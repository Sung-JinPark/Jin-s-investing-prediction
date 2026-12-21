"""Anthropic 래퍼: 재시도·토큰/검색 미터링·예산 중단.

- 리서치: messages.create + 서버사이드 web_search_20260209 (pause_turn 루프 처리)
- 추론: messages.create + **직접 검증** (structured outputs)
  — messages.parse 를 쓰지 않는 이유는 reasoning_call 독스트링 참조
- 모든 호출의 비용을 계산해 PipelineBudget에 가산. 초과 시 즉시 중단.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field

import anthropic
from pydantic import ValidationError

from . import config
from .schemas import ForecastResult

#: SDK 가 스키마를 API 로 보내기 전에 거치는 변환. 내부 모듈이라 이동에 대비해 방어한다.
try:  # pragma: no cover - SDK 배치에 따라 달라진다
    from anthropic.lib._parse._transform import transform_schema as _transform_schema
except Exception:  # noqa: BLE001
    _transform_schema = None


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    request_id: str | None = None
    cached_input_tokens: int = 0
    web_search_calls: int = 0


@dataclass
class PipelineBudget:
    limit_usd: float
    spent_usd: float = 0.0
    calls: list[Usage] = field(default_factory=list)

    def add(self, usage: Usage) -> None:
        self.calls.append(usage)
        self.spent_usd += usage.cost_usd

    def ensure_room(self, stage: str) -> None:
        if self.spent_usd >= self.limit_usd:
            raise BudgetExceeded(
                f"파이프라인 예산 초과: ${self.spent_usd:.2f} >= ${self.limit_usd:.2f} ({stage} 전 중단)")


def _cost(model: str, input_tokens: int, output_tokens: int, *,
          cache_write_tokens: int = 0, cache_read_tokens: int = 0,
          web_search_calls: int = 0, token_price_factor: float = 1.0) -> float:
    """실청구 단가 합산 — 상한 가드의 거짓말 교정 (2026-10-28).

    이전 구현은 (a) 웹서치 건당 요금($10/1k)을 더하지 않았고 (b) 캐시 쓰기 1.25x
    할증을 1.0x로 셌다. 2026-10-26 Console 청구 실측: 원장 $14.89 vs 실청구 $29.43
    — 월 상한($50) 가드가 실지출의 51%만 보고 있었다. C5-A4의 원칙("실패를 예산
    밖으로 빼면 상한이 거짓말이 된다")은 요금 항목 누락에도 똑같이 적용된다.

    token_price_factor: Batch API 는 토큰(캐시 쓰기·읽기 포함)만 50% 할인하고 웹검색
    건당 요금은 그대로다 (Pricing 문서, 2026-12-21 확인). 그래서 검색 요금에는 곱하지 않는다."""
    in_price, out_price = config.PRICES.get(model, (5.0, 25.0))
    tokens = ((input_tokens + 1.25 * cache_write_tokens + 0.1 * cache_read_tokens)
              / 1e6 * in_price
              + output_tokens / 1e6 * out_price)
    return (tokens * token_price_factor
            + web_search_calls * config.WEB_SEARCH_COST_PER_CALL)


def _usage_fields(usage) -> tuple[int, int]:
    """usage 객체와 원시 JSON dict 를 같은 규칙으로 읽는다.

    origin/main 의 `37ca3b66` 에서 가져왔다 — 그쪽은 raw-response 경로와 SDK 객체 경로를
    맞추려고 만들었고 그 경로는 2026-09-11 병합에서 없어졌지만, 이 함수는 남길 값어치가
    있다: **속성 접근을 기본값 있는 getattr 로 바꾼다.** `u.input_tokens` 를 직접 읽으면
    SDK 가 필드를 바꾸는 날 `_usage_of` 가 AttributeError 로 터지고, 그 호출은
    `budget.add` **전**이라 비용이 통째로 사라진다 — 2026-09-11 에 $1.564 를 태운 것과
    정확히 같은 실패 모양이다.
    """
    read = usage.get if isinstance(usage, dict) else (
        lambda key, default=0: getattr(usage, key, default))

    def count(key: str) -> int:
        return int(read(key, 0) or 0)

    # 서버사이드 검색의 과금 건수는 usage.server_tool_use.web_search_requests 가
    # 정본이다 (응답 블록 수 세기는 재시도·필터링 서브턴에서 어긋난다 — 2026-10-28).
    stu = read("server_tool_use", None)
    if isinstance(stu, dict):
        searches = int(stu.get("web_search_requests", 0) or 0)
    elif stu is not None:
        searches = int(getattr(stu, "web_search_requests", 0) or 0)
    else:
        searches = 0
    return (count("input_tokens"), count("output_tokens"),
            count("cache_creation_input_tokens"), count("cache_read_input_tokens"),
            searches)


def _usage_of(resp, model: str, *, token_price_factor: float = 1.0) -> Usage:
    raw_in, out, cache_write, cache_read, searches = _usage_fields(resp.usage)
    # ledger input_tokens 열의 의미(캐시 블렌드: 쓰기 1x + 읽기 ~0.1x)는 소급
    # 변경하지 않는다. 비용만 실청구 단가(쓰기 1.25x·읽기 0.1x·검색 건당)로 센다.
    inp = raw_in + cache_write + cache_read // 10
    return Usage(inp, out,
                 _cost(model, raw_in, out, cache_write_tokens=cache_write,
                       cache_read_tokens=cache_read, web_search_calls=searches,
                       token_price_factor=token_price_factor),
                 request_id=getattr(resp, "id", None),
                 cached_input_tokens=cache_read, web_search_calls=searches)


def _with_retries(fn):
    last = None
    for attempt in range(config.LLM_MAX_RETRIES):
        try:
            return fn()
        except (anthropic.RateLimitError, anthropic.InternalServerError,
                anthropic.APIConnectionError) as exc:
            last = exc
            time.sleep(2 ** attempt * 2)
        # BadRequest 등 4xx는 재시도 없이 즉시 전파
    raise last


#: 리서치 1회(검색 시도 1회)당 응답 수 상한 — 첫 응답 + pause_turn 재개. 동기·배치 공통.
RESEARCH_MAX_RESPONSES = 5


def _research_params(model: str, system: str, messages: list, search_limit: int) -> dict:
    """리서치 요청 본문. 동기 경로와 배치 경로가 **같은 요청**을 보내도록 한 곳에서 만든다
    (배치는 전송 방식만 다르고 모델·프롬프트·도구는 바뀌지 않는다)."""
    return dict(
        model=model,
        max_tokens=config.RESEARCH_MAX_TOKENS,
        system=system,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        tools=[{"type": "web_search_20260209", "name": "web_search",
                "max_uses": search_limit}],
        messages=messages,
        # 자동 캐싱 (2026-12-21). 서버 측 검색 루프는 반복마다 누적 맥락(검색 결과
        # 포함)을 입력으로 다시 읽는다 — 캐시가 없으면 그걸 매번 정가로 낸다(원장
        # 2026-09-11~11-14: 리서치 호출당 입력 ~17만 토큰, cached 0, 입력이 지출의 75%).
        # 요청에 캐싱이 켜져 있으면 서버가 도구 결과 뒤에 5분 캐시 쓰기를 끼워 넣어
        # 다음 반복·pause_turn 재개가 0.1x 로 읽는다. 모델·프롬프트·출력은 그대로다.
        cache_control={"type": "ephemeral"},
    )


def research_call(client: anthropic.Anthropic, system: str, user: str,
                  budget: PipelineBudget,
                  max_search_uses: int | None = None) -> tuple[str, int, Usage]:
    """웹서치 리서치 1회. (본문 텍스트, 검색결과 블록 수, 사용량) 반환.

    max_search_uses: per-call 검색 상한 (v3 WS-B lite 티어) — None이면 전역 기본.
    검색이 전멸(성공 0건 + 오류 블록 존재 — 분당 검색 한도 초과 등)하면
    65초 냉각 후 1회 재실행한다. 재시도 비용도 예산에 정직하게 가산.
    """
    model = config.RESEARCH_MODEL
    search_limit = max_search_uses if max_search_uses is not None \
        else config.WEB_SEARCH_MAX_USES
    total = Usage()

    for search_attempt in range(2):
        budget.ensure_room("research")
        messages = [{"role": "user", "content": user}]
        text_parts: list[str] = []
        n_sources = 0
        n_search_errors = 0

        for _ in range(RESEARCH_MAX_RESPONSES):  # pause_turn 연속 재개 상한
            resp = _with_retries(lambda: client.messages.create(
                **_research_params(model, system, messages, search_limit)))
            u = _usage_of(resp, model)
            total = Usage(total.input_tokens + u.input_tokens,
                          total.output_tokens + u.output_tokens,
                          total.cost_usd + u.cost_usd,
                          request_id=u.request_id or total.request_id,
                          cached_input_tokens=total.cached_input_tokens + u.cached_input_tokens,
                          web_search_calls=total.web_search_calls + u.web_search_calls)
            budget.add(u)

            for block in resp.content:
                if block.type == "text":
                    text_parts.append(block.text)
                elif block.type == "web_search_tool_result":
                    content = block.content
                    if isinstance(content, list):  # 오류 시 객체, 성공 시 리스트
                        n_sources += len(content)
                    else:
                        n_search_errors += 1

            if resp.stop_reason == "pause_turn":
                messages = messages + [{"role": "assistant", "content": resp.content}]
                continue
            if resp.stop_reason == "refusal":
                raise RuntimeError("리서치 호출이 refusal로 종료됨")
            break

        if n_sources == 0 and n_search_errors > 0 and search_attempt == 0:
            time.sleep(65)  # 분당 검색 한도 냉각
            continue
        return "\n".join(text_parts).strip(), n_sources, total

    return "\n".join(text_parts).strip(), n_sources, total


# ── 배치 리서치 (2026-12-21) ─────────────────────────────────────────
# Message Batches API: 토큰 50% 할인, 웹검색 지원, 결과는 최대 24시간 안에 온다.
# 요청 본문은 _research_params 그대로 — 전송 방식만 다르다. 동기 research_call 의
# 규칙(pause_turn 재개 상한·검색 전멸 시 1회 재시도·refusal 중단·전 호출 예산 가산)을
# 요청 단위 상태기계로 옮겼다. 한 라운드 = 아직 할 일이 남은 요청들을 담은 배치 1개.


class ResearchBatchError(RuntimeError):
    pass


@dataclass
class _ResearchJob:
    system: str
    user: str
    search_limit: int
    messages: list = field(default_factory=list)
    text_parts: list[str] = field(default_factory=list)
    n_sources: int = 0
    n_search_errors: int = 0
    responses: int = 0          # 이번 검색 시도에서 받은 응답 수
    search_attempt: int = 0
    transient_retries: int = 0
    total: Usage = field(default_factory=Usage)
    pending: bool = True
    cool_down: bool = False     # 다음 제출 전에 검색 한도 냉각이 필요한가
    failure: str | None = None

    def __post_init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.messages = [{"role": "user", "content": self.user}]
        self.text_parts = []
        self.n_sources = 0
        self.n_search_errors = 0
        self.responses = 0

    def add_usage(self, u: Usage) -> None:
        t = self.total
        self.total = Usage(t.input_tokens + u.input_tokens,
                           t.output_tokens + u.output_tokens,
                           t.cost_usd + u.cost_usd,
                           request_id=u.request_id or t.request_id,
                           cached_input_tokens=t.cached_input_tokens + u.cached_input_tokens,
                           web_search_calls=t.web_search_calls + u.web_search_calls)

    def absorb(self, msg) -> None:
        """성공 응답 하나를 반영하고 다음 할 일(재개·재시도·완료)을 정한다."""
        self.responses += 1
        for block in msg.content:
            if block.type == "text":
                self.text_parts.append(block.text)
            elif block.type == "web_search_tool_result":
                if isinstance(block.content, list):  # 오류 시 객체, 성공 시 리스트
                    self.n_sources += len(block.content)
                else:
                    self.n_search_errors += 1
        if msg.stop_reason == "refusal":
            self.pending, self.failure = False, "리서치 호출이 refusal로 종료됨"
            return
        if msg.stop_reason == "pause_turn" and self.responses < RESEARCH_MAX_RESPONSES:
            self.messages = self.messages + [{"role": "assistant", "content": msg.content}]
            return
        if self.n_sources == 0 and self.n_search_errors > 0 and self.search_attempt == 0:
            self.search_attempt = 1
            self.cool_down = True
            self.reset()
            return
        self.pending = False

    def result(self) -> tuple[str, int, Usage]:
        return "\n".join(self.text_parts).strip(), self.n_sources, self.total


def _journal(path, event: dict) -> None:
    """배치 저널(append-only JSONL). 프로세스가 대기 중에 죽어도 제출된 배치는 끝까지
    돌고 청구된다 — 저널이 있어야 다음 실행이 그 비용을 원장에 넣을 수 있다."""
    if path is None:
        return
    from datetime import datetime, timezone
    from pathlib import Path
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    row = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), **event}
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def _wait_for_batch(client, batch_id: str, deadline: float) -> bool:
    """끝나면 True, 대기 상한을 넘기면 False."""
    while True:
        batch = _with_retries(lambda: client.messages.batches.retrieve(batch_id))
        if batch.processing_status == "ended":
            return True
        if time.monotonic() >= deadline:
            return False
        time.sleep(config.RESEARCH_BATCH_POLL_SECONDS)


def _batch_usages(client, batch_id: str, model: str):
    """끝난 배치의 (custom_id, result, Usage|None). 성공 결과만 청구된다."""
    for item in _with_retries(lambda: list(client.messages.batches.results(batch_id))):
        res = item.result
        usage = None
        if res.type == "succeeded":
            usage = _usage_of(res.message, model,
                              token_price_factor=config.BATCH_TOKEN_PRICE_FACTOR)
        yield item.custom_id, res, usage


def research_batch(client: anthropic.Anthropic,
                   jobs: list[tuple[str, str, int | None]],
                   budget: PipelineBudget, *,
                   question_id: str = "",
                   journal_path=None) -> list[tuple[str, int, Usage]]:
    """리서치 여러 건(system, user, max_search_uses)을 배치로 실행한다.

    반환은 research_call 과 같은 (본문, 검색결과 블록 수, 사용량) 목록, 입력 순서 그대로.
    성공 응답은 전부 예산에 가산한 뒤에야 실패를 올린다 — 청구된 돈은 원장에 남아야 한다.
    """
    model = config.RESEARCH_MODEL
    states = [_ResearchJob(system, user,
                           limit if limit is not None else config.WEB_SEARCH_MAX_USES)
              for system, user, limit in jobs]
    deadline = time.monotonic() + config.RESEARCH_BATCH_MAX_WAIT_SECONDS
    max_rounds = 2 * (RESEARCH_MAX_RESPONSES + 1) + 1

    for _ in range(max_rounds):
        active = [(i, s) for i, s in enumerate(states) if s.pending]
        if not active:
            break
        budget.ensure_room("research:batch")
        if any(s.cool_down for _, s in active):
            time.sleep(65)  # 검색 전멸 재시도 — 동기 경로와 같은 냉각
            for _, s in active:
                s.cool_down = False
        requests = [{"custom_id": f"r{i}",
                     "params": _research_params(model, s.system, s.messages, s.search_limit)}
                    for i, s in active]
        batch = _with_retries(lambda: client.messages.batches.create(requests=requests))
        _journal(journal_path, {"event": "submitted", "batch_id": batch.id,
                                "question_id": question_id,
                                "custom_ids": [r["custom_id"] for r in requests]})
        print(f"  [batch] {batch.id} 제출 — 요청 {len(requests)}건, 완료 대기", flush=True)

        finished = _wait_for_batch(client, batch.id, deadline)
        if not finished:
            _with_retries(lambda: client.messages.batches.cancel(batch.id))
            # 취소는 진행 중 요청을 끝까지 돌리거나 버린다 — 끝난 뒤 청구분을 회수한다.
            _wait_for_batch(client, batch.id, float("inf"))

        for custom_id, res, usage in _batch_usages(client, batch.id, model):
            s = states[int(custom_id[1:])]
            if usage is not None:
                budget.add(usage)
                s.add_usage(usage)
                if finished:
                    s.absorb(res.message)
                continue
            if res.type == "errored":
                err = getattr(getattr(res, "error", None), "error", None)
                kind = getattr(err, "type", "unknown")
                if kind != "invalid_request_error" and s.transient_retries < 1:
                    s.transient_retries += 1  # 같은 요청 재제출 (오류 요청은 청구되지 않는다)
                    continue
                s.pending, s.failure = False, f"배치 요청 오류: {kind}"
            elif finished:
                s.pending, s.failure = False, f"배치 요청 {res.type}"
        _journal(journal_path, {"event": "settled", "batch_id": batch.id,
                                "question_id": question_id})
        if not finished:
            raise ResearchBatchError(
                f"배치 대기 상한 {config.RESEARCH_BATCH_MAX_WAIT_SECONDS}s 초과 — "
                f"{batch.id} 취소, 청구분은 예산에 가산함")
        failures = [s.failure for s in states if s.failure]
        if failures:
            raise ResearchBatchError("; ".join(failures))
    if any(s.pending for s in states):
        raise ResearchBatchError("배치 라운드 상한 초과")

    return [s.result() for s in states]


def reconcile_research_batches(client: anthropic.Anthropic, journal_path, *,
                               min_age_seconds: float | None = None) -> list[tuple[str, Usage]]:
    """저널에 제출만 있고 정산이 없는 배치(대기 중 프로세스가 죽은 경우)의 청구분을 회수한다.

    제출 후 min_age_seconds(기본: 대기 상한 + 1시간)가 지난 배치만 고아로 본다 — 그보다
    어린 배치는 다른 실행이 아직 회수 중일 수 있다. 끝난 배치만 정산하고, 아직 도는 배치는
    다음 실행으로 미룬다. 반환: (question_id, Usage).
    """
    from datetime import datetime, timezone
    from pathlib import Path
    p = Path(journal_path)
    if not p.exists():
        return []
    if min_age_seconds is None:
        min_age_seconds = config.RESEARCH_BATCH_ORPHAN_AGE_SECONDS
    now = datetime.now(timezone.utc)
    submitted: dict[str, tuple[str, str]] = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("event") == "submitted":
            submitted[row["batch_id"]] = (row.get("question_id", ""), row.get("ts", ""))
        elif row.get("event") == "settled":
            submitted.pop(row.get("batch_id"), None)
    model = config.RESEARCH_MODEL
    out: list[tuple[str, Usage]] = []
    for batch_id, (question_id, ts) in submitted.items():
        try:
            age = (now - datetime.fromisoformat(ts)).total_seconds()
        except (TypeError, ValueError):
            age = float("inf")  # 시각이 없거나 깨진 행은 오래된 것으로 본다
        if age < min_age_seconds:
            continue
        batch = _with_retries(lambda: client.messages.batches.retrieve(batch_id))
        if batch.processing_status != "ended":
            continue
        for _, _, usage in _batch_usages(client, batch_id, model):
            if usage is not None:
                out.append((question_id, usage))
        _journal(p, {"event": "settled", "batch_id": batch_id,
                     "question_id": question_id, "reconciled": True})
    return out


def structured_call(client: anthropic.Anthropic, system: str, user: str,
                    budget: PipelineBudget, output_format,
                    max_tokens: int = 2000):
    """소형 구조화 호출 (WS6 divergence 사후 리뷰 등). 파싱 실패 시 예외."""
    budget.ensure_room("structured")
    model = config.REASONING_MODEL
    resp = _with_retries(lambda: client.messages.parse(
        model=model, max_tokens=max_tokens, system=system,
        messages=[{"role": "user", "content": user}],
        output_format=output_format))
    usage = _usage_of(resp, model)
    budget.add(usage)
    parsed = resp.parsed_output
    if parsed is None:
        raise RuntimeError("structured 출력 파싱 실패")
    return parsed, usage


#: 계약 위반 시 **단 한 번** 붙이는 교정 지시. 확률을 바꾸라고 하지 않는다.
CONTRACT_RETRY_HINT = """

---
[계약 교정 — 직전 출력이 산술 계약을 위반했다]
위반 내용: {error}

**최종 확률(probability)은 절대 바꾸지 마라.** 고쳐야 하는 것은 판단이 아니라 **기록**이다.
절차 [4] 프리모템에서 확률을 재조정했다면, 그 재조정을 `adjustments` 에 항목으로 **추가**해
`anchor_pct + Σ(부호 있는 delta_pp) == probability` 가 성립하게 만들어라.
같은 확률 그대로, 조정 항목만 빠짐없이 채워 다시 출력하라."""


def _dump_reasoning_raw(attempt: int, text: str) -> None:
    """추론 원문을 스크래치에 남긴다. 실패해도 파이프라인을 막지 않는다.

    이 덤프가 없으면 계약 위반으로 죽었을 때 **무엇이 왜 틀렸는지 알 길이 없다** —
    2026-09-11 실측에서 정확히 그 상태였다.
    """
    try:
        scratch = config.SCRATCH_DIR
        scratch.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        (scratch / f"{stamp}_reasoning_attempt{attempt}.json").write_text(text, encoding="utf-8")
    except Exception:  # noqa: BLE001 - 진단 보조는 파이프라인을 막지 않는다
        pass


def json_output_format() -> dict | None:
    """`messages.parse` 가 서버로 보내는 것과 **동일한** `output_config.format` 객체.

    parse 의 구성(resources/messages/messages.py)을 그대로 따른다:
        schema = TypeAdapter(output_format).json_schema()
        JSONOutputFormatParam(schema=transform_schema(schema), type="json_schema")

    래퍼(`type: json_schema`)를 빼먹으면 서버가 400 으로 거절한다
    (`output_config.format.type: Input should be 'json_schema'`) — 2026-09-11 실측.
    그래서 이 구성은 테스트에서 parse 의 실제 전송 바디와 대조해 고정한다.
    """
    if _transform_schema is None:
        return None
    from pydantic import TypeAdapter

    schema = TypeAdapter(ForecastResult).json_schema()
    return {"type": "json_schema", "schema": _transform_schema(schema)}


def _reasoning_once(client: anthropic.Anthropic, system: str, user: str,
                    budget: PipelineBudget, model: str, attempt: int) -> tuple[str, Usage]:
    """추론 API 1회. **응답을 받으면 무엇이 실패하든 비용을 먼저 계상한다.**"""
    output_config: dict = {"effort": "high"}
    fmt = json_output_format()
    if fmt is not None:
        output_config["format"] = fmt

    resp = _with_retries(lambda: client.messages.create(
        model=model,
        max_tokens=config.REASONING_MAX_TOKENS,
        system=[{"type": "text", "text": system,
                 "cache_control": {"type": "ephemeral"}}],  # 다질문 연속 실행 시 캐시
        thinking={"type": "adaptive"},
        output_config=output_config,
        messages=[{"role": "user", "content": user}],
    ))
    usage = _usage_of(resp, model)
    budget.add(usage)          # ← 검증보다 먼저. 응답은 이미 과금됐다.

    text = "".join(block.text for block in (resp.content or [])
                   if getattr(block, "type", None) == "text")
    _dump_reasoning_raw(attempt, text)

    if getattr(resp, "stop_reason", None) == "refusal":
        raise RuntimeError("추론 호출이 refusal로 종료됨")
    if not text.strip():
        raise RuntimeError("추론 출력이 비어 있다 — 기록하지 않고 중단")
    return text, usage


def _peek_probability(text: str) -> int | None:
    """계약 검증 **전에** 확률만 훔쳐본다 — 교정 재시도가 판단을 바꿨는지 감시하려고."""
    try:
        value = json.loads(text).get("probability")
    except Exception:  # noqa: BLE001
        return None
    return value if isinstance(value, int) else None


def reasoning_call(client: anthropic.Anthropic, system: str, user: str,
                   budget: PipelineBudget) -> tuple[ForecastResult, Usage]:
    """추론 코어 1회 — structured output 강제. 파싱 실패 시 예외 (숫자 추측 금지).

    ## 왜 `messages.parse` 를 쓰지 않는가 (2026-09-11 실측 결함)

    SDK 의 `messages.parse` 는 HTTP 응답을 받은 뒤 **post-parser 안에서**
    `TypeAdapter(ForecastResult).validate_json` 을 돌린다. 그런데 `ForecastResult` 는
    `@model_validator` 로 `anchor_pct + Σ(부호 있는 delta_pp) == probability` 항등식을
    강제하고, 이 **교차 필드 항등식은 JSON Schema 로 표현할 수 없어 서버가 막아주지
    못한다** (SDK 의 `transform_schema` 는 `minimum`/`maximum` 조차 description 문자열로
    강등한다). 즉 계약 전량이 클라이언트 전용이다.

    결과: 위반 응답이 오면 `ValidationError` 가 `messages.parse` **안에서** 터져
    `budget.add()` 에 도달하지 못한다. 응답은 이미 과금됐는데 **사용량도 원문도 남지
    않아** 사후 진단이 불가능하다. 2026-09-11 `asml-eps-beat-2026q3` 실행이 정확히 이
    경로로 죽었다 — `cost_log.csv` 에 리서치 2행만 남고 추론 행이 없었다($1.564 소모,
    기록 0). OpenAI 경로는 `budget.add` 가 `model_validate` 보다 먼저라 같은 위반이
    3행을 남기므로, 이 비대칭 때문에 결함이 두 달간 드러나지 않았다.

    그래서 `create` 로 받아 **먼저 계상하고 원문을 남긴 뒤** 검증한다.

    ## 교정 재시도는 기록을 고치지 판단을 고치지 않는다

    항등식 위반은 대개 **기록 누락**이다 — 절차 [4] 프리모템에서 확률을 재조정하고도
    그 재조정을 `adjustments` 에 적지 않으면 합이 안 맞는다. 그래서 한 번만, 확률을
    바꾸지 말라고 명시해 재요청한다. 재시도가 확률을 바꾸면 **그 자체를 실패로 본다** —
    교정이 판단을 움직이면 그건 교정이 아니다.
    """
    budget.ensure_room("reasoning")
    model = config.REASONING_MODEL

    text, usage = _reasoning_once(client, system, user, budget, model, attempt=1)
    try:
        parsed = ForecastResult.model_validate_json(text)
    except ValidationError as exc:
        first_probability = _peek_probability(text)
        budget.ensure_room("reasoning:contract-retry")
        retry_user = user + CONTRACT_RETRY_HINT.format(error=str(exc)[:500])
        text, usage = _reasoning_once(client, system, retry_user, budget, model, attempt=2)
        parsed = ForecastResult.model_validate_json(text)   # 또 터지면 그대로 전파
        if first_probability is not None and parsed.probability != first_probability:
            raise RuntimeError(
                f"계약 교정 재시도가 확률을 바꿨다: {first_probability} → {parsed.probability}. "
                "교정은 기록을 고치는 것이지 판단을 고치는 것이 아니다 — 기록하지 않고 중단"
            ) from exc

    if not (1 <= parsed.probability <= 99) or parsed.ci80_lo > parsed.ci80_hi:
        raise RuntimeError(f"추론 출력 검증 실패: p={parsed.probability}, "
                           f"ci=[{parsed.ci80_lo},{parsed.ci80_hi}]")
    return parsed, usage
