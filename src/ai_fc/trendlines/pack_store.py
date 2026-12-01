"""Move immutable trendline history between its plain and packed forms.

Nothing is packed until a store is explicitly migrated, which writes the marker
that also lets later refreshes pack newly superseded captures. Whatever the
latest calculation pointers and the delivered charts select, with everything
those were calculated from, stays plain, so serving and the next refresh read
it as before. Every pack is read back and compared with the original bytes
before the original is removed; ``unpack`` restores the plain store.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
from collections import Counter
from pathlib import Path
from typing import Callable

from . import contracts as C, critical as K, delivery as D, full_history as F, long_boundaries as B
from . import packing as P, representative as V, research as R, storage as S

MARKER = Path("data/trendline_packing.json")
MARKER_CONTRACT = "trendlines_private_packing_v1"
# One keyframe serves itself and the nine captures of its asset packed after it.
KEYFRAME_EVERY = 10
LAYERS = (R.ROOT, F.ROOT, K.ROOT, V.ROOT, B.ROOT)
STORES = ((R.ROOT / "raw", "*.bin"), *((layer / "snapshots", "*.json") for layer in LAYERS),
          (D.ROOT / "snapshots", "*.json"))
POINTER_PATHS = ("snapshot_path", "manifest_path", "detail_path")
SOURCE_IDS = (("source_snapshot_id", R.ROOT), ("source_full_snapshot_id", F.ROOT),
              ("source_representative_snapshot_id", V.ROOT))
UNPACK_RESERVE_BYTES = 1024 ** 3


def enabled(root: Path) -> bool:
    marker = Path(root) / MARKER
    return marker.is_file() and S.read_json(marker).get("contract_id") == MARKER_CONTRACT


def _enable(root: Path) -> None:
    if not enabled(root):
        S.atomic_json(root / MARKER, {"schema_version": 1, "contract_id": MARKER_CONTRACT,
                                      "enabled_at": S.aware_time().isoformat()})


def selected_files(root: Path) -> set[Path]:
    """Artifacts the pointers select, and all they were calculated from."""
    root = Path(root).resolve()
    queue: list[str] = []
    for layer in LAYERS:
        latest = root / layer / "latest.json"
        if latest.is_file():
            for row in S.read_json(latest)["assets"].values():
                queue.extend(row[key] for key in POINTER_PATHS if key in row)
    queue.extend(S.read_json(path)["snapshot_path"] for path in (root / D.ROOT / "selected").glob("*.json"))
    selected: set[Path] = set()
    while queue:
        path = S.safe_path(root, queue.pop())
        if path in selected:
            continue
        selected.add(path)
        if path.parent.name != "snapshots" or not S.is_file(path):
            continue
        value = S.read_json(path)
        for row in (value.get("models") or {}).values():
            queue.extend(row[key] for key in POINTER_PATHS if key in row)
        queue.extend(value[key] for key in ("source_snapshot_path", "receipt_path") if key in value)
        if "raw_sha256" in value:
            queue.append((R.ROOT / "raw" / (value["raw_sha256"] + ".bin")).as_posix())
        queue.extend((store / "snapshots" / (value[key] + ".json")).as_posix()
                     for key, store in SOURCE_IDS if key in value)
        strict = (value.get("shadow") or {}).get("strict_snapshot_id")
        if strict:
            queue.append((K.ROOT / "snapshots" / (strict + ".json")).as_posix())
        selected.update(S.glob(path.parents[1] / "exports" / path.stem, "*.json"))
    return selected


def _write(path: Path, content: bytes) -> None:
    # A short temporary name keeps deep stores within the Windows path limit.
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".packing-", suffix=".tmp", delete=False) as handle:
        temporary = Path(handle.name)
        handle.write(content)
        handle.flush()
        os.fsync(handle.fileno())
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def _remove(path: Path, report: Counter) -> bool:
    try:
        path.unlink()
        return True
    except PermissionError:
        # Another process is reading it. Both forms hold the same bytes, and a
        # later run removes this one.
        report["busy"] += 1
        return False


def _replace_with_pack(path: Path, data: bytes, content: bytes | None, report: Counter) -> None:
    """Store ``content`` beside the original, prove it restores ``data``, then drop the original."""
    target = S.packed_path(path)
    if content is not None:
        _write(target, content)
    try:
        restored = P.load(path)
    except P.PackError:
        restored = None
    if restored != data:
        if content is not None:
            target.unlink(missing_ok=True)
        raise C.TrendlinesError("packed_artifact_differs_from_original: " + path.name)
    if _remove(path, report):
        report["plain_bytes"] += len(data)
        report["packed_bytes"] += target.stat().st_size


class _Keyframes:
    """The keyframes one directory already holds and how many deltas use each."""

    def __init__(self, directory: Path, pattern: str):
        self.directory = directory
        self.frames: dict[str, tuple[str, int]] = {}
        self.uses: Counter = Counter()
        for item in directory.glob(pattern + S.PACK_SUFFIX):
            self.add(item.name[:-len(S.PACK_SUFFIX)], P.read_header(item))

    def add(self, name: str, header: dict) -> None:
        if header["kind"] == "keyframe":
            self.frames[name] = (header["group"], header["order_ns"])
        elif header["kind"] == "delta":
            self.uses[header["base"]] += 1

    def base_for(self, name: str, group: str) -> P.Base | None:
        if self.uses[name]:  # Already a base: it must stay readable by itself.
            return None
        usable = [(order, frame) for frame, (owner, order) in self.frames.items()
                  if owner == group and frame != name and self.uses[frame] < KEYFRAME_EVERY - 1]
        return P.load_base(self.directory / max(usable)[1]) if usable else None


def _pack(root: Path, progress: Callable[[str], None] | None) -> dict:
    selected = selected_files(root)
    report: Counter = Counter()
    owners = None
    for relative, pattern in STORES:
        directory = root / relative
        plain = [path for path in directory.glob(pattern) if path.is_file()]
        report["kept_selected"] += sum(path in selected for path in plain)
        candidates = sorted((path for path in plain if path not in selected),
                            key=lambda path: (path.stat().st_mtime_ns, path.name))
        if not candidates:
            continue
        keyframes = _Keyframes(directory, pattern)
        raw = pattern == "*.bin"
        if raw and owners is None:
            receipts = (S.read_json(path) for path in (root / R.ROOT / "receipts").glob("*.json"))
            owners = {receipt["raw_sha256"]: receipt["asset_id"] for receipt in receipts}
        for number, path in enumerate(candidates, 1):
            data = path.read_bytes()
            if S.packed_path(path).is_file():  # An earlier run stopped before removing the original.
                _replace_with_pack(path, data, None, report)
                continue
            group = owners.get(path.stem, "") if raw else str(json.loads(data).get("asset_id", ""))
            content = P.build(data, json_artifact=not raw, group=group, order_ns=path.stat().st_mtime_ns,
                              base=keyframes.base_for(path.name, group))
            if len(content) >= len(data):
                report["kept_incompressible"] += 1
                continue
            header = P.parse(content)[0]
            _replace_with_pack(path, data, content, report)
            keyframes.add(path.name, header)
            report[header["kind"]] += 1
            if progress and (number % 100 == 0 or number == len(candidates)):
                progress(f"{relative.as_posix()} {number}/{len(candidates)}")
    for layer in P.EXPORT_LAYERS:
        exports = sorted(path for path in (root / "data" / layer / "exports").glob("*/*.json")
                         if path.is_file() and path not in selected)
        for number, path in enumerate(exports, 1):
            data = path.read_bytes()
            if P.derive(path) != data:
                # Not what its snapshot determines: leave it for the audit to report.
                raise C.TrendlinesError("packed_export_differs_from_snapshot: " + path.relative_to(root).as_posix())
            content = None if S.packed_path(path).is_file() else P.build_derived(data, order_ns=path.stat().st_mtime_ns)
            if content is not None and len(content) >= len(data):
                report["kept_incompressible"] += 1
                continue
            _replace_with_pack(path, data, content, report)
            report["derived"] += 1
            if progress and (number % 100 == 0 or number == len(exports)):
                progress(f"data/{layer}/exports {number}/{len(exports)}")
    return {key: report[key] for key in ("keyframe", "delta", "derived", "kept_selected", "kept_incompressible",
                                         "busy", "plain_bytes", "packed_bytes")}


def pack(root: Path, *, progress: Callable[[str], None] | None = None) -> dict:
    """Pack superseded history in a store that was already migrated."""
    root = Path(root).resolve()
    with S.writer_lock(root):
        if not enabled(root):
            raise C.TrendlinesError("trendline_store_not_migrated_to_packed_form")
        return _pack(root, progress)


def migrate(root: Path, *, progress: Callable[[str], None] | None = None) -> dict:
    """The explicit, resumable change of one store to the packed form."""
    root = Path(root).resolve()
    if not (root / R.ROOT).is_dir():
        raise C.TrendlinesError("trendline_store_not_found")
    with S.writer_lock(root):
        _enable(root)
        return _pack(root, progress)


def _packs(root: Path) -> list[Path]:
    return sorted(item for layer in (*LAYERS, D.ROOT) for item in (root / layer).rglob("*" + S.PACK_SUFFIX))


def unpack(root: Path, *, progress: Callable[[str], None] | None = None) -> dict:
    """Restore every original file, byte for byte, and stop packing this store."""
    root = Path(root).resolve()
    with S.writer_lock(root):
        headers = [(path, P.read_header(path)) for path in _packs(root)]
        needed = sum(header["length"] for _path, header in headers)
        if headers and shutil.disk_usage(root).free < needed + UNPACK_RESERVE_BYTES:
            raise C.TrendlinesError(f"unpack_needs_free_space: {needed + UNPACK_RESERVE_BYTES} bytes")
        (root / MARKER).unlink(missing_ok=True)
        report: Counter = Counter()
        # Keyframes last: until then every delta restores from its packed base.
        headers.sort(key=lambda item: item[1]["kind"] == "keyframe")
        for number, (packed, header) in enumerate(headers, 1):
            path = packed.with_name(packed.name[:-len(S.PACK_SUFFIX)])
            data = P.load(path)
            if path.is_file():
                if path.read_bytes() != data:
                    raise C.TrendlinesError("packed_artifact_conflicts_with_plain: " + path.name)
            else:
                _write(path, data)
                os.utime(path, ns=(header["order_ns"], header["order_ns"]))
                if path.read_bytes() != data:
                    raise C.TrendlinesError("unpacked_artifact_differs: " + path.name)
            if _remove(packed, report):
                report["restored"] += 1
                report["restored_bytes"] += len(data)
            if progress and (number % 200 == 0 or number == len(headers)):
                progress(f"unpack {number}/{len(headers)}")
        return {key: report[key] for key in ("restored", "restored_bytes", "busy")}


def status(root: Path) -> dict:
    """File counts and sizes of each store, without reconstructing anything."""
    root = Path(root).resolve()
    stores = {}
    for layer in (*LAYERS, D.ROOT):
        total: Counter = Counter()
        for path in (root / layer).rglob("*"):
            if not path.is_file():
                continue
            size = path.stat().st_size
            total["files"] += 1
            total["stored_bytes"] += size
            if path.name.endswith(S.PACK_SUFFIX):
                total["packed_files"] += 1
                total["original_bytes"] += P.read_header(path)["length"]
            else:
                total["original_bytes"] += size
        stores[layer.name] = {key: total[key] for key in ("files", "packed_files", "stored_bytes", "original_bytes")}
    return {"migrated": enabled(root), "stores": stores,
            **{key: sum(row[key] for row in stores.values())
               for key in ("files", "packed_files", "stored_bytes", "original_bytes")}}


def audit(root: Path) -> dict:
    """Every layer's integrity audit without numeric replay, and each delivered chart."""
    root = Path(root).resolve()
    errors = {}
    with R._audit_files():
        for name, module in (("research", R), ("full", F), ("critical", K), ("representative", V),
                             ("long_boundaries", B)):
            report = module.verify(root, replay=False)
            if not report["ok"]:
                errors[name] = report["errors"]
    for pointer in sorted((root / D.ROOT / "selected").glob("*.json")):
        try:
            delivered = D.load_selected(root, pointer.stem)
            for kind in D.KINDS:
                D.read_envelope(root, delivered, kind)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors["delivery:" + pointer.stem] = [str(exc)]
    return {"ok": not errors, "errors": errors}
