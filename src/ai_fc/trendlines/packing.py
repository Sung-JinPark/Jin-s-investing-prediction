"""Byte-exact packed form of immutable trendline artifacts.

An artifact at ``name`` may instead be stored as ``name.pack``. Reading it
returns exactly the original bytes, so every hash, identity and revision link
over those bytes is unchanged. Three kinds of pack exist:

``keyframe``  the artifact's representation, xz compressed
``delta``     its difference from one keyframe in the same directory (depth one)
``derived``   no content: an export recomputed from its immutable snapshot

A JSON artifact's representation stores repeated rows by column and omits bar
identifiers that are the hash of their own row. Reconstruction is checked
against the SHA256 and length recorded when the artifact was packed.
"""
from __future__ import annotations

import hashlib
import json
import lzma
import re
import threading
from collections import OrderedDict
from pathlib import Path
from typing import Any

from . import contracts as C, storage as S

MAGIC = b"TLPACK1\n"
HEADER_LIMIT = 4096
MAX_LOGICAL_BYTES = 64 * 1024 * 1024
PRESET = 6
# A delta whose literal bytes are below this share of the representation is kept
# without also compressing the artifact alone to compare the two sizes.
CLEAR_DELTA_SHARE = 0.3
BYTES, COLUMNS = "bytes", "json-columns-1"
SPLITTERS = {BYTES: re.compile(rb"[^>,\n}]*[>,\n}]|[^>,\n}]+$"), COLUMNS: re.compile(rb"[^,]*,|[^,]+$")}
SHINGLE = 4
EXPORT_LAYERS = ("trendlines_research_full", "trendlines_research_critical",
                 "trendlines_research_representative", "trendlines_research_long_boundaries")
BAR_PREFIX = "research-bar-"
UNHASHED_BAR_KEYS = frozenset({"bar_id", "session", "session_index"})
TABLE, REFS, DERIVED, CONSTANT, VALUES = "\0t", "\0r", "\0d", "\0c", "\0v"
SCALARS = (str, int, bool, type(None))

MEMO_LIMIT = 200_000
BASE_CACHE_ENTRIES = 12
DERIVED_CACHE_ENTRIES = 4


