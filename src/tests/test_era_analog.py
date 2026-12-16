import hashlib
import math
from pathlib import Path

import pytest

from ai_fc.era_analog import _COWLES_FILE, _industrial_cycles, build_era_analog


def test_industrial_cycles_cover_five_years_without_entering_forecasts() -> None:
    context = {"overlay": {"ai": [100, 120], "dotcom": [100, 150]},
               "analog": {"closest_era": "dotcom", "distance": 0.2}}
    model = build_era_analog(context)
    series = {row["id"]: row for row in model["series"]}
    for key, code, start, end, peak, high, final in (
        ("steel1897", "P-12", "1897-06", "1902-06", 48, 306.7, 239.6),
        ("railroads1879", "P-3", "1879-03", "1884-03", 27, 186.2, 151.2),
    ):
        row = series[key]
        audit = row["source_audit"]
        points = [round(100 * 10**v, 1) for v in row["log10_index"]]
        assert len(points) == 61 and points[0] == 100 and points[-1] == final
        assert row["available_through_m"] == 60 and row["overlay_start"] == start
        assert audit["series_id"] == code and audit["observed_through"] == end
        assert points[peak] == max(points) == high
        assert audit["displayed_peak_offset_months"] == peak
        assert row["model_use"] is False and row["display_only"] is True
    assert list(context["overlay"]) == ["ai", "dotcom"]
    assert [r["era"] for r in model["similarity_ranking"]] == ["dotcom", "ai"]
    assert model["forward_reference"]["n"] == 0
    assert build_era_analog({"overlay": {"ai": [100, 120]}})["status"] == "blocked"


def test_cowles_monthly_prices_match_the_reviewed_extract() -> None:
    data = _COWLES_FILE.read_text(encoding="utf-8")
    assert hashlib.sha256(data.encode()).hexdigest() == (
        "7763a9af33a5af2a6f81114c40f67ea3d92cb100f702ca7ba054126df68a8281"
    )
    for row in _industrial_cycles(_COWLES_FILE):
        code = row["source_audit"]["series_id"]
        prices = [float(line.split(",")[2]) for line in data.splitlines() if line.startswith(code + ",")]
        for price, value in zip(prices, row["log10_index"], strict=True):
            assert value == pytest.approx(math.log10(price / prices[0]), abs=5e-7)


@pytest.mark.parametrize("replacement", ["", "P-12,1897-07,13.4\n", "P-12,1897-06,nan\n", "P-12,1897-06,0\n"])
def test_industrial_cycle_rejects_incomplete_or_invalid_data(tmp_path: Path, replacement: str) -> None:
    path = tmp_path / "prices.csv"
    text = _COWLES_FILE.read_text(encoding="utf-8")
    path.write_text(text.replace("P-12,1897-06,13.4\n", replacement), encoding="utf-8")
    with pytest.raises(ValueError, match="Cowles"):
        _industrial_cycles(path)


def test_era_analog_is_log_normalized_and_reference_only() -> None:
    model = build_era_analog({
        "run_ts": "2099-01-02T00:00:00",
        "analog": {"asof": "2099-01-01", "closest_era": "dotcom", "distance": 0.2},
        "overlay": {"ai": [100, 200], "dotcom": [100, 1000]},
    })

    assert model["status"] == "ok"
    assert model["probability_space"] == "reference_only"
    series = {item["id"]: item for item in model["series"]}
    assert series["ai"]["log10_index"] == [0.0, 0.30103]
    assert series["dotcom"]["log10_index"] == [0.0, 1.0]
    assert series["ai"]["result_known"] is False
    assert series["dotcom"]["result_known"] is True
    assert series["dotcom"]["overlay_start"] == "1995-01"
    assert series["dotcom"]["model_anchor"] == "1996-01"
    assert series["dotcom"]["anchor_month"] == "1996-01"
    assert model["alignment_contract"] == {
        "mode": "cycle_start",
        "base_index": 100,
        "peak_aligned": False,
        "display_months": 60,
        "description": "각 혁신 사이클의 시작월을 100으로 맞춘 비교이며 정점 정렬이 아닙니다.",
    }
    assert series["ai"]["peak_aligned"] is False
    assert series["dotcom"]["source_audit"]["series_id"] == "^IXIC"
    assert model["anchor_sensitivity"]["status"] == "not_computed"


def test_dow_overlay_discloses_start_alignment_and_monthly_archive() -> None:
    model = build_era_analog({
        "run_ts": "2099-01-02T00:00:00",
        "analog": {"asof": "2099-01-01"},
        "overlay": {
            "ai": [100, 101],
            "dow1929": [100, 99.1, *([100] * 54), 298.1, 239.8],
        },
    })
    dow = next(row for row in model["series"] if row["id"] == "dow1929")
    assert dow["overlay_start"] == "1925-01"
    assert dow["peak_aligned"] is False
    assert dow["source_audit"]["series_id"] == "M1109BUSM293NNBR"
    assert dow["source_audit"]["frequency"] == "monthly_average"
    assert dow["source_audit"]["displayed_peak_month"] == "1929-09"
    assert dow["source_audit"]["displayed_peak_offset_months"] == 56


def test_era_analog_empty_state_does_not_invent_curves() -> None:
    model = build_era_analog(None)
    assert model["status"] == "empty"
    assert model["series"] == []


def test_small_knn_forward_is_case_list_only_with_run_asof() -> None:
    model = build_era_analog({
        "run_ts": "2099-01-02T00:00:00",
        "analog": {
            "asof": "2099-01-01", "model_run_asof": "2098-12-20",
            "fwd_return_dist": {"n": 5},
            "forward_cases": [{"date": "1999-01-31", "fwd_1m": -0.1}],
        },
        "overlay": {"ai": [100, 101], "dotcom": [100, 102]},
    })
    assert model["run_asof"] == "2098-12-20"
    assert model["forward_reference"]["display_mode"] == "case_list"
    assert model["forward_reference"]["median_emphasis_allowed"] is False
    assert model["forward_reference"]["cases"][0]["date"] == "1999-01-31"


def test_weekly_official_nasdaq_replaces_only_current_ai_leg() -> None:
    model = build_era_analog(
        {
            "run_ts": "2026-07-30T00:00:00",
            "analog": {"asof": "2026-07-29"},
            "overlay": {"ai": [100, 105], "dotcom": [100, 110, 120]},
        },
        current_ai={
            "values": [100, 110, 121, 133.1],
            "observed_through": "2026-09-01",
            "available_at": "2026-10-03T00:20:00Z",
            "refresh_cadence": "weekly",
            "series_id": "NASDAQCOM",
            "source_label": "NASDAQ Composite Index",
            "source_provider": "Federal Reserve Bank of St. Louis",
            "source_class": "official_statistical_agency",
            "frequency": "monthly_last_from_daily",
        },
    )

    series = {item["id"]: item for item in model["series"]}
    assert series["ai"]["log10_index"] == [0.0, 0.041393, 0.082785, 0.124178]
    assert series["ai"]["available_through_m"] == 3
    assert series["ai"]["source_audit"]["series_id"] == "NASDAQCOM"
    assert series["ai"]["source_audit"]["observed_through"] == "2026-09-01"
    assert series["dotcom"]["log10_index"] == [0.0, 0.041393, 0.079181]
    assert model["asof"] == "2026-09-01"
    assert model["refresh_policy"] == {
        "current_ai": "weekly",
        "historical_cycles": "frozen_reference",
        "forecast_extension": False,
    }
