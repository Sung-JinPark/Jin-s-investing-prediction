"""Packed history restores the exact original bytes, passes the same audits and fails closed."""

from __future__ import annotations

import hashlib
import json
import lzma
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from ai_fc.trendlines import contracts as C, critical as K, delivery as D, full_history as F, pack_store as P
from ai_fc.trendlines import long_boundaries as B, packing, representative as V, research as R, storage as S
from test_trendlines_critical import capture

REPOSITORY = Path(__file__).resolve().parents[2]
TOOL = REPOSITORY / "tools/pack_trendline_store.py"
CAPTURES = 5


def advance(root, count):
    """One refresh in the order the updater uses: capture, every layer, then the delivered cohort."""
    _result, stamp = capture(root, count=count)
    for module in (K, V, B):
        assert module.refresh(root, "bitcoin", now=stamp)["changed"]
    D.publish(root, "bitcoin", R.export_private_import(root, "bitcoin"))
    return stamp


@pytest.fixture(scope="module")
def template(tmp_path_factory):
    root = tmp_path_factory.mktemp("history")
    for relative in (C.CONTRACT_RELATIVE, C.ASSET_REGISTRY_RELATIVE, C.SOURCE_POLICY_RELATIVE,
                     K.POLICY_RELATIVE, V.POLICY_RELATIVE, B.POLICY_RELATIVE):
        target = root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(REPOSITORY / relative, target)
    with R.use_verified_replay_cache(R.VerifiedReplayCache()):
        for count in range(270, 270 + CAPTURES):
            stamp = advance(root, count)
    return root, stamp


@pytest.fixture
def store(template, tmp_path, monkeypatch):
    source, stamp = template
    root = tmp_path / "store"
    shutil.copytree(source, root)
    # A short keyframe interval gives a five-capture history several chains.
    monkeypatch.setattr(P, "KEYFRAME_EVERY", 3)
    packing.forget()
    return root.resolve(), stamp


@pytest.fixture
def packed(store):
    root, stamp = store
    before = originals(root)
    report = P.migrate(root)
    packing.forget()
    return root, stamp, before, report


def originals(root):
    """Original bytes of every artifact, however each is stored."""
    found = {}
    for path in (root / "data").glob("trendlines_research*/**/*"):
        if path.is_file():
            logical = path.with_name(path.name[:-5]) if path.name.endswith(".pack") else path
            found[logical.relative_to(root).as_posix()] = S.read_bytes(logical)
    return found


def audits(root, stamp, *, replay=True):
    return {"research": R.verify(root, replay=replay), "full": F.verify(root, replay=replay, now=stamp),
            "critical": K.verify(root, replay=replay, now=stamp),
            "representative": V.verify(root, replay=replay, now=stamp),
            "long": B.verify(root, replay=replay, now=stamp)}


def passed(reports):
    return {name: report["ok"] for name, report in reports.items()}


def packs(root, kind=None, layer="trendlines_research*"):
    return sorted(path for path in (root / "data").glob(layer + "/**/*.pack")
                  if kind is None or packing.read_header(path)["kind"] == kind)


def logical(path):
    return path.with_name(path.name[:-len(S.PACK_SUFFIX)])


# --- codec ------------------------------------------------------------------

def bar(i, **extra):
    row = {"session_date": f"2024-01-{i:02d}", "open": 1.5 + i, "close": -0.0 if i % 2 else 0.0, "flag": True,
           "count": 1, "none": None, "text": "같은 값", **extra}
    row["bar_id"] = "research-bar-" + C.canonical_hash(row)
    return row


def test_columns_restore_exact_bytes_and_omit_recomputable_identifiers():
    bars = [bar(i) for i in range(1, 29)]
    value = {"bars": bars, "engine": {"bars": [{**row, "session": row["session_date"], "session_index": i}
                                                for i, row in enumerate(bars)],
                                      "input_bar_ids": [row["bar_id"] for row in bars]},
             "mixed": [1, 1.0, True, "1", None, [], {}], "uneven": [{"a": 1}, {"b": 2}, {"a": 1}, {"a": 1}],
             "one": bar(1), "foreign": [{"bar_id": "research-bar-" + "0" * 64, "n": i} for i in range(5)]}
    data = S.encode(value)
    form, rep = packing.representation(data, json_artifact=True)
    assert form == packing.COLUMNS and packing._logical(form, rep) == data
    assert bars[3]["bar_id"].encode() not in rep and len(rep) < len(data) / 3