class PackError(S.TrendlinesStorageError):
    """A packed artifact cannot be reconstructed to its recorded bytes."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class _Recent:
    """A small thread-safe LRU; every key names the exact bytes its value came from."""

    def __init__(self, entries: int):
        self.entries, self.values, self.lock = entries, OrderedDict(), threading.Lock()

    def get(self, key):
        with self.lock:
            if key in self.values:
                self.values.move_to_end(key)
            return self.values.get(key)

    def put(self, key, value):
        with self.lock:
            self.values[key] = value
            self.values.move_to_end(key)
            while len(self.values) > self.entries:
                self.values.popitem(last=False)

    def clear(self):
        with self.lock:
            self.values.clear()


_DIGESTS = _Recent(MEMO_LIMIT)
_BASES = _Recent(BASE_CACHE_ENTRIES)
_EXPORTS = _Recent(DERIVED_CACHE_ENTRIES)


def forget() -> None:
    """Drop every process-local cache, as a new process would start."""
    for cache in (_DIGESTS, _BASES, _EXPORTS):
        cache.clear()


# --- JSON representation ----------------------------------------------------

def _bar_id(row: dict) -> str:
    return BAR_PREFIX + C.canonical_hash({k: v for k, v in row.items() if k not in UNHASHED_BAR_KEYS})


def _computes(row: dict) -> bool:
    value = row.get("bar_id")
    return isinstance(value, str) and value.startswith(BAR_PREFIX) and value == _bar_id(row)


def _identifiers(node: Any, found: dict[str, int]) -> None:
    """Every bar identifier in one fixed traversal order, shared by both directions."""
    if isinstance(node, dict):
        value = node.get("bar_id")
        if isinstance(value, str):
            found.setdefault(value, len(found))
        for key in sorted(node):
            _identifiers(node[key], found)
    elif isinstance(node, list):
        for item in node:
            _identifiers(item, found)


def _columns(node: Any, identifiers: dict[str, int]) -> Any:
    if isinstance(node, dict):
        return {key: [DERIVED] if key == "bar_id" and _computes(node) else _columns(value, identifiers)
                for key, value in node.items()}
    if not isinstance(node, list):
        return node
    if (len(node) >= 4 and isinstance(node[0], dict) and node[0]
            and all(isinstance(row, dict) and row.keys() == node[0].keys() for row in node)):
        keys, columns = sorted(node[0]), []
        for key in keys:
            column = [row[key] for row in node]
            first = column[0]
            if key == "bar_id" and all(_computes(row) for row in node):
                columns.append([DERIVED])
            elif type(first) in SCALARS and all(type(v) is type(first) and v == first for v in column):
                columns.append([CONSTANT, first])
            else:
                columns.append([VALUES, [_columns(v, identifiers) for v in column]])
        return {TABLE: [keys, len(node), columns]}
    if len(node) >= 4 and all(isinstance(v, str) and v in identifiers for v in node):
        return {REFS: [identifiers[v] for v in node]}
    return [_columns(v, identifiers) for v in node]


def _rows(node: Any, references: list) -> Any:
    if isinstance(node, list):
        return [_rows(v, references) for v in node]
    if not isinstance(node, dict):
        return node
    if len(node) == 1 and TABLE in node:
        keys, count, columns = node[TABLE]
        if not 0 <= count <= MAX_LOGICAL_BYTES // 16 or len(keys) != len(columns):
            raise PackError("packed table shape is invalid")
        rows: list[dict] = [{} for _ in range(count)]
        derived = False
        for key, column in zip(keys, columns):
            if column[0] == DERIVED:
                derived = True
            elif column[0] == CONSTANT:
                for row in rows:
                    row[key] = column[1]
            else:
                if len(column[1]) != count:
                    raise PackError("packed column length is invalid")
                for row, value in zip(rows, column[1]):
                    row[key] = _rows(value, references)
        if derived:
            for row in rows:
                row["bar_id"] = _bar_id(row)
        return rows
    if len(node) == 1 and REFS in node:
        target: list = []
        references.append((target, node[REFS]))
        return target
    derived = node.get("bar_id") == [DERIVED]
    row = {key: _rows(value, references) for key, value in node.items() if not (derived and key == "bar_id")}
    if derived:
        row["bar_id"] = _bar_id(row)
    return row


def _to_columns(data: bytes) -> bytes:
    value = json.loads(data)
    identifiers: dict[str, int] = {}
    _identifiers(value, identifiers)
    return json.dumps(_columns(value, identifiers), ensure_ascii=False, sort_keys=True,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")


def _from_columns(representation: bytes) -> bytes:
    references: list = []
    value = _rows(json.loads(representation), references)
    found: dict[str, int] = {}
    _identifiers(value, found)
    identifiers = list(found)
    for target, positions in references:
        target.extend(identifiers[position] for position in positions)
    return S.encode(value)


def representation(data: bytes, *, json_artifact: bool) -> tuple[str, bytes]:
    """The reversible form that is compressed: columns only when it restores these exact bytes."""
    if json_artifact:
        try:
            columns = _to_columns(data)
            if _from_columns(columns) == data:
                return COLUMNS, columns
        except (ValueError, KeyError, TypeError, IndexError, RecursionError):
            pass
    return BYTES, data


def _logical(form: str, rep: bytes) -> bytes:
    if form == BYTES:
        return rep
    if form == COLUMNS:
        return _from_columns(rep)
    raise PackError("packed artifact form is unknown")


# --- delta ------------------------------------------------------------------

class Base:
    """One keyframe representation cut into segments, indexed on first use for encoding."""

    def __init__(self, name: str, form: str, rep: bytes):
        self.name, self.form, self.sha256 = name, form, _sha(rep)
        self.segments = SPLITTERS[form].findall(rep)
        self._index = None

    def index(self) -> dict:
        if self._index is None:
            index: dict = {}
            for position in range(len(self.segments) - SHINGLE + 1):
                index.setdefault(tuple(self.segments[position:position + SHINGLE]), position)
            self._index = index
        return self._index


def _difference(base: Base, rep: bytes) -> tuple[list[tuple[int, int, int]], bytes]:
    """Copies (base position, segment count, literal bytes emitted before it) and the literals."""
    old, new, index = base.segments, SPLITTERS[base.form].findall(rep), base.index()
    copies, literals, length, position, expected = [], [], 0, 0, 0
    while position < len(new):
        if expected < len(old) and old[expected] == new[position]:
            start = expected
        else:
            start = index.get(tuple(new[position:position + SHINGLE]))
        if start is not None:
            count = 0
            while start + count < len(old) and position + count < len(new) and old[start + count] == new[position + count]:
                count += 1
            if count:
                copies.append((start, count, length))
                position += count
                expected = start + count
                continue
        literals.append(new[position])
        length += len(new[position])
        position += 1
        expected += 1
    return copies, b"".join(literals)


def _apply(base: Base, body: bytes) -> bytes:
    size = int.from_bytes(body[:4], "big")
    copies, literals = json.loads(body[4:4 + size]), body[4 + size:]
    parts, taken, total = [], 0, 0
    for start, count, before in copies:
        if not (0 <= start and 0 < count and start + count <= len(base.segments) and taken <= before <= len(literals)):
            raise PackError("packed delta is outside its base")
        piece = b"".join(base.segments[start:start + count])
        total += before - taken + len(piece)
        if total > MAX_LOGICAL_BYTES:
            raise PackError("packed artifact exceeds its size budget")
        parts.append(literals[taken:before])
        parts.append(piece)
        taken = before
    parts.append(literals[taken:])
    return b"".join(parts)


# --- file format ------------------------------------------------------------

def _compose(header: dict, payload: bytes = b"") -> bytes:
    line = S.encode(header)
    if len(MAGIC) + len(line) > HEADER_LIMIT:
        raise PackError("packed header is too large")
    return MAGIC + line + payload


def parse(content: bytes) -> tuple[dict, bytes]:
    end = content.find(b"\n", len(MAGIC), HEADER_LIMIT)
    if not content.startswith(MAGIC) or end < 0:
        raise PackError("packed artifact header is invalid")
    header = json.loads(content[len(MAGIC):end])
    if (not isinstance(header, dict) or header.get("kind") not in ("keyframe", "delta", "derived")
            or not isinstance(header.get("length"), int) or not 0 <= header["length"] <= MAX_LOGICAL_BYTES
            or not isinstance(header.get("sha256"), str)):
        raise PackError("packed artifact header is invalid")
    return header, content[end + 1:]


def read_header(packed: Path) -> dict:
    try:
        with packed.open("rb") as handle:
            return parse(handle.read(HEADER_LIMIT))[0]
    except ValueError as exc:
        raise PackError(f"packed artifact invalid: {packed.name}: {exc}") from exc


def _inflate(payload: bytes) -> bytes:
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
    body = decoder.decompress(payload, max_length=MAX_LOGICAL_BYTES + 1)
    if len(body) > MAX_LOGICAL_BYTES or not decoder.eof or decoder.unused_data:
        raise PackError("packed payload is truncated, oversized or has trailing bytes")
    return body


def _deflate(body: bytes) -> bytes:
    return lzma.compress(body, format=lzma.FORMAT_XZ, preset=PRESET)


def _header(kind: str, data: bytes, order_ns: int, **extra) -> dict:
    return {"schema_version": 1, "kind": kind, "sha256": _sha(data), "length": len(data), "order_ns": order_ns, **extra}


def build(data: bytes, *, json_artifact: bool, group: str, order_ns: int, base: Base | None = None) -> bytes:
    """Pack bytes alone, or against a base when that is smaller."""
    if len(data) > MAX_LOGICAL_BYTES:
        raise PackError("artifact exceeds the packing size budget")
    form, rep = representation(data, json_artifact=json_artifact)
    shared = {"form": form, "rep_sha256": _sha(rep), "group": group}
    delta = None
    if base is not None and base.form == form:
        copies, literals = _difference(base, rep)
        table = json.dumps(copies, separators=(",", ":")).encode("ascii")
        delta = _compose(_header("delta", data, order_ns, base=base.name, base_sha256=base.sha256, **shared),
                         _deflate(len(table).to_bytes(4, "big") + table + literals))
        if len(literals) < CLEAR_DELTA_SHARE * len(rep):
            return delta
    alone = _compose(_header("keyframe", data, order_ns, **shared), _deflate(rep))
    return delta if delta is not None and len(delta) < len(alone) else alone


def build_derived(data: bytes, *, order_ns: int) -> bytes:
    return _compose(_header("derived", data, order_ns))


def load_base(path: Path, *, form: str | None = None, expected: str | None = None) -> Base:
    """The representation of the keyframe at this artifact path, packed or still plain."""
    try:
        content = S.packed_path(path).read_bytes()
    except FileNotFoundError:
        content = None
    key = (str(path), _sha(content) if content is not None else "plain", form, expected)
    cached = _BASES.get(key) if content is not None else None
    if cached is not None:
        return cached
    if content is None:
        rep_form, rep = representation(path.read_bytes(), json_artifact=form != BYTES)
    else:
        header, payload = parse(content)
        if header["kind"] != "keyframe":
            raise PackError("packed delta base is not a keyframe")
        rep_form, rep = header["form"], _inflate(payload)
        if _sha(rep) != header["rep_sha256"]:
            raise PackError("packed keyframe differs from its recorded representation")
    base = Base(path.name, rep_form, rep)
    if (form is not None and base.form != form) or (expected is not None and base.sha256 != expected):
        raise PackError("packed delta base changed")
    if content is not None:
        _BASES.put(key, base)
    return base


# --- derived exports ---------------------------------------------------------

def export_snapshot_path(path: Path) -> Path:
    """The snapshot an export is calculated from: <layer>/exports/<id>/<name>."""
    if len(path.parents) < 3 or path.parents[1].name != "exports" or path.parents[2].name not in EXPORT_LAYERS:
        raise PackError("only a registered export can be derived")
    return path.parents[2] / "snapshots" / (path.parent.name + ".json")


def derive(path: Path) -> bytes:
    """The export bytes its snapshot determines, as the layer's audit requires them."""
    snapshot_path = export_snapshot_path(path)
    data, digest, _length = hashed(snapshot_path)
    layer = path.parents[2].name
    table = _EXPORTS.get((layer, digest))
    if table is None:
        from . import critical, full_history, long_boundaries, representative

        if data is None:
            data = S.read_bytes(snapshot_path)
        snapshot = json.loads(data)
        if layer == "trendlines_research_full":
            manifest, chunks = full_history._exports(snapshot)
            table = {"manifest.json": S.encode(manifest),
                     **{f"bars-{i:04d}.json": S.encode(chunk) for i, chunk in enumerate(chunks)}}
        else:
            module = dict(zip(EXPORT_LAYERS[1:], (critical, representative, long_boundaries)))[layer]
            table = {"detail.json": S.encode(module._export(snapshot))}
        _EXPORTS.put((layer, digest), table)
    if path.name not in table:
        raise PackError("snapshot does not determine this export")
    return table[path.name]


