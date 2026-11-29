"""Pure Fed EBP CSV parsing; no research-ledger or filesystem access."""
from __future__ import annotations

import csv
import io
import math
from datetime import datetime


def parse_ebp_csv(payload: bytes) -> list[tuple[str, float]]:
    """Accept the two published date formats and reject ambiguous bad rows."""
    reader = csv.DictReader(io.StringIO(payload.decode("utf-8-sig")))
    if not {"date", "ebp"} <= {name.strip() for name in reader.fieldnames or []}:
        raise ValueError("EBP CSV requires date and ebp headers")
    rows = {}
    for line, raw in enumerate(reader, start=2):
        row = {str(k).strip(): v for k, v in raw.items() if k is not None}
        day, value = str(row.get("date") or "").strip(), str(row.get("ebp") or "").strip()
        if not day or value in {"", "."}:
            continue
        for pattern in ("%Y-%m-%d", "%m/%d/%Y"):
            try:
                observed = datetime.strptime(day, pattern).date().isoformat()
                break
            except ValueError:
                continue
        else:
            raise ValueError(f"EBP CSV line {line}: unsupported date {day!r}")
        if observed in rows:
            raise ValueError(f"EBP CSV line {line}: duplicate date {observed}")
        for field in ("ebp", "gz_spread", "est_prob"):
            text = str(row.get(field) or "").strip()
            if text not in {"", "."} and not math.isfinite(float(text)):
                raise ValueError(f"EBP CSV line {line}: nonfinite {field}")
        rows[observed] = float(value)
    return sorted(rows.items())
