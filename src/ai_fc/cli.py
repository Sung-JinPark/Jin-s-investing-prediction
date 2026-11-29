"""ai-fc CLI 진입점.

사용: python -m ai_fc <command>  (src/ 디렉터리에서, 또는 PYTHONPATH=src)
"""

from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import typer

from . import config
from .db import ingest, queries
from .registry import (batch_should_abort, compute_due, load_registry,
                       prioritize_forecast_targets, propose_schedule)
from .scenario import refresh_scenario

app = typer.Typer(add_completion=False, help="AI Superforecaster P1 scaffold")


def _earnings_report(result: dict, report: Path | None = None) -> None:
    output = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if len(output.encode("utf-8")) > 16 * 1024:
        raise ValueError("earnings report exceeds its 16KiB contract")
    if report is not None:
        report.parent.mkdir(parents=True, exist_ok=True)
        temporary = report.with_suffix(report.suffix + ".tmp")
        temporary.write_text(output, encoding="utf-8")
        os.replace(temporary, report)
    typer.echo(output.rstrip())


@app.command("earnings-capture")
def cmd_earnings_capture(
    root: Path | None = typer.Option(None, "--root", help="실적 캘린더가 있는 체크아웃"),
    out: Path = typer.Option(Path(".tmp/earnings-capture"), "--out", help="공개 원문 불변 캡처 묶음"),
    report: Path | None = typer.Option(None, "--report", help="변경 후보·수집 상태 JSON"),
) -> None:
    """발표 전후 실적 원문만 수집한다. 예측·판정·정본 원장은 쓰지 않는다."""
    from .earnings_refresh import capture_earnings

    result = capture_earnings(root or config.ROOT, output_dir=out)
    if type(result.get("changed_hint")) is not bool:
        raise ValueError("earnings capture requires an explicit boolean changed_hint")
    _earnings_report(result, report)
    if result.get("status") != "captured":
        raise typer.Exit(code=1)


@app.command("earnings-apply")
def cmd_earnings_apply(
    bundle: Path = typer.Option(..., "--bundle", help="검증 후 재생할 공개 원문 묶음"),
    root: Path | None = typer.Option(None, "--root", help="최신 main의 별도 체크아웃"),
    report: Path | None = typer.Option(None, "--report", help="추가 행·배포 여부 JSON"),
) -> None:
    """원문을 다시 검증하고 표시용 실적만 append한다. 부분 수집은 보고서로 남긴다."""
    from .earnings_refresh import apply_earnings

    result = apply_earnings(root or config.ROOT, bundle_dir=bundle)
    if type(result.get("changed")) is not bool:
        raise ValueError("earnings replay requires an explicit boolean changed")
    _earnings_report(result, report)


@app.command("earnings-watch")
def cmd_earnings_watch(
    root: Path | None = typer.Option(None, "--root", help="등록 실적 일정이 있는 체크아웃"),
    out: Path = typer.Option(Path(".tmp/earnings-capture"), "--out"),
    report: Path | None = typer.Option(None, "--report"),
) -> None:
    """확정 발표가 가까우면 같은 배치에서 1분마다 확인하고 새 값에 즉시 반환한다."""
    from .earnings_watch import watch_earnings

    result = watch_earnings(root or config.ROOT, output_dir=out)
    if type(result.get("changed_hint")) is not bool:
        raise ValueError("earnings watch requires an explicit boolean changed_hint")
    _earnings_report(result, report)
    if result.get("status") != "captured":
        raise typer.Exit(code=1)


def _trendlines_report(result: dict, report: Path | None = None) -> None:
    """Keep operational decisions explicit, bounded and credential-free."""
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if len(output.encode("utf-8")) > 16 * 1024:
        raise ValueError("trendlines report exceeds its 16KiB contract")
    if report is not None:
        report.parent.mkdir(parents=True, exist_ok=True)
        temporary = report.with_suffix(report.suffix + ".tmp")
        temporary.write_text(output, encoding="utf-8")
        os.replace(temporary, report)
    typer.echo(output.rstrip())


@app.command("trendlines-refresh")
def cmd_trendlines_refresh(
    root: Path | None = typer.Option(None, "--root", help="별도 배치 체크아웃 루트"),
    as_of: str | None = typer.Option(None, "--as-of", help="시간대가 있는 공개 정보 기준 시각"),
    capture_only: bool = typer.Option(False, "--capture-only", help="정본 변경 없이 원본 묶음만 보존"),
    out: Path = typer.Option(Path(".tmp/trendlines-capture"), "--out"),
    bundle: Path | None = typer.Option(None, "--bundle", help="최신 main에 재생할 원본 묶음"),
    report: Path | None = typer.Option(None, "--report", help="변경·출판 허용 결정 JSON"),
) -> None:
    """승인된 OHLC로 별도 연구 추세선을 갱신한다. 미확보 자산은 미산출이다."""
    from .trendlines.pipeline import capture, refresh

    if capture_only and bundle is not None:
        raise typer.BadParameter("--capture-only와 --bundle은 함께 사용할 수 없습니다")
    if capture_only:
        result = _timeseries_exit(capture, root or config.ROOT, out=out, as_of=as_of)
    else:
        result = _timeseries_exit(refresh, root or config.ROOT, as_of=as_of, capture_bundle=bundle)
        if any(type(result.get(k)) is not bool for k in ("changed", "publication_allowed")):
            raise ValueError("trendlines refresh requires explicit boolean decisions")
    _trendlines_report(result, report)


@app.command("trendlines-verify")
def cmd_trendlines_verify(
    root: Path | None = typer.Option(None, "--root"),
    replay: bool = typer.Option(True, "--replay/--no-replay", help="원본부터 선까지 독립 재검산"),
) -> None:
    """불변 원본·revision·snapshot·추세선 계산을 검수한다."""
    from .trendlines.pipeline import verify

    result = _timeseries_exit(verify, root or config.ROOT, replay=replay)
    _trendlines_report(result)
    if result.get("ok") is not True:
        raise typer.Exit(code=1)


@app.command("trendlines-latest")
def cmd_trendlines_latest(root: Path | None = typer.Option(None, "--root")) -> None:
    """현재 검수 상태를 재확인하고 공개 포인터를 갱신한다."""
    from .trendlines.pipeline import latest, refresh

    _timeseries_exit(refresh, root or config.ROOT)
    result = _timeseries_exit(latest, root or config.ROOT)
    _trendlines_report(result or {"status": "hold", "reason_codes": ["missing_snapshot"]})


def _timeseries_exit(callable_, *args, **kwargs):
    """Render fail-closed research pipeline errors without leaking credentials."""
    from .timeseries.artifact import TimeSeriesArtifactError
    from .timeseries.model import TimeSeriesModelError
    from .timeseries.pipeline import TimeSeriesPipelineError

    try:
        return callable_(*args, **kwargs)
    except (OSError, ValueError, RuntimeError, TimeSeriesArtifactError,
            TimeSeriesModelError, TimeSeriesPipelineError) as exc:
        typer.echo(f"시계열 연구모델 중단: {exc}", err=True)
        raise typer.Exit(code=1) from exc


@app.command("timeseries-bootstrap")
def cmd_timeseries_bootstrap() -> None:
    """ALFRED 전체 빈티지를 raw-first append-only 원장으로 최초 백필한다."""
    from .timeseries.pipeline import bootstrap_timeseries

    result = _timeseries_exit(
        bootstrap_timeseries, config.ROOT, api_key=os.environ.get("FRED_API_KEY", ""),
    )
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-refresh")
def cmd_timeseries_refresh() -> None:
    """ALFRED 신규 원문과 수정 빈티지를 append한다."""
    from .alfred_refresh import refresh_alfred_operational

    result = _timeseries_exit(
        refresh_alfred_operational, config.ROOT, api_key=os.environ.get("FRED_API_KEY", ""),
    )
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-inputs-capture")
def cmd_timeseries_inputs_capture(
    out: Path = typer.Option(Path(".tmp/inputs-capture"), "--out", help="키 없는 원문 캡처 묶음 디렉터리"),
    root: Path | None = typer.Option(None, "--root", help="별도 배치 체크아웃 루트"),
) -> None:
    """핵심 시계열 입력만 수집한다. 모델 재적합과 원장 쓰기는 수행하지 않는다."""
    from .timeseries_inputs import capture_timeseries_inputs

    result = _timeseries_exit(
        capture_timeseries_inputs, root or config.ROOT, output_dir=out,
        api_key=os.environ.get("FRED_API_KEY", ""),
    )
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if result.get("status") != "captured":
        raise typer.Exit(code=1)


@app.command("timeseries-inputs-apply")
def cmd_timeseries_inputs_apply(
    bundle: Path = typer.Option(..., "--bundle", help="검증할 불변 원문 캡처 묶음"),
    report: Path | None = typer.Option(None, "--report", help="배치 변경·연쇄 허용 여부 JSON"),
    root: Path | None = typer.Option(None, "--root", help="최신 main을 담은 별도 배치 체크아웃 루트"),
) -> None:
    """원문을 최신 체크아웃에 재생하고 새 관측·가용성 변화만 보고한다."""
    from .timeseries_inputs import apply_timeseries_inputs

    result = _timeseries_exit(apply_timeseries_inputs, root or config.ROOT, bundle_dir=bundle)
    output = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if len(output.encode("utf-8")) > 16 * 1024:
        raise ValueError("input refresh report exceeds its 16KiB contract")
    if report is not None:
        report.parent.mkdir(parents=True, exist_ok=True)
        temporary = report.with_suffix(report.suffix + ".tmp")
        temporary.write_text(output, encoding="utf-8")
        os.replace(temporary, report)
    typer.echo(output.rstrip())


def _daily6m_sources_report(result: dict, report: Path | None = None) -> None:
    output = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if len(output.encode("utf-8")) > 16 * 1024:
        raise ValueError("daily6m source report exceeds its 16KiB contract")
    if type(result.get("changed")) is not bool:
        raise ValueError("daily6m sources require an explicit boolean changed")
    if report is not None:
        report.parent.mkdir(parents=True, exist_ok=True)
        temporary = report.with_suffix(report.suffix + ".tmp")
        temporary.write_text(output, encoding="utf-8")
        os.replace(temporary, report)
    typer.echo(output.rstrip())


@app.command("timeseries-daily6m-sources-capture")
def cmd_daily6m_sources_capture(
    out: Path = typer.Option(Path(".tmp/daily6m-sources-capture"), "--out"),
    root: Path | None = typer.Option(None, "--root"),
    report: Path | None = typer.Option(None, "--report"),
) -> None:
    """최신 완료 세션의 공식 원문만 캡처한다. 모델·원장은 수정하지 않는다."""
    from .daily6m_sources import capture_daily6m_sources

    result = _timeseries_exit(capture_daily6m_sources, root or config.ROOT, output_dir=out)
    _daily6m_sources_report(result, report)
    if result.get("status") != "captured":
        raise typer.Exit(code=1)


@app.command("timeseries-daily6m-sources-apply")
def cmd_daily6m_sources_apply(
    bundle: Path = typer.Option(..., "--bundle"),
    root: Path | None = typer.Option(None, "--root"),
    report: Path | None = typer.Option(None, "--report"),
) -> None:
    """원문을 재검증해 별도 연구 입력만 append하고 변경 여부를 보고한다."""
    from .daily6m_sources import apply_daily6m_sources

    result = _timeseries_exit(apply_daily6m_sources, root or config.ROOT, bundle_dir=bundle)
    _daily6m_sources_report(result, report)


@app.command("timeseries-collect-series")
def cmd_timeseries_collect_series(
    series: str = typer.Option(..., "--series", help="쉼표 구분 시리즈 ID (로스터 등록분만)"),
) -> None:
    """지정 시리즈의 ALFRED 전체 vintage 이력을 1회 백필한다.

    refresh의 증분 창(전 시리즈 공용 최신 수집시각 − 7일)은 신규 등록 시리즈의
    과거 이력을 가져오지 못하므로, 로스터에 새 시리즈를 추가한 뒤 이 명령으로
    전체 창(expanding_start=1996-01-01) 수집을 한 번 실행한다 (V9-D5 트랙).
    """
    from .timeseries.ledger import collect_alfred, registered_series
    from .timeseries.contracts import load_contract

    requested = [item.strip() for item in series.split(",") if item.strip()]
    roster = set(registered_series(load_contract(config.ROOT)))
    unknown = [item for item in requested if item not in roster]
    if unknown:
        raise typer.BadParameter(f"로스터에 등록되지 않은 시리즈: {unknown}")
    result = _timeseries_exit(
        collect_alfred, config.ROOT,
        api_key=os.environ.get("FRED_API_KEY", ""), series_ids=requested,
    )
    summary = {
        "requested": requested,
        "realtime_window": result.get("realtime_window"),
        "series": [
            {key: row.get(key)
             for key in ("series_id", "vintage_count", "batch_count", "normalized_facts")}
            for row in result.get("series", [])
        ],
        "facts": result.get("facts"),
        "failures": result.get("failures", []),
    }
    typer.echo(json.dumps(summary, ensure_ascii=False, indent=2))
    if result.get("failures"):
        raise typer.Exit(code=1)


@app.command("timeseries-fit")
def cmd_timeseries_fit(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
) -> None:
    """PIT DFM과 확장·10년 Ridge VARX를 적합한다."""
    from .timeseries.pipeline import fit_timeseries

    result = _timeseries_exit(
        fit_timeseries, config.ROOT, knowledge_cutoff=knowledge_cutoff,
    )
    typer.echo(f"fit: {result['run_id']} · {result['as_of']} · {result['status']}")


@app.command("timeseries-backtest")
def cmd_timeseries_backtest(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
    path_count: int = typer.Option(20000, "--path-count", min=20000, max=20000),
) -> None:
    """2007년 이후 purged rolling-origin 평가를 실행한다."""
    from .timeseries.pipeline import backtest_timeseries

    result = _timeseries_exit(
        backtest_timeseries,
        config.ROOT,
        knowledge_cutoff=knowledge_cutoff,
        path_count=path_count,
    )
    typer.echo(
        f"backtest: {result['run_id']} · gate={result['summary']['status']} · "
        f"origins={result['summary']['origin_count']}"
    )


@app.command("timeseries-forecast")
def cmd_timeseries_forecast(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
) -> None:
    """검증 Gate를 통과한 경우에만 최신 1·5·21·63일 분포를 append한다."""
    from .timeseries.pipeline import forecast_timeseries

    path, result = _timeseries_exit(
        forecast_timeseries, config.ROOT, knowledge_cutoff=knowledge_cutoff,
    )
    typer.echo(
        f"forecast: {path.relative_to(config.ROOT)} · "
        f"display={result['display_state']} · numbers={result['publication']['customer_numbers_visible']}"
    )


@app.command("timeseries-resolve")
def cmd_timeseries_resolve(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
) -> None:
    """성숙한 shadow 예측의 실제 결과를 append-only 해소 원장에 기록한다."""
    from .timeseries.pipeline import resolve_timeseries

    result = _timeseries_exit(
        resolve_timeseries, config.ROOT, knowledge_cutoff=knowledge_cutoff,
    )
    typer.echo(json.dumps(result, ensure_ascii=False))


