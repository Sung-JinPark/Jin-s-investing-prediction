"""Sprint 2 — orchestrator 파이프라인 테스트 (LLM 모킹, 합성 픽스처만)."""

from __future__ import annotations

import textwrap
from datetime import datetime
from pathlib import Path

import pytest

import ai_fc.orchestrator as orch
from ai_fc import config, files as F
from ai_fc.db import ingest
from ai_fc.models import EvidenceBrief
from ai_fc.aggregator import AggregateResult
from ai_fc.schemas import Adjustment, ForecastResult, SnapshotItem

REGISTRY = textwrap.dedent("""\
    version: 1
    updated: 2099-06-01
    questions:
      - id: fixture-coin-ath
        title: "픽스처코인 ATH"
        question: "픽스처코인이 2099-12-31까지 ATH를 경신할 확률은?"
        deadline: 2099-12-31
        resolution: "YES = 가공 거래소 신고가"
        resolution_source: "가공 거래소"
        domain: fixture
        cadence: "주 1회"
        schedule: [{per_week: 1}]
        action_link: "테스트"
        status: active
        created: 2099-06-01
        required_snapshots: ["기준가"]
        # WS1 등록필터 (v2): 컷오프 이후 created 질문은 근거 마커 필수 — 픽스처도 준수
        notes: "등록필터: (a) 픽스처 base rate 극단 — 테스트용"

      - id: fixture-tbd
        title: "기한 미정"
        question: "미정 질문?"
        deadline: null
        resolution: "YES = 가공"
        resolution_source: "가공"
        domain: fixture
        cadence: "주 1회"
        schedule: [{per_week: 1}]
        action_link: "테스트"
        status: active
        created: 2099-06-01
""")


def _fake_result(snapshot_value: str = "$123.45") -> ForecastResult:
    return ForecastResult(
        question_check="해소가능 — 진행",
        reference_class="가공 참조 클래스",
        base_rates=["가공 base rate 1", "가공 2", "가공 3"],
        anchor_pct=30,
        adjustments=[Adjustment(evidence="가공 증거", direction="up", delta_pp=5.0)],
        decomposition="가공 분해",
        premortem=["원인1", "원인2", "원인3"],
        probability=35, ci80_lo=20, ci80_hi=50,
        key_reasons=["근거1", "근거2", "근거3"],
        observables=["지표1", "지표2"],
        snapshots_filled=[SnapshotItem(name="기준가", value=snapshot_value)],
        unverified_notes=[],
    )


@pytest.fixture
def repo(tmp_path: Path, monkeypatch) -> Path:
    (tmp_path / "questions").mkdir()
    (tmp_path / "questions" / "registry.yaml").write_text(REGISTRY, encoding="utf-8")
    (tmp_path / "forecasts" / "2099").mkdir(parents=True)
    (tmp_path / "calibration").mkdir()
    (tmp_path / "calibration" / "ledger.csv").write_text(
        "resolved_date,question_id,forecast_id,forecast_date,probability,outcome,brier,domain,notes\n",
        encoding="utf-8")
    (tmp_path / "prompts").mkdir()
    (tmp_path / "prompts" / f"{config.PROMPT_VERSION}.md").write_text("절차", encoding="utf-8")

    monkeypatch.setattr(orch, "run_research", lambda *a, **k: [
        EvidenceBrief("general", "가공 종합 보고", 5, 0.30, 1000, 200),
        EvidenceBrief("devil", "가공 반대 보고", 3, 0.25, 800, 150),
    ])
    monkeypatch.setattr(orch.anthropic, "Anthropic", lambda **kw: object())
    monkeypatch.setattr(orch.config, "get_api_key", lambda: "sk-test-fixture")
    return tmp_path


def _patch_estimate(monkeypatch, result: ForecastResult) -> None:
    monkeypatch.setattr(orch.SingleRun, "estimate", lambda self, *a, **k: AggregateResult(
        probability=result.probability, ci80_lo=result.ci80_lo, ci80_hi=result.ci80_hi,
        result=result, runs=[result.probability]))


