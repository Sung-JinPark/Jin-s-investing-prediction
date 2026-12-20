"""배치 리서치 경로 (2026-12-21 사용자 지시 "배치 전환 진행").

고정하는 것:
- 배치 요청 본문이 동기 경로(_research_params)와 같다 — 전송 방식만 다르다.
- 토큰은 50% 할인, 웹검색 건당 요금은 그대로 원장에 들어간다.
- pause_turn 재개·검색 전멸 1회 재시도·refusal 중단·일시 오류 1회 재제출이 동기 경로 규칙과 같다.
- 성공 응답은 실패를 올리기 전에 전부 예산에 가산된다 (청구된 돈은 원장에 남는다).
- 대기 상한을 넘기면 취소하고 청구분을 회수한 뒤 실패한다.
- 저널: 제출/정산이 남고, 대기 중 죽은 배치는 다음 실행이 정산한다.
"""
from __future__ import annotations

import json
from datetime import date, datetime, timezone
from types import SimpleNamespace

import pytest

from ai_fc import config, llm
from ai_fc.agents import base as agents_base
from ai_fc.llm import PipelineBudget, ResearchBatchError
from ai_fc.llm_provider import AnthropicProvider


def _usage(inp=0, out=0, read=0, searches=0):
    return SimpleNamespace(input_tokens=inp, output_tokens=out,
                           cache_creation_input_tokens=0, cache_read_input_tokens=read,
                           server_tool_use=SimpleNamespace(web_search_requests=searches))


def _msg(text=None, stop="end_turn", sources=0, search_error=False, **usage):
    content = []
    if sources:
        content.append(SimpleNamespace(type="web_search_tool_result", content=[1] * sources))
    if search_error:
        content.append(SimpleNamespace(type="web_search_tool_result",
                                       content=SimpleNamespace(error_code="too_many_requests")))
    if text is not None:
        content.append(SimpleNamespace(type="text", text=text))
    return SimpleNamespace(id="msg", stop_reason=stop, content=content, usage=_usage(**usage))


def _ok(message):
    return SimpleNamespace(type="succeeded", message=message)


def _err(kind):
    return SimpleNamespace(type="errored", error=SimpleNamespace(error=SimpleNamespace(type=kind)))


class FakeBatches:
    """라운드마다 custom_id -> result 를 돌려주는 가짜 Batches API."""

    def __init__(self, rounds, *, never_ends=False):
        self.rounds = list(rounds)
        self.created: list[list[dict]] = []
        self.canceled: list[str] = []
        self.never_ends = never_ends
        self._results: dict[str, dict] = {}

    def create(self, requests):
        batch_id = f"msgbatch_{len(self.created) + 1}"
        self.created.append(requests)
        self._results[batch_id] = self.rounds.pop(0)
        return SimpleNamespace(id=batch_id, processing_status="in_progress")

    def retrieve(self, batch_id):
        ended = (not self.never_ends) or batch_id in self.canceled
        return SimpleNamespace(id=batch_id, processing_status="ended" if ended else "in_progress")

    def cancel(self, batch_id):
        self.canceled.append(batch_id)

    def results(self, batch_id):
        return [SimpleNamespace(custom_id=cid, result=res)
                for cid, res in self._results[batch_id].items()]


def _client(batches):
    return SimpleNamespace(messages=SimpleNamespace(batches=batches))


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch):
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)


def _jobs(n=2):
    return [(f"system-{i}", "user", None) for i in range(n)]


def test_batch_runs_every_profile_in_one_batch_with_the_sync_request_body(tmp_path):
    batches = FakeBatches([{
        "r0": _ok(_msg("보고서 A", sources=3, inp=100_000, out=4_000, searches=3)),
        "r1": _ok(_msg("보고서 B", sources=2, inp=50_000, out=2_000, searches=2)),
    }])
    budget = PipelineBudget(limit_usd=10.0)
    journal = tmp_path / "db" / "research_batches.jsonl"

    out = llm.research_batch(_client(batches), _jobs(), budget,
                             question_id="q1", journal_path=journal)

    assert [o[0] for o in out] == ["보고서 A", "보고서 B"]
    assert [o[1] for o in out] == [3, 2]
    assert len(batches.created) == 1
    sent = batches.created[0][0]["params"]
    assert sent == llm._research_params(config.RESEARCH_MODEL, "system-0",
                                        [{"role": "user", "content": "user"}],
                                        config.WEB_SEARCH_MAX_USES)
    assert sent["cache_control"] == {"type": "ephemeral"}
    # 토큰 50% + 검색 건당 요금 그대로
    expected_a = (100_000 / 1e6 * 5 + 4_000 / 1e6 * 25) * 0.5 + 3 * config.WEB_SEARCH_COST_PER_CALL
    assert out[0][2].cost_usd == pytest.approx(expected_a)
    assert budget.spent_usd == pytest.approx(sum(o[2].cost_usd for o in out))
    events = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines()]
    assert [e["event"] for e in events] == ["submitted", "settled"]
    assert events[0]["question_id"] == "q1"


