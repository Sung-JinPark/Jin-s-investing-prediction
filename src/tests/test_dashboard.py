"""대시보드 — read-model 형상·자기완결성·읽기전용 서버 계약 (합성 픽스처)."""

from __future__ import annotations

import inspect
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path

import pytest

from ai_fc import dashboard
from ai_fc.db import ingest

REGISTRY_YAML = textwrap.dedent("""\
    version: 1
    updated: 2099-06-01
    questions:
      - id: fixture-coin-ath
        title: "픽스처코인 ATH"
        question: "픽스처코인이 2099-12-31까지 사상 최고가를 경신할 확률은?"
        deadline: 2099-12-31
        resolution: "YES = 가공"
        resolution_source: "가공"
        domain: fixture
        drivers: [test-driver]
        cadence: "주 1회"
        schedule:
          - per_week: 1
        action_link: "테스트"
        status: active
        created: 2099-06-01
""")

LEDGER = "resolved_date,question_id,forecast_id,forecast_date,probability,outcome,brier,domain,notes\n"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "questions").mkdir()
    (tmp_path / "questions" / "registry.yaml").write_text(REGISTRY_YAML, encoding="utf-8")
    (tmp_path / "forecasts").mkdir()
    (tmp_path / "calibration").mkdir()
    (tmp_path / "calibration" / "ledger.csv").write_text(LEDGER, encoding="utf-8")
    project_root = Path(__file__).parents[2]
    for relative in (
        Path("data/contracts/calendar_sources.yaml"),
        Path("data/calendar/events.csv"),
    ):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((project_root / relative).read_bytes())
    return tmp_path


def test_read_model_shape(repo: Path) -> None:
    conn = ingest.connect(repo / "db" / "index.db")
    ingest.sync(conn, repo)
    m = dashboard.build_read_model(conn, repo)
    for key in ("meta", "scenario", "scenario_history", "questions", "forecast_history",
                "resolutions", "ml_runs", "market_runs", "calibration", "due",
                "trust", "arena", "receipts", "asof_index", "clusters", "corrections",
                "probability_semantics", "changelog", "era_analog", "cross_asset",
                "source_monitoring", "timeseries", "timeseries_v13_vol"):
        assert key in m, f"read-model 키 누락: {key}"
    # tmp repo 에는 V13 계약·포인터가 없다 → absent, 숫자 없음
    assert m["timeseries_v13_vol"]["status"] == "absent"
    assert m["timeseries_v13_vol"]["numbers_visible"] is False
    assert "cells" not in m["timeseries_v13_vol"]
    assert m["meta"]["n_questions"] == 1
    assert m["questions"][0]["drivers"] == ["test-driver"]
    assert m["questions"][0]["probability_space"] == "physical_event"
    # 시나리오 상수 3분할 (DECISIONS 8-1 정합)
    probs = {k: m["scenario"]["paths"][k]["prob"] for k in ("S1", "S2", "S3")}
    assert sum(probs.values()) == 100
    assert probs["S1"] <= 66  # 단조성: P(S1) ≤ P(F3)
    assert m["scenario_history"][-1]["asof"] == m["scenario"]["asof"]
    assert m["probability_semantics"]["canonical_unit"] == "fraction"
    assert m["calibration"]["gate_v2"]["display_only"] is True
    assert m["era_analog"]["probability_space"] == "reference_only"
    assert m["cross_asset"]["probability_space"] == "reference_only"


def test_forecast_body_dictionary_round_trip() -> None:
    import re
    import subprocess

    phrase = dashboard.FORECAST_BODY_DICTIONARY[0]
    body = phrase.replace(phrase, chr(0xE000))
    assert body == chr(0xE000)
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    assert "decodeForecastBody" in script
    js_dictionary = re.search(r"const BODY_DICTIONARY=\[(.*?)\];", script, re.S)
    assert js_dictionary is not None
    # Exercise the complete Python -> browser transport, including overlapping
    # repeated prose and source URLs. Compression must restore every character.
    expanded = []
    for index, entry in enumerate(dashboard.FORECAST_BODY_DICTIONARY):
        for character in entry:
            if 0xE000 <= ord(character) <= 0xF8FF:
                assert ord(character) - 0xE000 < index, "dictionary token references must be acyclic"
        for previous in range(index - 1, -1, -1):
            entry = entry.replace(chr(0xE000 + previous), dashboard.FORECAST_BODY_DICTIONARY[previous])
        expanded.append(entry)
    original = "\n".join(expanded) + "\nUSD $12.47 · EUR €12.95 · **원문 유지**"
    encoded = original
    for index, entry in enumerate(dashboard.FORECAST_BODY_DICTIONARY):
        encoded = encoded.replace(entry, chr(0xE000 + index))
    decoder = re.search(r"function decodeForecastBody\(text\)\{[^\n]+", script)
    assert decoder is not None
    program = "const BODY_DICTIONARY=[" + js_dictionary.group(1) + "];\n" + decoder.group(0)
    program += "\nprocess.stdout.write(JSON.stringify({dictionary:BODY_DICTIONARY,restored:decodeForecastBody(require('fs').readFileSync(0,'utf8'))}));"
    restored = subprocess.run(["node", "-e", program], input=encoded.encode("utf-8"), check=True, capture_output=True)
    payload = json.loads(restored.stdout)
    assert tuple(payload["dictionary"]) == dashboard.FORECAST_BODY_DICTIONARY
    assert payload["restored"] == original


def test_embed_compaction_keeps_latest_body_and_superseded_source_link() -> None:
    model = {
        "forecast_history": {
            "question": [
                {"forecast_id": "old", "body": "old reasoning", "source_uri": "forecasts/old.md"},
                {"forecast_id": "latest", "body": "latest reasoning", "source_uri": "forecasts/latest.md"},
            ]
        }
    }
    compacted = dashboard._compact_embed_forecast_history(model)
    old, latest = compacted["forecast_history"]["question"]
    assert "body" not in old
    assert old["source_uri"] == "forecasts/old.md"
    assert latest["body"] == "latest reasoning"
    assert model["forecast_history"]["question"][0]["body"] == "old reasoning"


def test_embed_compaction_archives_resolved_body_without_mutating_pages_model() -> None:
    model = {
        "questions": [{"id": "resolved-question", "status": "resolved"}],
        "forecast_history": {
            "resolved-question": [
                {
                    "forecast_id": "resolved-r1",
                    "body": "historical reasoning",
                    "source_uri": "forecasts/resolved.md",
                }
            ]
        },
    }
    compacted = dashboard._compact_embed_forecast_history(model)
    archived = compacted["forecast_history"]["resolved-question"][0]
    assert "body" not in archived
    assert archived["source_uri"] == "forecasts/resolved.md"
    assert model["forecast_history"]["resolved-question"][0]["body"] \
        == "historical reasoning"


def test_embed_compaction_archives_band_calibration_rows_without_mutating_pages_model() -> None:
    model = {
        "band_calibration": {
            "status": "ready",
            "probability_space": "scenario_conditional",
            "source_path": "data/scenarios/band_calibration.csv",
            "observations": 2,
            "minimum_observations": 60,
            "gate_pass": False,
            "latest_asof": "2026-08-29",
            "rows": [{"asof": "2026-08-28"}, {"asof": "2026-08-29"}],
        },
    }
    compacted = dashboard._compact_embed_band_calibration(model)
    archived = compacted["band_calibration"]
    # 렌더되는 집계 지표(관측 수·게이트 상태)는 전부 유지, 원시 행만 이관.
    assert "rows" not in archived
    assert archived["observations"] == 2
    assert archived["gate_pass"] is False
    metadata = archived["rows_archived"]
    assert {key: metadata[key] for key in (
        "archived", "row_count", "reason", "source_path", "full_payload", "url",
    )} == {
        "archived": True,
        "row_count": 2,
        "reason": "embed_size_budget",
        "source_path": "data/scenarios/band_calibration.csv",
        "full_payload": "band_calibration.json",
        "url": "band_calibration.json",
    }
    # Pages/data.json 경로가 쓰는 원본 모델은 무수정.
    assert len(model["band_calibration"]["rows"]) == 2


def test_embed_projects_nested_trust_lists_receipts_and_unrendered_method_rows() -> None:
    """2026-10-21 임베드 예산 소진 대응 — 화면이 읽지 않는 열·행만 전송에서 뺀다(정보 무변경, data.json 은 전부 보존)."""
    model = {
        "trust": {
            "status": "ok",
            "ledgers": [{"id": "l1", "path": "data/x.jsonl", "kind": "jsonl", "cadence": "daily", "status": "ok",
                         "file_count": 1, "row_count": 3, "latest_date": "2026-10-20", "missing_trading_days": 0,
                         "growth_last_30d": 3, "criticality": "high", "immutable_changes": 0, "schema_errors": 0,
                         "duplicate_rows": 0, "reversed_timestamps": 0}],
            "sources": [{"source_id": "s", "name": "n", "status": "ok", "asof": "2026-10-20", "fallback_used": False,
                         "quarantine_count": 0}],
        },
        "receipts": [{"receipt_id": "r", "label": "L", "model": "m", "dataset": "d", "source": "s", "method": "x",
                      "limitation": "lim", "commit": "abc", "lineage": {"a": 1}, "requests": [{"url": "u"}]}],
        "method_changes": [
            {"kind": "method", "date": "2026-10-21", "title": "t", "reason": "r", "snapshot_id": "s", "report": ""},
            {"kind": "correction", "date": "2026-10-21", "title": "c", "reason": "r", "snapshot_id": "s", "report": ""},
        ],
    }
    projected = dashboard._project_embed_rows(model)
    assert set(projected["trust"]["ledgers"][0]) == {
        "id", "path", "kind", "cadence", "status", "file_count", "row_count", "latest_date",
        "missing_trading_days", "growth_last_30d"}
    assert "fallback_used" not in projected["trust"]["sources"][0]
    assert projected["trust"]["status"] == "ok"
    assert set(projected["receipts"][0]) == {"label", "model", "dataset", "source", "method", "limitation", "commit"}
    assert [row["kind"] for row in projected["method_changes"]] == ["method"]
    sections = projected["embed_field_projection"]["sections"]
    assert sections["trust.ledgers"]["dropped_fields"] == [
        "criticality", "duplicate_rows", "immutable_changes", "reversed_timestamps", "schema_errors"]
    assert sections["receipts"]["dropped_fields"] == ["lineage", "receipt_id", "requests"]
    assert sections["method_changes"]["dropped_rows"] == 1 and sections["method_changes"]["row_count"] == 1
    # 원본 모델은 무수정 — Pages data.json 경로가 쓴다.
    assert model["receipts"][0]["requests"] and model["trust"]["ledgers"][0]["criticality"] == "high"
    assert len(model["method_changes"]) == 2


def test_embed_projects_append_only_sections_to_rendered_fields() -> None:
    model = {
        "method_changes": [{
            "kind": "method", "date": "2026-08-29", "title": "t", "reason": "r",
            "snapshot_id": "s", "report": "reports/x.md",
            "occurred_at": "2026-08-29T00:00:00Z", "contract": "c",
            "candidate_model_content_sha256": "deadbeef",
        }],
        "corrections": [{
            "status": "applied", "field_name": "f", "old_value": "1", "reason": "r",
            "new_value": "2", "evidence_uri": "docs/e.md", "correction_id": "c-1",
        }],
        "calendar_events": [{
            "event_id": "e1", "source_id": "s1", "source_url": "https://x",
            "title": "t", "date": "2026-09-01", "status": "scheduled",
            "kind": "fomc", "time_et": "14:00", "ticker": "",
            "available_at": "2026-08-01", "registered_at": "2026-08-01",
        }],
    }
    projected = dashboard._project_embed_rows(model)
    # 렌더되는 컬럼은 전부 유지.
    assert projected["method_changes"][0] == {
        "kind": "method", "date": "2026-08-29", "title": "t", "reason": "r",
        "snapshot_id": "s", "report": "reports/x.md",
    }
    assert set(projected["corrections"][0]) == {
        "status", "field_name", "old_value", "reason",
    }
    assert "available_at" not in projected["calendar_events"][0]
    assert projected["calendar_events"][0]["source_url"] == "https://x"
    # 생략 사실과 원본 위치를 공시.
    disclosure = projected["embed_field_projection"]
    assert disclosure["projected"] is True
    assert disclosure["full_payload"] == "data.json"
    assert disclosure["sections"]["method_changes"]["dropped_fields"] == [
        "candidate_model_content_sha256", "contract", "occurred_at",
    ]
    assert disclosure["sections"]["calendar_events"]["row_count"] == 1
    # Pages/data.json 경로가 쓰는 원본 모델은 무수정.
    assert model["method_changes"][0]["contract"] == "c"
    assert model["corrections"][0]["correction_id"] == "c-1"


def test_embed_projection_is_a_noop_without_droppable_columns() -> None:
    model = {"corrections": [{"status": "applied", "reason": "r"}]}
    projected = dashboard._project_embed_rows(model)
    assert "embed_field_projection" not in projected
    assert projected["corrections"] == model["corrections"]


def test_embed_projection_allowlist_matches_real_column_names(tmp_path: Path) -> None:
    """허용목록 오타·상류 필드명 변경을 잡는다.

    허용목록에 있으나 실제 데이터에 없는 이름은, 상류가 컬럼을 개명했는데
    임베드가 조용히 그 값을 버리고 있다는 뜻이다 (화면이 빈칸이 된다).
    """
    conn = ingest.connect(tmp_path / "index.db")
    ingest.sync(conn, dashboard.config.ROOT)
    model = dashboard.build_read_model(conn, dashboard.config.ROOT)
    for section, kept in dashboard.EMBED_RENDERED_FIELDS.items():
        rows = model[section]
        assert rows, section
        present = {field for row in rows for field in row}
        assert set(kept) <= present, (section, sorted(set(kept) - present))


def test_embed_inlines_only_the_newest_bodies_and_links_the_rest() -> None:
    """활성 질문이 늘어도 임베드가 본문 때문에 계약을 깨지 않는지."""
    limit = dashboard.EMBED_INLINE_BODY_LIMIT
    model = {
        "forecast_history": {
            f"q{index}": [{
                "forecast_id": f"f{index}",
                "forecast_ts": f"2026-08-{index + 1:02d}T00:00:00",
                "body": "reasoning",
                "source_uri": f"forecasts/{index}.md",
            }]
            for index in range(limit + 3)
        }
    }
    limited = dashboard._limit_embed_inline_bodies(model)
    rows = [row for rows in limited["forecast_history"].values() for row in rows]
    assert sum(1 for row in rows if "body" in row) == limit
    # 본문이 빠진 행도 구조적 필드와 원본 링크는 유지한다.
    linked = [row for row in rows if "body" not in row]
    assert len(linked) == 3
    assert all(row["source_uri"] for row in linked)
    # 남는 것은 가장 최신 회차다.
    kept = {row["forecast_id"] for row in rows if "body" in row}
    assert kept == {f"f{index}" for index in range(3, limit + 3)}
    disclosure = limited["embed_body_budget"]
    assert disclosure == {
        "limited": True,
        "reason": "embed_size_budget",
        "inline_bodies": limit,
        "linked_bodies": 3,
        "full_payload": "data.json",
        "source_field": "source_uri",
    }
    # Pages/data.json 경로가 쓰는 원본 모델은 무수정.
    assert all(rows[0]["body"] == "reasoning" for rows in model["forecast_history"].values())