@pytest.mark.parametrize("data", (
    b'{"b":1, "a":2}\n',                                  # not the canonical encoding
    S.encode({"\u0000t": [[], 0, []]}),                   # collides with a marker
    S.encode({"bar_id": ["\u0000d"], "n": 1}),            # looks like an omitted identifier
    b"not json at all",
))
def test_bytes_that_columns_cannot_restore_are_kept_as_bytes(data):
    form, rep = packing.representation(data, json_artifact=True)
    assert (form, rep) == (packing.BYTES, data)


def page(tag, rows=4000):
    return ("<html>" + "".join(f"<tr><td>{i}</td><td>{i * 7}.25</td></tr>\n" for i in range(rows))
            + f"<p>{tag}</p></html>").encode()


def write_pack(path, content):
    S.packed_path(path).write_bytes(content)
    return path


def chain_of_two(tmp_path):
    first, second = page("first"), page("second").replace(b"<td>35.25</td>", b"<td>36</td>")
    a, b = tmp_path / "a.bin", tmp_path / "b.bin"
    write_pack(a, packing.build(first, json_artifact=False, group="g", order_ns=1))
    write_pack(b, packing.build(second, json_artifact=False, group="g", order_ns=2, base=packing.load_base(a)))
    packing.forget()
    return a, b, first, second


def test_delta_restores_exact_bytes_and_is_much_smaller(tmp_path):
    a, b, first, second = chain_of_two(tmp_path)
    assert packing.read_header(S.packed_path(b))["kind"] == "delta"
    assert (S.read_bytes(a), S.read_bytes(b)) == (first, second)
    assert S.packed_path(b).stat().st_size < S.packed_path(a).stat().st_size / 3
    # The same delta still restores once its base is back in plain form.
    a.write_bytes(first)
    S.packed_path(a).unlink()
    packing.forget()
    assert S.read_bytes(b) == second


@pytest.mark.parametrize("damage", ("flip", "truncate", "trailing", "magic", "sha", "base_name", "base_gone",
                                    "base_changed", "base_is_delta"))
def test_damaged_or_unbound_pack_never_returns_bytes(tmp_path, damage):
    a, b, first, _second = chain_of_two(tmp_path)
    target = S.packed_path(b)
    content = target.read_bytes()
    header, payload = packing.parse(content)
    if damage == "flip":
        target.write_bytes(content[:-20] + bytes([content[-20] ^ 1]) + content[-19:])
    elif damage == "truncate":
        target.write_bytes(content[:-8])
    elif damage == "trailing":
        target.write_bytes(content + b"x")
    elif damage == "magic":
        target.write_bytes(b"X" + content[1:])
    elif damage in ("sha", "base_name"):
        header["sha256" if damage == "sha" else "base"] = "0" * 64 if damage == "sha" else "../a.bin"
        target.write_bytes(packing._compose(header, payload))
    elif damage == "base_gone":
        S.packed_path(a).unlink()
    elif damage == "base_changed":
        write_pack(a, packing.build(first + b"!", json_artifact=False, group="g", order_ns=1))
    else:
        c = tmp_path / "c.bin"
        write_pack(c, packing.build(page("third"), json_artifact=False, group="g", order_ns=0))
        write_pack(a, packing.build(first, json_artifact=False, group="g", order_ns=1, base=packing.load_base(c)))
    with pytest.raises((packing.PackError, FileNotFoundError)):
        S.read_bytes(b)


def test_decompression_stops_at_the_size_budget(tmp_path, monkeypatch):
    monkeypatch.setattr(packing, "MAX_LOGICAL_BYTES", 1024)
    with pytest.raises(packing.PackError):
        packing._inflate(lzma.compress(bytes(4096)))


def test_only_registered_exports_are_derived(tmp_path):
    for relative in ("data/trendlines_research_delivery/exports/x/detail.json",
                     "data/trendlines_research/snapshots/x.json"):
        with pytest.raises(packing.PackError, match="registered export"):
            packing.derive(tmp_path / relative)


# --- store ------------------------------------------------------------------

def test_nothing_is_packed_without_an_explicit_migration(store):
    root, _stamp = store
    before = originals(root)
    tool = runpy.run_path(str(REPOSITORY / "tools/refresh_private_trendlines.py"))
    assert tool["pack_superseded"](root) is None
    with pytest.raises(C.TrendlinesError, match="not_migrated"):
        P.pack(root)
    assert not packs(root) and originals(root) == before and not (root / P.MARKER).exists()