def test_pause_turn_continues_in_a_follow_up_batch_with_only_that_request():
    paused = _msg("앞부분", stop="pause_turn", sources=2, inp=10_000)
    batches = FakeBatches([
        {"r0": _ok(paused), "r1": _ok(_msg("B", sources=1, inp=5_000))},
        {"r0": _ok(_msg("뒷부분", sources=1, inp=20_000))},
    ])

    out = llm.research_batch(_client(batches), _jobs(), PipelineBudget(limit_usd=10.0))

    assert out[0][0] == "앞부분\n뒷부분"
    assert out[0][1] == 3
    second = batches.created[1]
    assert [r["custom_id"] for r in second] == ["r0"]
    assert second[0]["params"]["messages"][-1] == {"role": "assistant", "content": paused.content}


def test_search_wipeout_retries_once_from_scratch_like_the_sync_path():
    batches = FakeBatches([
        {"r0": _ok(_msg("검색 실패 본문", search_error=True, inp=1_000))},
        {"r0": _ok(_msg("재시도 본문", sources=4, inp=2_000))},
    ])

    out = llm.research_batch(_client(batches), _jobs(1), PipelineBudget(limit_usd=10.0))

    assert out[0][0] == "재시도 본문"
    assert out[0][1] == 4
    assert batches.created[1][0]["params"]["messages"] == [{"role": "user", "content": "user"}]
    # 두 시도 모두 청구분은 합산된다
    assert out[0][2].input_tokens == 3_000


def test_refusal_fails_only_after_every_billed_response_is_counted():
    batches = FakeBatches([{
        "r0": _ok(_msg(None, stop="refusal", inp=1_000)),
        "r1": _ok(_msg("B", sources=1, inp=40_000)),
    }])
    budget = PipelineBudget(limit_usd=10.0)

    with pytest.raises(ResearchBatchError, match="refusal"):
        llm.research_batch(_client(batches), _jobs(), budget)

    assert len(budget.calls) == 2  # 실패 회차 원장(_persist_failed_costs)이 둘 다 본다


def test_transient_error_is_resubmitted_once_and_invalid_request_fails():
    batches = FakeBatches([
        {"r0": _err("overloaded_error"), "r1": _ok(_msg("B", sources=1))},
        {"r0": _ok(_msg("A", sources=1))},
    ])
    out = llm.research_batch(_client(batches), _jobs(), PipelineBudget(limit_usd=10.0))
    assert [o[0] for o in out] == ["A", "B"]

    bad = FakeBatches([{"r0": _err("invalid_request_error")}])
    with pytest.raises(ResearchBatchError, match="invalid_request_error"):
        llm.research_batch(_client(bad), _jobs(1), PipelineBudget(limit_usd=10.0))
    assert len(bad.created) == 1


def test_wait_limit_cancels_then_bills_what_already_ran(monkeypatch, tmp_path):
    monkeypatch.setattr(config, "RESEARCH_BATCH_MAX_WAIT_SECONDS", 0.0)
    batches = FakeBatches([{
        "r0": _ok(_msg("A", sources=1, inp=10_000)),
        "r1": SimpleNamespace(type="canceled"),
    }], never_ends=True)
    budget = PipelineBudget(limit_usd=10.0)
    journal = tmp_path / "j.jsonl"

    with pytest.raises(ResearchBatchError, match="대기 상한"):
        llm.research_batch(_client(batches), _jobs(), budget, journal_path=journal)

    assert batches.canceled == ["msgbatch_1"]
    assert len(budget.calls) == 1
    assert budget.spent_usd > 0
    assert journal.read_text(encoding="utf-8").count('"settled"') == 1


