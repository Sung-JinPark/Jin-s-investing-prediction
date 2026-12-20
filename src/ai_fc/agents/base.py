"""ResearchAgent — 프로필 프롬프트 + web_search 호출 → EvidenceBrief."""

from __future__ import annotations

from datetime import date

import anthropic

from .. import config
from ..llm import PipelineBudget, research_call
from ..llm_provider import LLMProvider
from ..models import EvidenceBrief, Question
from .profiles import PROFILE_SETS, get_profile


def _user_prompt(q: Question, today: date) -> str:
    snapshots = "\n".join(f"- {s}" for s in q.required_snapshots) or "- (명시된 필수 스냅샷 없음)"
    deadline = (
        q.deadline.isoformat() if q.deadline_kind == "fixed" and q.deadline
        else f"rolling {q.rolling_days}일" if q.deadline_kind == "rolling"
        else "미확정 — 발표/이벤트 일자를 반드시 확인해 보고할 것"
    )
    return f"""오늘: {today.isoformat()} (KST)

[예측 질문]
{q.question}

[판정 기준] {q.resolution}
[판정 출처] {q.resolution_source}
[기한] {deadline}
[도메인] {q.domain}

[반드시 확정해야 할 스냅샷 값]
{snapshots}

위 질문의 판정에 필요한 정보를 당신의 프로필 임무에 따라 조사해 보고하세요."""


def run_research(client: anthropic.Anthropic, q: Question, n_agents: int,
                 budget: PipelineBudget, today: date) -> list[EvidenceBrief]:
    profiles = PROFILE_SETS.get(n_agents, PROFILE_SETS[2])
    assert "devil" in profiles, "데블스 애드버킷 생략 금지"
    user = _user_prompt(q, today)

    # v3 WS-B lite 티어: 검색량·분량만 축소 — 프로필 구성(데블스 포함)은 불변 (헌법)
    # T05(2026-09-11): lite 은퇴 — 은퇴일 이후에는 등록값이 lite 여도 standard 로 돈다.
    from ..registry import effective_tier
    lite = effective_tier(q, today) == "lite"
    words = config.LITE_RESEARCH_WORDS if lite else 900
    max_uses = config.LITE_SEARCH_MAX_USES if lite else None

    def brief(profile: str, text: str, n_sources: int, usage) -> EvidenceBrief:
        if not text:
            raise RuntimeError(f"{profile} 에이전트가 빈 보고서 반환")
        return EvidenceBrief(profile=profile, text=text, sources_count=n_sources,
                             cost_usd=usage.cost_usd,
                             input_tokens=usage.input_tokens,
                             output_tokens=usage.output_tokens,
                             request_id=usage.request_id,
                             cached_input_tokens=usage.cached_input_tokens,
                             web_search_calls=usage.web_search_calls)

    if use_batch_transport(client, q, today):
        # Batch API (2026-12-21): 프로필 전부를 배치 하나로 — 검색 한도는 API 가 배치
        # 안에서 조절한다. 요청 본문은 동기 경로와 같다.
        outs = client.research_many(
            [(get_profile(p, words), user, max_uses) for p in profiles], budget,
            question_id=q.question_id)
        return [brief(p, *out) for p, out in zip(profiles, outs)]

    def one(profile: str) -> EvidenceBrief:
        if isinstance(client, LLMProvider):
            text, n_sources, usage = client.research(
                get_profile(profile, words), user, budget,
                max_search_uses=max_uses)
        else:  # Backward-compatible seam used by existing tests and local callers.
            text, n_sources, usage = research_call(
                client, get_profile(profile, words), user, budget,
                max_search_uses=max_uses)
        return brief(profile, text, n_sources, usage)

    # 순차 실행 — 병렬 시 서버사이드 web_search 분당 한도를 버스트로 초과
    # ("Server tool use limit exceeded", 2026-07-15 실측). 벽시계보다 회수율 우선.
    return [one(p) for p in profiles]


def use_batch_transport(client, q: Question, today: date) -> bool:
    """리서치를 Batch API 로 보낼지. 배치를 지원하는 제공자 + 설정 batch + 마감 당일 아님.

    마감 당일(고정 기한 == 오늘) 질문은 배치 결과가 자정을 넘기면 기한 경과로 기록이
    막히고 돈만 남는다 — 그런 질문은 동기 경로로 돈다.
    """
    transport = config.RESEARCH_TRANSPORT
    if transport not in ("batch", "sync"):
        raise ValueError(f"AI_FC_RESEARCH_TRANSPORT 는 batch|sync: {transport!r}")
    if transport != "batch" or not callable(getattr(client, "research_many", None)):
        return False
    if q.deadline_kind == "fixed" and q.deadline and (q.deadline - today).days < 1:
        return False
    return True