def test_forecast_writes_immutable_record(repo: Path, monkeypatch) -> None:
    _patch_estimate(monkeypatch, _fake_result())
    conn = ingest.connect(repo / "db" / "index.db")
    ingest.sync(conn, repo)

    msg = orch.run_forecast(conn, repo, "fixture-coin-ath", dry_run=False)
    assert "35%" in msg

    files = list(F.iter_forecast_files(repo / "forecasts"))
    assert len(files) == 1
    rec = F.parse_forecast_file(files[0])
    assert rec.probability == 35 and rec.round == 1
    assert rec.snapshots.get("기준가") == "$123.45"
    # 증거 부록 존재
    assert files[0].with_name(files[0].stem + "_evidence.md").exists()
    # DB 동기화됨
    n = conn.execute("SELECT COUNT(*) AS n FROM forecasts").fetchone()["n"]
    assert n == 1
    # 재실행 → r2 (배타적 생성, round 증가)
    msg2 = orch.run_forecast(conn, repo, "fixture-coin-ath", dry_run=False)
    assert "r2" in msg2


def test_dry_run_touches_nothing(repo: Path, monkeypatch) -> None:
    _patch_estimate(monkeypatch, _fake_result())
    conn = ingest.connect(repo / "db" / "index.db")
    msg = orch.run_forecast(conn, repo, "fixture-coin-ath", dry_run=True)
    assert "[DRY]" in msg
    assert list(F.iter_forecast_files(repo / "forecasts")) == []
    assert any((repo / "db" / "scratch").glob("*_r1.md"))  # 스크래치에만


def test_missing_snapshot_aborts_without_write(repo: Path, monkeypatch) -> None:
    _patch_estimate(monkeypatch, _fake_result(snapshot_value="NOT FOUND"))
    conn = ingest.connect(repo / "db" / "index.db")
    with pytest.raises(orch.PreflightError, match="스냅샷"):
        orch.run_forecast(conn, repo, "fixture-coin-ath")
    assert list(F.iter_forecast_files(repo / "forecasts")) == []


def test_tbd_deadline_aborts(repo: Path, monkeypatch) -> None:
    conn = ingest.connect(repo / "db" / "index.db")
    with pytest.raises(orch.PreflightError, match="deadline"):
        orch.run_forecast(conn, repo, "fixture-tbd")


@pytest.mark.parametrize(
    "now",
    [
        datetime(2099, 12, 30, 23, 59, 59),
        datetime(2099, 12, 31, 23, 59, 59),
    ],
    ids=["before-deadline", "deadline-day-kst"],
)
def test_official_write_allowed_through_kst_deadline_date(
    repo: Path, monkeypatch, now: datetime
) -> None:
    _patch_estimate(monkeypatch, _fake_result())
    monkeypatch.setattr(orch, "_now_kst", lambda: now)
    conn = ingest.connect(repo / "db" / "index.db")

    message = orch.run_forecast(conn, repo, "fixture-coin-ath", dry_run=False)

    assert "35%" in message
    assert len(list(F.iter_forecast_files(repo / "forecasts"))) == 1


def test_expired_active_question_cannot_write_official_revision(
    repo: Path, monkeypatch
) -> None:
    monkeypatch.setattr(orch, "_now_kst", lambda: datetime(2100, 1, 1, 0, 0, 0))
    conn = ingest.connect(repo / "db" / "index.db")
    ledger = repo / "calibration" / "ledger.csv"
    ledger_before = ledger.read_bytes()

    with pytest.raises(orch.PreflightError, match="기한.*경과"):
        orch.run_forecast(conn, repo, "fixture-coin-ath", dry_run=False)

    assert list(F.iter_forecast_files(repo / "forecasts")) == []
    assert ledger.read_bytes() == ledger_before


def test_official_write_rechecks_deadline_after_forecast_work(
    repo: Path, monkeypatch
) -> None:
    _patch_estimate(monkeypatch, _fake_result())
    calls = 0

    def advancing_clock() -> datetime:
        nonlocal calls
        calls += 1
        if calls == 1:
            return datetime(2099, 12, 31, 23, 59, 59)
        return datetime(2100, 1, 1, 0, 0, 0)

    monkeypatch.setattr(orch, "_now_kst", advancing_clock)
    conn = ingest.connect(repo / "db" / "index.db")

    with pytest.raises(orch.PreflightError, match="기한.*경과"):
        orch.run_forecast(conn, repo, "fixture-coin-ath", dry_run=False)

    assert list(F.iter_forecast_files(repo / "forecasts")) == []