def test_reconcile_bills_ended_orphans_once_and_skips_running_batches(tmp_path):
    journal = tmp_path / "research_batches.jsonl"
    rows = [
        {"event": "submitted", "batch_id": "msgbatch_dead", "question_id": "q-dead"},
        {"event": "submitted", "batch_id": "msgbatch_running", "question_id": "q-run"},
        {"event": "submitted", "batch_id": "msgbatch_done", "question_id": "q-done"},
        {"event": "settled", "batch_id": "msgbatch_done", "question_id": "q-done"},
        # 방금 제출된 배치 — 다른 실행(다른 worktree)이 아직 회수 중일 수 있어 건드리지 않는다
        {"event": "submitted", "batch_id": "msgbatch_young", "question_id": "q-young",
         "ts": datetime.now(timezone.utc).isoformat(timespec="seconds")},
    ]
    journal.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")

    class Orphans:
        def retrieve(self, batch_id):
            assert batch_id != "msgbatch_young"
            status = "in_progress" if batch_id == "msgbatch_running" else "ended"
            return SimpleNamespace(id=batch_id, processing_status=status)

        def results(self, batch_id):
            assert batch_id == "msgbatch_dead"
            return [SimpleNamespace(custom_id="r0",
                                    result=_ok(_msg("A", inp=100_000, searches=2))),
                    SimpleNamespace(custom_id="r1", result=_err("api_error"))]

    settled = llm.reconcile_research_batches(_client(Orphans()), journal)

    assert [qid for qid, _ in settled] == ["q-dead"]
    assert settled[0][1].cost_usd == pytest.approx(
        100_000 / 1e6 * 5 * 0.5 + 2 * config.WEB_SEARCH_COST_PER_CALL)
    # 두 번째 정산은 아무것도 다시 청구하지 않는다
    assert llm.reconcile_research_batches(_client(Orphans()), journal) == []


def _question(deadline):
    return SimpleNamespace(question_id="q1", question="?", resolution="r",
                           resolution_source="s", deadline_kind="fixed", deadline=deadline,
                           rolling_days=None, domain="macro", required_snapshots=[])


def test_transport_choice(monkeypatch):
    provider = AnthropicProvider("client")
    today = date(2026, 12, 21)
    monkeypatch.setattr(config, "RESEARCH_TRANSPORT", "batch")
    assert agents_base.use_batch_transport(provider, _question(date(2026, 12, 31)), today)
    # 마감 당일은 동기 — 배치가 자정을 넘기면 기한 경과로 기록이 막힌다
    assert not agents_base.use_batch_transport(provider, _question(today), today)
    # 배치를 지원하지 않는 호출자(구형 클라이언트 seam·OpenAI)는 동기
    assert not agents_base.use_batch_transport(None, _question(date(2026, 12, 31)), today)
    monkeypatch.setattr(config, "RESEARCH_TRANSPORT", "sync")
    assert not agents_base.use_batch_transport(provider, _question(date(2026, 12, 31)), today)
    monkeypatch.setattr(config, "RESEARCH_TRANSPORT", "bogus")
    with pytest.raises(ValueError):
        agents_base.use_batch_transport(provider, _question(date(2026, 12, 31)), today)


def test_run_research_sends_profiles_through_research_many(monkeypatch):
    monkeypatch.setattr(config, "RESEARCH_TRANSPORT", "batch")
    calls = {}

    def fake_batch(client, jobs, budget, *, question_id="", journal_path=None):
        calls["jobs"], calls["qid"], calls["journal"] = jobs, question_id, journal_path
        return [(f"text-{i}", i + 1, llm.Usage(cost_usd=0.1)) for i in range(len(jobs))]

    monkeypatch.setattr(llm, "research_batch", fake_batch)
    provider = AnthropicProvider("client", batch_journal="journal.jsonl")

    briefs = agents_base.run_research(provider, _question(date(2026, 12, 31)), 2,
                                      PipelineBudget(limit_usd=10.0), date(2026, 12, 21))

    assert [b.profile for b in briefs] == ["general", "devil"]
    assert [b.text for b in briefs] == ["text-0", "text-1"]
    assert calls["qid"] == "q1" and calls["journal"] == "journal.jsonl"
    assert len(calls["jobs"]) == 2
