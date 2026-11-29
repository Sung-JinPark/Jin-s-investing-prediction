from __future__ import annotations

import gzip
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from ai_fc import alfred_refresh as A
from ai_fc import statistics_freshness as S
from ai_fc.timeseries import ledger as L
from ai_fc.timeseries_v2 import official_api_transport as T

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize("payload", [
    b"date,ebp\n2026-10-01,-0.25\n", b"date,ebp\n10/1/2026,-0.25\n",
    b"date,ebp,gz_spread,est_prob\n2026-10-01,-0.25,0.3,0.1\n",
])
def test_pure_ebp_parser_matches_audited_reference_without_research_import(payload):
    from ai_fc.ebp_csv import parse_ebp_csv
    from ai_fc.mts_research.fed_ebp_sidecar import parse_ebp_csv_any
    assert parse_ebp_csv(payload) == [(r.observation_time, r.ebp)
                                     for r in parse_ebp_csv_any(payload.decode())]


@pytest.mark.parametrize("payload", [
    b"date,value\n2026-10-01,0.1\n", b"date,ebp\n10-01-2026,0.1\n",
    b"date,ebp\n2026-10-01,0.1\n10/1/2026,0.2\n",
    b"date,ebp,gz_spread\n2026-10-01,0.1,nan\n",
])
def test_pure_ebp_parser_rejects_incomplete_ambiguous_or_nonfinite_rows(payload):
    from ai_fc.ebp_csv import parse_ebp_csv
    with pytest.raises(ValueError):
        parse_ebp_csv(payload)


@pytest.mark.parametrize("dates", [[], ["2026-11-01", "2026-11-24"]])
def test_wide_inventory_proves_empty_or_collects_only_requested_vintages(tmp_path, monkeypatch, dates):
    originals = []

    def fetch(spec, **kwargs):
        q = parse_qs(urlsplit(spec.url).query)
        if "vintagedates" in spec.url:
            assert q["realtime_start"] == ["1776-07-04"]
            payload = {"count": len(dates), "offset": 0, "vintage_dates": dates}
        else:
            assert q["realtime_start"] == q["realtime_end"] == ["2026-11-24"]
            payload = {"output_type": 3, "observations": [{"date": "2026-10-01", "M2SL_20261124": "23413.9"}]}
        raw = json.dumps(payload).encode()
        originals.append(raw)
        return 200, raw

    monkeypatch.setattr(L, "_fetch_alfred", fetch)
    report = A.recover_inventory(tmp_path, series_id="M2SL", api_key="fake-not-recorded",
                                 realtime_start="2026-11-20", realtime_end="9999-12-31")
    assert report["vintage_count"] == (1 if dates else 0)
    assert report["status"] == ("recovered" if dates else "verified_no_new_vintages")
    receipts = [json.loads(x) for x in (tmp_path / "data/timeseries/ledgers/raw_receipts.jsonl").read_text().splitlines()]
    assert [gzip.decompress((tmp_path / r["raw_path"]).read_bytes()) for r in receipts] == originals
    assert "fake-not-recorded" not in json.dumps(receipts)
    facts = L.read_facts(tmp_path)
    assert len(facts) == (1 if dates else 0)
    if facts:
        assert facts[0].value == 23413.9
        assert facts[0].vintage_start.startswith("2026-11-25")


@pytest.mark.parametrize("body", [
    {"vintage_dates": []}, {"count": 1, "vintage_dates": []},
    {"count": 1, "vintage_dates": ["bad-date"]},
    {"count": 2, "vintage_dates": ["2026-11-24", "2026-11-24"]},
])
def test_wide_inventory_cannot_hide_incomplete_or_invalid_response(tmp_path, monkeypatch, body):
    monkeypatch.setattr(L, "_fetch_alfred", lambda *a, **k: (200, json.dumps(body).encode()))
    with pytest.raises(ValueError):
        A.recover_inventory(tmp_path, series_id="M2SL", api_key="fake",
                            realtime_start="2026-11-20", realtime_end="9999-12-31")
    assert not L.read_facts(tmp_path)


def test_wide_inventory_fallback_pages_exactly_and_filters_after_complete_inventory(tmp_path, monkeypatch):
    offsets = []

    def fetch(spec, **kwargs):
        q = parse_qs(urlsplit(spec.url).query)
        offset = int(q["offset"][0]); offsets.append(offset)
        return 200, json.dumps({"count": 2, "offset": offset,
                                "vintage_dates": [["2026-10-27"], ["2026-11-24"]][offset]}).encode()

    monkeypatch.setattr(L, "_fetch_alfred", fetch)
    result = A.recover_inventory(tmp_path, series_id="M2SL", api_key="fake",
                                realtime_start="2026-11-25", realtime_end="9999-12-31")
    assert offsets == [0, 1] and result["vintage_count"] == 0
    assert len(result["receipt_ids"]) == 2