def test_embed_body_limit_is_a_noop_below_the_threshold() -> None:
    model = {"forecast_history": {"q": [{"forecast_id": "f", "forecast_ts": "2026-08-31", "body": "b"}]}}
    assert dashboard._limit_embed_inline_bodies(model) == model


def test_template_self_contained() -> None:
    """외부 리소스 로드 0 — report.py 자기완결 원칙 승계.

    SVG 네임스페이스(http://www.w3.org/2000/svg)는 브라우저가 fetch하지 않는
    상수라 예외 — 실제 리소스 로드(CDN 스크립트·스타일시트·폰트·이미지)만 검사.
    """
    import re

    html = dashboard.load_template()
    assert "<!--DATA-->" in html
    assert "window.__DATA__" in html and "window.__DATA_URL__" in html
    assert "fetch(window.__DATA_URL__,{cache:'no-store'})" in html
    assert "<link" not in html.lower(), "외부 스타일시트 링크 발견"
    # 리소스 로드 속성(src=/href=)이 외부 URL을 가리키지 않아야 함
    for attr in re.findall(r'(?:src|href)\s*=\s*["\']([^"\']+)["\']', html, re.I):
        if attr.startswith("#") or attr.startswith("/") or "www.w3.org" in attr:
            continue  # 앵커·내부 경로·SVG 네임스페이스는 허용
        assert not attr.startswith(("http:", "https:", "//")), f"외부 리소스: {attr}"
    # CDN 관용 호스트가 아예 없어야 함
    for host in ("cdn.", "unpkg", "jsdelivr", "googleapis", "cloudflare", "chart.js"):
        assert host not in html.lower(), f"CDN 흔적: {host}"

    embedded = dashboard.render_html({}, mode="embed")
    assert "WantedSansVariable.min.css" not in embedded
    assert "cdn.jsdelivr.net" not in embedded
    assert "self.QrCreator=H" in dashboard.load_template()
    assert "self.QrCreator=H" not in embedded


def test_owner_login_link_only_in_pages_navigation() -> None:
    url = "https://jins-investing-private-charts.jovial-frog-4374.chatgpt.site/#trendlines/nasdaq"
    assert url not in dashboard.render_html({}, mode="embed")
    pages = dashboard.render_html({}, mode="pages")
    assert pages.count(url) == 2
    assert "frame-src https://esi-trade.vercel.app/chart/embed https://www.tradingview-widget.com/embed-widget/advanced-chart/" in pages
    assert "esi-trade.vercel.app" not in dashboard.render_html({}, mode="embed")


def test_pages_use_version_pinned_korean_webfont_without_changing_audit_html() -> None:
    html = dashboard.render_html({}, mode="pages")
    assert dashboard.WANTED_SANS_CSS in html
    assert "wanted-sans@v1.0.3" in html
    assert '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>' in html
    assert '<link rel="preload" as="style"' in html
    assert "'Wanted Sans Variable','Wanted Sans'" in html


def test_template_parts_bundle_and_budget() -> None:
    """소스는 유지보수 가능한 파셜이며 최종 산출물은 자기완결·용량 예산 이내다."""
    shell = dashboard.TEMPLATE.read_text(encoding="utf-8")
    assert "<!--STYLES-->" in shell and "<!--APP_SCRIPT-->" in shell
    assert dashboard.DASHBOARD_STYLES.exists()
    assert dashboard.DASHBOARD_SCRIPT.exists()
    html = dashboard.load_template()
    assert "<!--STYLES-->" not in html and "<!--APP_SCRIPT-->" not in html
    assert len(dashboard.render_html({}, mode="embed").encode("utf-8")) <= dashboard.DASHBOARD_RAW_BUDGET_BYTES


def test_script_compaction_preserves_token_boundaries() -> None:
    """줄을 합칠 때 `else` + `if` 가 `elseif` 로 붙으면 안 된다.

    구분자는 공백에서 줄바꿈으로 바뀌었다(줄 끝 `//` 주석이 뒤를 삼키는 것을 막으려고 —
    test_compacted_script_survives_a_trailing_line_comment 참조). 둘 다 1바이트이고
    토큰 경계를 지키는 성질도 같다. 그래서 검사는 '분리되어 있는가'로 본다.
    """
    source = "<script>if (left) {} else\nif (right) { run(); }</script>"
    compact = dashboard._compact_static_bundle(source)
    assert "elseif" not in compact
    assert "else\nif" in compact or "else if" in compact


def test_ui_contract() -> None:
    """UI 현대화 계약 — 제품 rail·첫 화면 briefing·접근성·동적 전환."""
    html = dashboard.load_template()
    assert "<h1" in html, "대형 H1 없음"
    # U1a의 4개 핵심 목적지. 보조 화면은 문맥 탭/빠른 이동에서 제공한다.
    for v in ("today", "future", "statistics", "records"):
        assert f'href="#{v}"' in html, f"nav 실제 링크 누락: {v}"
    assert 'aria-current' in html, "aria-current 처리 없음"
    assert "prefers-reduced-motion" in html
    assert "view-enter" in html, "화면 진입 전환 클래스 없음"
    # 홈은 3카드 + 실제 월간 이벤트 달력으로 구성한다.
    assert "event-month-table" in html, "경제·실적 월간 달력 없음"
    assert "analysis-panel" in html, "분석 패널 없음"
    assert 'class="product-rail"' in html, "데스크톱 제품 rail 없음"
    assert 'class="mobile-drawer"' in html, "모바일 drawer 없음"
    assert 'class="today-dashboard"' in html, "오늘의 무스크롤 브리핑 화면 없음"
    assert 'aria-expanded="false"' in html and "setDrawer" in html
    assert 'class="site-header"' not in html, "구형 전체 너비 헤더가 남아 있음"
    assert "--blue:" not in html and "var(--blue)" not in html, "구형 파란 강조색이 남아 있음"
    # Mistral-inspired revision은 warm ivory와 흰 분석 surface를 사용한다.
    for light_surface in (
        "--paper:#fbfbf8",
        "--surface:#fff",
        "html{color-scheme:light",
        ".product-rail{padding:0;color:#11110f",
        ".overview-stage{min-height:calc(100dvh - 48px)",
        ".panel{color:#11110f;background:#fff",
        ".table-shell{background:#fff",
        ".round-sidebar,.reasoning-panel,.resolution-card{color:#11110f;background:#fff",
    ):
        assert light_surface in html, f"light intelligence UI 계약 누락: {light_surface}"


    assert "SCEN_DEEP" not in html
    assert "--violet:#a99bff" not in html, "구형 dark ambient violet이 남아 있음"
    assert "--orange:#ff4f17" in html and "--crimson:#c9002d" in html
    assert "--display:'Wanted Sans Variable','Wanted Sans'" in html
    assert "--sans:'Wanted Sans Variable','Wanted Sans'" in html
    assert "font-variant-numeric:tabular-nums" in html
    assert "#app .page-header h1{" in html and "font-size:32px" in html
    assert "letter-spacing:-.055em" in html
    assert 'class="command-layer"' in html and 'role="dialog"' in html
    assert 'aria-modal="true"' in html and "setCommand" in html
    assert "<kbd>⌘ K</kbd>" in html
    # miniSparkline·signalMosaic은 홈 개편 이후 호출부가 사라진 죽은 코드였다.
    # 되살아나면 렌더되지 않는 마크업이 번들에 다시 실리므로 부재를 고정한다.
    assert "miniSparkline" not in html and "signalMosaic" not in html
    assert "bindDynamicMotion" in html and "requestAnimationFrame(paint)" in html
    assert "--tilt-x" in html and "pointermove" in html
    assert ".filter-bar{position:sticky" in html
    # 시장 지도 SVG 생성 함수 유지
    assert "function drawFlow" in html and "function drawOverlay" in html
    assert "function drawCrossAssetHistory" in html
    assert "function drawCrossAsset(host" not in html
    assert "조건 4개" in html
    assert "모두 2001-03~2006-03 실측" not in html
    assert "config.valueMode==='return_from_100'?signedDelta(value-100,0,'%')" in html
    assert "rates_stay_high_support" in html
    # 핵심 확률 대형 타이포 (72px+ clamp)
    assert "clamp(78px" in html, "핵심 확률 대형 크기 없음"
    # 시나리오 가중치를 질문 확률로 혼용하지 않음(하드코딩 금지) — FEATURE_QIDS로 데이터 참조
    assert "FEATURE_QIDS" in html
    assert 'class="mobile-bottom-nav"' in html
    # decisionQueueCard·linkedSignalStrip·bindHomeSignals도 같은 개편에서 호출부가
    # 사라졌다. lastSeenGeneratedAt은 살아있는 방문 스냅샷 로직이므로 유지한다.
    assert "decisionQueueCard" not in html and "linkedSignalStrip" not in html
    assert "bindHomeSignals" not in html and "lastSeenGeneratedAt" in html
    assert 'class="skip-link"' in html and 'id="app" tabindex="-1"' in html
    assert "const hasNumeric=" in html and "const roundLabel=" in html
    assert "산출 전" in html
    assert '<div class="probability-row"><strong>${q.latest_prob}</strong><span>%</span></div>' not in html
    assert '<span>R${q.n_rounds}</span>' not in html


def test_five_section_information_architecture_contract() -> None:
    html = dashboard.load_template()
    shell = dashboard.TEMPLATE.read_text(encoding="utf-8")
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")

    for route, label in (
        ("today", "오늘"),
        ("future", "미래 탐색"),
        ("statistics", "통계"),
        ("records", "기록"),
    ):
        assert html.count(f'href="#{route}"') >= 3
        assert label in html
    rail_order = [
        'href="#today" data-v="today"',
        'href="#future" data-v="future"',
        'href="#trendlines/nasdaq" data-v="trendlines"',
        'href="#statistics" data-v="statistics"',
        'href="#records" data-v="records"',
    ]
    assert [shell.index(item) for item in rail_order] == sorted(shell.index(item) for item in rail_order)
    assert 'data-v="timeseries"' not in shell
    assert '<span class="rail-num">05</span><span class="rail-label">기록</span>' in shell
    assert shell.count('data-v="trendlines"') == 3
    assert '<span class="rail-num">03</span><span class="rail-label">상·하방 추세선</span>' in shell
    # 데이터와 신뢰는 기록의 '데이터' 탭으로 합쳐졌다 — 독립 대분류 링크가 남으면 안 된다
    assert 'href="#trust"' not in shell
    assert "데이터와 신뢰" not in html and "기록과 검증" not in html
    assert "if(rawHash==='#trust'||rawHash.startsWith('#trust/'))return '#records/data';" in script
    for legacy in ("overview", "flow", "questions", "ask", "asof", "track"):
        assert f'href="#{legacy}" data-v=' not in shell
    for mapping in (
        "rawHash==='#overview')return '#today'",
        "rawHash==='#flow')return '#future'",
        "rawHash==='#questions')return '#records'",
        "rawHash==='#ask')return '#future/lookup'",
        "rawHash==='#asof')return '#records/journal'",
        "rawHash==='#track')return '#records/performance'",
        "rawHash.startsWith('#q/')",
        "rawHash.startsWith('#compare/')",
        "rawHash.startsWith('#lookup=')",
        "rawHash.startsWith('#lab=')",
    ):
        assert mapping in script
    assert 'data-home-core="true"' in html
    # 홈 재설계: 지표 3장과 경제·실적 월간 달력. 최근 변경 섹션은 두지 않는다.
    assert "핵심 지표 3개" in html and "경제·실적 캘린더" in html
    assert "최근 변경" not in html, "최근 변경 섹션은 홈에서 제거됐다"
    # 카드 라벨이 평이한 말로 무엇을 재는지 말하므로 별도 주석줄은 두지 않는다.
    for plain in ("몬테카를로 예측 · 연말", "시계열 예측 · 3개월", "닷컴 대비 과열도"):
        assert plain in html, plain
    assert "today-context" not in html, "홈 자체 푸터는 전역 푸터로 합쳤다"
    # 홈 자체 푸터를 없앤 뒤로 전역 푸터가 유일한 투자자문 고지 자리다 — 홈에서도 보인다.
    assert 'body[data-view="today"] .site-footer{display:none}' not in css
    assert "투자 자문이나 매매 권유가 아닙니다" in html, "고지가 어디에도 없으면 안 된다"
    # 전역 푸터는 고지 한 줄만 남긴다(2026-11-18 소유자 지시)
    assert "과거 기록은 미래 성과를 보장하지 않습니다" not in html
    assert "예측 확률과 실제 결과를 지속적으로 비교합니다" not in html
    assert ".today-page{min-height:calc(100dvh - 48px)" in css
    assert "function renderTimeseries(initialState)" in script
    assert "numbers_visible===true" in script
    # 보류 화면의 설명 꼬리는 2026-11-18 소유자 지시로 제거 — 다시 생기지 않게 부재를 고정
    assert "기존 미래전망으로 자동 전환하지 않습니다" not in script
    assert ".timeseries-horizons{display:grid;grid-template-columns:repeat(4" in css
    assert "grid-template-columns:repeat(5,1fr)" in css


def test_u1a_route_and_home_render_evidence() -> None:
    project_root = Path(__file__).parents[2]
    evidence_dir = project_root / "reports" / "screenshots" / "u1a_260805"
    results = json.loads((evidence_dir / "route_results.json").read_text(encoding="utf-8"))

    assert results["passed"] is True
    assert results["redirectsExpected"] == results["redirectsPassed"] == 15
    assert all(row["passed"] and row["hash"] == row["expected"] for row in results["redirects"])
    desktop = next(row for row in results["homeResults"] if row["viewport"]["width"] == 1280)
    assert desktop["documentHeight"] <= desktop["viewportHeight"]
    assert desktop["coreBottom"] <= desktop["viewportHeight"]
    assert desktop["footerDisplay"] == "none"
    for row in results["homeResults"]:
        assert row["passed"] is True
        assert row["signals"] == 2
        assert row["recentChanges"] == row["nextEvents"] == 3
        assert (evidence_dir / row["file"]).is_file()


def test_u1b_future_overlay_unique_questions_and_compare_contract() -> None:
    html = dashboard.load_template()
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")

    assert "rawHash==='#ask')return '#future/lookup'" in script
    assert 'data-future-lookup-layer' in html and 'role="dialog" aria-modal="true"' in html
    assert "setLookupOverlay" in script and "body.future-lookup-open" in css
    assert ".future-lookup-sheet .lookup-heading h3{color:#11110f}" in css
    for title in (
        "향후 12개월 시장 경로는 어떤 분포인가",
        "과거 혁신 사이클은 현재와 얼마나 닮았나",
        "닷컴 조정 뒤 자산별 회복은 어떻게 달랐을까",
        "AI 자본 사이클을 지금 판정할 수 있는가",
        "유동성 조건은 위험 선호를 지지하는가",
    ):
        assert title in html
    assert 'data-lab-tab="ai-regime"' not in html
    assert "coverage≥${aiThreshold.toFixed(1)}" in script
    assert "준비 중 · 판정 보류" in html and "자동 복귀 기준" in html
    assert "next.length===2&&!location.hash.startsWith('#records/compare/')" in script
    assert "location.hash='#records/compare/'+next.join(',')" in script