def test_migration_keeps_selected_files_plain_and_restores_every_other_byte(packed):
    root, stamp, before, report = packed
    assert report["keyframe"] and report["delta"] and report["derived"] and not report["busy"]
    assert report["packed_bytes"] < report["plain_bytes"] / 4
    assert originals(root) == before
    selected = {path for path in P.selected_files(root) if path.is_file() or S.packed_path(path).is_file()}
    assert selected and all(path.is_file() and not S.packed_path(path).exists() for path in selected)
    # One cohort stays plain: every superseded capture's originals are packed.
    for relative, pattern in P.STORES:
        assert len(list((root / relative).glob(pattern))) < CAPTURES - 1
    for pack in packs(root, "delta"):
        header = packing.read_header(pack)
        assert packing.read_header(pack.parent / (header["base"] + ".pack"))["kind"] == "keyframe"
    status = P.status(root)
    assert status["migrated"] and status["packed_files"] == len(packs(root))
    assert status["original_bytes"] > status["stored_bytes"]


def test_packed_store_passes_cold_and_warm_audits_with_numeric_replay(packed):
    root, stamp, _before, _report = packed
    assert passed(audits(root, stamp)) == dict.fromkeys(("research", "full", "critical", "representative", "long"), True)
    packing.forget()
    with R.use_verified_replay_cache(R.VerifiedReplayCache()):
        cold, warm = audits(root, stamp), audits(root, stamp)
    assert cold == warm and all(passed(warm).values())
    assert {name: report["snapshots"] for name, report in warm.items()} == dict.fromkeys(warm, CAPTURES)
    assert P.audit(root) == {"ok": True, "errors": {}}


def test_warm_audit_hashes_stored_packs_without_reconstructing_them(packed, monkeypatch):
    root, stamp, _before, _report = packed
    with R.use_verified_replay_cache(R.VerifiedReplayCache()):
        # The first audit reconstructs; the second records a digest for each pack
        # that the first only read as bytes.
        assert all(passed(audits(root, stamp)).values())
        assert all(passed(audits(root, stamp)).values())
        rebuilt = []
        original = packing.reconstruct
        monkeypatch.setattr(packing, "reconstruct", lambda path, content: rebuilt.append(path) or original(path, content))
        assert all(passed(audits(root, stamp)).values())
    assert rebuilt == []


def test_every_past_projection_is_served_exactly_as_before(packed):
    root, stamp, before, _report = packed
    seen = 0
    for sid in (path.stem for path in S.glob(root / F.ROOT / "snapshots", "*.json")):
        export = F.ROOT / "exports" / sid
        assert S.read_bytes(root / export / "manifest.json") == before[(export / "manifest.json").as_posix()]
        assert S.encode(F.load_chunk(root, "bitcoin", sid, 0, now=stamp)) == before[(export / "bars-0000.json").as_posix()]
        seen += 1
    assert seen == CAPTURES
    for module in (K, V, B):
        for path in S.glob(root / module.ROOT / "snapshots", "*.json"):
            relative = (module.ROOT / "exports" / path.stem / "detail.json").as_posix()
            body = module.decode_envelope(S.read_json(root / relative))
            assert body["projection_sessions"] and S.read_bytes(root / relative) == before[relative]
    for path in S.glob(root / R.ROOT / "snapshots", "*.json"):
        assert R._checked(path)["engine_snapshot"] == json.loads(before[path.relative_to(root).as_posix()])["engine_snapshot"]


def test_unpack_restores_the_plain_store_byte_for_byte(store):
    root, stamp = store
    files = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in (root / "data").rglob("*") if path.is_file()}
    P.migrate(root)
    report = P.unpack(root)
    assert report["restored"] and not report["busy"] and not packs(root) and not (root / P.MARKER).exists()
    assert {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in (root / "data").rglob("*")
            if path.is_file()} == files
    assert all(passed(audits(root, stamp)).values())


def test_refresh_continues_on_a_packed_store_and_packs_what_it_superseded(packed):
    root, _stamp, before, _report = packed
    count = len(packs(root))
    tool = runpy.run_path(str(REPOSITORY / "tools/refresh_private_trendlines.py"))
    with R.use_verified_replay_cache(R.VerifiedReplayCache()):
        stamp = advance(root, 270 + CAPTURES)
        report = tool["pack_superseded"](root)
        assert all(passed(audits(root, stamp)).values())
    assert report["keyframe"] + report["delta"] and report["derived"] and len(packs(root)) > count
    assert all(S.read_bytes(root / relative) == data for relative, data in before.items()
               if not relative.endswith("latest.json") and "/selected/" not in relative)
    assert P.pack(root)["keyframe"] + P.pack(root)["delta"] == 0


def test_immutable_writes_recognise_packed_originals(packed):
    root, _stamp, _before, _report = packed
    path = logical(packs(root, layer="trendlines_research_full/snapshots")[0])
    value = S.read_json(path)
    S.atomic_json(path, value, immutable=True)
    assert not path.exists()
    with pytest.raises(S.TrendlinesStorageError, match="immutable artifact collision"):
        S.atomic_json(path, {**value, "changed": True}, immutable=True)
    raw = logical(packs(root, layer="trendlines_research/raw")[0])
    R._write_raw(root, {"raw_path": raw.relative_to(root).as_posix()}, S.read_bytes(raw))
    assert not raw.exists()
    with pytest.raises(C.TrendlinesError, match="immutable_raw_collision"):
        R._write_raw(root, {"raw_path": raw.relative_to(root).as_posix()}, b"other")