# --- reading ----------------------------------------------------------------

def reconstruct(path: Path, content: bytes) -> tuple[bytes, list[Path]]:
    """Original bytes of the artifact at ``path`` and the other artifacts they were rebuilt from."""
    try:
        header, payload = parse(content)
        needs: list[Path] = []
        if header["kind"] == "derived":
            data = derive(path)
            snapshot = export_snapshot_path(path)
            needs = [snapshot, *_needs_of(snapshot)]
        elif header["kind"] == "keyframe":
            data = _logical(header["form"], _inflate(payload))
        else:
            name = header["base"]
            if not isinstance(name, str) or Path(name).name != name or name == path.name:
                raise PackError("packed delta base name is invalid")
            base = load_base(path.parent / name, form=header["form"], expected=header["base_sha256"])
            data = _logical(header["form"], _apply(base, _inflate(payload)))
            needs = [path.parent / name]
        if len(data) != header["length"] or _sha(data) != header["sha256"]:
            raise PackError("reconstructed bytes differ from the packed original")
    except (lzma.LZMAError, ValueError, KeyError, TypeError, IndexError, RecursionError) as exc:
        raise PackError(f"packed artifact invalid: {path.name}: {exc}") from exc
    return data, needs


def _needs_of(path: Path) -> list[Path]:
    """The base a packed delta snapshot is rebuilt from, if that is how it is stored now."""
    if path.is_file():
        return []
    header = read_header(S.packed_path(path))
    return [path.parent / header["base"]] if header["kind"] == "delta" else []