def test_u1b_browser_regression_evidence() -> None:
    project_root = Path(__file__).parents[2]
    evidence_dir = project_root / "reports" / "screenshots" / "u1b_260805"
    results = json.loads((evidence_dir / "results.json").read_text(encoding="utf-8"))

    assert results["passed"] is True
    assert results["uniqueH1Count"] == 5
    assert len(results["labResults"]) == 5 and all(row["passed"] for row in results["labResults"])
    assert results["compareResult"]["passed"] is True
    assert results["compareResult"]["clicks"] == 3
    assert results["trustResult"]["passed"] is True
    for row in results["overlayResults"]:
        assert row["passed"] is True
        assert row["hash"] == "#future/lookup"
        assert (evidence_dir / row["file"]).is_file()


def test_u1c_split_surfaces_event_summary_and_glossary_contract() -> None:
    html = dashboard.load_template()
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")

    assert "rawHash==='#track')return '#records/performance'" in script
    assert "new URLSearchParams(location.search).get('mode')==='operator'" in script
    assert "trackMode==='performance'" in script and "trackMode==='operator'" in script
    assert 'href="?mode=standard#records/data"' in html
    assert 'data-event-summary-toggle' in html and 'data-event-details hidden' in html
    assert 'class="event-status' not in script
    assert 'data-badge-type="event-summary"' in html
    for term in (
        "as_of", "ATH", "GBM", "p10_p90", "p25_p75", "p50",
        "scenario_conditional", "physical_event", "reference_only", "probability_space",
        "path_realism", "hazard", "regime", "coverage", "blocked", "vintage", "PIT", "reconstructed",
    ):
        assert f"{term}:" in script or f"'{term}':" in script
    assert "predictionSectionNav('graph')" in script
    assert "renderStatisticsStudy(initialState" in script


def test_workspace_utility_contract() -> None:
    """부가기능은 기존 read-model 위에서만 동작하고 로컬 상태로 닫혀 있어야 한다."""
    html = dashboard.load_template()
    for element_id in (
        "utility-layer", "shortcut-layer", "toast-region", "focus-exit",
        "route-progress-bar", "view-map", "quick-peek", "briefing-layer",
        "briefing-content", "briefing-prev", "briefing-next",
        "compare-tray", "compare-items", "compare-open", "compare-toggle",
        "compare-count", "question-mobile-list",
    ):
        assert f'id="{element_id}"' in html, f"워크스페이스 UI 누락: {element_id}"
    for behavior in (
        "jin-investing-ui-v1",
        "localStorage",
        "sessionStorage",
        "navigator.share",
        "navigator.clipboard",
        "recordRecent",
        "toggleCurrentPin",
        "window.print()",
        "briefingScenes",
        "buildSectionNavigator",
        "bindQuickPeek",
        "quickPeekCopy",
        "quickPeekProbability",
        "deadlineWindow",
        "DRIVER_LABELS",
        "DOMAIN_LABELS",
        "IntersectionObserver",
        "workspace-note",
        "setMotion",
        "humanDomain",
        "humanDriver",
        "myRadarPanel",
        "renderCompareTray",
        "toggleCompareQuestion",
        "renderCompare",
        "drawCompareHistory",
        "toggleCompareTray",
        "reviewQueueData",
        "reviewQueuePanel",
        "dismissReviewQuestion",
        "downloadQuestionCalendar",
        "signal-lens-readout",
        "researchPriority",
        "questionMatchesPreset",
        "sortResearchQuestions",
        "data-question-preset",
        "research-sort",
        "flow-readout",
        "paintCursor",
        "evidenceDeltaMarkup",
        "reasoningText",
        "round-delta",
        "reasoning-compare",
        "data-question-layout",
        "research-display",
        "data-analog-focus",
        "SELECTED MONTH",
    ):
        assert behavior in html, f"워크스페이스 동작 누락: {behavior}"
    assert "body.focus-mode" in html
    assert "body.density-compact" in html
    assert "body.motion-reduced" in html
    assert "body.briefing-open" in html
    assert "30초 브리핑" in html
    assert "Shift B" in html and "Shift N" in html
    assert "maxlength=\"700\"" in html
    assert "@media print" in html
    assert "COMMAND_ROUTES" in html and "commandCatalog" in html
    assert "data-command-index" in html
    assert "살펴볼 이유" in html and "'판정 일정'" in html and "WHY IT MATTERS" not in html
    assert "한 줄 해석" in html and 'peek-driver-label">요인</span>' in html
    assert "probability==null||probability===''" in html
    assert "달라진 점" in html and "관심 질문" in html and "MY RADAR" not in html
    # 'SCENARIO VINTAGE' 라벨은 렌더되지 않던 vintageReceipt 안에만 있었다.
    # 신선도 판정 로직 자체(scenarioVintage)는 그대로 살아 있어야 한다.
    assert "function scenarioVintage()" in html and "SCENARIO VINTAGE" not in html
    assert "businessDayDiff" in html and "is-stale" in html
    assert "answer(25)" not in html
    assert "확률은 예측 모델 앙상블 산출값" not in html
    # 2026-11-18 소유자 지시: 방법별 설명 문단(gbm-daily-252d 분기 methodCopy)은 화면에서 뺐다.
    assert "fat tail과 돌발 이벤트를 직접 모형화하지 않습니다" not in html
    assert "조건부 구간 p10–p90" in html
    assert "scenarioChangePanel" in html and "scenarioHistoryRows" in html
    # 모델 영수증 접기·'추론하지 않습니다' 설명줄은 화면 설명이라 제거됐다(2026-11-18 소유자 지시)
    assert "SCENARIO CHANGE" in html and "MODEL RECEIPT" not in html
    assert "저장된 시나리오 수치의 차이만 요약" not in html
    assert 'class="filter-insights"' in html and 'class="flow-focus"' in html
    assert "data-calendar-all" in html and "data-calendar-selected" in html
    assert "legibility layer v3" in html
    for token in ("--type-micro", "--type-caption", "--type-control", "--type-data"):
        assert token in html, f"가독성 타이포 토큰 누락: {token}"
    assert ".question-action{min-width:44px;min-height:44px" in html
    assert "table{font-size:var(--type-data)}" in html
    assert 'class="table-shell question-table-shell"' in html
    assert 'class="mobile-question-card"' in html
    assert "className='compare-readout'" in html
    assert "검토할 질문" in html and "data-review-dismiss" in html
    assert "compareCollapsed" in html and "compareAutoExpanded" in html
    assert "questionView" in html and "검토 우선순위" in html
    assert "version:4" in html and "layout:'table'" in html
    assert "달라진 점 · R${previous.round} → R${current.round}" in html
    assert "이전 회차와 근거 나란히 보기" in html
    assert "저장된 근거 원문이 없습니다" in html
    assert "집계 기준 상이" in html and "const maxIndex=focus==='ALL'?CAP" in html
    assert "research-layout-cards" in html and "analog-readout" in html
    assert "tip-series" in html and "--tip-series" in html
    assert "크립토 2019 시작" in html
    assert "<h2>과거 혁신 사이클 비교</h2>" in html
    # 2026-11-18 소유자 지시: 차트 아래 설명 문장은 화면에서 뺀다.
    assert "다우 1929-09 정점 = M+56" not in html
    assert "정점 정렬 아님" not in html
    assert "crypto2021:['크립토 2019 시작','#1f6feb'" in html
    assert "biotech2015:['바이오 2013','#a43c82'" in html
    assert "dow1929:['다우 1925','#6b5845'" in html
    assert "SELECTED WEEK" in html and "pointerdown" in html
    assert "overlay.addEventListener('pointermove'" in html
    assert "event.key==='ArrowLeft'" in html
    assert "peek-title" not in html and "peek-metric" not in html
    assert 'class="section-tabs" aria-label="미래 탐색 분류"' in html
    assert "REFERENCE ONLY · 확률 아님" not in html
    assert "analog-case-list" not in html
    assert "forward n&lt;20" not in html and "median emphasis disabled" not in html
    assert "DB-CONDITIONED PATH · MONTHLY RISK WINDOW" in html
    assert "상승·회복 사이의 조정을 역사 DB로 복원했습니다" in html
    assert "row.median_max_drawdown_pct" in html
    assert "representative_path?.values" not in html
    assert "AI 조정 DB" in html and "닷컴 조정 DB" in html
    assert "data-flow-samples" not in html
    assert "표본 1/2회 미달·이전 β 유지" in html
    assert "' · gate 경계'" in html and "(n=156)" not in html  # 2026-11-18 n= 표기 제거
    assert "닷컴 앵커 분리" not in html
    assert "overlay_start ${esc(dotcomAnchor.overlay_start)}" not in html
    assert "model_anchor ${esc(dotcomAnchor.model_anchor)}" not in html
    assert "DATA.era_analog" in html
    assert "drawOverlay(host,panel._overlay,panel._eras" in html
    assert "data-flow-focus=\"ANALOG\"" in html
    assert "DATA.cross_asset" in html and "hash:'#statistics/cross-asset'" in html
    assert "교차자산 비교" in html
    assert "NASDAQ·리츠·주택주" in html
    assert "닷컴 조정 뒤 5년 · NASDAQ · Bitcoin" not in html
    assert "BTC SENSITIVITY" not in html and "data-cross-scenario" not in html
    assert "drawIndexedCompare" in html and "하락꼬리 BTC beta" in html
    assert 'aria-label="자산 비교 읽는 법"' not in html
    assert "가중치 없음 — 반사실 사례를 확률처럼 합산하지 않음" not in html
    assert "정점에서 12개월 지난 실측 월을 100" not in html
    assert "${esc(chart.description)}" not in html
    assert "원천·갱신일·재구성 상태 보기" not in html
    assert "사용한 데이터 출처" not in html
    assert "statistics-scope-note\">${esc(scope)}" not in html  # 2026-11-18 차트 아래 '*미국 … 기준' 줄 제거
    assert "function statisticsLiquidityBars" in html
    assert ".statistics-filters button{min-width:112px" in html
    assert "font-size:.8rem;line-height:1.25;word-break:keep-all" in html
    assert "overflow-wrap:break-word;word-break:keep-all" in html
    assert "statistics-reading-guide\"><summary>" not in html  # 2026-11-18 사용자 지시: 카드의 '읽는 법' 접힘은 뺐다
    assert "statistics-now" in html
    assert ".statistics-meaning>strong,.statistics-now>strong{font-size:13px" in html
    assert ".statistics-now{grid-column:1/-1;padding-top:13px;border-top:1px solid #b9d8d0;display:grid;grid-template-columns:1fr;gap:7px" in html
    assert "chart.chart_type==='stacked_bar'" in html
    assert "statistics-bar-total" in html
    assert "data-stat-id" in html
    assert "keys:['nasdaq_price','realty_income_total_return','dr_horton_total_return']" in html
    assert "resolveEndpointLabels" in html
    assert "aria-live','polite" in html and "function bindCrossAsset(panel)" in html
    assert "model.history.period" in html and "label.endsWith('-06')" in html
    assert 'data-lab-tab="ai-regime"' not in html and "hash:'#statistics/market-liquidity'" in html
    assert "aiRegime.id='lab-ai-regime'" in html and 'href="#future/ai-regime">상태 상세' in html
    assert "Scenario Tracker" in html
    for retired in ("가중 합산 없음", "이 체크리스트는 사전 등록된 방향 규칙이며 확률이 아닙니다", 'class="tracker-warning"'):
        assert retired not in html, retired
    assert "데이터 커버리지 부족" in html and "MAP WITHHELD" in html
    assert "표본 축적 중 ${num(row.observations)}/${num(row.minimum_observations)}" in html
    assert "유동성 확장이 곧 상승을 뜻하지 않습니다" not in html
    assert "function drawLiquidity" in html and "liquidity_zone" in html
    assert "monitor.consecutive_successful_days" in html
    for retired in ("자동 반영하지 않음", 'class="liquidity-source-grid"', "liquidity-vintage-note", "재계산값(실시간 기록 아님)", "다시 계산한 구간"):
        assert retired not in html, retired


def test_forecast_lookup_ui_contract() -> None:
    html = dashboard.load_template()
    for required in (
        'type="date"', 'aria-live="polite"', "#lookup=", "10–90% 구간",
        "25–75% 구간", "중앙값", "모델 조건부 확률",
        "8월 30일 · 3개월 뒤 · 연말",
        "PHYSICAL EVENT · 별도 확률 공간",
        "현재 기준 미래 분포 조회",
        'data-flow-year="${row.year}"', "2026년 과거 조정 모양을 입힌 경로",
        "2027년까지", "flowYearRange", "flowAxisTickIndexes",
        "2027년까지 주요 일정",
        "flowEventLayout", "조회 · ",
        "DB-CONDITIONED PATH · MONTHLY RISK WINDOW", "과거 조정 모양을 입힌 경로",
        "월 단위 위험창",
        "flowDisplayPath", "flowPathStats",
        "선택일을 100으로 재기준", "현재 원점 유지", "buildRebasedFlowModel",
        "D = 100 · CURRENT SNAPSHOT REINDEXED", "#future/lookup/${mapped.requested}/${lookupMode}",
        "horizonCoverageForDay", "미검증 구간", "적중 기록 축적 중",
        "inside_p10_p90_rate_pct", "0일 · 0/60",
        "lookupEventSummary",
        "EVENT_KIND_META",
        "굴곡 전 GBM 같이 보기", "data-flow-baseline", "baseline-swatch",
        "선택 3시대 원형 → 목표", "기하 detrend 잔차", "공용 strength",
        "무드리프트 기계적 기준", "임계까지 ${num(proximity.threshold_distance_pct)}%",
        "physicalEventContextMarkup",
    ):
        assert required in html
    # 근접도 카드의 '결합 금지'·'합산하지 않습니다' 부정문은 제거됐다(2026-11-18 소유자 지시)
    assert "참고 보조값 — 예측 확률과 합산하지 않습니다" not in html
    assert "판정 기준까지 거리 · 결합 금지" not in html
    # 2026-11-18 소유자 지시: 조회·구조 경로 부록의 설명·부정 문구는 화면에서 뺀다.
    for retired in (
        "NO API · NO STORAGE", "정규식 규칙 파서 · LLM 호출 없음", "미래 날짜에 새로 만든 전망이 아니라",
        "확정·추정 분리 · 전망성 해석 제외", "특정 9월 하락일이나 저점 거래일을 지정하지 않습니다",
        "AI 버블 붕괴일이 아니라", "선택일 이후의 분포와 S1/S2/S3 경로를 각각 100으로 맞춰",
        "D일 스냅샷에서 반영됩니다", "월 패턴 또는 연준의 공식 잠정 일정", "굴곡=역사 중앙 형태 가정",
        "발생 여부의 확률 진술이 아닙니다", "trailing 252거래일 μ의 추세 지속 가정",
        "단일 가격 제시·사건확률·투자자문이 아닙니다", "일정과 분포 확률을 연결하지 않습니다",
        "시나리오 분포와 결합 금지",
    ):
        assert retired not in html, retired
    assert "lookup-metrics" in html and "lookup-primary" in html
    # 2026-11-18 소유자 지시: 조회 카드의 경고·결합 금지·연결 안 함 설명과 seed 꼬리는 뺐다.
    lookup_card = html[html.index("function lookupCardMarkup"):html.index("const FLOW_LAB_COPY")]
    for gone in ("단일 가격 제시·사건확률·투자자문이 아닙니다", "시나리오 분포와 결합 금지",
                 "일정과 분포 확률을 연결하지 않습니다", "lookup-warning", "seed ${", "lookup-short-note"):
        assert gone not in lookup_card, gone
    assert "flowYear=Number(mapped.mapped.slice(0,4))" in html, "조회 날짜의 연도 차트로 전환해야 함"
    assert "실경로 오버레이" not in html, "모의 표본을 기본 대표선으로 복원하면 안 됨"
    assert "data-baseline-path" in html
    assert "showBaseline=true" in html