def first_pack(root, kind, layer):
    return packs(root, kind, layer)[0]


def flip(path):
    content = path.read_bytes()
    path.write_bytes(content[:-12] + bytes([content[-12] ^ 1]) + content[-11:])


def restate(path):
    header, payload = packing.parse(path.read_bytes())
    path.write_bytes(packing._compose({**header, "sha256": "0" * 64}, payload))


DAMAGE = {
    "raw_delta": ("trendlines_research/raw", "delta", flip),
    "raw_keyframe_gone": ("trendlines_research/raw", "keyframe", Path.unlink),
    "research_keyframe": ("trendlines_research/snapshots", "keyframe", flip),
    "full_delta": ("trendlines_research_full/snapshots", "delta", flip),
    "full_keyframe_gone": ("trendlines_research_full/snapshots", "keyframe", Path.unlink),
    "full_chunk_stub": ("trendlines_research_full/exports", "derived", restate),
    "full_chunk_gone": ("trendlines_research_full/exports", "derived", Path.unlink),
    "critical_stub_gone": ("trendlines_research_critical/exports", "derived", Path.unlink),
    "representative_stub": ("trendlines_research_representative/exports", "derived", restate),
    "long_snapshot": ("trendlines_research_long_boundaries/snapshots", "keyframe", flip),
}


@pytest.mark.parametrize("name", DAMAGE)
def test_damage_to_packed_evidence_fails_the_cold_and_the_warm_audit(packed, name):
    root, stamp, _before, _report = packed
    layer, kind, damage = DAMAGE[name]
    with R.use_verified_replay_cache(R.VerifiedReplayCache()):
        assert all(passed(audits(root, stamp)).values())
        damage(first_pack(root, kind, layer))
        warm = passed(audits(root, stamp))
    packing.forget()
    cold = passed(audits(root, stamp))
    assert warm == cold and not all(cold.values())


def test_stray_plain_file_is_what_gets_audited(packed):
    root, stamp, before, _report = packed
    path = logical(first_pack(root, "keyframe", "trendlines_research/raw"))
    path.write_bytes(before[path.relative_to(root).as_posix()] + b" ")
    assert not R.verify(root)["ok"]
    with pytest.raises(C.TrendlinesError, match="differs_from_original"):
        P.pack(root)
    assert path.is_file() and S.packed_path(path).is_file()


def test_interrupted_or_busy_removal_is_finished_by_a_later_run(store, monkeypatch):
    root, stamp = store
    before = originals(root)
    unlink = Path.unlink

    def held(self, *args, **kwargs):
        if self.suffix == ".bin":
            raise PermissionError("in use")
        return unlink(self, *args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "unlink", held)
        report = P.migrate(root)
    held_files = [logical(path) for path in packs(root, layer="trendlines_research/raw")]
    assert report["busy"] == len(held_files) > 0 and all(path.is_file() for path in held_files)
    assert originals(root) == before and R.verify(root)["ok"]
    assert not P.pack(root)["busy"] and not any(path.exists() for path in held_files)
    assert originals(root) == before and all(passed(audits(root, stamp)).values())


def test_export_that_differs_from_its_snapshot_is_never_replaced(store):
    root, _stamp = store
    selected = P.selected_files(root)
    path = next(path for path in sorted((root / K.ROOT / "exports").glob("*/detail.json")) if path not in selected)
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(C.TrendlinesError, match="differs_from_snapshot"):
        P.migrate(root)
    assert path.read_bytes().endswith(b" ") and not S.packed_path(path).exists()


def test_tool_reports_status_and_original_digest(packed):
    root, _stamp, before, _report = packed

    def run(*arguments):
        result = subprocess.run([sys.executable, str(TOOL), *arguments, "--out", str(root)],
                                capture_output=True, text=True, encoding="utf-8", timeout=120)
        assert result.returncode == 0, result.stderr
        return result.stdout

    assert json.loads(run("status"))["migrated"] is True
    path = logical(packs(root)[0])
    assert run("logical-sha", str(path)).strip() == hashlib.sha256(before[path.relative_to(root).as_posix()]).hexdigest()
    report = json.loads(run("unpack"))
    assert report["audit_before"]["ok"] and report["audit_after"]["ok"] and report["after"]["packed_files"] == 0
    assert originals(root) == before
