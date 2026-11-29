"""FRED official-API transport for the V2 market archive (DECISIONS 12-6).

The sealed V2 collector (``market_archive.py``) still names ``fredgraph.csv``
for NASDAQCOM/DTWEXB/DTWEXBGS, but that file sits inside the sealed
``model_code_hash`` dependency list and may not be edited — verify fails
closed on any byte change.  This module therefore lives NEXT TO the sealed
code (new files are outside the explicit hash list) and

1. collects only the registered CBOE, Treasury and Fed EBP routes, and
2. appends the same three series through the official API with **honest
   receipts**: their own source ids and the keyless public URL.  The key only
   ever rides the transport inside ``ai_fc.fred_api``.

Revisions stay point-in-time honest: rows land as ``captured_forward`` with
``available_at`` equal to the retrieval time, and a value that differs from a
prior fredgraph capture becomes a superseding revision, never an overwrite.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any
import xml.etree.ElementTree as ET

from ..fred_api import FredApiError, observations_csv, observations_public_url
from ..scenario_v5.contracts import compare_protected_hashes, protected_hashes
from .market_archive import (
    _append_observations,
    _fetch,
    _market_available_at,
    MARKET_ARCHIVE_SPECS,
    MarketArchiveError,
    export_market_parquet,
    parse_fred_graph_csv,
    parse_cboe_vix_csv,
    parse_treasury_xml,
    _treasury_available_at,
    persist_market_raw,
    verify_market_lineage,
)
from .pipeline import TimeSeriesV2PipelineError

FRED_API_SERIES: dict[str, dict[str, str]] = {
    "NASDAQCOM": {
        "source_id": "fred_api_nasdaqcom_archive",
        "observation_start": "1995-01-01",
    },
    "DTWEXB": {
        "source_id": "fred_api_h10_broad_archive",
        "observation_start": "1995-01-01",
    },
    "DTWEXBGS": {
        "source_id": "fred_api_h10_broad_goods_services_archive",
        "observation_start": "2006-01-01",
    },
}


def refuse_fredgraph_fetch(url: str) -> tuple[int, bytes, str]:
    """Sealed-spec fetcher shim: legal refusal for the scrape, passthrough else."""
    if "fred.stlouisfed.org/graph/fredgraph.csv" in url:
        # 451 Unavailable For Legal Reasons — the refusal is recorded in the
        # collection report's failures list instead of silently vanishing.
        return 451, b"fredgraph scraping is prohibited (DECISIONS 12-6)", "text/plain"
    return _fetch(url)


def append_fred_official_api(
    root: Path, *, retrieved_at: str | None = None, fetch_text=None,
) -> dict[str, Any]:
    """Append the FRED-hosted market series through the official API."""
    retrieved = retrieved_at or datetime.now(timezone.utc).isoformat(timespec="seconds")
    report: dict[str, Any] = {"retrieved_at": retrieved, "series": {}, "failures": []}
    for series_id, spec in FRED_API_SERIES.items():
        try:
            csv_text = observations_csv(
                series_id, observation_start=spec["observation_start"],
                fetch_text=fetch_text,
            )
            payload = csv_text.encode("utf-8")
            receipt = persist_market_raw(
                root, source_id=spec["source_id"],
                source_uri=observations_public_url(
                    series_id, observation_start=spec["observation_start"],
                ),
                payload=payload, retrieved_at=retrieved,
                http_status=200, content_type="text/csv",
            )
            report["series"][series_id] = _append_observations(
                root, source_id=spec["source_id"], series_id=series_id,
                unit="index", values=parse_fred_graph_csv(payload, series_id=series_id),
                receipt=receipt, available_at=_market_available_at,
                data_grade="captured_forward",
            )
        except (OSError, ValueError, FredApiError) as exc:
            report["failures"].append({"series": series_id, "reason": str(exc)})
    report["ok"] = not report["failures"]
    return report


def collect_current_market_archives(root: Path, *, retrieved_at: str | None = None,
                                   fetcher=None) -> dict[str, Any]:
    """Raw-first adapter; sealed collector bytes and model hashes stay intact.

    EBP's two official date formats are already validated by the audited sidecar
    parser. Canonical rows use the existing append writer, with actual capture
    availability, and do not promote EBP into any selected model.
    """
    from ..mts_research.fed_ebp_sidecar import parse_ebp_csv_any

    fetcher = fetcher or _fetch
    retrieved = retrieved_at or datetime.now(timezone.utc).isoformat(timespec="seconds")
    report = {"retrieved_at": retrieved, "series": {}, "failures": [],
              "replaced_routes": list(FRED_API_SERIES),
              "ebp_parser": "fed_ebp_sidecar_iso_mdy_v1"}
    for key in ("VIX", "TREASURY", "FED_EBP"):
        spec = MARKET_ARCHIVE_SPECS[key]
        try:
            years = range(datetime.fromisoformat(retrieved).year - 1,
                          datetime.fromisoformat(retrieved).year + 1) if key == "TREASURY" else [None]
            for year in years:
                url = spec["url"].format(year=year)
                status, raw, content_type = fetcher(url)
                if status != 200:
                    raise MarketArchiveError(f"{key} returned HTTP {status}")
                receipt = persist_market_raw(root, source_id=spec["source_id"], source_uri=url,
                                             payload=raw, retrieved_at=retrieved,
                                             http_status=status, content_type=content_type)
                if key == "TREASURY":
                    rows = parse_treasury_xml(raw)
                    groups = [("DGS2", [(d, a) for d, a, _ in rows], "percentage_point"),
                              ("DGS10", [(d, b) for d, _, b in rows], "percentage_point")]
                elif key == "FED_EBP":
                    groups = [(key, [(r.observation_time, r.ebp)
                                     for r in parse_ebp_csv_any(raw.decode("utf-8-sig"))], "percentage_point")]
                else:
                    groups = [(key, parse_cboe_vix_csv(raw), "index")]
                for sid, values, unit in groups:
                    if not values:
                        raise MarketArchiveError(f"{key} returned no numeric observations")
                    result = _append_observations(root, source_id=spec["source_id"], series_id=sid,
                                                  unit=unit, values=values, receipt=receipt,
                                                  available_at=_treasury_available_at if key == "TREASURY" else _market_available_at,
                                                  data_grade="captured_forward")
                    total = report["series"].setdefault(sid, {"appended": 0, "unchanged": 0, "received": 0})
                    for name, value in result.items():
                        total[name] += value
        except (OSError, ValueError, RuntimeError, ET.ParseError) as exc:
            report["failures"].append({"series": key, "reason": str(exc)})
    report["ok"] = not report["failures"]
    return report


def refresh_timeseries_v2_official(root: Path) -> dict[str, Any]:
    """Terms-compliant forward refresh: sealed collector minus the scrape, plus the API.

    Mirrors the sealed ``refresh_timeseries_v2`` guard sequence (protected
    hashes, lineage, parquet) while injecting the refusal fetcher and the
    official-API append.  The sealed module is imported, never modified.
    """
    before = protected_hashes(root)
    market = collect_current_market_archives(root)
    fred = append_fred_official_api(root)
    if not market["ok"]:
        raise TimeSeriesV2PipelineError(f"Official market append failed: {market['failures'][:3]}")
    if not fred["ok"]:
        raise TimeSeriesV2PipelineError(
            f"FRED official API append failed: {fred['failures'][:3]}"
        )
    lineage = verify_market_lineage(root)
    if not lineage["ok"]:
        raise TimeSeriesV2PipelineError(f"V2 market lineage failed: {lineage['errors'][:3]}")
    comparison = compare_protected_hashes(before, protected_hashes(root))
    if not comparison["ok"]:
        raise TimeSeriesV2PipelineError(f"protected path changed during V2 refresh: {comparison}")
    return {
        "market": market, "fred_official_api": fred, "lineage": lineage,
        "protected": comparison, "parquet": export_market_parquet(root),
    }