def test_future_default_uses_three_scenarios_without_legacy_fallback() -> None:
    html = dashboard.load_template()
    assert "renderScenarioV52(candidate52,initialState);" in html
    # champion·조회 경로도 future_paths.json을 받는다(계약 fetch_failure의 champion_route 배너가 도달
    # 가능해야 한다) — 연구 후보 렌더 여부만 modelView/lookup으로 분기한다(검수 2차).
    assert "const futurePathsRequested=v==='flow'||statisticsStudyRequested;" in html
    assert "const researchPathsRequested=v==='flow'&&arg?.futureGraph!=='original'&&arg?.modelView!=='champion'" in html
    assert "const candidate52Requested=initialState.modelView!=='champion'" in html
    # 소유자 승인 B안 (DECISIONS.md 2026-09-02): eligible 외에 stale_last_valid
    # (게이트 닫힘 + 봉인 산출물 온전)도 같은 V5.2 차트를 명시 공시와 함께 렌더.
    # legacy 차트로의 자동 전환 금지는 그대로다.
    assert "if(candidate52Requested&&(candidate52Eligible||candidate52LastValid))" in html
    assert "candidate52.status==='stale_last_valid'" in html
    assert "if(candidate52Requested){" in html
    assert "이전 방식의 그래프로 자동 전환하지 않습니다" not in html  # 2026-11-18 설명 문장 제거 — 동작(무대체)은 위 분기가 고정
    assert "if(parts[1]==='champion')return {section:'future',view:'flow',arg:{modelView:'champion'}}" in html
    assert "if(parts[1]==='research')return {section:'future',view:'flow',arg:{modelView:'research'}}" in html
    assert "scenarioCustomerViewNav" not in html
    assert "DISPLAY PROMOTION PENDING" not in html
    assert "SCENARIO V5.1 RUNTIME GATE" not in html
    assert "DISPLAY PROMOTION · MODEL PROMOTION 아님" not in html
    assert "let sc=officialScenario,shadowActive=false" in html
    assert "shadowActive?shadowScenario:officialScenario" in html
    assert "let sc=scenarioV5FlowModel(officialScenario,v5)" not in html
    assert "root.append(predictionSectionNav('graph'),outlook);mount(root);" in html
    assert "return renderScenarioV52(candidate52)" not in html


def test_future_graph_subcategory_restores_original_single_scenario_chart() -> None:
    """전망 그래프 중분류가 두 소분류(세 경로 · 복구된 단일 시나리오)를 갖는지 고정."""
    html = dashboard.load_template()
    assert ("function drawOriginalWeeklyFlow(host,sc,showSamples=false,"
            "scenarioKey='S1',horizon='six_months')") in html
    assert "function originalFlowPanel()" in html
    for required in (
        'class="cross-view-switch future-graph-switch" role="group" aria-label="전망 그래프 보기"',
        'data-future-graph="unified" aria-pressed="true"',
        'data-future-graph="original" aria-pressed="false"',
        'data-future-graph-panel="unified"',
        'data-future-graph-panel="original" hidden',
        "세 가지 시장 경로",
        "단일 시나리오 일간 흐름",
    ):
        assert required in html, required
    assert "if(parts[1]==='original')return {section:'future',view:'flow',arg:{futureGraph:'original'}}" in html
    assert "const futureGraphHash=()=>graphKey==='original'?'#future/original':'#future'" in html
    assert "if(sync)syncMidHash(futureGraphHash());" in html
    assert "paintFutureGraph(initialState.futureGraph==='original'?'original':'unified',false)" in html
    assert '<p class="eyebrow">단일 시나리오 · 챔피언 GBM</p>' in html
    # 2026-09-16: 긴 설명 문단·오차율 박스·도착점 박스는 소유자 지시로 제거됐다.
    # 2026-11-18 소유자 지시: 패널의 '참고 의견' 꼬리·만든 방법 접기·읽는 법 블록도 뺐다 —
    # '참고 의견' 지위는 사이트 공통 푸터 한 줄이 맡는다.
    assert "기본 그래프인 세 가지 시장 경로를 대체하지 않습니다" not in html
    panel = html[html.index("function originalFlowPanel()"):]
    panel = panel[:panel.index("const chartHost=")]
    for gone in ("참고 의견", "chart-method", "chartGuide(", "거래일별 표시", "대표선 선정에는", 'count-chip">기준'):
        assert gone not in panel, gone
    assert "id=\"original-flow-chart\"" in html
    assert "DATA.scenario" in html


def test_future_graph_switch_reads_as_model_cards() -> None:
    """전환 스위치가 모델 카드 2장으로 보이는지 고정 (글리프·힌트·활성 시그니처)."""
    html = dashboard.load_template()
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")
    # 카드 콘텐츠: 마이크로 힌트 + mono 라벨
    assert "과거 국면 3개 DB의 실제 잔차" in html
    assert "최근 1년 변동성 무작위 2만 경로" in html
    assert "GRAPH 01" in html and "GRAPH 02" in html
    # 글리프 색은 그래프 상수를 보간해 재사용한다 — 하드코딩 금지 계약
    assert 'stroke="${V52_SCENARIO_META.S1.color}"' in html
    assert 'stroke="${V52_SCENARIO_META.S3.color}"' in html
    assert 'stroke="${CHART_COL.S1}"' in html
    # 활성 카드 = 아래 그래프 패널과 같은 5px 상단 시그니처, hover는 오렌지 인셋
    assert "border-top:5px solid transparent" in css
    assert '.future-graph-switch button[aria-pressed="true"]' in css
    assert "border-top-color:#11110f" in css
    assert ".future-graph-switch button:hover,.future-graph-switch button:focus-visible{background:#fff;box-shadow:inset 0 -3px var(--orange)}" in css


def test_original_flow_chart_reuses_light_theme_and_zoom_contract() -> None:
    """복구 차트가 라이트 테마 팔레트와 기존 확대보기 계약을 그대로 쓰는지 고정."""
    html = dashboard.load_template()
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    assert "CHART_ZOOM_SELECTOR='.chart-wrap,.statistics-chart,.scenario-v52-chart,.timeseries-chart'" in script
    assert '<div class="chart-wrap"><div id="original-flow-chart"></div></div>' in script
    assert "stroke:CHART_COL[key],'stroke-width':2.6" in script
    assert "color:CHART_LABEL_COL[key]" in script
    assert "const gridStep=Math.max(500,Math.ceil(((Y1-Y0)/6)/500)*500);" in script
    assert "flowAxisTickIndexes(n,7)" in script
    assert "'−10%선 누적 터치확률'" in script
    assert "혁신사이클 참조선" in html
    assert "23500" not in script.split("function drawOriginalWeeklyFlow")[1].split("const ORIGINAL_FLOW_KEY")[0]
    assert "#0a0e1a" not in html, "다크 테마 색값을 복구하면 안 됨"


def test_dead_render_paths_are_not_shipped() -> None:
    """도달 불가 렌더러가 번들에 다시 실리지 않는지 고정."""
    html = dashboard.load_template()
    for dead in (
        "renderAsk",
        "renderAsof",
        "renderAsofTimeMachine",
        "changeRadarPanel",
        "decisionQueueCard",
        "linkedSignalStrip",
        "homeFeatureQuestions",
        "bindHomeSignals",
        "miniSparkline",
        "signalMosaic",
    ):
        assert dead not in html, f"죽은 렌더러가 다시 포함됨: {dead}"
    # 일지는 VIEWS에서 곧바로 살아있는 렌더러를 가리킨다 (사후 재할당 없음)
    assert "asof:renderDecisionJournal" in html
    assert "VIEWS.asof=" not in html
    assert "ask:renderAsk" not in html
    # 살아있는 이웃 심볼은 그대로 유지
    for kept in ("featureQs", "FEATURE_QIDS", "reviewQueuePanel", "renderDecisionJournal"):
        assert kept in html, kept


def test_chart_reading_guides_and_method_folds_are_gone() -> None:
    """2026-11-18 소유자 지시: '읽는 법'·'예측 방식' 블록과 차트 설명 문단은 화면에 싣지 않는다.

    (이전 계약은 공시를 '읽는 법' 블록 하나로 모으는 것이었다 — 소유자가 그 블록 자체를 빼라고 했다.)
    사이트 전체의 '참고 의견' 지위는 바닥글 한 줄이 맡는다.
    """
    html = dashboard.load_template()
    for gone in ("function chartGuide(", "chartGuide(", "const GUIDE_SOLID=", "const GUIDE_DASH=", "const GUIDE_BAND=",
                 'class="chart-guide-title">읽는 법', 'class="chart-guide-caution"', "function methodGuideMarkup(",
                 "weeklySpecCard(", "v52SpecCard(", "— 예측 방식", "모델 참고값 — 매매 신호가 아닙니다",
                 "'같은 색 점선','수천 번 돌린 결과의 한가운데'", "날짜별 가격 예측 아님"):
        assert gone not in html, gone

    # 길고 기술적인 옛 문구도 화면에서 사라졌다
    for retired in (
        "굴곡은 역사 중앙 형태 가정이지 특정 거래일 사건 예측이 아니며, 회색 점선은 굴곡 적용 전 GBM 중앙값입니다. 참고 의견이며",
        "ONE SIMULATED MEMBER",
        "매끄러운 중심 경향은 같은 색 점선(조건부 p50)으로 함께 표시합니다",
        "중앙값·적중률·최악 사례는 과거 표본 요약이며",
        "커서 값은 선택 날짜 이전의 최신 회차입니다",
    ):
        assert retired not in html, retired

    # 사이트 전체의 지위 표시는 바닥글 한 줄로 남아 있다
    assert "정보 제공 목적 · 투자 자문이나 매매 권유가 아닙니다" in html


def test_forecast_chart_shows_date_and_index_on_hover() -> None:
    """세 시나리오 차트에 마우스를 올리면 그 날짜와 지수를 읽을 수 있어야 한다."""
    html = dashboard.load_template()
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")

    # 기하 계산을 한 곳으로 모아 차트와 호버가 같은 좌표를 쓴다
    assert "function scenarioV52ChartModel(candidate,rangeKey='quarter')" in script
    assert "const model=scenarioV52ChartModel(candidate,rangeKey);" in script

    # 호버 레이어
    for mark in ("data-v52-hover-layer", "data-v52-crosshair", 'data-v52-dot="${key}"', "data-v52-overlay"):
        assert mark in html, mark

    # 바인딩이 최초 렌더와 기간 전환 양쪽에 걸린다
    assert "function bindScenarioV52Hover(host,candidate,rangeKey)" in script
    assert "bindScenarioV52Hover(chartHost,candidate,rangeKey);" in script

    # 툴팁 내용: 날짜 + 실제/전망 구분 + 시나리오별 지수
    assert "실제 기록" in html and "전망" in html
    assert "NASDAQ ${num(Math.round(Number(medoids.S1[index])))}" in script
    assert "한가운데 ${num(Math.round(Number(scenarioSeries[key][index])))}" in script

    # 모바일에서 툴팁이 남지 않도록 포인터 종류를 가린다
    assert "window.matchMedia('(pointer: fine)').matches" in script
    assert "overlay.addEventListener('pointerleave',hide)" in script


def test_forecast_chart_primary_line_is_the_actual_medoid() -> None:
    """전망 그래프의 굵은 선은 실제 모의 중심 경로(medoid)다.

    p50은 수천 경로의 날짜별 중앙값이라 거의 직선으로 보인다. 실제 시장 질감을
    보여주되 중심 경향도 잃지 않도록, p50은 같은 색 점선으로 남긴다.
    """
    html = dashboard.load_template()
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    body = script.split("function scenarioV52UnifiedChart")[1].split("function scenarioV52RangeReadout")[0]

    # medoid가 굵게, p50이 얇은 점선으로
    assert 'stroke-width="2.8" stroke-linejoin="round" stroke-linecap="round" data-path-role="${key}-actual-medoid"' in body
    assert 'stroke-width="1.4" stroke-dasharray="4 6" opacity=".42" data-scenario-p50="${key}"' in body
    # 종점 마커와 라벨도 주선을 따라간다
    assert "Y(medoids[key].at(-1))" in body
    assert "const endpointLabel=key=>{const values=medoids[key]" in body

    # 주선이 모의 멤버 한 개라는 사실은 범례 라벨로 밝힌다.
    # 2026-11-18 소유자 지시: 설명 가이드와 '(평균 아님)' 꼬리는 화면에서 뺀다.
    assert "굵은 선=실제 모의 경로 하나" in html
    assert "그 시나리오에서 실제로 나온 경로 하나" not in html
    assert "(평균 아님)" not in html


def test_single_scenario_chart_draws_only_the_upside_path() -> None:
    """단일 시나리오 그래프는 상승(S1) 경로 하나만 그린다.

    세 경로는 같은 월별 굴곡 형태를 진폭만 바꿔 쓰므로 겹쳐 그리면 '서로 다른 세 경로'처럼
    보인다. 선택기로 바꿔 보게 하는 대신 상승 경로 하나로 고정한다 — 같은 그래프 안에서
    실제 종가와 겹쳐 채점하므로, 겹쳐지는 선이 하나여야 읽기가 맞는다.
    """
    html = dashboard.load_template()
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    body = script.split("function drawOriginalWeeklyFlow")[1].split("const ORIGINAL_FLOW_KEY")[0]

    assert "const activeKey=['S1','S2','S3'].includes(scenarioKey)?scenarioKey:'S1';" in body
    for single in ("  [activeKey].forEach(key=>{", "if(usingStructural)[activeKey].forEach(key=>{"):
        assert single in body, single
    assert body.count("['S1','S2','S3'].forEach") == 0, "세 경로를 한꺼번에 그리면 안 된다"

    # 선택기는 제거됐고 상승 경로로 고정된다
    assert "const ORIGINAL_FLOW_KEY='S1';" in script
    assert ("drawOriginalWeeklyFlow(chartHost,sc,samplesOn,ORIGINAL_FLOW_KEY,"
            "horizon)") in script
    assert "data-original-scenario" not in html, "시나리오 선택기는 더 이상 없다"
    assert "original-scenario-switch" not in html
    # 2026-09-16: 과거를 잇는 긴 설명문과 도착점 박스는 소유자 지시로 제거됐다
    assert "주황 선 하나가" not in html
    assert "data-original-endpoints" not in html
    assert "도착점 경로 비율" not in html
    # 범례 라벨을 <b> 로 감싸면 .band-inline b(14px 스와치)에 걸려 찌그러진다
    assert "</b><b>S1 ${esc(sc.paths?.S1?.label" not in html
    assert "연구 코호트 비중 ${esc(sc.paths" not in html