def test_recovery_keeps_auth_failure_and_failed_wide_probe_visible(tmp_path, monkeypatch):
    failures = [{"series_id": "M2SL", "status": 500, "reason": "ALFRED M2SL vintage_dates returned HTTP 500: error"},
                {"series_id": "CPIAUCSL", "status": 403, "reason": "denied"}]
    monkeypatch.setattr(A, "refresh_timeseries", lambda *a, **k: {
        "failures": failures, "realtime_window": {"start": "2026-11-20", "end": "9999-12-31"}})
    monkeypatch.setattr(L, "_fetch_alfred", lambda *a, **k: (_ for _ in ()).throw(
        L.AlfredFetchError("wide HTTP 500", retryable=True, status=500)))
    result = A.refresh_alfred_operational(tmp_path, api_key="fake")
    assert len(result["failures"]) == 2 and result["inventory_recoveries"] == []
    assert result["failures"][0]["wide_inventory_recovery_error"] == "wide HTTP 500"
    assert result["failures"][1] == failures[1]


def test_ebp_iso_and_legacy_capture_revisions_are_raw_first_and_never_backdated(tmp_path):
    ebp = b"date,ebp\n2026-10-01,-0.25\n"

    def fetch(url):
        assert "fredgraph" not in url
        if "ebp_csv" in url:
            return 200, ebp, "text/csv"
        if "VIX_History" in url:
            return 200, b"DATE,CLOSE\n11/27/2026,20.5\n", "text/csv"
        return 200, b'<feed><properties><NEW_DATE>2026-11-25</NEW_DATE><BC_2YEAR>4.6</BC_2YEAR><BC_10YEAR>4.8</BC_10YEAR></properties></feed>', "text/xml"

    from ai_fc.timeseries_v2.market_archive import ARCHIVE_FACTS, ARCHIVE_RECEIPTS, read_market_observations
    first = T.collect_current_market_archives(tmp_path, retrieved_at="2026-11-28T05:00:00+00:00", fetcher=fetch)
    assert first["ok"] and first["series"]["FED_EBP"]["appended"] == 1
    prefix = (tmp_path / ARCHIVE_FACTS).read_bytes()
    again = T.collect_current_market_archives(tmp_path, retrieved_at="2026-11-29T05:00:00+00:00", fetcher=fetch)
    assert again["series"]["FED_EBP"]["unchanged"] == 1
    ebp = b"date,ebp\n10/1/2026,-0.35\n"
    revision = T.collect_current_market_archives(tmp_path, retrieved_at="2026-11-30T05:00:00+00:00", fetcher=fetch)
    assert revision["ok"] and (tmp_path / ARCHIVE_FACTS).read_bytes().startswith(prefix)
    rows = [r for r in read_market_observations(tmp_path) if r.series_id == "FED_EBP"]
    assert rows[0].revision_seq == 2 and rows[0].supersedes
    assert rows[0].available_at == "2026-11-30T05:00:00+00:00"
    assert rows[0].value == -0.35
    assert (tmp_path / ARCHIVE_RECEIPTS).is_file()
    ebp = b"date,ebp\n2026-10-01,nan\n"
    bad = T.collect_current_market_archives(tmp_path, fetcher=fetch)
    assert not bad["ok"] and bad["failures"][0]["series"] == "FED_EBP"


@pytest.mark.parametrize("observed,checked,status", [
    ("2026-09-01", "2026-11-23T21:00:00+00:00", "current"),
    ("2026-09-01", "2026-11-24T19:59:59+00:00", "current"),
    ("2026-09-01", "2026-11-24T20:00:00+00:00", "observation_overdue"),
    ("2026-08-01", "2026-11-01T12:00:00+00:00", "observation_overdue"),
    ("2026-10-01", "2026-11-30T12:00:00+00:00", "current"),
    ("2026-11-01", "2027-01-26T20:00:00+00:00", "observation_overdue"),
])
def test_m2_release_cadence_does_not_mask_a_missed_release(observed, checked, status):
    now = datetime.fromisoformat(checked)
    source = {"series_id": "M2SL", "native_frequency": "monthly", "latest_observation": observed,
              "available_at": checked}
    assert S._source_health(source, now=now)["status"] == status
    source["refresh_status"] = "verified_cache_waiting_source"
    assert S._source_health(source, now=now)["status"] == "source_waiting"


def test_m2_holiday_shift_uses_registered_board_calendar(monkeypatch):
    monkeypatch.setattr("ai_fc.forecast_source_freshness.board_business_day",
                        lambda d: d.isoformat() != "2026-11-24")
    assert S._m2_next_release_deadline(datetime(2026, 9, 1).date()).isoformat() == "2026-11-25T20:00:00+00:00"


def test_stats_workflow_installs_calendar_used_by_dashboard_validation():
    text = (ROOT / ".github/workflows/statistics-refresh.yml").read_text(encoding="utf-8")
    assert '"exchange-calendars>=4.6,<5" pytest' in text


def test_source_only_workflow_cannot_trigger_model_generation():
    import yaml
    doc = yaml.safe_load((ROOT / ".github/workflows/source-integrity-refresh.yml").read_text(encoding="utf-8"))
    assert set(doc.get("on", doc.get(True))) == {"workflow_dispatch"}
    commands = "\n".join(s.get("run", "") for s in doc["jobs"]["capture"]["steps"])
    for command in ("timeseries-v2-prepare", "timeseries-v2-fit", "timeseries-v2-forecast", "timeseries-v2-backtest"):
        assert command not in commands
    assert commands.count("gh workflow run") == 1 and "gh workflow run pages.yml" in commands
    assert "git pull --rebase" not in commands
    assert "unexpected source paths" in commands