def _content(path: Path) -> bytes:
    packed = S.packed_path(path)
    if packed.is_symlink():
        raise PackError("packed artifact must be a regular file: " + packed.name)
    return packed.read_bytes()


def load(path: Path) -> bytes:
    """Reconstruct the artifact stored as ``path`` + .pack; FileNotFoundError if it is not."""
    return reconstruct(path, _content(path))[0]


def _stored(path: Path, seen: dict | None) -> str:
    """SHA256 of whichever file currently holds this artifact."""
    key = str(path)
    if seen is not None and key in seen:
        return seen[key]
    try:
        digest = _sha(path.read_bytes())
    except FileNotFoundError:
        digest = _sha(_content(path))
    if seen is not None:
        seen[key] = digest
    return digest


def hashed(path: Path, seen: dict | None = None) -> tuple[bytes | None, str, int]:
    """(bytes, SHA256, length) of an artifact's original bytes, plain or packed.

    The bytes are None when the stored pack, and every file it is rebuilt from,
    hash as they did when this process reconstructed them: the digest is then
    that reconstruction's. ``seen`` shares those stored digests within an audit.
    """
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        pass
    else:
        return data, _sha(data), len(data)
    try:
        content = _content(path)
    except FileNotFoundError:
        data = path.read_bytes()
        return data, _sha(data), len(data)
    key = (str(path), _sha(content))
    known = _DIGESTS.get(key)
    if known is not None and all(_stored(need, seen) == digest for need, digest in known[2]):
        return None, known[0], known[1]
    data, needs = reconstruct(path, content)
    digest = _sha(data)
    _DIGESTS.put(key, (digest, len(data), tuple((need, _stored(need, seen)) for need in needs)))
    return data, digest, len(data)