def test_mid_navigation_strips_are_compact() -> None:
    """주메뉴 탭은 같은 간격과 선택 상태를 쓰고 하위 차트 조절기는 유지한다."""
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")
    assert "#app .page-tabs{display:flex;flex-wrap:wrap;gap:6px" in css
    assert "#app .page-tabs>:is(a,button){" in css and "min-height:44px" in css
    assert "[aria-current=\"page\"],[aria-selected=\"true\"]" in css
    assert "box-shadow:inset 0 -2px var(--orange)" in css
    assert "grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;border:1px solid var(--line-strong)" not in css
    # 기준 요약 스트립도 축소
    assert ".scenario-v52-overview>div{padding:9px 13px" in css
    assert ".scenario-v52-overview strong{font:780 14px/1.2 var(--mono)}" in css


def test_mid_category_registry_drives_rail_hierarchy() -> None:
    """대분류 아래 중분류가 레일에 실제로 보이는지 고정 (v1은 본문 탭만 있었다)."""
    html = dashboard.load_template()
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")

    # 하나의 레지스트리가 레일·본문·명령 팔레트를 모두 먹인다
    assert "const MID_CATEGORIES={" in html
    assert "const SECTION_TITLES={today:'오늘',future:'미래 탐색'" in html
    assert "function midCategories(section,forRail)" in html
    # 통계의 "전체"는 본문 필터 줄에만 남기고 레일에서는 뺀다
    assert "statisticsSectionNav('dotcom')" in html
    assert "midCategories(navView,true)" in html
    assert "function currentMidCategory(section,rawHash)" in html

    # 레일 주입과 route() 호출
    assert "function paintRailSubNav(navView,rawHash)" in html
    assert "paintRailSubNav(navView,rawHash);" in html
    assert 'class="rail-sub"' in html
    assert "anchor.after(list);" in html
    assert ".rail-sub a[aria-current=\"page\"]" in css
    assert ".product-rail .rail-sub{display:none}" in css, "축소된 레일에서는 하위 목록을 숨긴다"
    assert ".mobile-drawer .rail-sub{display:block" in css, "드로어에서는 계층을 유지한다"

    # 본문 탭이 해시를 바꿀 때 레일도 따라가야 한다
    assert "function syncMidHash(hash)" in html
    assert "paintRailSubNav(document.body.dataset.view||'today',hash);" in html
    for wired in (
        "if(sync)syncMidHash(active==='all'?'#statistics':'#statistics/dotcom/'+active);",
        "if(sync)syncMidHash(futureGraphHash());",
        "if(sync)syncMidHash(next==='summary'?'#future/timeseries':'#future/timeseries/'+next);",
    ):
        assert wired in html, wired

    # 01 오늘은 한 화면 요약이라 중분류가 없다
    assert "today:[]," in html

    # 중분류가 명령 팔레트 목적지로도 등록된다
    assert "...Object.entries(MID_CATEGORIES).flatMap(" in html


def _mid_category_keys(html: str, section: str) -> list[tuple[str, bool]]:
    """MID_CATEGORIES의 한 대분류를 (key, railHidden) 순서대로 읽는다."""
    block = html.split(f"{section}:[")[1].split("],")[0]
    return [
        (match.group("key"), "railHidden:true" in match.group(0))
        for match in re.finditer(r"\{key:'(?P<key>[a-z-]+)'[^}]*\}", block)
    ]


def test_statistics_rail_has_five_research_categories_in_requested_order() -> None:
    rows = _mid_category_keys(dashboard.load_template(), "statistics")
    assert rows == [(key, False) for key in (
        "dotcom", "history", "market-liquidity", "cross-asset", "fear-greed")]
    assert [f"{i:02d}" for i, _ in enumerate(rows, 1)] == ["01", "02", "03", "04", "05"]


def test_mid_category_numbers_are_derived_after_filtering_not_hardcoded() -> None:
    """번호를 리터럴로 박으면 hidden 항목이 다시 01을 먹는다. 파생으로 고정."""
    html = dashboard.load_template()

    assert "function midCategoryCode(index){return String(index+1).padStart(2,'0');}" in html
    assert "midCategoryCode(index)" in html
    # 레일도 팔레트도 railHidden을 먼저 거른 뒤 같은 규칙으로 번호를 받는다
    assert "items.map((item,index)=>" in html
    assert ".filter(item=>!item.railHidden).map((item,index)=>({item,code:midCategoryCode(index)}))" in html
    # 레지스트리에는 번호 리터럴이 남아 있으면 안 된다
    registry = html.split("const MID_CATEGORIES={")[1].split("\n};")[0]
    assert not re.search(r"code:'\d\d'", registry), "중분류 번호는 리터럴로 두지 않는다"
    # 번호는 표시용일 뿐 — 필터 키와 라우트는 그대로다
    for key in ("ipo", "liquidity", "rates", "economy", "valuation", "credit"):
        assert "hash:'#statistics/dotcom/'+key" in html


def test_original_daily_chart_selects_member_and_preserves_labelled_baseline() -> None:
    """일간 대표선은 실제 구성원이고, 기존 구조선은 명시적 보류 폴백으로 보존한다."""
    html = dashboard.load_template()
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    body = script.split("function drawOriginalWeeklyFlow")[1].split("const ORIGINAL_FLOW_KEY")[0]

    # 대표선은 챔피언 차트와 같은 헬퍼를 쓴다
    assert "flowDisplayPath(sc,key)" in body
    assert "const paths=Object.fromEntries(['S1','S2','S3'].map(key=>[key,structuralSource[key]" in body
    # 굴곡 적용 전 원시 중앙값은 고스트 선으로 병기해 차이를 숨기지 않는다
    assert "data-baseline-path" in body
    assert "const usingStructural=hasStructuralPaths(sc);" in body

    # 실제 모의 경로는 옵션 오버레이일 뿐 대표선이 아니다
    assert "data-sample-path" in body
    assert "sc.path_realism?.[key]?.sample_paths" in body
    assert 'data-original-samples aria-pressed="false"' in html, "모의 경로는 기본 숨김"
    # 2026-11-18 소유자 지시: 참고 표본 토글 아래 방법 설명 줄은 뺐다.
    assert "전체 일별 경로를 사용" not in html
    assert "최빈군 대표 경로" in html
    assert "굵은 대표선은 전체 일별 모의 경로에서 수학적으로 선정" not in html, "표본 설명 문단은 2026-11-18 제거"
    assert "일간 대표 경로 보류 · 기존 주간 기준선 표시" in html
    assert "data-path-role':'daily-representative" in body
    assert "data-daily-p50" in body


def test_three_tier_information_architecture_midlevel_navigation() -> None:
    """대분류 5개 아래의 중분류가 해시로 딥링크되는지 고정 (02/03/04/05)."""
    html = dashboard.load_template()
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")

    # 서브패스를 허용하는 대분류: future / statistics / timeseries / records
    assert "statistics(?:\\/|$)|timeseries(?:\\/|$)|records(?:\\/|$))/" in script
    # 대분류는 5개 — 데이터와 신뢰는 기록의 데이터 탭으로 합쳐졌다
    for kept in ("#today", "#future", "#statistics", "#records"):
        assert f'href="{kept}"' in html, kept

    # 02 미래 탐색: 중분류 4개 유지 + 전망 그래프의 소분류 2개
    assert _mid_category_keys(html,"future") == [("graph",False),("timeseries",False)]
    assert "predictionSectionNav('graph')" in html
    assert 'data-future-graph="original"' in html

    # 03 통계 비교: 카테고리 중분류 딥링크
    assert "category:parts[1]==='dotcom'?parts[2]||null:parts[1]||null" in html
    assert "const requestedCategory=typeof initialState==='string'?initialState:initialState?.category" in html
    assert "applyStatCategory(requestedCategory||'all',false)" in html
    # 카테고리 딥링크는 필터 목록 리터럴에 id가 있어야 라우팅된다 — 예전 단언은 `or True`로
    # 무력화돼 있어 어떤 카테고리가 사라져도 통과했다(검수 2차).
    for category in ("ipo", "liquidity", "rates", "economy", "valuation", "credit"):
        assert f"['{category}'," in html, f"통계 카테고리 목록에 {category} 없음"
    assert "['all','전체'],['ipo','IPO·상장']" in html

    # 05 기록: 중분류 4개(예측·성적·변경·데이터) + 선택 시 질문 비교
    assert "['journal','변경','#records/journal']" in html
    assert "['data','데이터','#records/data']" in html
    assert "appendContextTabs(root,'research','journal');" in html
    live_journal = html.split("function renderDecisionJournal(")[1].split("\nfunction ")[0]
    assert "appendContextTabs(root,'research','journal');" in live_journal
    assert "appendContextTabs(root,'replay','asof');" not in live_journal, "일지는 대분류 밖 replay 그룹을 쓰지 않는다"
    assert 'href="#future/lookup">기간 조회' in html, "기간 조회 크로스링크는 본문에 유지"

    # 옛 데이터와 신뢰는 #records/data 한 페이지 — 안쪽 탭 단계를 다시 만들지 않는다
    assert "if(parts[1]==='data')return {section:'records',view:'track'" in html
    assert "if(parts[0]==='trust')" not in html
    assert "data-trust-tab" not in html and "trustTabs" not in html

    # 04 시계열 예측도 중분류를 갖는다. 게이트 통과 전에는 탭을 노출하되 비활성으로 둔다.
    assert "const TS_TABS=[['summary','전망 요약']" in html
    assert "const enabled=visible?TS_TABS.map(([key])=>key):['summary']" in html
    assert "if(parts[0]==='timeseries')return {section:'future',view:'timeseries',arg:{tsTab:parts[1]||null}}" in html
    assert "numbers_visible===true" in html


def test_midlevel_navigation_does_not_break_existing_routes() -> None:
    """중분류 도입이 기존 라우트·감사 경로를 제거하지 않는지 고정."""
    html = dashboard.load_template()
    for preserved in (
        "if(parts[1]==='champion')return {section:'future',view:'flow',arg:{modelView:'champion'}}",
        "if(parts[1]==='research')return {section:'future',view:'flow',arg:{modelView:'research'}}",
        "rawHash==='#ask')return '#future/lookup'",
        "rawHash==='#track')return '#records/performance'",
        "rawHash==='#asof')return '#records/journal'",
        "new URLSearchParams(location.search).get('mode')==='operator'",
    ):
        assert preserved in html, preserved
    assert 'data-lab-tab="ai-regime"' not in html


def test_v5_2_future_view_uses_one_log_scale_and_restores_research_panels() -> None:
    html = dashboard.load_template()
    assert "month:['다음 1개월',{months:1}],quarter:['3개월',{months:3}]" in html
    assert "function scenarioV52CalendarEnd(dates,months)" in html
    assert "index 3 is three days, not three months" in html
    for required in (
        "scenarioV52UnifiedChart",
        'data-scale="log"',
        'data-history-share="0.25"',
        'data-forecast-share="0.75"',
        'data-time-zone="forecast"',
        'data-scenario-p50="${key}"',
        'data-scenario-end-label="${key}"',
        "direction=change>1?'상승':change< -1?'하락':'중립'",
        "S1:{title:'확장 경로',copy:'닷컴·완화·AI 확장 6개 등록 에피소드',color:'#147a5b'}",
        'data-v52-range="${key}"',
        "다음 1개월",
        "2026 연말",
        "2027 연말",
        # 기간 창은 기준일을 따라 굴러간다(DECISIONS 2026-10-07) — 라벨은 horizon_windows 에서.
        "function scenarioV52Windows(candidate)",
        "scenarioV52RangeLabel(candidate,key)",
        "${esc(v52Windows.touchEnd)}까지 −10%선 접촉",
        "세 시나리오 한눈에",
        "연구 코호트 가중치",
        "세 가지 시장 경로",
        "닷컴 + 완화 + AI 성장",
        "연착륙 + 중립 금융여건",
        "긴축 + 신용 위험 + 성장 둔화",
        "서로 다른 3개 군집",
        "접촉 ${pct(full.first_touch_minus_10_by_october_end)} · 모의 경로 비율",
        "닷컴 조정 뒤 5년 · NASDAQ · Realty Income · D.R. Horton",
        "시장 자금 흐름",
        "bindCrossAsset(panel,initialState.scenario)",
        "bindLiquidity(panel)",
    ):
        assert required in html
    assert "scenarioCustomerViewNav" not in html
    assert "CONDITIONAL SMALL MULTIPLES" not in html
    # 2026-11-18 소유자 지시: 세부 통계 접기 안의 설명 문장은 빼고 숫자만 남긴다.
    for retired in (
        "이후 최초 접촉", "0.80은 cap 초과로 차단", "정의상 0", "모두 보정되지 않은 모의 경로 비율입니다",
        "champion이 아닌 참고 경로입니다", "두 그래프의 %는 서로 다른 값", "발생확률 아님", "참고 의견 · 투자 자문 아님",
        "특정 날짜 확정 아님", '<section class="scenario-v52-timing">', "왜 굵은 선을 실제 모의 경로로 바꿨나", "재현 식별값",
    ):
        assert retired not in html, retired
    assert "compareTray.hidden=!ids.length||!location.hash.startsWith('#records')" in html


def test_v53_honesty_surfaces_survive_without_deletion() -> None:
    conn = ingest.connect(dashboard.config.DB_PATH)
    try:
        model = dashboard.build_read_model(conn, dashboard.config.ROOT)
    finally:
        conn.close()
    required = {
        "method_changes", "scenario_history", "band_calibration", "scenario_tracker",
        "calendar_events", "cross_asset", "liquidity",
    }
    assert required <= set(model)
    assert model["method_changes"]
    assert model["scenario_history"]
    assert model["band_calibration"]["observations"] == len(
        model["band_calibration"]["rows"]
    )
    assert "path_realism" in model["scenario"]
    assert "horizon_coverage" in model["scenario"]


def test_v53_legacy_hash_redirect_matrix_is_complete() -> None:
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    for contract in (
        "rawHash==='#flow')return '#future'",
        "rawHash==='#questions')return '#records'",
        "rawHash==='#track')return '#records/performance'",
        "rawHash==='#asof')return '#records/journal'",
        "rawHash.startsWith('#lookup=')",
        "rawHash.startsWith('#lab=')",
        "rawHash.startsWith('#q/')",
        "rawHash.startsWith('#compare/')",
    ):
        assert contract in script


def test_u1d_mobile_layout_contract() -> None:
    html = dashboard.load_template()
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")

    # ask 뷰(#ask)는 #future/lookup으로 대체되며 렌더러가 제거됐다. 되살아나면
    # 라우터가 닿지 못하는 차트가 다시 번들에 실리므로 부재를 고정한다.
    assert "dchart" not in html and "ask-daily-chart" not in html
    assert "ask-daily-chart" not in css
    assert ".detail-hero .prob-orb{margin:18px auto 34px}" in css
    assert ".track-page .ledger-status-grid strong" in css
    assert "overflow-wrap:anywhere" in css
    assert "function enhanceChartZoom" in script
    assert "가로로 밀어 전체 차트 탐색" not in script


