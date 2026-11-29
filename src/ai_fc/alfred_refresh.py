"""Operational recovery outside the sealed numerical dependency set.

A narrow, empty vintage window can return HTTP 500. Only a complete, validated
official wide inventory can prove there are no releases in that window. Preserve
its exact raw bytes; never manufacture an empty response or move vintage clocks.
"""
from __future__ import annotations

import json
from datetime import date, datetime, timezone
from pathlib import Path

from .official_sources import alfred_vintage_dates_request
from .timeseries import ledger as L
from .timeseries.pipeline import refresh_timeseries


def recover_inventory(root: Path, *, series_id: str, api_key: str,
                      realtime_start: str, realtime_end: str) -> dict:
    dates, receipts, offset = [], [], 0
    total = None
    # The documented full range avoids the range-sensitive empty-window error.
    for _ in range(100):
        spec = alfred_vintage_dates_request(series_id, api_key=api_key, offset=offset)
        status, payload = L._fetch_alfred(spec, series_id=series_id,
                                        endpoint="vintage_dates_wide", max_attempts=2,
                                        timeout_seconds=60)
        captured = datetime.now(timezone.utc).isoformat(timespec="seconds")
        receipt = L.persist_response(root, series_id=series_id, status=status,
                                     payload=payload, retrieved_at=captured, request_url=spec.url)
        receipts.append(receipt)
        body = json.loads(payload)
        if not isinstance(body, dict):
            raise ValueError("ALFRED wide inventory response must be an object")
        page, count = body.get("vintage_dates"), body.get("count")
        if (status != 200 or not isinstance(page, list) or type(count) is not int
                or count < offset + len(page) or (not page and count != offset)
                or body.get("offset", offset) != offset
                or (total is not None and count != total)):
            raise ValueError("ALFRED wide inventory incomplete or changed during pagination")
        total = count
        for day in page:
            if not isinstance(day, str) or date.fromisoformat(day).isoformat() != day:
                raise ValueError("ALFRED wide inventory date invalid")
        if page != sorted(set(page)) or (dates and page and page[0] <= dates[-1]):
            raise ValueError("ALFRED wide inventory is duplicated or unordered")
        dates.extend(page)
        offset += len(page)
        if offset == count:
            break
    else:
        raise ValueError("ALFRED wide inventory pagination limit reached")
    selected = [day for day in dates if realtime_start <= day <= realtime_end]
    pending = []
    for index in range(0, len(selected), L.ALFRED_VINTAGE_BATCH_SIZE):
        batch = selected[index:index + L.ALFRED_VINTAGE_BATCH_SIZE]
        for spec, status, raw in L._observation_responses(
                series_id=series_id, api_key=api_key, vintage_dates=batch):
            captured = datetime.now(timezone.utc).isoformat(timespec="seconds")
            receipts.append(L.persist_response(root, series_id=series_id, status=status,
                                              payload=raw, retrieved_at=captured, request_url=spec.url))
            facts = L.normalize_alfred(raw, series_id=series_id, retrieved_at=captured)
            if not facts or any(not batch[0] <= fact.source_revision_id.rsplit(":", 1)[-1] <= batch[-1]
                                for fact in facts):
                raise ValueError("ALFRED requested vintage observations missing or outside inventory")
            pending.extend(facts)
    appended = L.append_facts(root, L._close_vintage_intervals(root, pending))
    return {"series_id": series_id, "inventory_count": len(dates),
            "vintage_count": len(selected), "normalized_facts": len(pending),
            "receipt_ids": [r.receipt_id for r in receipts], "facts": appended,
            "status": "recovered" if selected else "verified_no_new_vintages"}


def refresh_alfred_operational(root: Path, *, api_key: str) -> dict:
    result = refresh_timeseries(root, api_key=api_key)
    unresolved, recovered = [], []
    for failure in result.get("failures", []):
        # Authentication, rate limits, parser errors and non-inventory failures
        # retain their original failure; this is not a general error suppressor.
        if failure.get("status") != 500 or "vintage_dates returned HTTP 500" not in failure.get("reason", ""):
            unresolved.append(failure)
            continue
        try:
            entry = recover_inventory(root, series_id=failure["series_id"], api_key=api_key,
                                      realtime_start=result["realtime_window"]["start"],
                                      realtime_end=result["realtime_window"]["end"])
            recovered.append({**entry, "original_failure": failure["reason"]})
        except (OSError, ValueError, RuntimeError) as exc:
            unresolved.append({**failure, "wide_inventory_recovery_error": str(exc)})
    result["failures"] = unresolved
    result["inventory_recoveries"] = recovered
    if any(entry["normalized_facts"] for entry in recovered):
        L.build_parquet_training_view(root)
    return result