@app.command("timeseries-verify")
def cmd_timeseries_verify() -> None:
    """latest pointer·content hash·확률 단위·PIT 표시 Gate를 검증한다."""
    from .timeseries.pipeline import verify_timeseries

    result = _timeseries_exit(verify_timeseries, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("timeseries-workbook")
def cmd_timeseries_workbook() -> None:
    """JSONL 정본과 Parquet read model을 대사한 8-sheet Excel 감사본을 생성한다."""
    from .timeseries.workbook import export_timeseries_workbook

    path, summary = _timeseries_exit(export_timeseries_workbook, config.ROOT)
    typer.echo(
        f"workbook: {path.relative_to(config.ROOT)} · sheets={summary['sheets']} · "
        f"observations={summary['observations']} · sha256={summary['sha256']}"
    )


@app.command("timeseries-v2-bootstrap")
def cmd_timeseries_v2_bootstrap() -> None:
    """공식 시장 아카이브를 raw-first V2 원장으로 최초 백필한다."""
    from .timeseries_v2.pipeline import bootstrap_timeseries_v2

    result = _timeseries_exit(bootstrap_timeseries_v2, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v2-refresh")
def cmd_timeseries_v2_refresh() -> None:
    """공식 시장 아카이브의 신규 관측·수정치를 V2에 append한다.

    FRED 계열은 약관 준수 경로(공식 API, DECISIONS 12-6)로만 수집한다 —
    봉인된 수집기의 fredgraph 경로는 호출하지 않고, 같은 계열이
    official_api_transport를 통해 키 없는 영수증과 함께 append된다.
    """
    from .timeseries_v2.official_api_transport import refresh_timeseries_v2_official

    result = _timeseries_exit(refresh_timeseries_v2_official, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v2-source-health")
def cmd_timeseries_v2_source_health() -> None:
    """원천 영수증과 관측 연결만 검증한다. 모델 생성·공식 예측 쓰기 없음."""
    from .timeseries_v2.market_archive import verify_market_lineage

    result = _timeseries_exit(verify_market_lineage, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if result.get("ok") is not True:
        raise typer.Exit(code=1)


@app.command("timeseries-v2-prepare")
def cmd_timeseries_v2_prepare(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
    max_dfm_cutoffs: int | None = typer.Option(None, "--max-dfm-cutoffs", min=1),
) -> None:
    """ALFRED 원점별 DFM 캐시와 공식 시장 표본을 준비한다."""
    from .timeseries_v2.pipeline import prepare_timeseries_v2

    result = _timeseries_exit(
        prepare_timeseries_v2, config.ROOT,
        knowledge_cutoff=knowledge_cutoff, max_dfm_cutoffs=max_dfm_cutoffs,
    )
    if isinstance(result.get("dfm"), dict):
        result["dfm"] = {
            key: value for key, value in result["dfm"].items() if key != "entries"
        }
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v2-backtest")
def cmd_timeseries_v2_backtest(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
    path_count: int = typer.Option(20000, "--path-count", min=20000, max=20000),
) -> None:
    """동결 후보 C1~C5 개발 선택과 2019+ 봉인 평가를 한 번 실행한다."""
    from .timeseries_v2.pipeline import backtest_timeseries_v2

    result = _timeseries_exit(
        backtest_timeseries_v2, config.ROOT, knowledge_cutoff=knowledge_cutoff,
        path_count=path_count,
    )
    typer.echo(json.dumps({
        "run_id": result["run_id"], "selected_candidate": result["selected_candidate"],
        "gate_pass": result["summary"]["gate_pass"],
        "reasons": result["summary"]["reasons"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v2-monitor-backtest")
def cmd_timeseries_v2_monitor_backtest(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
    path_count: int = typer.Option(1000, "--path-count", min=200, max=20000),
) -> None:
    """봉인된 승자를 바꾸지 않고 월간 워크포워드 성능만 갱신한다."""
    from .timeseries_v2.pipeline import monitor_backtest_timeseries_v2

    result = _timeseries_exit(
        monitor_backtest_timeseries_v2, config.ROOT,
        knowledge_cutoff=knowledge_cutoff, path_count=path_count,
    )
    typer.echo(json.dumps({
        "run_id": result["run_id"], "selected_candidate": result["selected_candidate"],
        "gate_pass": result["summary"]["gate_pass"],
        "candidate_selection_reopened": result["candidate_selection_reopened"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v2-fit")
def cmd_timeseries_v2_fit(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
) -> None:
    """선택이 봉인된 V2 핵심 후보를 주간 재적합한다."""
    from .timeseries_v2.pipeline import fit_timeseries_v2

    result = _timeseries_exit(
        fit_timeseries_v2, config.ROOT, knowledge_cutoff=knowledge_cutoff,
    )
    typer.echo(json.dumps({
        "run_id": result["run_id"], "candidate_id": result["candidate_id"],
        "as_of": result["as_of"], "backtest_gate_pass": result["backtest_gate_pass"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v2-forecast")
def cmd_timeseries_v2_forecast(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
    ralph_run_id: str | None = typer.Option(None, "--ralph-run-id"),
) -> None:
    """봉인 Gate 통과 시에만 V2 연구 숫자를 append·공개한다."""
    from .timeseries_v2.pipeline import forecast_timeseries_v2

    path, result = _timeseries_exit(
        forecast_timeseries_v2, config.ROOT,
        knowledge_cutoff=knowledge_cutoff, ralph_run_id=ralph_run_id,
    )
    typer.echo(json.dumps({
        "path": path.relative_to(config.ROOT).as_posix(),
        "display_state": result["display_state"],
        "numbers_visible": result["publication"]["customer_numbers_visible"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v2-verify")
def cmd_timeseries_v2_verify() -> None:
    """V2 계보·PIT 캐시·봉인·공개 상태를 fail-closed 검증한다."""
    from .timeseries_v2.pipeline import verify_timeseries_v2

    result = _timeseries_exit(verify_timeseries_v2, config.ROOT)
    # Ralph release gate requires an explicit final boolean, not inference from status.
    result["publication_gate_pass"] = bool(
        result["ok"] and result["sealed_disclosed"] and result["numbers_visible"]
    )
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("timeseries-v8-dev-backtest")
def cmd_timeseries_v8_dev_backtest(
    config_json: str = typer.Option("{}", "--config", help="사전등록 grid 내부의 config override JSON"),
    label: str = typer.Option("", "--label", help="실험 라벨 (예: E1_B1_alone)"),
    role: str = typer.Option("design", "--role", help="design 또는 holdout"),
    parent: str | None = typer.Option(None, "--parent", help="비교 기준 experiment_id"),
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
) -> None:
    """V8 개발(2019-blind) 워크포워드 평가를 실행하고 실험 원장에 append한다."""
    from .timeseries_v8.pipeline import dev_backtest_timeseries_v8

    result = _timeseries_exit(
        dev_backtest_timeseries_v8, config.ROOT,
        config_overrides=json.loads(config_json), experiment_label=label,
        window_role=role, parent_experiment_id=parent,
        knowledge_cutoff=knowledge_cutoff,
    )
    typer.echo(json.dumps({
        "experiment_id": result["experiment_id"],
        "experiment_label": result["experiment_label"],
        "window_role": result["window_role"],
        "config": result["config"],
        "horizons": result["horizons"],
        "paired_long_horizon": result["paired_long_horizon"],
        "gfc_regime_coverage": result.get("gfc_regime_coverage"),
        "proxy": result["proxy"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v9-dev-backtest")
def cmd_timeseries_v9_dev_backtest(
    config_json: str = typer.Option(
        "{}", "--config", help='사전등록 grid 내 JSON (예: {"features": ["F1_m2sl_liquidity"]})'),
    label: str = typer.Option("", "--label", help="실험 라벨 (예: V9_E1_m2sl_liquidity)"),
    role: str = typer.Option("design", "--role", help="design 또는 holdout"),
    holdout_approval: str = typer.Option(
        "", "--holdout-approval", help="홀드아웃 소모 시 명시적 사용자 승인 문구 (없으면 거부)"),
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
) -> None:
    """V9 개발(2019-blind) 워크포워드 평가 — V8 봉인 엔진을 읽기 전용으로 호출한다."""
    from .timeseries_v9.pipeline import dev_backtest_timeseries_v9

    parsed = json.loads(config_json)
    result = _timeseries_exit(
        dev_backtest_timeseries_v9, config.ROOT,
        feature_set=list(parsed.get("features", [])), experiment_label=label,
        window_role=role, window_override=str(parsed.get("window", "")),
        holdout_user_approval=holdout_approval,
        knowledge_cutoff=knowledge_cutoff,
    )
    typer.echo(json.dumps({
        "experiment_id": result["experiment_id"],
        "experiment_label": result["experiment_label"],
        "window_role": result["window_role"],
        "feature_set": result["feature_set"],
        "horizons": result["horizons"],
        "paired_long_horizon": result["paired_long_horizon"],
        "gfc_regime_coverage": result.get("gfc_regime_coverage"),
        "proxy": result["proxy"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v10-dev-backtest")
def cmd_timeseries_v10_dev_backtest(
    label: str = typer.Option(..., "--label", help="사전등록 실험 라벨 (계약 큐 내)"),
) -> None:
    """V10 포크 평가 루프의 design 반복 1회를 실행하고 원장에 append한다."""
    from .timeseries_v10 import cli as v10_cli

    result = _timeseries_exit(v10_cli.run_dev_backtest, config.ROOT, label)
    typer.echo(v10_cli.render(result))


@app.command("timeseries-v10-verify")
def cmd_timeseries_v10_verify() -> None:
    """V10 계약·핀·원장·진단 의무를 검증한다."""
    from .timeseries_v10 import cli as v10_cli

    result = _timeseries_exit(v10_cli.run_verify, config.ROOT)
    typer.echo(v10_cli.render(result))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("timeseries-v9-verify")
def cmd_timeseries_v9_verify() -> None:
    """V9 사전등록·선행자 핀·예산·원장 무결성을 검증한다."""
    from .timeseries_v9.pipeline import verify_timeseries_v9

    result = _timeseries_exit(verify_timeseries_v9, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("timeseries-v8-backtest")
def cmd_timeseries_v8_backtest(
    user_signoff: str = typer.Option(..., "--user-signoff", help="명시적 사용자 승인 문구 (R8-D2)"),
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
    path_count: int = typer.Option(20000, "--path-count", min=20000, max=20000),
) -> None:
    """동결된 승자의 일회성 2019+ 봉인평가를 실행한다 (사용자 사인오프 필수)."""
    from .timeseries_v8.pipeline import sealed_backtest_timeseries_v8

    result = _timeseries_exit(
        sealed_backtest_timeseries_v8, config.ROOT,
        user_signoff=user_signoff, knowledge_cutoff=knowledge_cutoff,
        path_count=path_count,
    )
    typer.echo(json.dumps({
        "run_id": result["run_id"],
        "gate_pass": result["summary"]["gate_pass"],
        "reasons": result["summary"]["reasons"],
        "sealed_window": result["sealed_window"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v8-forecast")
def cmd_timeseries_v8_forecast(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
) -> None:
    """동결 승자의 주간 포워드 shadow 예측을 해시체인 원장에 append한다."""
    from .timeseries_v8.pipeline import shadow_forecast_timeseries_v8

    result = _timeseries_exit(
        shadow_forecast_timeseries_v8, config.ROOT, knowledge_cutoff=knowledge_cutoff,
    )
    typer.echo(json.dumps({
        "forecast_id": result.get("forecast_id"),
        "origin": result.get("origin"),
        "iso_week": result.get("iso_week"),
        "skipped": result.get("skipped"),
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v8-resolve")
def cmd_timeseries_v8_resolve() -> None:
    """성숙한 shadow 예측 지평을 실현 수익률로 채점해 append한다."""
    from .timeseries_v8.pipeline import shadow_resolve_timeseries_v8

    result = _timeseries_exit(shadow_resolve_timeseries_v8, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v8-latest")
def cmd_timeseries_v8_latest() -> None:
    """봉인 게이트+운영 게이트를 fail-closed로 판정해 V8 latest 포인터를 쓴다."""
    from .timeseries_v8.pipeline import publish_latest_timeseries_v8

    result = _timeseries_exit(publish_latest_timeseries_v8, config.ROOT)
    typer.echo(json.dumps({
        "status": result["status"],
        "customer_numbers_visible": result["publication"]["customer_numbers_visible"],
        "reasons": result["gate"]["reasons"],
        "as_of": result["as_of"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v8-daily")
def cmd_timeseries_v8_daily(
    offline: bool = typer.Option(False, "--offline", help="원천 잠정치 수집 없이 아카이브만 쓴다"),
) -> None:
    """동결 V8로 마지막 마감 세션 원점의 '표시 전용' 일일 예측을 쓰고 표시 포인터를 갱신한다.

    채점·성적은 주간 shadow 원장이 맡는다 — 이 행은 해소·채점·score100에서 제외된다.
    """
    from .timeseries_v8_daily import daily_forecast_timeseries_v8, publish_daily_display_latest

    kwargs = {"fetcher": None} if offline else {}
    result = _timeseries_exit(daily_forecast_timeseries_v8, config.ROOT, **kwargs)
    pointer = _timeseries_exit(publish_daily_display_latest, config.ROOT)
    typer.echo(json.dumps({
        **result,
        "pointer_as_of": pointer["as_of"],
        "customer_numbers_visible": pointer["publication"]["customer_numbers_visible"],
        "reasons": pointer["gate"]["reasons"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v8-daily-verify")
def cmd_timeseries_v8_daily_verify() -> None:
    """일일 표시 원장의 해시체인·supersede 규율·채점 제외를 검증한다."""
    from .timeseries_v8_daily import verify_daily_display

    result = _timeseries_exit(verify_daily_display, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("timeseries-v8-verify")
def cmd_timeseries_v8_verify() -> None:
    """V8 사전등록·V2 predecessor 핀·실험 원장 규율을 fail-closed 검증한다."""
    from .timeseries_v8.pipeline import verify_timeseries_v8

    result = _timeseries_exit(verify_timeseries_v8, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


# ── U3: V15 정합성 섀도 verb 11개 (참고 의견, 매매 신호 아님 — verdict 는 사람 실행) ─────────────────
@app.command("timeseries-v15-plan")
def cmd_timeseries_v15_plan(
    event: str = typer.Option("workflow_dispatch", "--event"),
    schedule: str = typer.Option("", "--schedule"),
    mode: str = typer.Option("auto", "--mode"),
    v8_run_head_sha: str = typer.Option("", "--v8-run-head-sha"),
    github_output: str | None = typer.Option(None, "--github-output"),
) -> None:
    """V15 섀도 워크플로 계획(대기 팔·V8 입력 스냅숏·A5 발행·MDE·A0 identity) — 쓰기 없음."""
    from .timeseries_v15.plan import github_output_lines, plan_run

    result = _timeseries_exit(plan_run, config.ROOT, event=event, schedule=schedule, mode=mode,
                              v8_run_head_sha=v8_run_head_sha or None)
    if github_output:
        with open(github_output, "a", encoding="utf-8") as handle:
            for line in github_output_lines(result):
                handle.write(line + "\n")
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v15-forecast")
def cmd_timeseries_v15_forecast(
    arm: str = typer.Option(..., "--arm", help="A0..A5"),
    stage_out: str = typer.Option(..., "--stage-out", help="staging JSON 경로(원장 쓰기 없음)"),
    v8_forecast_id: str | None = typer.Option(None, "--v8-forecast-id"),
    data_root: str | None = typer.Option(None, "--data-root", help="V8 cutoff 시점 main 스냅숏 worktree"),
    snapshot_sha: str | None = typer.Option(None, "--snapshot-sha"),
    v8_run_head_sha: str = typer.Option("", "--v8-run-head-sha"),
    issue_now: bool = typer.Option(False, "--issue-now", help="A5 — 발행 시각을 knowledge_cutoff 로"),
) -> None:
    """V15 팔 1개를 V8 원점·입력 스냅숏에서 계산해 staging 에만 쓴다(track_open 필요)."""
    from pathlib import Path as _Path

    from .timeseries_v15.pipeline import stage_arm_forecast

    result = _timeseries_exit(
        stage_arm_forecast, config.ROOT, arm=arm, stage_out=_Path(stage_out), v8_forecast_id=v8_forecast_id,
        data_root=_Path(data_root) if data_root else None, snapshot_sha=snapshot_sha, issue_now=issue_now,
        v8_run_head_sha=v8_run_head_sha or None,
    )
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v15-collect")
def cmd_timeseries_v15_collect(
    staging: str = typer.Option(..., "--staging"),
    expected_arms: str = typer.Option("[]", "--expected-arms", help='JSON 배열 — 예: ["A0","A1"]'),
    v8_forecast_id: str = typer.Option("", "--v8-forecast-id"),
    a5: bool = typer.Option(False, "--a5", help="A5 발행 마감(다음 세션 open − 300s) 검사 뒤 append"),
) -> None:
    """A0 를 V8 행과 대조(≤1e-12)하고 A0..A4 순으로 해시체인 원장에 append — identity FAIL 원점도 커밋."""
    from pathlib import Path as _Path

    from .timeseries_v15.pipeline import collect_a5, collect_staged

    if a5:
        result = _timeseries_exit(collect_a5, config.ROOT, staging=_Path(staging))
    else:
        arms = json.loads(expected_arms)
        if not isinstance(arms, list) or not v8_forecast_id:
            typer.echo("--expected-arms(JSON 배열)·--v8-forecast-id 가 필요하다", err=True)
            raise typer.Exit(code=1)
        result = _timeseries_exit(collect_staged, config.ROOT, staging=_Path(staging), expected_arms=arms,
                                  v8_forecast_id=v8_forecast_id)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v15-resolve")
def cmd_timeseries_v15_resolve() -> None:
    """V15 예측 원장 두 개의 성숙 지평을 xnas_v1 라벨로 채점(append-only, 개정은 supersedes 행)."""
    from .timeseries_v15.pipeline import resolve_v15

    result = _timeseries_exit(resolve_v15, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v15-status")
def cmd_timeseries_v15_status() -> None:
    """건수·도달 여부·T* 만 담은 상태 파일을 다시 쓴다(d̄·CI 없음)."""
    from .timeseries_v15.pipeline import write_status

    result = _timeseries_exit(write_status, config.ROOT)
    typer.echo(json.dumps(result["counts"], ensure_ascii=False, indent=2))


@app.command("timeseries-v15-verify")
def cmd_timeseries_v15_verify() -> None:
    """V15 무결성만 검증(체인·kernel·fork patch·rule hash·판정 코드·prereg 핀) — identity 는 health 가 본다."""
    from .timeseries_v15.pipeline import verify_v15

    result = _timeseries_exit(verify_v15, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("timeseries-v15-health")
def cmd_timeseries_v15_health(
    fail_on_identity_streak: bool = typer.Option(False, "--fail-on-identity-streak"),
    ack_identity_streak: bool = typer.Option(False, "--ack-identity-streak",
                                             help="사람 확인 — attempts 에 identity_streak_ack 1행(로컬·PR 로 머지)"),
    reason: str = typer.Option("", "--reason"),
) -> None:
    """커밋 뒤 identity 연속 실패(최근 3개 V8 원점) 검사 — 쓰기 없음(ack 제외)."""
    from .timeseries_v15.pipeline import ack_identity_streak as _ack
    from .timeseries_v15.pipeline import health_v15

    if ack_identity_streak:
        typer.echo(json.dumps(_timeseries_exit(_ack, config.ROOT, reason=reason), ensure_ascii=False, indent=2))
        return
    result = _timeseries_exit(health_v15, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if fail_on_identity_streak and result["alert"]:
        typer.echo("V15 A0 identity 가 최근 3개 V8 원점 연속 실패 — 사람 확인 필요(행은 이미 커밋됨)", err=True)
        raise typer.Exit(code=1)


@app.command("timeseries-v15-mde-replay")
def cmd_timeseries_v15_mde_replay(
    arm: str = typer.Option(..., "--arm", help="A0..A5"),
    data_snapshot_sha: str = typer.Option(..., "--data-snapshot-sha"),
    stage_out: str = typer.Option(..., "--stage-out"),
) -> None:
    """설계창(2007~2014, 2014-12-31 절단) 결정론 재생 — 수치모델 예외, MDE 참조 전용, staging 에만 쓴다."""
    from pathlib import Path as _Path

    from .timeseries_v15.mde import design_replay
    from .timeseries_v15.pipeline import _write_json

    payload = _timeseries_exit(design_replay, config.ROOT, arm=arm, data_snapshot_sha=data_snapshot_sha)
    _write_json(_Path(stage_out), payload)
    typer.echo(json.dumps({"arm": arm, "origin_count": payload["origin_count"], "stage_out": stage_out},
                          ensure_ascii=False, indent=2))


@app.command("timeseries-v15-mde-summary")
def cmd_timeseries_v15_mde_summary(staging: str = typer.Option(..., "--staging")) -> None:
    """MDE 7파일(replay 6 + mde_v1) 원자 쓰기 — 전부 또는 없음, 하나라도 있으면 거부(write-once)."""
    from pathlib import Path as _Path

    from .timeseries_v15.mde import write_mde_prereg

    result = _timeseries_exit(write_mde_prereg, config.ROOT, staging=_Path(staging))
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v15-a0-identity")
def cmd_timeseries_v15_a0_identity(
    v8_forecast_id: str | None = typer.Option(None, "--v8-forecast-id"),
    data_root: str | None = typer.Option(None, "--data-root"),
    snapshot_sha: str | None = typer.Option(None, "--snapshot-sha"),
    stage_out: str | None = typer.Option(None, "--stage-out"),
    record: str | None = typer.Option(None, "--record", help="staged identity JSON → 새 a<N> 시도 파일(write-once)"),
) -> None:
    """A0 라이브 identity 시도(라벨 미열람) — 계산은 staging 에, --record 는 새 시도 파일만 쓴다."""
    from pathlib import Path as _Path

    from .timeseries_v15.pipeline import a0_identity_attempt, record_identity_attempt

    if record:
        result = _timeseries_exit(record_identity_attempt, config.ROOT, staged=_Path(record))
    else:
        if not (v8_forecast_id and data_root and snapshot_sha and stage_out):
            typer.echo("--v8-forecast-id·--data-root·--snapshot-sha·--stage-out 가 필요하다", err=True)
            raise typer.Exit(code=1)
        result = _timeseries_exit(a0_identity_attempt, config.ROOT, v8_forecast_id=v8_forecast_id,
                                  data_root=_Path(data_root), snapshot_sha=snapshot_sha, stage_out=_Path(stage_out))
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v15-verdict")
def cmd_timeseries_v15_verdict(
    family: str = typer.Option(..., "--family", help="superiority | noninferiority"),
    append: bool = typer.Option(False, "--append", help="T*_F(또는 마감 컷) 뒤 가족당 1회만 — 사람 실행"),
) -> None:
    """V15 가족 판정 — 기본 출력만(T* 전에는 insufficient·건수). 승격·화면·게이트와 연결되지 않는다."""
    from .timeseries_v15.pipeline import verdict_v15

    result = _timeseries_exit(verdict_v15, config.ROOT, family=family, append=append)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-daily6m-forecast")
def cmd_timeseries_daily6m_forecast(
    as_of: str | None = typer.Option(None, "--as-of", help="시간대가 있는 발행 시각"),
    supersedes: str | None = typer.Option(None, "--supersedes", help="정정할 기존 연구 forecast ID"),
    refresh_latest: bool = typer.Option(False, "--refresh-latest", help="최신 완료 세션은 이력을 보존한 새 revision으로 반영"),
) -> None:
    """주간 6개월 공동 일별 경로를 별도 연구 원장에 추가한다 (기존 모델 불변)."""
    from .timeseries_daily6m.pipeline import forecast_timeseries_daily6m

    if refresh_latest:
        if supersedes is not None:
            raise typer.BadParameter("--refresh-latest와 --supersedes는 함께 사용할 수 없습니다")
        from .timeseries_daily6m.refresh import refresh_timeseries_daily6m
        result = _timeseries_exit(refresh_timeseries_daily6m, config.ROOT, as_of=as_of)
    else:
        result = _timeseries_exit(forecast_timeseries_daily6m, config.ROOT, as_of=as_of, supersedes=supersedes)
    typer.echo(json.dumps({key: result.get(key) for key in (
        "status", "run_id", "forecast_id", "as_of", "anchor_date", "forecast_end_date", "skipped", "supersedes", "refresh_policy", "gate",
    )}, ensure_ascii=False, indent=2))


@app.command("timeseries-daily6m-resolve")
def cmd_timeseries_daily6m_resolve(
    as_of: str | None = typer.Option(None, "--as-of"),
) -> None:
    """완료되고 관측이 공개된 일별 결과만 별도 append-only 연구 원장에 채점한다."""
    from .timeseries_daily6m.pipeline import resolve_timeseries_daily6m

    result = _timeseries_exit(resolve_timeseries_daily6m, config.ROOT, as_of=as_of)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-daily6m-latest")
def cmd_timeseries_daily6m_latest(
    as_of: str | None = typer.Option(None, "--as-of"),
) -> None:
    """주간 일별 연구 프리뷰의 입력·재현성·비교·신선도 게이트를 재확인한다."""
    from .timeseries_daily6m.pipeline import publish_latest_timeseries_daily6m

    result = _timeseries_exit(publish_latest_timeseries_daily6m, config.ROOT, as_of=as_of)
    typer.echo(json.dumps({key: result.get(key) for key in (
        "status", "numbers_visible", "as_of", "anchor_date", "gate",
    )}, ensure_ascii=False, indent=2))


@app.command("timeseries-daily6m-verify")
def cmd_timeseries_daily6m_verify() -> None:
    """새 연구 원장의 해시체인·정정 연결·계약·불변 산출물을 검증한다."""
    from .timeseries_daily6m.pipeline import verify_timeseries_daily6m

    result = _timeseries_exit(verify_timeseries_daily6m, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result.get("ok"):
        raise typer.Exit(code=1)


# ── U4: daily6m v2 섀도 verb 5개 (비공개 연구 원장, v1 불변, 참고 의견) ──────────────────────────────
@app.command("daily6m-v2-forecast")
def cmd_daily6m_v2_forecast(as_of: str | None = typer.Option(None, "--as-of")) -> None:
    """daily6m v2 섀도: 최신 v1 원점과 같은 입력으로 세 팔을 발행한다 (비공개·v1 불변)."""
    from .timeseries_daily6m_v2.pipeline import forecast_daily6m_v2

    result = _timeseries_exit(forecast_daily6m_v2, config.ROOT, as_of=as_of)
    typer.echo(json.dumps({k: result.get(k) for k in ("status", "run_id", "paired_v1_forecast_id", "pair_status",
                                                      "pair_eligibility", "origin_session", "skipped", "reasons")},
                          ensure_ascii=False, indent=2))


@app.command("daily6m-v2-resolve")
def cmd_daily6m_v2_resolve(as_of: str | None = typer.Option(None, "--as-of")) -> None:
    """v1 해소 원장의 고정 종가로 v2 세 팔을 쌍대 채점한다 (append-only)."""
    from .timeseries_daily6m_v2.pipeline import resolve_daily6m_v2

    typer.echo(json.dumps(_timeseries_exit(resolve_daily6m_v2, config.ROOT, as_of=as_of), ensure_ascii=False, indent=2))


@app.command("daily6m-v2-scorecard")
def cmd_daily6m_v2_scorecard() -> None:
    """비중첩 솎음 표본 판정(문턱 첫 도달 시 1회 영수증)과 서술 지표를 원장에서 결정론 재생성한다 (표시 없음)."""
    from .timeseries_daily6m_v2.scorecard import write_scorecard

    result = _timeseries_exit(write_scorecard, config.ROOT)
    typer.echo(json.dumps({k: result.get(k) for k in ("n_runs", "n_pairs_missing", "thinned_counts", "verdicts_appended")},
                          ensure_ascii=False, indent=2))


@app.command("daily6m-v2-verify")
def cmd_daily6m_v2_verify() -> None:
    """v2 해시체인·선택 상태 체인·쌍대 해소 재계산·판정 원장 재계산·v1 읽기 전용성을 검증한다."""
    from .timeseries_daily6m_v2.pipeline import verify_daily6m_v2

    result = _timeseries_exit(verify_daily6m_v2, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result.get("ok"):
        raise typer.Exit(code=1)


@app.command("daily6m-v2-design-check")
def cmd_daily6m_v2_design_check() -> None:
    """설계창(2007-2014) 상수를 아카이브에서 재계산해 사전등록 파일과 대조한다 (로컬 약 14분, 실측 829초)."""
    from .timeseries_daily6m_v2.design import check_design_constants

    result = _timeseries_exit(check_design_constants, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result.get("ok"):
        raise typer.Exit(code=1)


@app.command("timeseries-v13-vol-latest")
def cmd_timeseries_v13_vol_latest() -> None:
    """V13-VOL 동결 계수로 최신 변동성 이벤트 기준율 포인터를 fail-closed 발행한다 (재적합 없음)."""
    from .timeseries_v13.pipeline import publish_latest_timeseries_v13_vol

    result = _timeseries_exit(publish_latest_timeseries_v13_vol, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v13-vol-resolve")
def cmd_timeseries_v13_vol_resolve() -> None:
    """성숙한 V13-VOL 라이브 원점을 채점해 append-only 해상 원장에 남긴다 (판정 없음)."""
    from .timeseries_v13.resolve import resolve_live_timeseries_v13_vol

    result = _timeseries_exit(resolve_live_timeseries_v13_vol, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v13-vol-live-verdict")
def cmd_timeseries_v13_vol_live_verdict(
    draws: int = typer.Option(120, "--draws", help="y-block 귀무 추출 수 (holdout 과 동일 기본 120)"),
    as_json: bool = typer.Option(False, "--json", help="표 대신 JSON 전체를 출력"),
    as_of: str = typer.Option("", "--as-of", help="resolved_session 이 이 날짜 이하인 행만(재현용)"),
) -> None:
    """V13-VOL 라이브 전진 판정 **산술만** 인쇄한다 (읽기 전용 — 원장·포인터·계약 무수정, 강등 적용 없음).

    셀당 성숙 원점 60 미만이면 '표본 부족'만, 60 이상이면 계약 live_forward_gate 의 쌍대 손실차 CI90·
    y-block 귀무·degeneracy_guard·T7 집계를 그대로 계산한다. 결과 전에 만든 판정 코드다.
    V13-D14 보고 확장(로그점수·Murphy·두 반창 상수·RV 기계확정·체크포인트)은 인쇄 전용이다 —
    `--draws` 는 전체 표본 status 에만 걸리고 checkpoint 필드는 120 고정이다.
    """
    from .timeseries_v13.live_verdict import live_verdict, main_json, render_table

    result = _timeseries_exit(live_verdict, config.ROOT, draws=draws, as_of=as_of or None)
    typer.echo(main_json(result) if as_json else render_table(result))


@app.command("timeseries-v13-vol-apply-verdict")
def cmd_timeseries_v13_vol_apply_verdict(
    approval_receipt: str = typer.Option("", "--approval-receipt",
                                         help="approvals.jsonl 의 V13-D15 영수증 id (없으면 원장을 읽기 전에 거부)"),
    dry_run: bool = typer.Option(False, "--dry-run", help="계산만 하고 적용 원장에 쓰지 않는다"),
    verify_only: bool = typer.Option(False, "--verify-only",
                                     help="적용 원장 엄격 검증만(쓰기 0, 영수증 불필요) — 오류 있으면 종료코드 1"),
) -> None:
    """★ 원장 쓰기: 라이브 판정 체크포인트(성숙 60, 이후 +20)의 계약 산술을 계산해 적용 원장에 append 한다.

    사람이 대화형 세션에서 실행한다(워크플로·예약 작업·cron 에이전트 금지 — CI 환경변수면 거부). 표본은 해상 원장에
    처음 기록된 순서로 앞 k 개 — 늦게 돌려도 결과가 같다. 성숙이 체크포인트에 못 미치면 아무것도 쓰지 않는다(조기 적용 없음).
    강등은 영구이며 해제 경로가 없다. 참고 의견, 매매 신호 아님.
    """
    from .timeseries_v13.verdict_apply import apply_live_verdicts, verify_live_verdict_applications

    if verify_only:
        result = _timeseries_exit(verify_live_verdict_applications, config.ROOT)
        typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
        if not result["ok"]:
            raise typer.Exit(code=1)
        return
    result = _timeseries_exit(apply_live_verdicts, config.ROOT,
                              approval_receipt_id=approval_receipt, dry_run=dry_run)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v13-vol-holdout")
def cmd_timeseries_v13_vol_holdout(
    approval_receipt: str = typer.Option("", "--approval-receipt",
                                         help="approvals.jsonl 의 V13-D3 영수증 id (없으면 거부)"),
) -> None:
    """★ 비가역: V13-VOL 홀드아웃(2015-2018) 1회 채점. 승인 영수증 없이는 데이터를 읽기 전에 거부한다."""
    from .timeseries_v13.holdout import score_holdout

    result = _timeseries_exit(score_holdout, config.ROOT, approval_receipt_id=approval_receipt)
    typer.echo(json.dumps({
        "status": result["status"], "finalist_id": result["finalist_id"],
        "pass_cells": result["pass_cells"], "fail_cells": result["fail_cells"],
        "episode_thin_pass_cells": result["episode_thin_pass_cells"],
        "wiring_eligible_cells": result["wiring_eligible_cells"],
        "untestable_cells": result["untestable_cells"],
        "family_p_binomial": result["family_p_binomial"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v13-vol-verify")
def cmd_timeseries_v13_vol_verify() -> None:
    """V13-VOL 포인터·라이브 원장 체인·계수 핀·아카이브 재계산 대사를 검증한다."""
    from .timeseries_v13.pipeline import verify_timeseries_v13_vol
    from .timeseries_v13.resolve import verify_live_resolutions

    result = _timeseries_exit(verify_timeseries_v13_vol, config.ROOT)
    resolutions = _timeseries_exit(verify_live_resolutions, config.ROOT)
    result["resolutions"] = resolutions
    result["ok"] = bool(result["ok"] and resolutions["ok"])
    result["errors"] = list(result["errors"]) + list(resolutions["errors"])
    # V13-D15 적용 원장 — 이 verb 는 보호 라이브 워크플로의 commit 앞 단계다. 적용 원장 문제로 축적을 멈추지 않는다:
    # 결과는 싣고, 오류는 경고로만. 엄격 실패는 `timeseries-v13-vol-apply-verdict --verify-only` 와 verify.yml pytest.
    warnings = list(result.get("warnings") or [])
    try:
        from .timeseries_v13.verdict_apply import verify_live_verdict_applications
        applications = verify_live_verdict_applications(config.ROOT)
        result["verdict_applications"] = applications
        warnings += [f"verdict_applications: {e}" for e in applications["errors"]]
        warnings += [f"verdict_applications: {w}" for w in applications["warnings"]]
    except Exception as exc:  # noqa: BLE001 — 축적 경로 보호
        result["verdict_applications"] = {"ok": None, "error": f"{type(exc).__name__}: {exc}"}
        warnings.append(f"verdict_applications: check failed — {type(exc).__name__}: {exc}")
    result["warnings"] = warnings
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


# ── U5: V15-VOL 섀도 verb 4개 (참고 의견, 매매 신호 아님 — verdict 는 수동·인쇄 전용) ──────────────
@app.command("timeseries-v15-vol-shadow")
def cmd_timeseries_v15_vol_shadow() -> None:
    """V15-VOL 섀도: V13 라이브 원장 행에서 3팔(R1·R2·R3)을 동결 상수로 유도해 append-only 원장에 기록한다 (표시 없음)."""
    from .timeseries_v15_vol.shadow import publish_shadow_v15_vol

    result = _timeseries_exit(publish_shadow_v15_vol, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v15-vol-resolve")
def cmd_timeseries_v15_vol_resolve() -> None:
    """V15-VOL 섀도 행을 V13 해상 라벨(XNAS 세션 가드)로 채점해 append-only 해상 원장에 남긴다 (판정 없음)."""
    from .timeseries_v15_vol.resolve import resolve_shadow_v15_vol

    result = _timeseries_exit(resolve_shadow_v15_vol, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v15-vol-verify")
def cmd_timeseries_v15_vol_verify() -> None:
    """V15-VOL 계약·상수 핀·판정 코드 핀·원장 해시·V13 행 재계산·완전성·라벨 동일성·무장행을 검증한다."""
    from .timeseries_v15_vol.resolve import verify_shadow_resolutions_v15_vol
    from .timeseries_v15_vol.shadow import verify_shadow_v15_vol

    result = _timeseries_exit(verify_shadow_v15_vol, config.ROOT)
    resolutions = _timeseries_exit(verify_shadow_resolutions_v15_vol, config.ROOT)
    result["resolutions"] = resolutions
    result["ok"] = bool(result["ok"] and resolutions["ok"])
    result["errors"] = list(result["errors"]) + list(resolutions["errors"])
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("timeseries-v15-vol-verdict")
def cmd_timeseries_v15_vol_verdict(
    draws: int = typer.Option(120, "--draws", help="블록 부호반전 귀무 추출 수 (계약 기본 120)"),
    as_json: bool = typer.Option(False, "--json", help="표 대신 JSON 전체를 출력"),
) -> None:
    """V15-VOL 섀도 판정 **산술만** 인쇄한다 (읽기 전용 — 쓰기 0, 승격·표시 적용 없음, 참고 의견)."""
    from .timeseries_v15_vol.verdict import main_json, render_table, shadow_verdict

    result = _timeseries_exit(shadow_verdict, config.ROOT, draws=draws)
    typer.echo(main_json(result) if as_json else render_table(result))


@app.command("timeseries-v2-preflight")
def cmd_timeseries_v2_preflight(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
) -> None:
    """봉인 구간을 열지 않는 Ralph용 제한 계산 백테스트를 실행한다."""
    from .timeseries_v2.pipeline import quick_backtest_timeseries_v2

    result = _timeseries_exit(
        quick_backtest_timeseries_v2, config.ROOT, knowledge_cutoff=knowledge_cutoff,
    )
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("timeseries-v2-resolve")
def cmd_timeseries_v2_resolve(
    knowledge_cutoff: str | None = typer.Option(None, "--knowledge-cutoff"),
) -> None:
    """성숙한 V2 shadow 예측을 실제 NASDAQ 결과로 append-only 해소한다."""
    from .timeseries_v2.pipeline import resolve_timeseries_v2

    result = _timeseries_exit(
        resolve_timeseries_v2, config.ROOT, knowledge_cutoff=knowledge_cutoff,
    )
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v2-workbook")
def cmd_timeseries_v2_workbook() -> None:
    """V2 정본과 모델·봉인·Ralph 계보를 8-sheet 검토본으로 생성한다."""
    from .timeseries_v2.workbook import export_timeseries_v2_workbook

    path, summary = _timeseries_exit(export_timeseries_v2_workbook, config.ROOT)
    typer.echo(json.dumps({
        "path": path.relative_to(config.ROOT).as_posix(), **summary,
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v3-backtest")
def cmd_timeseries_v3_backtest(
    sample_count: int | None = typer.Option(
        None, "--sample-count", min=200,
        help="Research diagnostics only; omitted uses the frozen contract count.",
    ),
    bootstrap_iterations: int = typer.Option(
        1000, "--bootstrap-iterations", min=100, max=10000,
    ),
) -> None:
    """Run the fixed-comparator V3 pseudo-OOS research evaluation."""
    from .timeseries_v3.pipeline import run_research_backtest

    result = _timeseries_exit(
        run_research_backtest, config.ROOT,
        sample_count=sample_count, bootstrap_iterations=bootstrap_iterations,
    )
    typer.echo(json.dumps({
        "run_id": result["run_id"],
        "gate_pass": result["research_gate"]["pass"],
        "reasons": result["research_gate"]["reasons"],
        "origin_count": result["origin_count"],
        "customer_numbers_visible": False,
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v3-forecast")
def cmd_timeseries_v3_forecast() -> None:
    """Append a non-public V3 validation forecast without changing customer UI."""
    from .timeseries_v3.pipeline import build_latest_shadow

    result = _timeseries_exit(build_latest_shadow, config.ROOT)
    typer.echo(json.dumps({
        "forecast_id": result["forecast"]["forecast_id"],
        "display_state": result["latest"]["display_state"],
        "research_gate_pass": result["forecast"]["research_gate_pass"],
        "customer_numbers_visible": result["latest"]["customer_numbers_visible"],
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v3-verify")
def cmd_timeseries_v3_verify() -> None:
    """Verify V2 immutability and V3 fail-closed publication controls."""
    from .timeseries_v3.pipeline import verify_v3

    result = _timeseries_exit(verify_v3, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("timeseries-v3-workbook")
def cmd_timeseries_v3_workbook() -> None:
    """Export the deterministic eight-sheet V3 audit workbook."""
    from .timeseries_v3.workbook import export_timeseries_v3_workbook

    path, summary = _timeseries_exit(export_timeseries_v3_workbook, config.ROOT)
    typer.echo(json.dumps({
        "path": path.relative_to(config.ROOT).as_posix(), **summary,
    }, ensure_ascii=False, indent=2))


def _v4_retrying_fetcher(fetch_once, *, attempts: int = 3, sleep=None):
    """Wrap the sealed V4 fetcher with bounded retries on transport errors.

    The V4 model code is hash-bound by its run record, so the operational
    concern lives here at the CLI boundary: a single upstream read timeout
    (2026-08-29 schedule run: fred_nasdaq100 "The read operation timed out")
    must not fail the whole fail-closed weekly collection.  An HTTP error
    status is a definitive upstream answer and is never retried; retries never
    change what is stored — the payload is still receipted exactly once.
    """
    import http.client
    import time as time_module
    import urllib.error

    if sleep is None:
        sleep = time_module.sleep
    transient = (TimeoutError, ConnectionError, http.client.HTTPException, urllib.error.URLError)

    def fetch(url: str):
        for attempt in range(1, attempts + 1):
            try:
                return fetch_once(url)
            except urllib.error.HTTPError:
                raise
            except transient:
                if attempt == attempts:
                    raise
                sleep(min(30.0, 2.0 * 2 ** (attempt - 1)))
        raise RuntimeError("unreachable: attempts >= 1")  # pragma: no cover

    return fetch


@app.command("timeseries-v4-collect")
def cmd_timeseries_v4_collect(
    volume_start_year: int = typer.Option(2009, "--volume-start-year", min=2009),
) -> None:
    """Collect the V4 official/public market and expectation archives raw-first."""
    from .timeseries_v4.source_store import _fetch, export_v4_parquet
    from .timeseries_v4_official_transport import collect_v4_official

    result = _timeseries_exit(
        collect_v4_official, config.ROOT, volume_start_year=volume_start_year,
        fetcher=_v4_retrying_fetcher(_fetch),
    )
    if result.get("ok"):
        result["parquet"] = _timeseries_exit(export_v4_parquet, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result.get("ok"):
        raise typer.Exit(code=1)


@app.command("timeseries-v4-verify-sources")
def cmd_timeseries_v4_verify_sources() -> None:
    """Verify every V4 receipt, raw blob and append-only observation link."""
    from .timeseries_v4.source_store import verify_v4_source_store

    result = _timeseries_exit(verify_v4_source_store, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result.get("ok"):
        raise typer.Exit(code=1)


@app.command("timeseries-v4-backtest")
def cmd_timeseries_v4_backtest(
    bootstrap_iterations: int = typer.Option(1000, "--bootstrap-iterations", min=100),
) -> None:
    """Run the exact predecessor replay and V4 PIT distributional Gate."""
    from .timeseries_v4.pipeline import run_v4_backtest

    result = _timeseries_exit(
        run_v4_backtest, config.ROOT, bootstrap_iterations=bootstrap_iterations,
    )
    typer.echo(json.dumps({
        "run_id": result["run_id"],
        "status": result["status"],
        "research_gate": result["research_gate"],
        "customer_numbers_visible": False,
    }, ensure_ascii=False, indent=2))


@app.command("timeseries-v4-verify")
def cmd_timeseries_v4_verify() -> None:
    """Verify V4 hashes, lineage, predecessor identity and fail-closed state."""
    from .timeseries_v4.pipeline import verify_v4_run

    result = _timeseries_exit(verify_v4_run, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result.get("ok"):
        raise typer.Exit(code=1)


@app.command("timeseries-v5-collect")
def cmd_timeseries_v5_collect(
    source: list[str] | None = typer.Option(None, "--source"),
) -> None:
    """Collect registered V5 public sources raw-first into the private store."""
    from .timeseries_v5.pipeline import collect_v5
    result = _timeseries_exit(collect_v5, config.ROOT, source_ids=source)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command("timeseries-v5-init")
def cmd_timeseries_v5_init() -> None:
    """Freeze the V1-V4, Scenario and official-ledger protection baseline."""
    from .timeseries_v5.pipeline import initialize_v5
    typer.echo(json.dumps(_timeseries_exit(initialize_v5, config.ROOT), ensure_ascii=False, indent=2))


@app.command("timeseries-v5-materialize")
def cmd_timeseries_v5_materialize() -> None:
    """Build the PIT Parquet read model from append-only observations."""
    from .timeseries_v5.pipeline import materialize_v5
    typer.echo(json.dumps(_timeseries_exit(materialize_v5, config.ROOT), ensure_ascii=False, indent=2))


@app.command("timeseries-v5-reconcile")
def cmd_timeseries_v5_reconcile() -> None:
    """Append registered V5 availability-time normalization corrections."""
    from .timeseries_v5.pipeline import reconcile_availability_v5
    typer.echo(json.dumps(_timeseries_exit(reconcile_availability_v5, config.ROOT), ensure_ascii=False, indent=2))


@app.command("timeseries-v5-mature-labels")
def cmd_timeseries_v5_mature_labels() -> None:
    """Append matured direct 1/5/21/63-session NASDAQ labels."""
    from .timeseries_v5.pipeline import mature_labels_v5
    typer.echo(json.dumps(_timeseries_exit(mature_labels_v5, config.ROOT), ensure_ascii=False, indent=2))


@app.command("timeseries-v5-train")
def cmd_timeseries_v5_train() -> None:
    """Verify and freeze the preregistered V5 experiment bundle."""
    from .timeseries_v5.pipeline import train_v5
    typer.echo(json.dumps(_timeseries_exit(train_v5, config.ROOT), ensure_ascii=False, indent=2))


@app.command("timeseries-v5-backtest")
def cmd_timeseries_v5_backtest(
    sample_count: int = typer.Option(4000, "--sample-count", min=500),
    bootstrap_iterations: int | None = typer.Option(None, "--bootstrap-iterations", min=100),
) -> None:
    """Run the fixed-comparator direct-distribution research Gate."""
    from .timeseries_v5.pipeline import backtest_v5
    result = _timeseries_exit(backtest_v5, config.ROOT, sample_count=sample_count, bootstrap_iterations=bootstrap_iterations)
    typer.echo(json.dumps({"run_id": result["run_id"], "research_gate": result["research_gate"], "origin_count": result["origin_count"]}, ensure_ascii=False, indent=2))


@app.command("timeseries-v5-gate")
def cmd_timeseries_v5_gate() -> None:
    """Report the research and operational publication decisions."""
    from .timeseries_v5.pipeline import gate_v5
    typer.echo(json.dumps(_timeseries_exit(gate_v5, config.ROOT), ensure_ascii=False, indent=2))


@app.command("timeseries-v5-forecast")
def cmd_timeseries_v5_forecast() -> None:
    """Publish V5 research numbers only when both gates pass."""
    from .timeseries_v5.pipeline import forecast_v5
    typer.echo(json.dumps(_timeseries_exit(forecast_v5, config.ROOT), ensure_ascii=False, indent=2))


@app.command("timeseries-v5-resolve")
def cmd_timeseries_v5_resolve() -> None:
    """Append mature V5 forecast outcomes."""
    from .timeseries_v5.pipeline import resolve_v5
    typer.echo(json.dumps(_timeseries_exit(resolve_v5, config.ROOT), ensure_ascii=False, indent=2))


@app.command("timeseries-v5-verify")
def cmd_timeseries_v5_verify() -> None:
    """Verify V5 hashes, lineage, gates and protected isolation."""
    from .timeseries_v5.pipeline import verify_v5
    result = _timeseries_exit(verify_v5, config.ROOT)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result.get("ok"):
        raise typer.Exit(code=1)


@app.command("timeseries-v5-workbook")
def cmd_timeseries_v5_workbook() -> None:
    """Export the eight-sheet V5 audit workbook."""
    from .timeseries_v5.workbook import export_timeseries_v5_workbook
    path, result = _timeseries_exit(export_timeseries_v5_workbook, config.ROOT)
    typer.echo(json.dumps({"path": path.relative_to(config.ROOT).as_posix(), **result}, ensure_ascii=False, indent=2))


@app.command("audit-ledgers")
def cmd_audit_ledgers(
    check: bool = typer.Option(False, "--check", help="Do not rewrite baseline/report files"),
) -> None:
    """Audit every registered append/archive ledger for growth and integrity."""
    from .ledger_audit import audit_ledgers, has_violations

    report = audit_ledgers(config.ROOT, write=not check)
    summary = report["summary"]
    typer.echo(
        "ledger audit: "
        f"accumulating={summary['accumulating']} stalled={summary['stalled']} "
        f"inactive={summary['inactive']} violation={summary['violation']} "
        f"planned={summary['planned']}"
    )
    if has_violations(report):
        raise typer.Exit(code=1)


@app.command("export-research-pack")
def cmd_export_research_pack(
    month: str | None = typer.Option(None, "--month", help="Pack month in YYYY-MM"),
) -> None:
    """Export registered ledgers to an immutable monthly Parquet research pack."""
    from .research_pack import ResearchPackError, export_research_pack

    try:
        path = export_research_pack(config.ROOT, month)
    except ResearchPackError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"research pack: {path.relative_to(config.ROOT)}")


def _conn(root: Path):
    return ingest.connect(root / "db" / "index.db")


def _sync_or_exit(conn, root: Path) -> None:
    report = ingest.sync(conn, root, strict=True)
    if not report.ok:
        typer.echo(report.summary(), err=True)
        raise typer.Exit(code=1)


@app.command("provider-guard")
def cmd_provider_guard() -> None:
    """CI-safe check that official provider config has an exact human approval."""
    from .provider_governance import assert_official_provider_allowed

    snapshot = (
        config.OPENAI_OFFICIAL_MODEL
        if config.OFFICIAL_LLM_PROVIDER == "openai"
        else config.REASONING_MODEL
    )
    try:
        assert_official_provider_allowed(
            config.ROOT, config.OFFICIAL_LLM_PROVIDER, snapshot
        )
    except (PermissionError, ValueError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(f"official provider approved: {config.OFFICIAL_LLM_PROVIDER}:{snapshot}")


@app.command("openai-smoke")
def cmd_openai_smoke(
    model: str | None = typer.Option(
        None, "--model", help="승인된 OpenAI tier/snapshot (기본: 환경 설정)"
    ),
) -> None:
    """최소 유료 호출로 OpenAI 키·모델·비용 원장 연결을 검증한다."""
    from .llm import PipelineBudget
    from .llm_provider import OpenAIResponsesProvider
    from .provider_governance import assert_official_provider_allowed

    root = config.ROOT
    selected = (model or config.OPENAI_OFFICIAL_MODEL).strip()
    if not selected:
        typer.echo("AI_FC_OPENAI_OFFICIAL_MODEL 또는 --model이 필요합니다.", err=True)
        raise typer.Exit(code=2)
    try:
        assert_official_provider_allowed(root, "openai", selected)
    except (PermissionError, ValueError) as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc

    conn = _conn(root)
    _sync_or_exit(conn, root)
    now = datetime.now(ZoneInfo(config.TZ_NAME))
    provider_spend = queries.month_cost(conn, now.year, now.month, "openai")
    if provider_spend >= config.OPENAI_MONTHLY_BUDGET:
        typer.echo(
            f"OpenAI 월 예산 초과: ${provider_spend:.2f} >= "
            f"${config.OPENAI_MONTHLY_BUDGET:.2f}",
            err=True,
        )
        raise typer.Exit(code=1)

    provider = OpenAIResponsesProvider(model=selected, role="official")
    _text, usage = provider.smoke(PipelineBudget(limit_usd=0.10))
    queries.log_cost(
        conn,
        "_system",
        "smoke",
        selected,
        usage.input_tokens,
        usage.output_tokens,
        usage.cost_usd,
        provider="openai",
        snapshot=selected,
        request_id=usage.request_id,
        cached_input_tokens=usage.cached_input_tokens,
        web_search_calls=usage.web_search_calls,
        ledger_path=root / "calibration" / "cost_log.csv",
    )
    typer.echo(
        f"OpenAI 연결 정상 · model={selected} · "
        f"tokens={usage.input_tokens}+{usage.output_tokens} · "
        f"estimated_cost=${usage.cost_usd:.6f}"
    )


@app.command("security-check")
def cmd_security_check() -> None:
    """Fail CI when a source artifact resembles a committed API credential."""
    from .security_audit import scan

    findings = scan(config.ROOT)
    if findings:
        typer.echo("secret-like values found:\n" + "\n".join(findings), err=True)
        raise typer.Exit(code=1)
    typer.echo("secret pattern scan clean")


@app.command("scenario")
def cmd_scenario(
    asof: str | None = typer.Option(
        None, "--asof", help="이 날짜까지의 마지막 확정 일봉으로 생성 (YYYY-MM-DD)"),
    force: bool = typer.Option(
        False, "--force", help="같은 시장 기준일이어도 스냅샷을 다시 생성"),
) -> None:
    """NASDAQ 시장 맵 시나리오를 공개 확정 일봉에서 재생성한다."""
    try:
        cutoff = date.fromisoformat(asof) if asof else None
    except ValueError as exc:
        raise typer.BadParameter("--asof는 YYYY-MM-DD 형식이어야 합니다.") from exc
    path, payload, changed = refresh_scenario(config.ROOT, asof=cutoff, force=force)
    state = "갱신" if changed else "변경 없음"
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} · 시장 기준 {payload['asof']} · "
        f"S1/S2/S3 {payload['paths']['S1']['prob']}/"
        f"{payload['paths']['S2']['prob']}/{payload['paths']['S3']['prob']}%"
    )


@app.command("scenario-structure")
def cmd_scenario_structure() -> None:
    """기존 분포를 재모의하지 않고 DB 조건부 연도별 구조 경로를 추가한다."""
    from .scenario import upgrade_scenario_structure

    path, payload, changed = upgrade_scenario_structure(config.ROOT)
    state = "갱신" if changed else "변경 없음"
    years = payload["structural_forecast"]["years"]
    diagnostics = ", ".join(
        f"{row['year']} S1 {row['path_diagnostics']['S1']['max_drawdown_pct']}%"
        for row in years
    )
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} · 시장 기준 {payload['asof']} · "
        f"DB 구조 경로 {diagnostics}"
    )


@app.command("scenario-daily-flow-build")
def cmd_scenario_daily_flow_build() -> None:
    """Build an immutable daily display derivative from the committed snapshot."""
    from .scenario_daily_flow import DailyFlowError
    from .scenario_daily_flow_artifact import build_artifact

    try:
        path, payload, changed = build_artifact(config.ROOT)
    except (DailyFlowError, OSError, KeyError, TypeError, ValueError) as exc:
        typer.echo(f"Daily scenario flow build blocked: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(
        f"{'updated' if changed else 'content no-op'}: {path.relative_to(config.ROOT)} | "
        f"artifact={payload['artifact_id']} | source={payload['source_snapshot_id']} | "
        f"through={payload['calendar_end']} | DISPLAY DERIVATIVE - NOT A MODEL PROMOTION"
    )


@app.command("scenario-daily-flow-verify")
def cmd_scenario_daily_flow_verify(
    path: Path | None = typer.Option(None, "--path", help="Daily flow archive or latest reference to verify"),
    replay: bool = typer.Option(True, "--replay/--no-replay", help="Exactly reproduce the deterministic derivative"),
) -> None:
    """Verify same-input shadow checks, source binding and daily-path replay."""
    from .scenario_daily_flow_artifact import verify_artifact

    if path is not None and not path.is_absolute():
        path = config.ROOT / path
    result = verify_artifact(config.ROOT, path, replay=replay)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("scenario-v5-build")
def cmd_scenario_v5_build(
    force: bool = typer.Option(False, "--force", help="Rewrite even when inputs are unchanged"),
) -> None:
    """Build the additive Evidence-Conditioned Scenario V5 research candidate."""
    from .scenario_v5.artifact import ScenarioV5Error, build_candidate
    from .scenario_v5.audit import build_reports, capture_protected_baseline

    capture_protected_baseline(config.ROOT)
    try:
        path, payload, changed = build_candidate(config.ROOT, force=force)
        build_reports(config.ROOT)
    except (ScenarioV5Error, FileNotFoundError, KeyError, TypeError, ValueError) as exc:
        typer.echo(f"Scenario V5 build blocked: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    state = "updated" if changed else "no-op"
    scenarios = payload["conditional_distribution"]["scenarios"]
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} | "
        f"S1/S2/S3={scenarios['S1']['probability']:.4f}/"
        f"{scenarios['S2']['probability']:.4f}/{scenarios['S3']['probability']:.4f} | "
        f"ESS={payload['posterior_diagnostics']['effective_sample_size']:.1f} | "
        "RESEARCH CANDIDATE - NOT OFFICIAL - NOT CHAMPION"
    )


@app.command("scenario-v5-verify")
def cmd_scenario_v5_verify(
    path: Path | None = typer.Option(None, "--path", help="Candidate JSON to verify"),
) -> None:
    """Verify V5 schema, probability, provenance, and source-snapshot integrity."""
    from .scenario_v5.artifact import verify_candidate

    result = verify_candidate(config.ROOT, path)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("scenario-v5-1-build")
def cmd_scenario_v5_1_build(
    force: bool = typer.Option(False, "--force", help="Rewrite even when model content is unchanged"),
) -> None:
    """Build the additive, fail-closed Scenario V5.1 research candidate."""
    from .scenario_v5.hardening import ScenarioV51Error, build_candidate_v5_1

    try:
        path, payload, changed = build_candidate_v5_1(config.ROOT, force=force)
    except (ScenarioV51Error, FileNotFoundError, KeyError, TypeError, ValueError) as exc:
        typer.echo(f"Scenario V5.1 build blocked: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    state = "updated" if changed else "model-content no-op"
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} | "
        f"model={payload['model_content_sha256']} | "
        f"receipt={payload['build_receipt_sha256']} | "
        "RESEARCH CANDIDATE - NOT OFFICIAL"
    )


@app.command("scenario-v5-1-verify")
def cmd_scenario_v5_1_verify(
    path: Path | None = typer.Option(None, "--path", help="Candidate JSON to verify"),
) -> None:
    """Verify V5.1 schema, replay, source hashes, and circularity gates."""
    from .scenario_v5.hardening import verify_candidate_v5_1

    result = verify_candidate_v5_1(config.ROOT, path)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("scenario-v5-2-build")
def cmd_scenario_v5_2_build(
    force: bool = typer.Option(False, "--force", help="Rewrite even when model content is unchanged"),
) -> None:
    """Build the macro-actualized historical-shape research candidate."""
    from .scenario_v5_2 import build_candidate
    from .scenario_v5_2.engine import ScenarioV52Error

    try:
        path, payload, changed = build_candidate(config.ROOT, force=force)
    except (ScenarioV52Error, FileNotFoundError, KeyError, TypeError, ValueError) as exc:
        typer.echo(f"Scenario V5.2 build blocked: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    state = "updated" if changed else "model-content no-op"
    probabilities = payload["ablations"]["full_evidence"]["probabilities"]
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} | "
        f"model={payload['model_content_sha256']} | "
        f"P(-10% touch)={probabilities['first_touch_minus_10_by_october_end']:.4f} | "
        "RESEARCH CANDIDATE - NOT OFFICIAL - NOT CHAMPION"
    )


@app.command("scenario-v5-2-verify")
def cmd_scenario_v5_2_verify(
    path: Path | None = typer.Option(None, "--path", help="Candidate JSON to verify"),
    replay: bool = typer.Option(True, "--replay/--no-replay", help="Regenerate deterministic model output"),
) -> None:
    """Verify V5.2 PIT, replay, probability, circularity, and display gates."""
    from .scenario_v5_2 import verify_candidate

    result = verify_candidate(config.ROOT, path, replay=replay)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if not result["ok"]:
        raise typer.Exit(code=1)


@app.command("scenario-v5-2-learn-event")
def cmd_scenario_v5_2_learn_event(
    input_path: Path = typer.Option(..., "--input", help="Normalized event JSON"),
) -> None:
    """Append one PIT-safe macro event, rebuild V5.2, and refresh both dashboards."""
    from . import dashboard as dash
    from .scenario_v5_2.event_learning import EventLearningError, learn_event

    resolved = input_path if input_path.is_absolute() else config.ROOT / input_path
    try:
        receipt = learn_event(config.ROOT, resolved)
        conn = _conn(config.ROOT)
        try:
            dashboard_path = dash.write_dashboard(conn, config.ROOT)
        finally:
            conn.close()
    except (EventLearningError, FileNotFoundError, KeyError, TypeError, ValueError) as exc:
        typer.echo(f"Scenario V5.2 event learning blocked: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    receipt["repository_dashboard_path"] = dashboard_path.relative_to(config.ROOT).as_posix()
    typer.echo(json.dumps(receipt, ensure_ascii=False, indent=2))


@app.command("scenario-v5-backtest")
def cmd_scenario_v5_backtest() -> None:
    """Materialize the PIT-safe rolling-origin framework without fabricated scores."""
    from .scenario_v5.audit import rolling_origin_framework

    path = rolling_origin_framework(config.ROOT)
    typer.echo(
        f"framework only: {path.relative_to(config.ROOT)} | "
        "promotion blocked pending approved PIT rolling origins"
    )


@app.command("scenario-v5-report-views")
def cmd_scenario_v5_report_views() -> None:
    """Print every V5 evidence view and its numerical-use decision."""
    from .scenario_v5.audit import report_views

    payload = report_views(config.ROOT)
    typer.echo(json.dumps(payload, ensure_ascii=False, indent=2))
    if payload["status"] != "ok":
        raise typer.Exit(code=1)


@app.command("scenario-v4-shadow")
def cmd_scenario_v4_shadow() -> None:
    """Build the RCFHS-SB v1 candidate as a shadow artifact only."""
    from .scenario_v4_shadow import refresh_shadow

    path, payload, changed = refresh_shadow(config.ROOT)
    state = "updated" if changed else "unchanged"
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} · source "
        f"{payload.get('source_snapshot_id')} · promotion {payload['promotion_state']}"
    )


@app.command("cross-asset")
def cmd_cross_asset(
    asof: str | None = typer.Option(
        None, "--asof", help="이 날짜까지의 마지막 공통 확정 일봉 (YYYY-MM-DD)"),
    force: bool = typer.Option(
        False, "--force", help="같은 시장 기준일이어도 스냅샷을 다시 생성"),
) -> None:
    """닷컴기 실측축과 BTC 반사실 민감도를 공개 가격에서 재생성한다."""
    from .cross_asset import refresh_cross_asset

    try:
        cutoff = date.fromisoformat(asof) if asof else None
    except ValueError as exc:
        raise typer.BadParameter("--asof는 YYYY-MM-DD 형식이어야 합니다.") from exc
    path, payload, changed = refresh_cross_asset(
        config.ROOT, asof=cutoff, force=force)
    state = "갱신" if changed else "변경 없음"
    metrics = payload["diagnostics"]["corr_60d"]
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} · 공통 시장 기준 {payload['asof']} · "
        f"60일 corr BTC/NDX {metrics['bitcoin_nasdaq']} · O/NDX "
        f"{metrics['realty_income_nasdaq']}"
    )


@app.command("o-entry-cohort")
def cmd_o_entry_cohort(
    asof: str | None = typer.Option(
        None, "--asof", help="이 날짜까지 완결된 O cohort만 산출 (YYYY-MM-DD)"),
) -> None:
    """사전 등록된 Realty Income 월별 진입 cohort를 PIT 규칙으로 재생성한다."""
    from .o_entry_cohort import refresh_cohort

    try:
        cutoff = date.fromisoformat(asof) if asof else None
    except ValueError as exc:
        raise typer.BadParameter("--asof는 YYYY-MM-DD 형식이어야 합니다.") from exc
    path, payload, changed = refresh_cohort(config.ROOT, asof=cutoff)
    state = "갱신" if changed else "변경 없음"
    main = [row for row in payload["summary"]
            if row["sample"] == "dotcom_1998_2005" and row["cohort"] == "all_months"
            and row["horizon_months"] == 12 and row["basis"] == "total_return_proxy"]
    n = main[0]["n"] if main else 0
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} · 기준 {payload['asof']} · "
        f"1998–2005 12개월 총수익 cohort n={n} · entry-state 규칙 없음"
    )


@app.command("cross-asset-horizon")
def cmd_cross_asset_horizon() -> None:
    """감사된 최신 입력을 고정한 채 교차자산 조건부 지평만 5년으로 승격한다."""
    from .cross_asset import upgrade_cross_asset_horizon

    path, payload, changed = upgrade_cross_asset_horizon(config.ROOT)
    state = "갱신" if changed else "변경 없음"
    source = payload["forecast"].get("source_snapshot_id") or "현재 스냅샷"
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} · 시장 기준 {payload['asof']} · "
        f"M0-M{payload['forecast']['horizon_months']} · 측정 입력 {source} 고정"
    )


@app.command("market-extensions")
def cmd_market_extensions(
    asof: str | None = typer.Option(
        None, "--asof", help="이 날짜까지의 마지막 확정 주간으로 생성 (YYYY-MM-DD)"),
) -> None:
    """사전등록 Scenario Tracker와 reference-only 유동성 지도를 갱신한다."""
    from .market_extensions import refresh_market_extensions

    try:
        cutoff = date.fromisoformat(asof) if asof else None
    except ValueError as exc:
        raise typer.BadParameter("--asof는 YYYY-MM-DD 형식이어야 합니다.") from exc
    result = refresh_market_extensions(config.ROOT, asof=cutoff)
    tracker = result["tracker"]
    liquidity = result["liquidity"]
    typer.echo(
        f"시장 확장 기준 {tracker['asof']} · tracker "
        f"{tracker['summary']['available']}/{tracker['summary']['total']} 신호 · "
        f"liquidity zone {liquidity['zone']} · probability=표시 안 함"
    )
    if result.get("liquidity_history_error"):
        # 주간 스냅샷은 이미 기록됐다. 화면용 장기 이력만 실패했음을 실패로 남긴다.
        typer.echo(f"[실패] 유동성 장기 이력(2019~): {result['liquidity_history_error']}", err=True)
        raise typer.Exit(code=1)
    typer.echo(
        f"유동성 장기 이력 {'갱신' if result.get('liquidity_history_changed') else '이미 최신'}"
    )


@app.command("signals")
def cmd_signals(
    skip_vix: bool = typer.Option(False, "--skip-vix", help="VIX 갱신 건너뜀"),
    skip_fear_greed: bool = typer.Option(False, "--skip-fear-greed", help="공포탐욕 갱신 건너뜀"),
    skip_nasdaq: bool = typer.Option(False, "--skip-nasdaq", help="NASDAQ 최신 종가 갱신 건너뜀"),
) -> None:
    """시장 심리 표시 표면(VIX · 공포탐욕 · NASDAQ 최신 종가)을 갱신한다.

    **둘 다 표시 전용이다.** 확률이 아니고 어떤 예측·시나리오·base rate 와도
    산술 결합하지 않는다. 한쪽이 실패해도 다른 쪽은 갱신한다 — 하나의 원천 장애가
    화면 전체를 비우게 두지 않는다. 실패는 종료코드 1 로 남긴다.
    """
    from .fear_greed import append_reading, read_now, write_latest
    from .market_quotes import refresh_nasdaq
    from .market_session import is_regular_session_open
    from .vix_surface import refresh as refresh_vix

    root = config.ROOT
    now_utc = datetime.now(timezone.utc)
    today = now_utc.astimezone(ZoneInfo(config.TZ_NAME)).date()
    failures: list[str] = []

    if not skip_vix:
        try:
            vix = refresh_vix(root, today=today, now=now_utc)
            typer.echo(
                f"VIX {vix['level']} ({vix['band_label']}) · {vix['observed_date']} · "
                f"하드룰 25 까지 {vix['hard_rule']['distance']:+.2f}")
        except Exception as exc:  # noqa: BLE001 — 원천 장애가 다른 표면을 비우지 않게
            failures.append(f"vix: {type(exc).__name__}: {exc}")
            typer.echo(f"[실패] VIX 갱신: {exc}", err=True)

    if not skip_nasdaq:
        try:
            quote = refresh_nasdaq(root, now=now_utc)
            typer.echo(f"NASDAQ {quote['close']:,.2f} · {quote['session_date']} 종가 · "
                       f"{quote.get('source')}")
        except Exception as exc:  # noqa: BLE001 — 원천 장애가 다른 표면을 비우지 않게
            failures.append(f"nasdaq: {type(exc).__name__}: {exc}")
            typer.echo(f"[실패] NASDAQ 최신 종가: {exc}", err=True)

    if not skip_fear_greed and is_regular_session_open(now_utc, root=root):
        # 장중 값은 그날(KST)의 값으로 잠그지 않는다 — 원장은 하루 첫 값이 이긴다.
        typer.echo("공포탐욕 건너뜀 — 미국 정규장 중(09:30~16:15 ET)에는 기록하지 않습니다")
    elif not skip_fear_greed:
        try:
            reading = read_now(today=today)
            appended = append_reading(root, reading)
            write_latest(root, today=today)
            typer.echo(
                f"공포탐욕 {reading.value} ({reading.band_label}) · "
                f"{reading.observed_date} · {'원장 추가' if appended else '이미 기록됨'}")
        except Exception as exc:  # noqa: BLE001 — 원천 장애가 다른 표면을 비우지 않게
            failures.append(f"fear_greed: {type(exc).__name__}: {exc}")
            typer.echo(f"[실패] 공포탐욕 갱신: {exc}", err=True)

    if failures:
        typer.echo("표시 표면 갱신 실패 — 마지막 값을 재사용하지 않습니다:", err=True)
        for item in failures:
            typer.echo(f"  - {item}", err=True)
        raise typer.Exit(code=1)


@app.command("fear-greed-components-refresh")
def cmd_fear_greed_components_refresh() -> None:
    """무료 공개 API의 구성요소 7종을 수집·검증한다(표시 전용)."""
    from .fear_greed_components import refresh

    pointer = refresh(config.ROOT)
    typer.echo(f"구성요소 7종 · {pointer['source_as_of']} · {pointer['snapshot_id']}")


@app.command("wait-for-close")
def cmd_wait_for_close(
    deadline_utc: str = typer.Option("23:00", "--deadline-utc", help="이 시각(UTC)까지만 기다린다"),
    interval: int = typer.Option(300, "--interval", help="원천 재확인 간격(초)"),
    max_wait_minutes: int = typer.Option(330, "--max-wait-minutes", help="최대 대기(분)"),
) -> None:
    """아침 8시 최신성 규칙 — 미국 세션 종가가 원천(Cboe 지연 시세·Nasdaq 시세)에 실릴 때까지 대기.

    이미 세 표면이 그 세션을 싣고 있으면 곧바로 끝내고 GITHUB_OUTPUT 에
    already_recorded=true 를 남긴다(다음 단계가 건너뛴다). 마감을 넘기면 있는 값으로
    진행한다 — 종료코드는 언제나 0 이다.
    """
    from .market_quotes import wait_for_close

    result = wait_for_close(config.ROOT, deadline_utc=deadline_utc, interval=interval,
                            max_wait_minutes=max_wait_minutes, log=typer.echo)
    typer.echo(f"대상 세션 {result['target']} — {result['status']}")
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as handle:
            recorded = "true" if result["status"] == "already_recorded" else "false"
            handle.write(f"already_recorded={recorded}\n")
            handle.write(f"wait_status={result['status']}\n")


@app.command("freshness-check")
def cmd_freshness_check() -> None:
    """아침 8시 최신성 규칙 — 공포·탐욕 · VIX · NASDAQ 이 마지막 마감 세션을 싣는지 검사.

    결과는 data/market_quotes/freshness_status.json 에 쓰고 화면이 '지연' 칩으로 드러낸다.
    위반이어도 종료코드는 0 이다 — 갱신 작업을 실패로 멈추지 않고 상태를 커밋한다.
    """
    from .market_quotes import write_freshness_status

    status = write_freshness_status(config.ROOT)
    marks = " · ".join(f"{key} {item['session'] or '없음'} {'OK' if item['ok'] else '지연'}"
                       for key, item in status["items"].items())
    typer.echo(f"기대 세션 {status['expected_session']} — {marks}")
    if not status["all_ok"]:
        typer.echo("[지연] 최신 마감 세션을 싣지 못한 표면이 있습니다", err=True)


@app.command("consensus")
def cmd_consensus(
    on_date: str | None = typer.Option(
        None, "--on-date", help="이 미국 날짜의 이벤트만 수집 (YYYY-MM-DD)"
    ),
    previous_us_session: bool = typer.Option(
        False, "--previous-us-session", help="KST 오늘 기준 직전 미국 정규장 세션만 수집"
    ),
) -> None:
    """이벤트 발표값 표(실제·예상·이전)를 공개 캘린더에서 받아 append-only 원장에 덧붙인다.

    표시 전용 — 어떤 예측·확률과도 결합하지 않는다. 일부 이벤트 수집이 실패해도 받은 행은
    남기고 종료코드 1 로 실패를 드러낸다.
    """
    from .earnings_date_sync import sync_estimated_earnings
    from .event_consensus import refresh
    from .market_session import session_reflected_by

    if on_date and previous_us_session:
        raise typer.BadParameter("--on-date와 --previous-us-session은 함께 쓸 수 없습니다")
    try:
        target_date = date.fromisoformat(on_date) if on_date else None
    except ValueError as exc:
        raise typer.BadParameter("--on-date는 YYYY-MM-DD 형식이어야 합니다.") from exc
    if previous_us_session:
        target_date = session_reflected_by(datetime.now(ZoneInfo(config.TZ_NAME)).date(), root=config.ROOT)

    # 추정 실적일을 먼저 확정일로 대체한다 — 그래야 아래 수집이 실제 발표일 창을 본다.
    sync = sync_estimated_earnings(config.ROOT)
    for line in sync["promoted"]:
        typer.echo(f"[일정 확정] {line}")
    result = refresh(config.ROOT, on_date=target_date)
    typer.echo(f"이벤트 {result['events']}개 · 값 {result['rows_seen']}행 · 새 행 {result['appended']}")
    failures = [*sync["failures"], *result["failures"]]
    for failure in failures:
        typer.echo(f"[실패] {failure}", err=True)
    if failures:
        raise typer.Exit(1)


@app.command("calendar-refresh")
def cmd_calendar_refresh(
    asof: str | None = typer.Option(
        None, "--asof", help="경제 캘린더 갱신 기준일 (YYYY-MM-DD)"
    ),
    horizon_days: int = typer.Option(
        400, "--horizon-days", min=31, max=730, help="앞으로 유지할 일정 일수"
    ),
) -> None:
    """PCE·소비자신뢰·ISM 제조업/서비스업 PMI 일정을 append-only 갱신한다."""
    from .event_calendar import CalendarError, refresh_calendar

    try:
        cutoff = date.fromisoformat(asof) if asof else None
    except ValueError as exc:
        raise typer.BadParameter("--asof는 YYYY-MM-DD 형식이어야 합니다.") from exc
    try:
        result = refresh_calendar(
            config.ROOT, as_of=cutoff, horizon_days=horizon_days
        )
    except CalendarError as exc:
        typer.echo(f"경제 캘린더 갱신 중단: {exc}", err=True)
        raise typer.Exit(code=1) from exc
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))
    if result["failures"]:
        raise typer.Exit(code=1)


@app.command("admin-traffic")
def cmd_admin_traffic(
    render_only: bool = typer.Option(
        False, "--render-only", help="새 스냅샷 없이 기존 이력으로 대시보드만 렌더"
    ),
) -> None:
    """관리자 전용 저장소 방문 통계(Traffic API): 스냅샷 축적 + 로컬 대시보드. Pages 사이트 방문은 미포함."""
    from .admin_traffic import render_dashboard, take_snapshot

    if not render_only:
        snapshot = take_snapshot(config.ROOT)
        views = snapshot["views"]
        typer.echo(
            f"스냅샷 저장: 최근 14일 조회 {views['count']} · 고유 {views['uniques']} · "
            f"referrer {len(snapshot['referrers'])}종 · 경로 {len(snapshot['paths'])}종"
        )
    path = render_dashboard(config.ROOT)
    typer.echo(f"대시보드: {path.relative_to(config.ROOT)} (로컬 전용 — gitignore)")


@app.command("statistics-refresh")
def cmd_statistics_refresh() -> None:
    """닷컴과 현재 사이클의 공개 통계 비교 DB를 갱신한다 (매일 원천 확인)."""
    from .statistics_lab import refresh_statistics_lab

    path, payload, changed = refresh_statistics_lab(config.ROOT)
    state = "갱신" if changed else "변경 없음"
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} · 기준 {payload['as_of']} · "
        f"차트 {len(payload['charts'])}개 · model_use=false"
    )


@app.command("statistics-freshness")
def cmd_statistics_freshness(
    output: Path | None = typer.Option(None, "--output", help="지표별 원천 확인 JSON 보고서 저장 경로"),
    strict: bool = typer.Option(False, "--strict", help="확인 지연·원천 장애가 있으면 종료코드 1"),
) -> None:
    """14개 지표의 자료 기간과 실제 원천 재확인 상태를 구분해 검사한다."""
    from .statistics_freshness import audit_statistics_freshness, freshness_markdown
    import yaml

    try:
        report = audit_statistics_freshness(config.ROOT)
    except (OSError, ValueError, yaml.YAMLError) as exc:
        # Preserve a machine-readable failure even when a required artifact is
        # absent/corrupt. Exception text can contain source URLs, so keep a closed
        # category/type rather than copying untrusted details into a report.
        report = {"schema_version": 1, "dataset_id": "statistics_indicator_freshness_v1",
                  "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  "status": "error", "indicators": [], "issues": ["audit_artifact_error"],
                  "auxiliary_issues": [], "error_type": type(exc).__name__,
                  "error_category": "missing_data_or_artifact"}
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    typer.echo(freshness_markdown(report))
    if strict and report["status"] != "ok":
        raise typer.Exit(code=1)


@app.command("overheat-watchdog")
def cmd_overheat_watchdog(
    output: Path | None = typer.Option(None, "--output", help="감시 결과 JSON 저장 경로"),
    markdown: Path | None = typer.Option(None, "--markdown", help="이슈 본문용 마크다운 저장 경로"),
    last_success: str | None = typer.Option(None, "--last-success",
                                            help="마지막으로 성공한 statistics-refresh 시각(ISO, 워크플로가 넘긴다)"),
    no_live: bool = typer.Option(False, "--no-live", help="배포 사이트 data.json 을 읽지 않는다"),
) -> None:
    """닷컴 대비 과열도 자동 감시 — 원천 대조·갱신 생존·라이브 사이트·IPO·테마 상장 감시를 독립 점검."""
    import os

    from .overheat_watchdog import render_markdown, run_watchdog

    report = run_watchdog(config.ROOT, fred_key=os.environ.get("FRED_API_KEY") or None,
                          last_success=last_success, live=None if no_live else "fetch")
    text = render_markdown(report)
    if output is not None:
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if markdown is not None:
        markdown.parent.mkdir(parents=True, exist_ok=True)
        markdown.write_text(text, encoding="utf-8")
    typer.echo(text)


@app.command("overheat-profile")
def cmd_overheat_profile() -> None:
    """닷컴 정점 대비 부문별 프로필(합산 없음)을 원장에서 계산해 산출물로 쓴다."""
    from .dotcom_overheat_profile import PROFILE_RELATIVE, materialize

    payload = materialize(config.ROOT)
    scores = " · ".join(f"{row['label']} {row['score']}" for family in payload.get("families") or []
                        for row in family["indicators"] if row.get("status") == "ok")
    typer.echo(f"과열도 프로필: {PROFILE_RELATIVE.as_posix()} · 상태 {payload['status']} · "
               f"기준일 {payload.get('as_of')} · {scores or payload.get('reason')} · 합산 없음")


@app.command("ipo-reference-batch")
def cmd_ipo_reference_batch() -> None:
    """IPO 학술 원천 변경을 확인하고 현재 구간 검토 배치를 기록한다."""
    from .ipo_reference_batch import refresh_ipo_reference_batch

    path, payload, new_receipts = refresh_ipo_reference_batch(config.ROOT)
    typer.echo(
        f"IPO 참고통계 배치: {path.relative_to(config.ROOT)} · "
        f"상태 {payload['status']} · 새 영수증 {new_receipts}개 · "
        "historical_rows_locked=true"
    )


@app.command("ipo-monthly-counts")
def cmd_ipo_monthly_counts() -> None:
    """미국 운영기업 IPO 월별 건수 — Ritter IPOALL(확정) + Nasdaq 캘린더(잠정) 갱신."""
    from .ipo_monthly_counts import refresh_ipo_monthly_counts

    path, status = refresh_ipo_monthly_counts(config.ROOT)
    ritter, nasdaq = status["ritter"], status["nasdaq"]
    typer.echo(
        f"IPO 월별 건수: {path.relative_to(config.ROOT)} · Ritter {ritter['status']}"
        f"(확정 {ritter.get('last_confirmed_month') or '-'}) · Nasdaq 잠정 {nasdaq['status']}"
        " · 지수 입력=Ritter 확정치만"
    )


@app.command("theme-listing-watch")
def cmd_theme_listing_watch() -> None:
    """테마 기업 해외 상장 감시 — 거래소 신규상장 목록을 모아 전수 명단·검수 기록과 대조한다(판정은 사람)."""
    from .theme_listing_watch import WATCH_RELATIVE, refresh_theme_listing_watch

    payload = refresh_theme_listing_watch(config.ROOT)
    summary = payload["summary"]
    stale = [venue for venue, state in payload["venues"].items() if state["status"] != "current"]
    typer.echo(
        f"테마 상장 감시: {WATCH_RELATIVE.as_posix()} · 상장 {summary['listings']}건 · "
        f"미검수 {summary['pending_review']}건(기한 초과 {summary['pending_overdue']}) · "
        f"검수 완료 {summary['reviewed_through'] or '-'}까지 · 시장 {summary['venues_ok']}/{summary['venues_total']}"
        + (f" · 지연: {', '.join(stale)}" if stale else "")
    )


@app.command("alert-notify")
def cmd_alert_notify(
    body_out: str = typer.Option(
        "alert_email_body.md", help="발송 본문(markdown)을 쓸 경로 — 커밋하지 않는다."),
    test: bool = typer.Option(
        False, "--test", help="전이가 없어도 개통 확인 메일 본문을 만든다."),
) -> None:
    """접근-경보 단계 전이를 감지해 이메일 발송 여부·본문·상태 파일을 만든다."""
    from .alert_notify import STATE_PATH, run_alert_notify

    result = run_alert_notify(
        config.ROOT, body_out=Path(body_out), force_test=test)
    typer.echo(f"send={'true' if result['send'] else 'false'}")
    typer.echo(f"subject={result['subject']}")
    typer.echo(
        f"경보 전이 {len(result['transitions'])}건 · 추적 차트 {result['tracked_charts']}개 · "
        f"상태 {STATE_PATH}"
    )


@app.command("ipo-edgar-watch")
def cmd_ipo_edgar_watch() -> None:
    """EDGAR 424B4를 훑어 신규 AI IPO를 자동 판정·반영한다."""
    from .ipo_edgar_watch import refresh_edgar_candidates

    path, payload, pending = refresh_edgar_candidates(config.ROOT, auto_classify=True)
    counts = payload["counts"]
    typer.echo(
        f"IPO EDGAR 감시: {path.relative_to(config.ROOT)} · "
        f"상태 {payload['status']} · 창 {payload['window_start']}~{payload['window_end']} · "
        f"후보 {counts['candidates']}건 (자동 편입 {counts['auto_included']} · "
        f"자동 제외 {counts['auto_excluded']} · 미처리 {pending} · 코호트 기수록 "
        f"{counts['already_in_cohort']})"
    )


@app.command("official-data-workbook")
def cmd_official_data_workbook() -> None:
    """공식 원천 누적 DB를 사람이 검토할 수 있는 Excel 감사본으로 내보낸다."""
    from .official_data_workbook import export_official_data_workbook

    path, counts = export_official_data_workbook(config.ROOT)
    typer.echo(
        f"Excel 감사본: {path.relative_to(config.ROOT)} · "
        f"원천 {counts['sources']} · 관측 {counts['observations']} · "
        f"영수증 {counts['receipts']} · 장표 {counts['charts']}"
    )


@app.command("segment-filing-inventory")
def cmd_segment_filing_inventory(
    asof: str | None = typer.Option(
        None, "--asof", help="SEC filing accession 목록 기준일 (YYYY-MM-DD)"),
) -> None:
    """L1-1 준비용 4사×최근 12개 10-Q/K accession만 목록화한다."""
    from .segment_filing_inventory import refresh_inventory

    try:
        cutoff = date.fromisoformat(asof) if asof else None
    except ValueError as exc:
        raise typer.BadParameter("--asof는 YYYY-MM-DD 형식이어야 합니다.") from exc
    path, payload, changed = refresh_inventory(config.ROOT, asof=cutoff)
    state = "갱신" if changed else "변경 없음"
    counts = "/".join(str(payload["companies"][symbol]["filing_count"])
                      for symbol in ("MSFT", "AMZN", "GOOGL", "META"))
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} · 4사 filing {counts} · "
        "segment extraction not_started"
    )


@app.command("registered-debt")
def cmd_registered_debt(
    start: str = typer.Option("2025-01-01", "--start", help="수집 시작일 (YYYY-MM-DD)"),
    end: str | None = typer.Option(None, "--end", help="수집 종료일 (기본: 오늘)"),
) -> None:
    """사전 고정 발행사의 SEC 등록채권 발행액을 수수료 명세서에서 집계한다."""
    from .registered_debt import refresh_registered_debt

    try:
        first = date.fromisoformat(start)
        last = date.fromisoformat(end) if end else date.today()
    except ValueError as exc:
        raise typer.BadParameter("--start/--end는 YYYY-MM-DD 형식이어야 합니다.") from exc
    if last < first:
        raise typer.BadParameter("--end는 --start보다 빠를 수 없습니다.")
    result = refresh_registered_debt(config.ROOT, start=first, end=last)
    summary = result["summary"]
    measured = ", ".join(summary["measured_issuers"]) or "없음"
    unmeasured = ", ".join(summary["unmeasured_issuers"]) or "없음"
    typer.echo(
        f"등록채권 {first}~{last} · 측정 {measured} · 미측정 {unmeasured} · "
        f"합계 {summary['total_debt_amount_usd'] / 1e9:.1f}B USD "
        f"(신규 {result['rows_appended']}건 / 누적 {result['rows_total']}건)"
    )
    typer.echo("미측정 발행사는 0이 아니라 기계판독 가능한 수수료 표가 없다는 뜻입니다.")


@app.command("ai-capital-cycle")
def cmd_ai_capital_cycle(
    asof: str | None = typer.Option(
        None, "--asof", help="D0–D2 수집 기준일 (YYYY-MM-DD)"),
) -> None:
    """SEC D1 layer와 D2 disclosure-coverage gate를 갱신한다."""
    from .ai_capital_cycle import refresh_ai_capital_cycle

    try:
        cutoff = date.fromisoformat(asof) if asof else None
    except ValueError as exc:
        raise typer.BadParameter("--asof는 YYYY-MM-DD 형식이어야 합니다.") from exc
    result = refresh_ai_capital_cycle(config.ROOT, asof=cutoff)
    coverage = result["coverage"]
    gate_label = (
        "D3 map blocked"
        if coverage["status"] == "insufficient"
        else "D3 gate eligible"
    )
    typer.echo(
        f"AI 자본사이클 D2 기준 {coverage['asof']} · coverage "
        f"{coverage['coverage']:.0%}/{coverage['coverage_threshold']:.0%} · "
        f"{gate_label}"
    )


@app.command("source-monitor")
def cmd_source_monitor(
    asof: str | None = typer.Option(
        None, "--asof", help="후보 원천 D0 모니터링 기준일 (YYYY-MM-DD)"),
) -> None:
    """비활성 후보 원천의 스키마 안정성 영수증만 수집한다."""
    from .source_monitoring import collect_defillama_health

    try:
        cutoff = date.fromisoformat(asof) if asof else None
    except ValueError as exc:
        raise typer.BadParameter("--asof는 YYYY-MM-DD 형식이어야 합니다.") from exc
    path, status, changed = collect_defillama_health(config.ROOT, asof=cutoff)
    state = "갱신" if changed else "변경 없음"
    typer.echo(
        f"{state}: {path.relative_to(config.ROOT)} · DefiLlama D0 "
        f"{status['consecutive_successful_days']}/{status['required_successful_days']}일 · "
        f"license={status['license_status']} · activation={status['activation_eligible']}"
    )


@app.command("sync")
def cmd_sync(
    rebuild: bool = typer.Option(False, "--rebuild", help="DB 전체 재구축 (불변성 사전대조 포함)"),
    force: bool = typer.Option(False, "--force", help="rebuild 사전대조 불일치를 무시하고 재기준화"),
    check: bool = typer.Option(False, "--check", help="드리프트 검사만 — 이상 시 비정상 종료"),
) -> None:
    """파일(진실) → SQLite(파생 인덱스) 동기화."""
    root = config.ROOT
    if check:
        report, counts = ingest.check(root)
        typer.echo(report.summary())
        typer.echo(
            f"질문 {counts['questions']} / 예측 {counts['forecasts']} / 해소 {counts['resolutions']}"
        )
        if not report.ok:
            raise typer.Exit(code=1)
        return
    conn = _conn(root)
    report = ingest.sync(conn, root, rebuild=rebuild, force=force, strict=True)
    typer.echo(report.summary())
    n_f = conn.execute("SELECT COUNT(*) AS n FROM forecasts").fetchone()["n"]
    n_q = conn.execute("SELECT COUNT(*) AS n FROM questions").fetchone()["n"]
    n_r = conn.execute("SELECT COUNT(*) AS n FROM resolutions").fetchone()["n"]
    typer.echo(f"질문 {n_q} / 예측 {n_f} / 해소 {n_r}")
    if not report.ok:
        raise typer.Exit(code=1)
    from .inventory import write_inventory
    write_inventory(root, conn)


@app.command("inventory")
def cmd_inventory(
    check: bool = typer.Option(False, "--check", help="생성 문서가 현재 원천/DB와 같은지 검사"),
) -> None:
    """원천 파일과 파생 인덱스의 자동 현황 문서를 생성한다."""
    from .inventory import OUTPUT, inventory_is_current, write_inventory

    root = config.ROOT
    conn = _conn(root)
    _sync_or_exit(conn, root)
    if check:
        if not inventory_is_current(root, conn):
            typer.echo(f"inventory drift: {OUTPUT.as_posix()}", err=True)
            raise typer.Exit(code=1)
        typer.echo(f"inventory current: {OUTPUT.as_posix()}")
        return
    path = write_inventory(root, conn)
    typer.echo(f"generated: {path.relative_to(root)}")


@app.command("due")
def cmd_due(
    as_json: bool = typer.Option(False, "--json"),
    explain: bool = typer.Option(False, "--explain", help="질문별 다음 due 근거 표시"),
    notify: bool = typer.Option(False, "--notify", help="텔레그램 다이제스트 발송"),
) -> None:
    """재예측/해소 기한 도래 목록 (실행 전 sync 자동 수행)."""
    root = config.ROOT
    conn = _conn(root)
    _sync_or_exit(conn, root)

    questions = load_registry(root / "questions" / "registry.yaml")
    due = compute_due(
        questions,
        queries.latest_forecasts(conn),
        queries.open_rolling_windows(conn),
        queries.resolved_forecast_ids(conn),
        datetime.now(),
        latest_probs=queries.latest_probabilities(conn),
        ml_refs=queries.latest_ml_refs(conn, config.ML_REF_MAX_AGE_DAYS),
        divergence_classes=queries.latest_divergence_classes(conn),
    )

    if as_json:
        typer.echo(json.dumps(
            [{"qid": d.question_id, "kind": d.kind, "reason": d.reason,
              "overdue_days": d.overdue_days} for d in due],
            ensure_ascii=False, indent=2))
    else:
        if not due:
            typer.echo("due 없음 — 모든 질문이 cadence 내에 있음")
        for d in due:
            typer.echo(f"[{d.kind:13s}] {d.question_id:28s} {d.reason}")

    # 수동 base rate 빈티지 경고 (AUDIT-260715 D-5 — 경고만, 차단 아님)
    from .base_rates import scan_stale_base_rates
    stale = scan_stale_base_rates(root, config.BASE_RATE_VINTAGE_WARN_DAYS)
    for name, last in stale:
        typer.echo(f"[빈티지 경고 ] base_rates/{name:24s} 최신 수집일 {last} "
                   f"({config.BASE_RATE_VINTAGE_WARN_DAYS}일+ 경과 — 갱신 검토)")

    # V13 라이브 판정 체크포인트 도래 (V13-D15 — 경고만, 적용은 사람이 대화형 세션에서 verb 실행)
    v13_lines: list[str] = []
    try:
        from .timeseries_v13.verdict_ledger import pending_from_root
        for item in pending_from_root(root):
            if item.get("error"):
                v13_lines.append(f"[V13 판정 도래] 적용 원장 판독 실패: {item['error']}")
            else:
                v13_lines.append(f"[V13 판정 도래] {item['cell']:10s} 성숙 {item['matured']}/{item['checkpoint']} — 적용 기록 없음 "
                                 f"→ python -m ai_fc timeseries-v13-vol-apply-verdict --approval-receipt {item['receipt']} "
                                 "(대화형 세션만 · 예약 작업 금지)")
    except Exception as exc:  # noqa: BLE001 — due 본 기능을 막지 않는다
        v13_lines.append(f"[V13 판정 도래] 확인 실패: {type(exc).__name__}: {exc}")
    for line in v13_lines:
        typer.echo(line, err=as_json)   # --json 이면 stderr — stdout JSON 을 오염시키지 않는다

    if explain:
        from .registry import active_interval_days
        typer.echo("\n── 질문별 다음 due 근거 ──")
        lf = queries.latest_forecasts(conn)
        for q in questions:
            if q.status != "active":
                continue
            interval = active_interval_days(q, datetime.now().date())
            last = lf.get(q.question_id)
            typer.echo(f"{q.question_id:28s} 간격={interval if interval else 'manual/once'}일 "
                       f"마지막={last.date() if last else '없음'}")

    if notify:
        from .notify import send_digest
        send_digest(due, extra_lines=v13_lines)


@app.command("migrate-schedule")
def cmd_migrate_schedule(
    write: bool = typer.Option(False, "--write", help="registry.yaml에 schedule 필드 기록"),
) -> None:
    """한국어 cadence → schedule 필드 제안 (1회성 보조 마이그레이션).

    --write 없이 실행하면 제안만 표시. --write 시 registry.yaml 갱신
    (registry는 가변 — 단, git diff로 검토할 것).
    """
    root = config.ROOT
    registry_path = root / "questions" / "registry.yaml"
    questions = load_registry(registry_path)

    proposals: dict[str, list] = {}
    for q in questions:
        if q.schedule:
            continue  # 이미 있음
        prop = propose_schedule(q.cadence_raw)
        marker = json.dumps(prop, ensure_ascii=False) if prop else "(해석 불가 — manual 유지)"
        typer.echo(f"{q.question_id:28s} {q.cadence_raw!r}\n{'':30s}→ {marker}")
        if prop:
            proposals[q.question_id] = prop

    if not write:
        typer.echo("\n--write로 registry.yaml에 반영 (반영 후 git diff로 검토 권장)")
        return

    import yaml
    data = yaml.safe_load(registry_path.read_text(encoding="utf-8"))
    for q in data["questions"]:
        if q["id"] in proposals and "schedule" not in q:
            q["schedule"] = proposals[q["id"]]
    registry_path.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=100),
        encoding="utf-8")
    typer.echo(f"\n{len(proposals)}개 질문에 schedule 기록 완료 — git diff로 검토하세요")


@app.command("forecast")
def cmd_forecast(
    question_id: str = typer.Argument(None),
    due_all: bool = typer.Option(False, "--due", help="due 질문 전체 실행"),
    max_n: int = typer.Option(3, "--max"),
    agents: int = typer.Option(2, "--agents", help="리서치 에이전트 수 (2 또는 4)"),
    budget: float = typer.Option(config.DEFAULT_PIPELINE_BUDGET, "--budget"),
    dry_run: bool = typer.Option(False, "--dry-run", help="스크래치패드에만 기록 (forecasts/ 무접촉)"),
    yes: bool = typer.Option(False, "--yes", help="확인 프롬프트 생략"),
) -> None:
    """질문 예측 실행: 리서치 → 추론 → 불변 기록 → DB 동기화."""
    from .orchestrator import run_forecast

    root = config.ROOT
    conn = _conn(root)
    _sync_or_exit(conn, root)

    if due_all:
        questions = load_registry(root / "questions" / "registry.yaml")
        due = compute_due(questions, queries.latest_forecasts(conn),
                          queries.open_rolling_windows(conn),
                          queries.resolved_forecast_ids(conn), datetime.now())
        # divergence는 의도적으로 제외 — "재예측 트리거 후보"일 뿐, 실행은 인간 결정 (ML 게이트)
        # C5-A3 (2026-09-09): ① 마감 임박 ② 첫 예측 미실행 ③ 마감 순.
        # 정렬 근거는 registry.prioritize_forecast_targets.
        deadlines = {q.question_id: q.deadline for q in questions}
        ordered = prioritize_forecast_targets(due, deadlines, datetime.now().date())

        # 2026-09-10 수정: 등록필터 위반 질문은 **배치에서 건너뛴다**.
        # 이전에는 run_forecast 의 PreflightError 가 배치 전체를 죽여서,
        # 2026-08-31 에 근거 없이 등록된 질문 5건 때문에 주간 자동화가 9/5 부터
        # 매주 실패했다(그 사이 자동 예측 0건). 한 질문의 등록 하자가 나머지
        # 준수 질문의 예측까지 막는 것은 과잉 차단이다.
        # 명시적으로 지목한 실행(`forecast <qid>`)에서는 여전히 하드 에러 —
        # 사용자가 그 질문을 요청했으므로 조용히 건너뛰면 안 된다.
        from .registry import estimated_deadline_block, factory_filter_violation
        by_id = {q.question_id: q for q in questions}
        skipped = [d.question_id for d in ordered
                   if factory_filter_violation(by_id[d.question_id])]
        for qid in skipped:
            typer.echo(f"[건너뜀] {qid}: 등록필터 근거 없음 — "
                       "notes에 '등록필터:' 기재 후 재실행 (배치는 계속)", err=True)

        # 2026-09-14 추가: 마감이 **추정**인 질문은 무인 배치에서 건너뛴다.
        # 기존 가드는 `오늘 > 마감` 일 때만 막는데, 추정 마감은 실제 이벤트가 그보다
        # 먼저 올 수 있다. orcl-eps-beat-fq1-2027 이 정확히 그랬다 — 마감 09-14(추정),
        # 실제 발표 09-10, D-3 세그먼트가 09-11 에 열려 우선순위 1위였다. 그대로
        # 돌았다면 **이미 발표된 실적을 예측한 회차**가 표본에 들어갔다.
        # 사람이 지목한 실행(`forecast <qid>`)은 막지 않는다 — 발표 여부를 확인할 수
        # 있는 것은 사람뿐이고, 확인했다면 D-0 회차가 가장 값진 회차다.
        today_kst = datetime.now(ZoneInfo(config.TZ_NAME)).date()
        estimated = [d.question_id for d in ordered
                     if d.question_id not in set(skipped)
                     and estimated_deadline_block(by_id[d.question_id], today_kst)]
        for qid in estimated:
            typer.echo(f"[건너뜀] {qid}: "
                       f"{estimated_deadline_block(by_id[qid], today_kst)} (배치는 계속)",
                       err=True)
        blocked = set(skipped) | set(estimated)
        targets = [d.question_id for d in ordered
                   if d.question_id not in blocked][:max_n]
        if not targets:
            typer.echo("예측 due 없음")
            return
    elif question_id:
        targets = [question_id]
    else:
        typer.echo("question_id 또는 --due 필요", err=True)
        raise typer.Exit(code=2)

    # 확인 프롬프트에 이달 소진을 같이 보여 준다. 회차당 상한만 보이면 "이번 건이
    # $4 안"이라는 것만 알고 **월 상한까지 몇 건 남았는지**는 모르는 채로 누르게 된다.
    _now = datetime.now(ZoneInfo(config.TZ_NAME))
    _spent = queries.month_cost(conn, _now.year, _now.month)
    _floor = config.MONTHLY_BUDGET * (1 - config.MONTHLY_BUDGET_RESERVE_RATIO)
    _zone = " · 예비 구간(마감 임박 전용)" if _spent >= _floor else ""
    # 한 질문이 실패해도 배치는 계속한다. 추론 출력의 산술 정합성 위반 같은 질문 고유
    # 사유로 뒤 질문까지 못 돌던 문제(2026-09-11: asml 실패가 배치를 두 번 끊었다)를
    # 막는다. 판정 규칙은 registry.batch_should_abort.
    failures: list[tuple[str, str]] = []
    for qid in targets:
        if not yes and not dry_run:
            typer.confirm(
                f"{qid} 예측을 실행할까요? (예상 비용 ~${budget:.2f} 이내 · "
                f"이달 ${_spent:.2f}/${config.MONTHLY_BUDGET:.0f}{_zone})", abort=True)
        try:
            result = run_forecast(conn, root, qid, n_agents=agents,
                                  budget_usd=budget, dry_run=dry_run)
        except BaseException as exc:
            # 지목 실행(`forecast <qid>`)은 조용히 넘기지 않는다 — 사용자가 그 질문을 요청했다.
            if batch_should_abort(exc) or len(targets) == 1:
                raise
            failures.append((qid, f"{type(exc).__name__}: {exc}"))
            typer.echo(f"[실패] {qid}: {type(exc).__name__}: {exc} — 기록 없음, 배치는 계속",
                       err=True)
            continue
        typer.echo(result)

    if failures:
        typer.echo(f"\n예측 실패 {len(failures)}/{len(targets)}건 — 기록된 것은 없습니다:", err=True)
        for qid, reason in failures:
            typer.echo(f"  - {qid}: {reason}", err=True)
        raise typer.Exit(code=1)


@app.command("resolve")
def cmd_resolve(
    question_id: str = typer.Argument(None),
    outcome: str = typer.Option(None, "--outcome", help="yes | no | void"),
    forecast_id: str = typer.Option(None, "--forecast-id", help="rolling 인스턴스 지정"),
    evidence: str = typer.Option("", "--evidence", help="판정 근거 (URL·설명)"),
    resolution_data: Path = typer.Option(
        None, "--resolution-data",
        help="macro/earnings 이중 출처 관측 JSON (--draft 전용)"),
    draft: bool = typer.Option(False, "--draft",
                               help="기계 판정 초안만 출력 (원장 무기록 — 확정은 사람)"),
    yes: bool = typer.Option(False, "--yes"),
) -> None:
    """해소 판정 보조: Brier 계산 후 확인받고 원장 append. --draft는 초안만."""
    from .resolver import (draft_verdicts, load_resolution_observations,
                           resolve_question)

    root = config.ROOT
    conn = _conn(root)
    _sync_or_exit(conn, root)

    if draft:
        observations = {}
        if resolution_data is not None:
            try:
                observations = load_resolution_observations(resolution_data)
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                typer.echo(f"판정 관측 JSON 오류: {exc}", err=True)
                raise typer.Exit(code=2) from exc
        verdicts = draft_verdicts(
            conn, root, question_id, observations=observations)
        if not verdicts:
            typer.echo("기계 판정 초안 대상 없음 (가격·macro·earnings 결정론형 + 기한 도래만)")
            return
        typer.echo("기계 판정 초안 — 참고 의견 (P3 게이트 전) · 원장 무기록, 확정은 사람:")
        for v in verdicts:
            fid = f" [{v.forecast_id}]" if v.forecast_id else ""
            oc = v.outcome or "판정불가"
            typer.echo(f"  {v.question_id:28s}{fid} → {oc:6s} ({v.confidence}) "
                       f"{v.evidence_value} {v.note}")
            if v.comparison_log:
                typer.echo(f"    ↳ source-check {v.comparison_log}")
        typer.echo("⚠ macro/earnings는 두 출처 수치가 일치할 때만 초안 판정. "
                   "가격형은 여전히 2차 공식 출처 대조가 필요하며, 불일치는 held.")
        typer.echo("확정: python -m ai_fc resolve <qid> --outcome yes|no --evidence <근거>")
        return

    if not question_id:
        typer.echo("question_id 필요 (--draft 없이 실행 시)", err=True)
        raise typer.Exit(code=2)
    resolve_question(conn, root, question_id, outcome=outcome,
                     forecast_id=forecast_id, evidence=evidence, assume_yes=yes)


@app.command("report")
def cmd_report(
    open_browser: bool = typer.Option(False, "--open"),
) -> None:
    """캘리브레이션 HTML 대시보드 생성."""
    from .report import render_report

    root = config.ROOT
    conn = _conn(root)
    _sync_or_exit(conn, root)
    out = render_report(conn, root)
    typer.echo(f"생성: {out}")
    if open_browser:
        import webbrowser
        webbrowser.open(out.as_uri())


@app.command("dashboard")
def cmd_dashboard(
    serve: bool = typer.Option(False, "--serve", help="LAN 서버 구동 (stdlib http.server, 읽기 전용)"),
    host: str = typer.Option("127.0.0.1", "--host", help="바인드 주소 — 팀 공유는 0.0.0.0"),
    port: int = typer.Option(8899, "--port"),
    pages_out: str = typer.Option(None, "--pages-out", help="GitHub Pages 정적 배포 디렉터리 (CI용)"),
    open_browser: bool = typer.Option(False, "--open"),
) -> None:
    """예측 흐름 조회 대시보드 — 스냅샷 / LAN 서버 / GitHub Pages 정적 빌드 (전부 읽기 전용).

    스냅샷: reports/dashboard.html (브라우저로 열면 끝, 의존성 0).
    서버:   --serve [--host 0.0.0.0]  ← 팀 공유 (LAN).
    Pages:  --pages-out <dir>  ← CI가 <dir>/index.html 생성 → github-pages 배포.
    """
    from pathlib import Path as _P

    from . import dashboard as dash

    root = config.ROOT
    if serve:
        conn = _conn(root)
        _sync_or_exit(conn, root)  # 최신화 후 서버는 매 요청 라이브 재조회
        conn.close()
        dash.serve(root, host, port)
        return
    conn = _conn(root)
    _sync_or_exit(conn, root)
    if pages_out:
        out = dash.write_pages(conn, _P(pages_out), root)
        typer.echo(f"Pages 빌드: {out}")
        return
    out = dash.write_dashboard(conn, root)
    typer.echo(f"생성: {out.relative_to(root)}")
    typer.echo("팀 공유(LAN): python -m ai_fc dashboard --serve --host 0.0.0.0")
    if open_browser:
        import webbrowser
        webbrowser.open(out.as_uri())


@app.command("quant")
def cmd_quant(
    no_write: bool = typer.Option(False, "--no-write", help="base_rates 갱신 없이 콘솔만"),
) -> None:
    """정량 도구 재적합 (오버레이·Hurst·DTW·LPPL·GBM·미드텀) → base_rates 자동 갱신."""
    from .quant.runner import run_all, write_base_rates

    typer.echo("원시 데이터 수집·재적합 중 (Yahoo·FRED, ~30초)...")
    results, md = run_all()
    typer.echo(md)
    if not no_write:
        out = write_base_rates(config.ROOT, md)
        typer.echo(f"\nbase_rates 갱신: {out.relative_to(config.ROOT)}")


@app.command("ml")
def cmd_ml(
    no_write: bool = typer.Option(False, "--no-write", help="base_rates 갱신 없이 콘솔만"),
) -> None:
    """오픈웨이트 추론 (Chronos 분위수·FinBERT 감성) → 이력 기록 + base_rates 갱신. 학습 없음."""
    from .ml.runner import run_all, run_and_record, write_base_rates

    typer.echo("오픈웨이트 추론 중 (최초 실행 시 HF 모델 다운로드)...")
    if no_write:
        _, md = run_all()
        typer.echo(md)
        return
    root = config.ROOT
    conn = _conn(root)
    _, md = run_and_record(root, conn)
    typer.echo(md)
    out = write_base_rates(root, md)
    typer.echo(f"\nbase_rates 갱신: {out.relative_to(root)} · 이력: data/ml_history/")


@app.command("market")
def cmd_market(
    no_write: bool = typer.Option(False, "--no-write", help="base_rates 갱신 없이 콘솔만"),
) -> None:
    """시장내재확률 수집 (Kalshi·Polymarket·CBOE 옵션) → 이력 기록. 참조 전용 — P3 게이트 봉인."""
    from .market.runner import run_all, run_and_record, render_md, write_base_rates

    typer.echo("시장내재확률 수집 중 (무료·무인증 소스, fail-soft)...")
    if no_write:
        typer.echo(render_md(run_all()))
        return
    root = config.ROOT
    conn = _conn(root)
    _, md = run_and_record(root, conn)
    typer.echo(md)
    out = write_base_rates(root, md)
    typer.echo(f"\nbase_rates 갱신: {out.relative_to(root)} · 이력: data/ml_history/")


@app.command("sigma-quote")
def cmd_sigma_quote(
    series: str = typer.Argument(..., help="정규화 저장소 계열명 (NASDAQCOM·VIXCLS·T10Y2Y·DGS2·DGS10·DFF·NFCI)"),
    quantity: str = typer.Argument(..., help="질문이 묻는 양 — terminal_log_return | window_max | window_min | window_count_above"),
    horizon: int = typer.Option(..., "--horizon", "-h", help="지평(영업일)"),
    threshold: float = typer.Option(None, "--threshold", help="**사람이 정한** 임계. 주면 z 를 함께 인쇄한다"),
    center: float = typer.Option(None, "--center", help="**사람이 정한** 중심추정. 생략하면 참조클래스 중앙값을 쓴다"),
    since: str = typer.Option(None, "--since", help="표본 시작일 (예: 2010-01-01) — 계산 **전에** 정한다"),
    start_min: float = typer.Option(None, "--start-min", help="출발 상태 조건 하한"),
    start_max: float = typer.Option(None, "--start-max", help="출발 상태 조건 상한"),
    count_threshold: float = typer.Option(None, "--count-threshold", help="window_count_above 의 초과 기준"),
    with_v8: bool = typer.Option(False, "--with-v8", help="같은 양이면 V8 분위수 견적도 올려 큰 σ 를 채택"),
) -> None:
    """T03 — 등록 시점 σ 견적. **임계는 정하지 않는다.**

    σ 는 자이지 과녁이 아니다. 이 명령은 질문이 묻는 양의 산포를 재서 건네고,
    임계와 중심추정을 사람이 넣으면 z 만 계산해 계약 밴드에 비춘다.
    조건화(--since·--start-min/max)는 **계산 전에** 정해야 한다 — 여러 조건화를
    돌려보고 큰 σ 를 고르는 것은 조건화 쇼핑이고 adopt() 가 거부한다.
    """
    from . import config
    from .sigma_supply import (SigmaSupplyError, adopt, load_store, reference_class_sigma,
                               supply_lines, v8_sigma)

    root = config.ROOT
    try:
        store = load_store(root)
        cond_parts = []
        if since:
            cond_parts.append(f"{since} 이후")
        if start_min is not None or start_max is not None:
            cond_parts.append(f"출발 {start_min if start_min is not None else '-inf'}~"
                              f"{start_max if start_max is not None else '+inf'}")
        condition = None
        if start_min is not None or start_max is not None:
            lo = start_min if start_min is not None else float("-inf")
            hi = start_max if start_max is not None else float("inf")
            condition = lambda v: lo <= v <= hi   # noqa: E731 — 조건은 한 줄로 읽히는 게 낫다

        quotes = [reference_class_sigma(
            store, series, quantity, horizon_business_days=horizon, since=since,
            start_condition=condition, conditioning=" & ".join(cond_parts),
            count_threshold=count_threshold)]
        if with_v8:
            quotes.append(v8_sigma(root, horizon_business_days=horizon))

        decision = adopt(quantity, quotes)
    except SigmaSupplyError as exc:
        typer.echo(f"[거부] {exc}", err=True)
        raise typer.Exit(code=1)

    for line in supply_lines(decision):
        typer.echo(line)

    if threshold is None:
        typer.echo("")
        typer.echo("임계(--threshold)를 주지 않았으므로 z 를 계산하지 않는다 — 임계는 사람이 정한다.")
        return
    c = center if center is not None else decision.adopted.center
    if c is None:
        typer.echo("중심추정(--center)이 필요하다 — 이 양에는 참조클래스 중앙값이 없다.", err=True)
        raise typer.Exit(code=1)
    z = decision.z(threshold=threshold, center=c)
    band = ("accept (z >= 1.0)" if z >= 1.0 else
            "exception_slot (0.7 <= z < 1.0)" if z >= 0.7 else "reject (z < 0.7)")
    typer.echo("")
    typer.echo(f"z = |{threshold} − {c:.6g}| / {decision.adopted.value:.6g} = {z:.3f} → 계약 밴드 {band}")
    typer.echo("등록 여부는 이 값만으로 정해지지 않는다 — 사구간·문항 상한·예외 슬롯은 "
               "portfolio_prereg.evaluate_candidate 가 함께 본다.")


@app.command("vol-wiring-status")
def cmd_vol_wiring_status() -> None:
    """T03 — V13 기후 기저율 표시 배선 상태. 자격 미달이면 아무것도 표시하지 않는다."""
    from . import config
    from .vol_base_rate_wiring import wiring_status

    status = wiring_status(config.ROOT)
    typer.echo(f"자격 셀(홀드아웃 통과 ∧ 국면 가드 통과 ∧ 라이브 판정불가(제한) 아님): {', '.join(status['eligible_cells']) or '(없음)'}")
    blocked = status.get("blocked_by_claim_restriction") or []
    if blocked:  # V13-D13 — 계약 자격은 있으나 라이브 라벨(사건<20·국면<5)로 막힌 셀
        reasons = status.get("claim_block_reasons") or {}
        typer.echo("판정불가(제한) 차단: " + ", ".join(f"{c}[{'·'.join(reasons.get(c, []))}]" for c in blocked))
    if status.get("scoreboard_error"):
        typer.echo(f"라이브 성적표 읽기 실패(페일클로즈): {status['scoreboard_error']}")
    typer.echo(f"매핑된 셀: {', '.join(status['mapped_cells']) or '(없음)'}")
    typer.echo(f"배선 대상: {status['targets']}건 · 페일클로즈 {status['fail_closed']}")
    typer.echo(f"사유: {status['reason']}")
    typer.echo(f"표시층으로 넘기지 않는 모델 필드: {', '.join(status['forbidden_fields_never_exported'])}")


@app.command("notify")
def cmd_notify(test: bool = typer.Option(False, "--test")) -> None:
    """텔레그램 연결 테스트."""
    from .notify import send_message
    ok = send_message("ai-fc 알림 테스트 ✅" if test else "ai-fc")
    typer.echo("발송 성공" if ok else "발송 실패 (토큰/챗ID 확인)")


@app.command("ml-reference-resolve")
def cmd_ml_reference_resolve(
    dry_run: bool = typer.Option(False, "--dry-run", help="원장 append 없이 후보 행만 인쇄"),
) -> None:
    """ML 참조 채점 원장 append — ML_M4_REFERENCE_SCORING (라이브 전진만 · 기록·표시만 · 게이트 무관)."""
    from .ml.reference_scoring import render_resolve, resolve_reference

    result = resolve_reference(config.ROOT, dry_run=dry_run)
    typer.echo(render_resolve(result))


@app.command("ml-reference-status")
def cmd_ml_reference_status() -> None:
    """ML 참조 채점 요약 — pre_registration 행 제외 n·평균 Brier·커버리지 (판정 없음)."""
    from .ml.reference_scoring import render_status, summarize

    typer.echo(render_status(summarize(config.ROOT)))


def main() -> None:
    if sys.platform == "win32":
        sys.stdout.reconfigure(encoding="utf-8")  # 한국어 콘솔 출력
        sys.stderr.reconfigure(encoding="utf-8")
    app()


if __name__ == "__main__":
    main()