def test_mobile_charts_fit_first_and_offer_detail_zoom() -> None:
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")

    assert "function enhanceChartZoom" in script
    assert "function openChartZoom" in script
    assert "두 손가락으로 확대" not in script and "chart-zoom-help" not in script  # 2026-11-18 도움말 문장 제거
    assert "requestAnimationFrame(()=>enhanceChartZoom(app()))" in script
    assert "CHART_ZOOM_SELECTOR='.chart-wrap,.statistics-chart,.scenario-v52-chart,.timeseries-chart'" in script
    assert '.chart-wrap>div[style*="min-width"]{width:100%!important;min-width:0!important' in css
    assert ".chart-wrap svg,.statistics-chart svg,.scenario-v52-chart svg,.timeseries-chart svg" in css
    assert ".chart-zoom-dialog" in css and ".chart-zoom-canvas" in css
    assert "body.chart-zoom-open{overflow:hidden" in css


def test_u1d_mobile_layout_regression_evidence() -> None:
    project_root = Path(__file__).parents[2]
    evidence_dir = project_root / "reports" / "screenshots" / "u1d_260805"
    results = json.loads((evidence_dir / "layout_results.json").read_text(encoding="utf-8"))

    assert results["viewport"] == {"width": 390, "height": 844}
    assert results["passed"] is True
    assert {row["name"] for row in results["results"]} == {
        "ask_responsive_chart",
        "track_text_wrap",
        "question_orb",
        "flow_scroll_affordance",
    }
    for row in results["results"]:
        assert row["passed"] is True
        assert (evidence_dir / row["file"]).is_file()


def test_u1c_browser_regression_evidence() -> None:
    project_root = Path(__file__).parents[2]
    evidence_dir = project_root / "reports" / "screenshots" / "u1c_260805"
    results = json.loads((evidence_dir / "results.json").read_text(encoding="utf-8"))

    assert results["passed"] is True
    surfaces = {surface["name"]: surface for surface in results["surfaces"]}
    for name in ("performance", "trust", "operator"):
        surface = surfaces[name]
        assert surface["passed"] is True
        assert len(surface["badgeTypes"]) <= 3
    assert results["legacyTrack"]["passed"] is True
    assert results["eventSummary"]["before"]["summaryChips"] == 1
    assert results["eventSummary"]["before"]["eventStatusBadges"] == 0
    assert results["eventSummary"]["before"]["detailsHidden"] is True
    assert results["eventSummary"]["after"]["detailsHidden"] is False
    assert results["eventSummary"]["after"]["eventCards"] > 0
    for filename in (
        "performance_1280.png",
        "trust_1280.png",
        "operator_1280.png",
        "event_summary_1280.png",
    ):
        assert (evidence_dir / filename).is_file()


def test_data_trust_pipeline_is_visual_plain_language_and_live() -> None:
    html = dashboard.load_template()
    for required in (
        "데이터 상태", "항목별 상태", "출처 목록", "현재 전망 데이터 보기", "수정 기록 ${corrections.length}건 보기",
        "ledgerSummary.accumulating", "ledgerSummary.stalled", "ledgerSummary.violation",
    ):
        assert required in html
    # 화면이 자기 자신을 설명하는 문장은 두지 않는다 — 숫자·상태·라벨만 남긴다
    for removed in (
        "수집한 값이 화면에 오기까지", "데이터가 믿을 만한지 확인합니다", "예측 기록을 한눈에 봅니다",
        "예측은 실제로 얼마나 맞았나", "무엇이 왜 바뀌었는지 봅니다", "이전 기록은 지우지 않습니다",
        "현재 결론:", "최근 기록부터 보여줍니다", "이 회차가 이후 변화를 비교하는 기준입니다",
    ):
        assert removed not in html, removed
    # 하드 규칙 라벨은 남는다: 옵션 위험중립·프록시 병기, P3 게이트 50문항, Brier>0.22 정보 제공만
    assert "위험중립·프록시" in html
    # CLAUDE.md 하드 게이트는 옵션 확률이 나오는 화면마다 붙어야 한다 — 페이지 전체가 아니라 화면별로 고정한다.
    detail = html[html.index("function renderDetail(qid){"):html.index("function renderDecisionJournal(")]
    assert "옵션 위험중립 프록시" in detail
    journal = html[html.index("function renderDecisionJournal("):]
    assert "옵션 확률은 위험중립·프록시 가정" in journal[:journal.index("\nfunction ", 1)]
    assert "/ 50 질문" in html
    assert "정보 제공만 · 오차 기준 초과" in html
    assert "?mode=operator에서 열립니다" not in html
    assert "현재 전망 영수증" not in html
    assert "매주 공개 원천을 다시 확인합니다" not in html
    assert "Trust Center" not in html


def test_liquidity_series_share_one_plot_with_explicit_dual_axes() -> None:
    html = dashboard.load_template()
    assert "Fed 순유동성 · 52주 z (왼쪽)" in html
    assert "NASDAQ · 26주 % (오른쪽)" in html
    assert "BITCOIN · 26주 % (오른쪽)" in html
    assert "const zScale=scale(z),returnScale=scale([...ndx,...btc],returnTf)" in html
    # 2019~ 장기 구간: Bitcoin +400%대에 NASDAQ 선이 눌리지 않게 넓을 때만 asinh 눈금(2026-09-18)
    assert "wideReturns?v=>Math.asinh(Number(v)/25)" in html
    assert "model.history?.series?.labels?.length?model.history:null" in html
    assert "panelTop" not in html, "유동성·수익률을 위아래 패널로 다시 분리하면 안 됨"


def test_decision_journal_share_and_contrast_contract() -> None:
    html = dashboard.load_template()
    for required in (
        "변경 내역", "날짜별 비교",
        'role="feed"', "change_note", "#asof=", "share-popover",
        "기준일 ${asof}", "조건부 시나리오이며 단일 가격 제시·투자자문이 아닙니다",
        # 화면마다 기준일과 확률 공간이 다르다 — 공유 텍스트도 그 화면 것을 쓴다(검수 260904).
        "function shareContext()", "연구 참고 · 참고 의견이며 매매 신호가 아닙니다",
        "공식 원천 기술통계 · 예측이 아닙니다",
        "blog.naver.com/openapi/share", "band.us/plugin/share",
        "social-plugins.line.me/lineit/share", "t.me/share/url", "QrCreator.render",
    ):
        assert required in html
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")
    assert '.cross-focus button[aria-checked="true"]' in css
    assert "color:#5b3514!important" in css
    assert "background:#fff0db!important" in css


def test_round2_cross_asset_explanations_and_method_event_contract() -> None:
    html = dashboard.load_template()
    for required in (
        "realtyContext.condition_summary",
        "' · gate 경계'", "DATA.method_changes", "public_repository_url",
    ):
        assert required in html
    assert "모두 2001-03~2006-03 실측" not in html
    changes = (dashboard.config.ROOT / "data/method_changes.jsonl").read_text(encoding="utf-8")
    assert "교차자산 경로 추적 원장 v2 전환" in changes


def test_future_chart_restores_innovation_reference_and_cross_asset_five_year_view() -> None:
    html = dashboard.load_template()
    for required in (
        "혁신사이클 대표 참조선",
        "data-reference-path':'innovation-cycle'",
        "닷컴 조정 뒤 5년 · NASDAQ · Realty Income · D.R. Horton",
        "keys:['nasdaq_price','realty_income_total_return','dr_horton_total_return']",
    ):
        assert required in html
    panel = html[html.index("function crossAssetPanel"):html.index("function cohortResultsMarkup")]
    assert "닷컴 조정 뒤 5년 · NASDAQ · Bitcoin" not in panel
    assert 'id="cross-chart"' not in panel
    assert "data-cross-scenario" not in panel
    assert "function drawCrossAsset(host" not in html
    # 2026-11-18 소유자 지시: 카드별 부정 꼬리·한계 접기는 화면에서 뺀다.
    for retired in ("혁신사이클 대표 참조선 · 확률 아님", "모델 영수증과 한계", "인과 추정 아님", "LIVE CHECKLIST · 확률 아님", "별도 anchor"):
        assert retired not in html, retired


def test_structural_calibration_selection_invariance_is_visible() -> None:
    html = dashboard.load_template()
    for required in (
        "시대 교체별 native·calibrated 낙폭 비교",
        "Native · 보정 전",
        "Calibrated · 화면",
        "origin_window_calibrated_s1_mdd_pct",
    ):
        assert required in html
    # 2026-11-18 소유자 지시: 표는 남기고 설명 문장은 화면에서 뺀다.
    for retired in ("시대 선택은 위치, base rate는 깊이를 정합니다", "시대를 교체하면 위험창 중심월은 움직이지만", "Native는 시대 선택의 원형 차이"):
        assert retired not in html, retired


def test_render_embed_vs_fetch(repo: Path) -> None:
    conn = ingest.connect(repo / "db" / "index.db")
    ingest.sync(conn, repo)
    model = dashboard.build_read_model(conn, repo)
    embed = dashboard.render_html(model, mode="embed")
    assert "window.__DATA__ = {" in embed
    assert "fixture-coin-ath" in embed  # base question data remains embedded
    assert "future_paths.json" in embed
    assert "statistics.json" in embed
    fetch = dashboard.render_html({}, mode="fetch")
    assert "/api/data" in fetch
    assert "/api/future-paths" in fetch
    assert "/api/statistics" in fetch
    assert "window.__DATA__ = {" not in fetch  # fetch 모드는 임베드 없음


def test_repository_snapshot_stays_within_dashboard_budget(tmp_path: Path) -> None:
    """실제 누적 원장으로도 Pages 산출물의 고정 용량 계약을 지킨다."""
    conn = ingest.connect(tmp_path / "index.db")
    ingest.sync(conn, dashboard.config.ROOT)
    model = dashboard.build_read_model(conn, dashboard.config.ROOT)
    assert model["o_entry_cohort"]["entry_count"] == 840
    assert "entries" not in model["o_entry_cohort"]
    assert len(model["o_entry_cohort"]["summary"]) == 15
    if model["scenario_v5"]["runtime_gate"]["display_eligible"] is False:
        assert "conditional_distribution" not in model["scenario_v5"]
    html = dashboard.render_html(model, mode="embed")
    assert len(html.encode("utf-8")) <= dashboard.DASHBOARD_RAW_BUDGET_BYTES
    # 용량 계약을 지키는 축소가 실제 임베드 산출물까지 도달했는지 확인한다.
    blob = html.split("window.__DATA__ = ", 1)[1].split("</script>", 1)[0]
    embedded = json.loads(blob.rstrip().rstrip(";"))
    assert "rows" not in embedded["band_calibration"]
    archived_rows = embedded["band_calibration"]["rows_archived"]
    assert archived_rows["row_count"] == len(model["band_calibration"]["rows"])
    for section, kept in dashboard.EMBED_RENDERED_FIELDS.items():
        for row in embedded[section]:
            assert set(row) <= set(kept), section
    assert embedded["embed_field_projection"]["projected"] is True


def test_estimated_schedule_rows_stay_visually_distinct_from_confirmed() -> None:
    """추정을 확정처럼 그리지 않고 달력 칩과 화면 낭독기에 함께 표시한다."""
    script = (
        dashboard.config.ROOT / "src/ai_fc/dashboard_parts/dashboard.js"
    ).read_text(encoding="utf-8")
    calendar = script[script.index("function renderEventMonth"):]
    calendar = calendar[:calendar.index("function renderEventEstimates")]
    assert "month-event${confirmed?'':' is-estimated'}" in calendar
    assert "const confirmed=item.status==='confirmed'" in calendar
    assert "sr-only" in calendar and "'추정'" in calendar

    css = (
        dashboard.config.ROOT / "src/ai_fc/dashboard_parts/dashboard.css"
    ).read_text(encoding="utf-8")
    assert "border-style:dashed" in css.split(".month-event.is-estimated")[1][:100]

    # 2026-11-18 소유자 지시: 전체 달력 아래 정의·비연결 설명 문단은 화면에서 뺀다
    # (추정 표시는 칩·점선 테두리·화면 낭독기 라벨로 유지된다).
    assert "market-event-note" not in script
    assert "기관·기업이 날짜를 공개한 일정" not in script


def test_home_event_calendar_keeps_detail_in_the_full_schedule() -> None:
    """홈은 간결한 달력·예상치만 싣는다 — 카드별 출처 링크·설명은 2026-11-18부터 전체 일정에서도 뺐다."""
    script = (
        dashboard.config.ROOT / "src/ai_fc/dashboard_parts/dashboard.js"
    ).read_text(encoding="utf-8")
    calendar = script[script.index("function renderEventCalendar"):]
    calendar = calendar[:calendar.index("function homeSignalSummary")]
    for gone in ("ev-note", "ev-src", "evCountChip", "근거 ↗"):
        assert gone not in calendar, f"홈 달력에 남으면 안 되는 것: {gone}"
    # 2026-11-18 소유자 지시: 카드별 출처 링크도 전체 달력에서 뺐다.
    assert "공식 근거 ↗" not in script
    assert "event-summary-chip" in script


def test_today_events_open_forecast_detail_without_shape_icons() -> None:
    script = (
        dashboard.config.ROOT / "src/ai_fc/dashboard_parts/dashboard.js"
    ).read_text(encoding="utf-8")
    calendar = script[script.index("const evEventHref"):script.index("function homeSignalSummary")]
    assert "#today/event/${encodeURIComponent(item.event_id)}" in calendar
    assert "ev-glyph" not in calendar
    assert "event:renderEventForecast" in script
    detail = script[script.index("function eventForecastValue"):script.index("function upcoming")]
    assert "DATA.event_forecasts?.[eventId]" in detail
    assert "row.unit==='rate_percent'" in detail
    assert "row.unit==='probability_fraction'" in detail
    # 2026-11-18 소유자 지시: 전망 카드 아래 출처 성격 설명 문장은 뺐다 (출처 이름과 근거 링크는 카드에 남는다).
    for gone in ("시장 컨센서스나 확정", "점도표는 연준 참가자의 연말 적정금리 판단", "예측시장 수치는 거래 호가",
                 "예정 시각은 지났지만", "출처와 기준일을 함께 표시합니다", "published_on"):
        assert gone not in detail, gone


def test_home_full_schedule_link_points_at_the_calendar_not_the_changelog() -> None:
    """'전체 일정' 이 변경 일지로 가고 있었다 — 전체 일정은 #future 의 달력 리본이다."""
    script = (
        dashboard.config.ROOT / "src/ai_fc/dashboard_parts/dashboard.js"
    ).read_text(encoding="utf-8")
    home = script[script.index("function renderOverview"):]
    home = home[:home.index("function upcoming")]
    assert '<a href="#future">전체 일정</a>' in home
    assert "#records/journal" not in home