def test_inconsistent_aggregate_is_rejected_before_official_write(
    repo: Path, monkeypatch
) -> None:
    invalid = _fake_result().model_copy(update={"probability": 36})
    _patch_estimate(monkeypatch, invalid)
    conn = ingest.connect(repo / "db" / "index.db")

    with pytest.raises(ValueError, match="signed adjustments"):
        orch.run_forecast(conn, repo, "fixture-coin-ath", dry_run=False)

    assert list(F.iter_forecast_files(repo / "forecasts")) == []


def test_lockfile_blocks_double_run(repo: Path, monkeypatch) -> None:
    _patch_estimate(monkeypatch, _fake_result())
    conn = ingest.connect(repo / "db" / "index.db")
    lock = repo / "db" / ".ai_fc.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    lock.write_text("")
    with pytest.raises(orch.PreflightError, match="락파일"):
        orch.run_forecast(conn, repo, "fixture-coin-ath")
    lock.unlink()


def _orphan_client(input_tokens: int):
    """대기 중 죽은 실행이 남긴 배치 하나(끝남, 성공 1건)를 돌려주는 가짜 클라이언트."""
    from types import SimpleNamespace
    usage = SimpleNamespace(input_tokens=input_tokens, output_tokens=0,
                            cache_creation_input_tokens=0, cache_read_input_tokens=0,
                            server_tool_use=SimpleNamespace(web_search_requests=1))
    msg = SimpleNamespace(id="msg_orphan", usage=usage, content=[], stop_reason="end_turn")
    batches = SimpleNamespace(
        retrieve=lambda batch_id: SimpleNamespace(id=batch_id, processing_status="ended"),
        results=lambda batch_id: [SimpleNamespace(
            custom_id="r0", result=SimpleNamespace(type="succeeded", message=msg))],
    )
    return SimpleNamespace(messages=SimpleNamespace(batches=batches))


def _write_orphan_journal(repo: Path) -> Path:
    import json
    journal = Path(config.RESEARCH_BATCH_JOURNAL)  # conftest 가 임시 경로로 돌려 둔다
    journal.parent.mkdir(parents=True, exist_ok=True)
    journal.write_text(json.dumps({"event": "submitted", "batch_id": "msgbatch_dead",
                                   "question_id": "q-old"}) + "\n", encoding="utf-8")
    return journal


def test_orphan_batch_costs_are_settled_into_the_ledger_before_research(
        repo: Path, monkeypatch) -> None:
    """배치 대기 중 프로세스가 죽어도 청구분은 다음 실행이 원장에 넣는다 (2026-12-21)."""
    _patch_estimate(monkeypatch, _fake_result())
    journal = _write_orphan_journal(repo)
    monkeypatch.setattr(orch.anthropic, "Anthropic", lambda **kw: _orphan_client(100_000))
    conn = ingest.connect(repo / "db" / "index.db")

    orch.run_forecast(conn, repo, "fixture-coin-ath", dry_run=False)

    ledger = (repo / "calibration" / "cost_log.csv").read_text(encoding="utf-8")
    assert "failed:batch-orphan:1" in ledger and "q-old" in ledger
    assert journal.read_text(encoding="utf-8").count('"settled"') == 1


def test_orphan_settlement_rechecks_the_monthly_cap(repo: Path, monkeypatch) -> None:
    """정산된 고아 청구분이 월 상한 여유를 먹으면 새 회차는 막힌다."""
    _patch_estimate(monkeypatch, _fake_result())
    _write_orphan_journal(repo)
    # 500만 토큰 x $5 x 0.5 = $12.5 — 월 상한 $15 에서 $4 회차 여유가 남지 않는다
    monkeypatch.setattr(orch.config, "MONTHLY_BUDGET", 15.0)
    monkeypatch.setattr(orch.anthropic, "Anthropic", lambda **kw: _orphan_client(5_000_000))
    conn = ingest.connect(repo / "db" / "index.db")

    with pytest.raises(orch.PreflightError):
        orch.run_forecast(conn, repo, "fixture-coin-ath", dry_run=False)
    assert list(F.iter_forecast_files(repo / "forecasts")) == []