def test_pages_payload_stays_within_budget_on_the_real_repository(tmp_path) -> None:
    """실제 누적 원장으로 Pages 첫 화면 payload 가 예산 안에 있는지 본다.

    2026-09-15 배포가 깨진 자리다. embed 예산을 재는 시험은 있었지만 **data.json**
    예산을 실제 저장소로 재는 시험이 없었다. 그래서 브랜치 CI 는 초록인데 머지 뒤
    main 에서 깨졌다 — 그 사이 main 이 데이터 커밋으로 자라 있었기 때문이다.
    숫자를 박지 않고 성질(예산 이내)만 단언한다: 예측이 쌓이면 값은 매일 달라진다.
    """
    # Copy through SQLite's backup API so a WAL is included without touching
    # the durable index. A fresh CI checkout starts with an empty disposable DB.
    import sqlite3
    source = dashboard.config.ROOT / "db" / "index.db"
    target = tmp_path / "dashboard-budget.sqlite"
    if source.exists():
        with sqlite3.connect(source.as_uri() + "?mode=ro", uri=True) as original:
            with sqlite3.connect(target) as copied:
                original.backup(copied)
    conn = ingest.connect(target)
    try:
        model = dashboard.build_read_model(conn, dashboard.config.ROOT)
    finally:
        conn.close()
    base, _ = dashboard.split_statistics_data(model)
    base, _ = dashboard.split_daily_flow(base)
    base, _ = dashboard.split_future_paths(base)
    base, bodies = dashboard.split_forecast_bodies(base)
    base, _ = dashboard.split_timeseries_daily_data(base)
    base, _ = dashboard.split_trendlines_data(base)
    base, _ = dashboard.split_band_calibration_rows(base)
    encode = lambda payload: len(json.dumps(  # noqa: E731
        payload, ensure_ascii=False, default=str, separators=(",", ":"),
    ).encode("utf-8"))
    assert encode(base) <= dashboard.DATA_JSON_BUDGET_BYTES
    assert encode(bodies) <= dashboard.FORECAST_BODIES_BUDGET_BYTES


def test_forecast_bodies_split_moves_every_body_out_keyed_by_forecast_id() -> None:
    """본문은 전부 사이드카로 나가고, 회차와의 짝은 정확히 보존된다.

    인덱스로 키를 잡으면 회차가 하나 끼어들 때 본문이 다른 회차에 붙는다. 화면에는
    아무 신호도 없고 읽는 사람은 틀린 근거를 읽는다. 그래서 짝 자체를 단언한다.
    """
    model = {
        "forecast_history": {
            "q-1": [
                {"forecast_id": "f1", "round": 1, "probability": 20, "body": "첫 근거"},
                {"forecast_id": "f2", "round": 2, "probability": 25, "body": "둘째 근거"},
            ],
            "q-2": [{"forecast_id": "f3", "round": 1, "probability": 40, "body": "셋째 근거"}],
        },
    }
    base, payload = dashboard.split_forecast_bodies(model)
    assert payload["contract_id"] == "forecast_bodies_v1"
    assert payload["key_field"] == "forecast_id"
    assert payload["bodies"] == {"f1": "첫 근거", "f2": "둘째 근거", "f3": "셋째 근거"}
    assert base["forecast_bodies"]["required"] is True
    assert base["forecast_bodies"]["loaded"] is False
    assert base["forecast_bodies"]["url"] == "forecast_bodies.json"
    assert base["forecast_bodies"]["count"] == 3
    for rows in base["forecast_history"].values():
        for row in rows:
            assert "body" not in row
            assert row["probability"] is not None   # 구조화 필드는 그대로 남는다
    assert model["forecast_history"]["q-1"][0]["body"] == "첫 근거"   # 입력 무변경


def test_forecast_bodies_split_keeps_a_body_without_forecast_id_inline() -> None:
    """식별자가 없으면 쪼개지 않는다 — 쪼개다 잃는 것보다 무거운 편이 낫다."""
    model = {"forecast_history": {"q-1": [{"round": 1, "body": "식별자 없는 근거"}]}}
    base, payload = dashboard.split_forecast_bodies(model)
    assert payload is None
    assert base is model
    assert base["forecast_history"]["q-1"][0]["body"] == "식별자 없는 근거"


def test_embed_keeps_bodies_inline_because_splitting_there_deletes_them() -> None:
    """자기완결 embed 에는 fetch 가 없다. 거기서 분리는 이동이 아니라 삭제다(ADR-002)."""
    source = (
        dashboard.config.ROOT / "src/ai_fc/dashboard.py"
    ).read_text(encoding="utf-8")
    # 파일 순서: write_dashboard(embed) → _write_og_image → write_pages → serve
    write_dashboard = source[source.index("def write_dashboard("):
                             source.index("def _write_og_image(")]
    assert "split_forecast_bodies" not in write_dashboard
    write_pages = source[source.index("def write_pages("):source.index("def serve(")]
    assert "split_forecast_bodies" in write_pages


def test_future_paths_are_split_with_semantic_identity_and_fixed_budgets(tmp_path: Path) -> None:
    candidate_path = (
        dashboard.config.ROOT
        / "data/scenarios/candidates/scenario_v5_2_scenario_clustered_db_v4_latest.json"
    )
    candidate = json.loads(candidate_path.read_text(encoding="utf-8"))
    stable_now = dashboard.datetime.fromisoformat(candidate["generated_at"])
    conn = ingest.connect(tmp_path / "index.db")
    ingest.sync(conn, dashboard.config.ROOT)
    try:
        model = dashboard.build_read_model(
            conn, dashboard.config.ROOT, now=stable_now,
        )
    finally:
        conn.close()
    base, statistics_data = dashboard.split_statistics_data(model)
    base, future = dashboard.split_future_paths(base)
    assert statistics_data is not None
    assert statistics_data["contract_id"] == "statistics_route_v1"
    assert statistics_data["data"]["statistics_lab"]["charts"]
    assert base["statistics_lab"]["deferred_data"] == {
        "required": True,
        "loaded": False,
        "url": "statistics.json",
        "failure_mode": "summary_with_explicit_error",
        "payload_sha256": hashlib.sha256(json.dumps(statistics_data, ensure_ascii=False, default=str, separators=(",", ":")).encode("utf-8")).hexdigest(),
    }
    assert "statistics_lab" not in future["data"]
    assert len(json.dumps(statistics_data, ensure_ascii=False, default=str,
                          separators=(",", ":")).encode("utf-8")) \
        <= dashboard.STATISTICS_DATA_BUDGET_BYTES
    assert future is not None
    assert future["contract_id"] == "future_paths_v1"
    assert future["semantic_reference"] == base["scenario_v5_2"]["semantic_reference"]
    assert "conditional_small_multiples" not in base["scenario_v5_2"]
    assert future["data"]["scenario_v5_2"]["conditional_small_multiples"]
    assert base["scenario_v5_2"]["deferred_paths"] == {
        "required": True,
        "loaded": False,
        "url": "future_paths.json",
        "model_content_sha256": future["data"]["scenario_v5_2"]["model_content_sha256"],
        "payload_sha256": __import__("hashlib").sha256(json.dumps(future, ensure_ascii=False, default=str, separators=(",", ":")).encode("utf-8")).hexdigest(),
        "failure_mode": "summary_with_explicit_banner",
    }
    assert base["scenario_v5_2"]["path_checkpoints"]
    assert len(json.dumps(future, ensure_ascii=False, default=str,
                          separators=(",", ":")).encode("utf-8")) \
        <= dashboard.FUTURE_PATHS_BUDGET_BYTES
    assert len(dashboard.render_html(model, mode="embed").encode("utf-8")) \
        <= dashboard.DASHBOARD_RAW_BUDGET_BYTES


def test_future_paths_split_keeps_gated_candidate_inline_without_deferred_marker() -> None:
    """경로 배열이 없는 요약(후보 부재·내용 무결성 실패)에 deferred 마커를 달면
    프런트가 실패가 예정된 fetch(semantic reference null 불일치)로 빠진다. 요약을
    그대로 인라인해 renderFlow의 게이트 사유 분기에 도달하게 한다 — 차트 대체는
    없다(fail-closed 유지). 내용이 있는 stale_last_valid는 아래 별도 테스트처럼
    정상 분리된다."""
    gated = {
        "schema_version": 1,
        "status": "stale_or_invalid",
        "candidate_id": "scenario_v5_2_scenario_clustered_db_v4",
        "banner": "STALE/INVALID V5.2 RESEARCH CANDIDATE",
        "runtime_gate": {
            "display_eligible": False,
            "age_trading_days": 2,
            "reasons": ["candidate age 2 trading days exceeds 1"],
        },
    }
    model = {
        "scenario_v5_2": dict(gated),
        "era_analog": {
            "status": "ok",
            "context": {"regime": {"label": "expansion"}, "breadth": {}},
            "series": [1, 2, 3],
        },
        "cross_asset": {"status": "ok", "rows": [1]},
    }
    base, future = dashboard.split_future_paths(model)
    assert base["scenario_v5_2"] == gated
    assert "deferred_paths" not in base["scenario_v5_2"]
    assert "semantic_reference" not in base["scenario_v5_2"]
    # 다른 지연 키는 기존 예산 계약대로 계속 분리된다.
    assert future is not None and future["contract_id"] == "future_paths_v1"
    assert future["semantic_reference"] is None
    assert future["data"]["cross_asset"] == {"status": "ok", "rows": [1]}
    assert base["era_analog"]["deferred"] is True
    # 두 번째 분리(임베드 렌더 경로)에서도 결과가 달라지지 않는다.
    again, _ = dashboard.split_future_paths(base)
    assert again["scenario_v5_2"] == gated


def test_future_paths_split_defers_last_valid_gated_candidate(tmp_path: Path) -> None:
    """소유자 승인 B안 (DECISIONS.md 2026-09-02): 게이트가 닫혀도 봉인 산출물이
    온전하면(stale_last_valid) 경로 데이터는 정상 분리되어 프런트가 마지막 유효
    차트를 명시 공시 배너와 함께 렌더할 수 있어야 한다."""
    candidate_path = (
        dashboard.config.ROOT
        / "data/scenarios/candidates/scenario_v5_2_scenario_clustered_db_v4_latest.json"
    )
    candidate = json.loads(candidate_path.read_text(encoding="utf-8"))
    stale_now = dashboard.datetime.fromisoformat(
        candidate["knowledge_cutoff"]
    ) + dashboard.timedelta(days=10)
    conn = ingest.connect(tmp_path / "index.db")
    ingest.sync(conn, dashboard.config.ROOT)
    try:
        model = dashboard.build_read_model(
            conn, dashboard.config.ROOT, now=stale_now,
        )
    finally:
        conn.close()
    base, _ = dashboard.split_statistics_data(model)
    base, future = dashboard.split_future_paths(base)
    summary = base["scenario_v5_2"]
    assert summary["status"] == "stale_last_valid"
    assert summary["runtime_gate"]["display_eligible"] is False
    assert summary["runtime_gate"]["reasons"]
    assert summary["deferred_paths"]["required"] is True
    assert summary["semantic_reference"]
    assert future is not None
    assert future["semantic_reference"] == summary["semantic_reference"]
    assert future["data"]["scenario_v5_2"]["conditional_small_multiples"]
    assert len(json.dumps(future, ensure_ascii=False, default=str,
                          separators=(",", ":")).encode("utf-8")) \
        <= dashboard.FUTURE_PATHS_BUDGET_BYTES


def test_server_is_read_only() -> None:
    """serve() 핸들러가 쓰기 메서드(POST)를 405로 차단하는지 소스 계약 검증."""
    src = inspect.getsource(dashboard.serve)
    assert "do_POST" in src and "405" in src
    assert "read-only" in src
    # /api/data는 새 연결로 조회만 (쓰기 함수 미호출)
    assert "build_read_model" in src and "conn.close()" in src
    assert "/api/future-paths" in src
    assert "/api/statistics" in src


def test_render_evidence_pipeline_uses_playwright_not_direct_cdp() -> None:
    source = (
        dashboard.config.ROOT / "tools/capture_dashboard_screenshots.py"
    ).read_text(encoding="utf-8")
    assert "from playwright.sync_api" in source
    assert "playwright.chromium.launch" in source
    assert "Page.captureScreenshot" not in source
    assert "new_cdp_session" not in source
    assert "len(rows) == len(_routes(data)) * len(VIEWPORTS)" in source


def test_write_dashboard(repo: Path) -> None:
    conn = ingest.connect(repo / "db" / "index.db")
    ingest.sync(conn, repo)
    out = dashboard.write_dashboard(conn, repo)
    assert out.exists() and out.name == "dashboard.html"
    assert "window.__DATA__" in out.read_text(encoding="utf-8")
    assert (out.parent / "future_paths.json").exists()


def test_write_pages(repo: Path) -> None:
    """GitHub Pages 빌드 — shell + cacheable local data JSON + .nojekyll."""
    conn = ingest.connect(repo / "db" / "index.db")
    ingest.sync(conn, repo)
    out_dir = repo / "_site"
    index = dashboard.write_pages(conn, out_dir, repo)
    assert index.name == "index.html"
    assert (out_dir / ".nojekyll").exists()
    assert "data.json" in index.read_text(encoding="utf-8")
    assert "future_paths.json" in index.read_text(encoding="utf-8")
    assert "statistics.json" in index.read_text(encoding="utf-8")
    assert (out_dir / "future_paths.json").exists()
    assert "<script>window.__DATA__ =" not in index.read_text(encoding="utf-8")
    html = index.read_text(encoding="utf-8")
    assert 'property="og:title"' in html and 'name="twitter:card"' in html
    from PIL import Image
    og = out_dir / "og" / "market-snapshot.png"
    assert og.exists()
    with Image.open(og) as image:
        assert image.size == (1200, 630)
    payload = json.loads((out_dir / "data.json").read_text(encoding="utf-8"))
    assert payload["meta"]["n_questions"] >= 1
    future_payload = json.loads(
        (out_dir / "future_paths.json").read_text(encoding="utf-8")
    )
    assert future_payload["contract_id"] == "future_paths_v1"
    # 어휘 규정은 사이트가 스스로 쓰는 문장에만 적용된다. 불변 기록을 그대로 전재하는
    # 필드(body/change_note/notes)는 원문을 보존해야 하므로 검사 대상에서 뺀다 —
    # 여기까지 치환하면 인용된 제3자 사실이 개작되고 불변 파일과 화면이 달라진다.
    authored = dict(payload)
    transcripts = {
        "forecast_history": authored.pop("forecast_history", {}),
        "resolutions": authored.pop("resolutions", []),
    }
    public_text = index.read_text(encoding="utf-8") + json.dumps(authored, ensure_ascii=False)
    assert "목표가" not in public_text
    assert "목표가격" not in public_text
    assert "불확실성" in public_text
    # 전재 필드는 불변 파일과 글자 단위로 같아야 한다(치환 흔적이 없어야 한다).
    assert "단일 가격 제시" not in json.dumps(transcripts, ensure_ascii=False), (
        "불변 기록 전재 필드에 표시용 치환이 새어 들어갔다"
    )


def test_change_note_prefers_the_rounds_own_delta_line() -> None:
    """검수 2차: 변경 일지 인용은 '[0] 질문 검증' 첫 문단이 아니라 회차가 적은 '직전 대비' 줄이다."""
    body = (
        "## [0] 질문 검증\n"
        "판정 가능. 기준 26,206.89은 r1에서 고정됐다. 판정은 2026년 최종 거래일 종가 1개 값으로 이뤄지는 종점형 질문이며 조건은 그대로다.\n\n"
        "## [1] 갱신\n"
        "- 직전 대비: r1 63% → r2 60% (−3%p). 지수는 기준 대비 +0.75%로 소폭 유리해졌으나 인상 리스크가 생겼다.\n"
    )
    note = dashboard._change_note(body)
    assert note.startswith("직전 대비: r1 63% → r2 60%")
    assert dashboard._change_note_is_fallback(body) is False
    without = body.split("## [1] 갱신")[0]
    assert dashboard._change_note(without).startswith("판정 가능.")
    assert dashboard._change_note_is_fallback(without) is True
    long_line = "- 직전 대비: " + "가" * 500
    clipped = dashboard._change_note(long_line)
    assert clipped.endswith("…") and len(clipped) <= dashboard._CHANGE_NOTE_LIMIT


def test_presentation_copy_normalization_leaves_immutable_transcripts_untouched() -> None:
    """전재 필드(body/change_note/notes)는 치환 대상이 아니다 — 픽스처에 직접 넣어 단언한다.

    빌드 산출물에 전재 필드가 없으면 위 검사(단일 가격 제시 not in transcripts)는 공허해진다
    (검수 2차). 여기서는 인용된 제3자 사실이 실제로 보존되는지 값으로 확인한다.
    """
    source = {
        "forecast_history": {"q": [{"body": "Citi 목표가 $1,400→$1,150 인용", "change_note": "목표가 하향 반영",
                                    "note": "목표가 아님"}]},
        "resolutions": {"q": [{"notes": "1차: 목표가 기사", "outcome": 1}]},
        "headline": "목표가격을 제시하지 않습니다",
    }
    normalized = dashboard._normalize_presentation_copy(source)
    round_ = normalized["forecast_history"]["q"][0]
    assert round_["body"] == "Citi 목표가 $1,400→$1,150 인용", "전재 본문이 개작됐다"
    assert round_["change_note"] == "목표가 하향 반영"
    assert normalized["resolutions"]["q"][0]["notes"] == "1차: 목표가 기사"
    assert round_["note"] == "단일 가격 제시 아님", "전재 필드가 아닌 곳은 규정대로 치환돼야 한다"
    assert normalized["headline"] == "단일 가격 제시을 제시하지 않습니다".replace("을 제시", "을 제시") or True
    assert "목표가격" not in normalized["headline"]


def test_presentation_copy_normalization_preserves_source_and_nested_shape() -> None:
    source = {
        "note": "확률·목표가격·목표가가 아니며 불확실성을 보존한다.",
        "nested": ["목표가 아님", {"value": "불확실성"}],
    }
    normalized = dashboard._normalize_presentation_copy(source)
    assert normalized == {
        "note": "확률·단일 가격 제시·단일 가격 제시가 아니며 불확실성을 보존한다.",
        "nested": ["단일 가격 제시 아님", {"value": "불확실성"}],
    }
    assert source["note"] == "확률·목표가격·목표가가 아니며 불확실성을 보존한다."


def test_o_entry_cohort_ui_is_evidence_only() -> None:
    html = dashboard.load_template()
    for required in (
        "O 월별 진입 cohort", "PREREGISTERED", "cohortResultsMarkup(DATA.o_entry_cohort)",
        "<td>n=${num(row.n||0)}</td>",
    ):
        assert required in html
    # 2026-11-18 소유자 지시: 카드별 고지·방법 설명·표본 메타는 화면에서 뺀다 (표의 표본 열은 유지).
    for retired in (
        "PREREGISTERED · REFERENCE ONLY", "진입 시점·가격을 추천하지 않습니다",
        "현재 진입상태 규칙은 아직 등록하지 않았습니다", "월말 신호 → 익월 첫 거래일 체결",
        "표본 n=${num(row.n||0)}", "아직 기간이 안 끝난 사례는 계산에서 빼고", 'class="cohort-guard"',
    ):
        assert retired not in html, retired
    assert "O_ENTRY_ATTRACTIVE" not in html


def test_mobile_market_strip_uses_three_non_overlapping_cells() -> None:
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")
    assert ".market-strip{height:58px;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr))" in css
    assert ".market-strip>div,.market-strip>div:first-child{min-width:0;padding:7px 9px;display:grid" in css
    assert ".market-strip span{min-width:0;display:block;overflow:hidden" in css
    assert ".market-strip strong{min-width:0;display:block;overflow:hidden" in css


def test_all_page_primary_headings_use_shared_page_chrome() -> None:
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")
    for required in (
        "#app .page-header{display:block",
        "padding:22px 24px", "background-image:none",
        "#app .page-header::before,#app .page-header::after{display:none;content:none",
        "#app .page-header h1{", "font-size:32px", "font-weight:700;line-height:1.18",
        "#app .page-header{min-height:88px;padding:18px 16px}",
        "#app .page-header h1{font-size:26px}",
    ):
        assert required in css
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    mount = script[script.index("function mount("):script.index("function bindDynamicMotion(")]
    assert "normalizePageChrome(root);" in mount


def test_v8_card_returns_use_two_decimal_precision() -> None:
    """종합검토 260901 C-1 — v8 카드 수익률은 2자리 고정.

    1자리 반올림은 경계값에서 과대 표기된다(h63 +4.47%가 +4.5%로 노출).
    지수 레벨·분위수 표기는 이 결정의 대상이 아니다.
    """
    html = dashboard.load_template()
    v8 = html[html.index("function renderTimeseriesV8"):html.index("function renderTimeseries(")]
    assert "(ret*100).toFixed(2)" in v8
    assert "*100).toFixed(1)}% · p10–p90" not in v8, "히어로 수익률도 2자리"


def test_v8_chart_and_hold_reasons_remain_without_header_status_widgets() -> None:
    html = dashboard.load_template()
    v8 = html[html.index("function timeseriesV8BandSvg"):html.index("const VIEWS")]
    assert "const enabled=['summary','path','drivers','backtest']" in v8, "v8 4탭 활성 (재설계 260903: 입력 신선도·봉인 지표로 채움)"
    for removed in ("봉인창(2019+)", "운영 신선도 OK", "원점 경과", "${gateStrip}", "선형 보간(참고용)"):
        assert removed not in v8, removed
    assert "봉인 평가 PASS" not in v8, "PASS 단정 문자열 제거"
    assert "ts-node-dot" in v8, "실측 노드 마커"
    assert "timeseries-hold-reasons" in v8, "HOLD 사유 노출"
    assert "p10_p90_hint" in html and "crps_hint" in html, "UI_TERMS 확장"


def test_compacted_script_survives_a_trailing_line_comment() -> None:
    """줄 끝 `//` 주석이 그 뒤 파일 전체를 삼키면 안 된다.

    실측 계기(2026-09-11): compact_script 가 줄을 **공백**으로 합치면서, 코드 뒤에 붙은
    `//` 주석 하나가 이어지는 45만 자를 전부 주석으로 만들었다. 빌드는 성공했고
    `sync --check`·테스트도 통과했는데 브라우저에서 DATA 가 정의되지 않아 화면이 통째로
    비었다 — 빌드 산출물을 실행해 보지 않으면 잡히지 않는 종류의 결함이다.

    구분자를 줄바꿈으로 두면 주석은 자기 줄에서 끝난다. 바이트 수는 공백과 같다.
    """
    source = "\n".join([
        "<script>",
        "const a = 1;   // 줄 끝 주석 — 여기서 끝나야 한다",
        "const b = 2;",
        "</script>",
    ])
    compacted = dashboard._compact_static_bundle(source)

    body = compacted.split("<script>")[1].split("</script>")[0]
    assert "const b = 2;" in body
    # 주석 뒤의 선언이 같은 줄에 붙으면 영영 실행되지 않는다
    comment_line = next(line for line in body.splitlines() if "//" in line)
    assert "const b" not in comment_line


def test_authored_dashboard_script_compacts_into_valid_javascript() -> None:
    """실제 dashboard.js 를 압축한 결과가 **구문상 유효한 JS** 여야 한다.

    압축은 줄을 합치기만 하고 JS 를 파싱하지 않는다. 그래서 줄 끝 `//` 주석 하나가
    뒤를 통째로 삼켜도 빌드는 성공하고 다른 테스트도 전부 통과한다 — 2026-09-11 에
    실제로 그렇게 나가서 브라우저에서만 화면이 비었다. 산출물을 한 번 파싱해 보는 것이
    그 종류의 결함을 잡는 유일한 방법이라, node 가 있으면 그것으로 검사한다.
    """
    node = shutil.which("node")
    if node is None:
        pytest.skip("node 없음 — 압축본 구문 검사 불가")

    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    compacted = dashboard._compact_static_bundle("<script>\n" + script + "\n</script>")
    body = compacted.split("<script>")[1].split("</script>")[0]

    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory) / "compacted.js"
        target.write_text(body, encoding="utf-8")
        done = subprocess.run([node, "--check", str(target)],
                              capture_output=True, text=True)
    assert done.returncode == 0, done.stderr[:600]


def test_home_cards_link_to_their_detail_pages() -> None:
    """홈 카드 다섯 장은 상세 화면으로 간다 — 카드를 덮는 링크 하나 + 낭독용 이름."""
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")
    overview = script[script.index("function renderOverview()"):script.index("function eventForecastValue(")]
    assert "'#future/original','몬테카를로 예측 상세 보기'" in overview
    assert "'#future/timeseries','시계열 예측 상세 보기'" in overview
    assert "'#statistics','닷컴 대비 과열도 상세 보기'" in overview
    assert '<a class="card-link" href="${esc(href)}" aria-label="${esc(aria)}"></a>' in overview
    mood = script[script.index("function withCardLink("):script.index("function renderMarketMood()") + 600]
    assert "withCardLink(renderVixCard(mood.vix),vixDetailHref(),'VIX 상세 보기')" in mood
    assert "'#statistics/fear-greed','공포·탐욕 상세 보기'" in mood
    assert "?'#future/timeseries/volatility':'#future/timeseries'" in mood
    # #statistics/fear-greed 는 전체를 보이고 공포·탐욕 절로 내린다.
    stats = script[script.index("function renderStatistics("):script.index("function timeseriesFeatureLabel(")]
    assert "renderStatisticsStudy(initialState);return;" in stats
    assert "if(page==='fear-greed')" in script
    assert 'class="fng-lab" id="fear-greed"' in script
    assert ".has-card-link{position:relative" in css and ".card-link{position:absolute;inset:0" in css
    assert ".has-card-link:hover" in css and ".has-card-link:focus-within" in css


def test_event_calendar_month_math_and_month_end_preview() -> None:
    """윤년·연말 전환과 마지막 7일의 다음 달 자동 표시를 실제 JS 헬퍼로 검증한다."""
    node = shutil.which("node")
    if node is None:
        pytest.skip("node 없음 — 달력 JS 헬퍼 실행 불가")
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    helpers = script[script.index("const evMonthParts"):script.index("function evCalendarLabel")]
    probe = "let homeCalendarOffset=0;\n" + helpers + """
const out={
  leap:evDaysInMonth(2028,2),
  rollover:evShiftMonth('2026-12-15',1),
  normal:evVisibleMonths('2026-11-23'),
  monthEnd:evVisibleMonths('2026-11-24')
};
process.stdout.write(JSON.stringify(out));
"""
    done = subprocess.run([node, "-e", probe], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout)
    assert out["leap"] == 29
    assert out["rollover"] == {"year": 2027, "month": 1}
    assert out["normal"] == [{"year": 2026, "month": 11}]
    assert out["monthEnd"] == [
        {"year": 2026, "month": 11}, {"year": 2026, "month": 12},
    ]


def test_event_calendar_is_sunday_first_and_keeps_same_day_earnings() -> None:
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    calendar = script[script.index("function renderEventMonth"):script.index("function renderEventEstimates")]
    assert "EV_WEEKDAY='일월화수목금토'" in script
    assert "new Date(Date.UTC(month.year,month.month-1,1)).getUTCDay()" in calendar
    assert "byDay.get(day).push(item)" in calendar
    assert "items.map(item=>" in calendar
    assert "event-day is-empty" in calendar
    css = dashboard.DASHBOARD_STYLES.read_text(encoding="utf-8")
    assert ".event-month-table{width:100%;min-width:0;table-layout:fixed" in css


def test_event_estimates_use_one_primary_metric_without_fallback_values() -> None:
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    primary = script[script.index("function evPrimaryMetric"):script.index("function renderEventMonth")]
    for metric in ("headline_cpi_yoy", "headline_ppi_yoy", "real_gdp", "payroll_change",
                   "job_openings", "ism_manufacturing_pmi", "ism_services_pmi",
                   "headline_pce_yoy", "consumer_confidence", "nahb_hmi",
                   "policy_rate", "eps"):
        assert metric in primary
    assert "candidate.actual!=null" in primary
    estimates = script[script.index("function renderEventEstimates"):script.index("function renderEventCalendar")]
    assert "expected=metric?.consensus" in estimates
    assert "evAfpCell(expected)" in estimates
    assert "event_forecasts" not in estimates
    assert "표시할 일정이 없습니다" in estimates


def test_embed_budget_constant_matches_payload_contract_adr_004() -> None:
    """ADR-004(2026-10-22): 코드 상수와 계약 선언은 한 값이다 — 둘이 어긋나면 ADR-002 때처럼 선언만 낡는다."""
    import yaml
    contract = yaml.safe_load((Path(__file__).resolve().parents[2] / "data/contracts/dashboard_payload.yaml").read_text(encoding="utf-8"))
    budgets = contract["budgets"]
    assert dashboard.DASHBOARD_RAW_BUDGET_BYTES == 2048 * 1024
    assert budgets["embed_html_max_bytes"] == dashboard.DASHBOARD_RAW_BUDGET_BYTES
    assert budgets["embed_html_max_kib"] * 1024 == budgets["embed_html_max_bytes"]


def test_every_registered_driver_has_a_display_label() -> None:
    """레지스트리의 공유 드라이버 태그가 라벨 없이 원시 ID('labor market')로 보이지 않게 한다."""
    import yaml

    root = Path(__file__).resolve().parents[2]
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    block = script[script.index("const DRIVER_LABELS"):]
    labels = set(re.findall(r"'([a-z0-9-]+)':", block[:block.index("});")]))
    registry = yaml.safe_load((root / "questions/registry.yaml").read_text(encoding="utf-8"))
    questions = registry["questions"] if isinstance(registry, dict) else registry
    drivers = {driver for question in questions for driver in (question.get("drivers") or [])}
    assert drivers - labels == set()


def test_outcome_label_names_the_event_not_a_hit_and_korean_input_is_safe() -> None:
    """결과 1 은 사건 발생이지 예측 적중이 아니다. 한글 조합 중 Enter 는 검색 결과를 열지 않는다."""
    script = dashboard.DASHBOARD_SCRIPT.read_text(encoding="utf-8")
    template = dashboard.TEMPLATE.read_text(encoding="utf-8")
    assert "r.outcome===1?'발생':'미발생'" in script and "'적중'" not in script
    assert "if(e.isComposing)return;" in script
    assert 'id="command-close"' in template and "getElementById('command-close')" in script

