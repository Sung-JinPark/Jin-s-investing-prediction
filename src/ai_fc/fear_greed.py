# -*- coding: utf-8 -*-
"""주식 공포·탐욕 지수 — 표시 전용 수집기.

## 일일 수집과 과거 시드를 나눈 이유

CNN 의 공식 엔드포인트(`production.dataviz.cnn.io/index/fearandgreed/{graphdata,current}`)는
**plain curl 에 HTTP 418** 을 돌려준다(2026-09-15 실측). HTML 페이지는 200 이지만
`data-initial-fetch-delay` 속성만 있고 점수는 클라이언트가 그 막힌 API 로 다시 가져오므로
서버 응답에 숫자가 없다. 브라우저 User-Agent 위장은 봇 차단 우회라 하지 않는다.

그래서 두 경로를 나눈다.

- **과거 1년치(시드)**: 사람이 쓰는 것과 같은 **실제 브라우저**로 CNN 페이지를 열어
  읽었다(2026-09-15, 251일). 행마다 `source_id: cnn_graphdata` 와 `seeded: true` 가 붙는다.
  일회성이고 CI 에서는 재현되지 않는다.
- **매일 갱신**: 같은 지수를 **서버 렌더링 schema.org 구조화 데이터로 공표하는 재공표처**
  에서 받는다. 프레젠테이션 마크업을 긁는 것이 아니라 `application/ld+json` 안에서
  이름이 정확히 일치하는 `QuantitativeValue` 하나만 읽는다 — 같은 페이지에 암호화폐
  지수도 있어 이름을 고정하지 않으면 자산군이 섞인다. 못 찾으면 마지막 값을 재사용하지
  않고 실패한다(페일클로즈).

두 경로의 값은 같은 지수다(2026-09-15 대조: CNN 30.94 → 31, 재공표처 31). 그래도 행마다
출처를 남겨 어디서 온 값인지 섞이지 않게 한다. **안정성 배지(n/14일)는 시드를 세지
않는다** — 그 숫자가 재는 것은 우리 일일 수집이 며칠째 끊기지 않았는가이기 때문이다.

## 이 값의 지위

- **표시 전용.** 어떤 예측·확률·시나리오와도 결합하지 않는다.
- 재배포 약관 **미확인**(`license_status: review_required`). 카드에 출처와 상태를 적는다.
- 원장은 append-only. 같은 날짜를 두 번 쓰지 않는다.
"""

from __future__ import annotations

import bisect
import json
import re
import urllib.request
from dataclasses import dataclass, asdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Optional

SOURCE_ID = "fear_greed_index"
ENDPOINT = "https://feargreedmeter.com/"
# 이 이름으로 공표되는 QuantitativeValue 만 받는다. 같은 페이지에 암호화폐 지수도
# 실려 있어서, 이름을 고정하지 않으면 **다른 자산군 숫자를 주식 지수로 표시**하게 된다.
SCHEMA_NAME = "Stock Market Fear and Greed Index"
HISTORY_RELATIVE = Path("data/fear_greed/fng_history.jsonl")
LATEST_RELATIVE = Path("data/fear_greed/fng_latest.json")
# 원천 안정성 게이트 — defillama_stablecoins 와 같은 규율(14일 연속 성공).
# 표시는 첫날부터 하되 카드가 n/14 를 함께 보여 준다. 그 구분이 없으면 읽는 사람이
# 하루짜리 관측을 검증된 계열로 오해한다.
STABILITY_GATE_DAYS = 14

# 5구간 — CNN 이 쓰는 경계 그대로(0–24 / 25–44 / 45–55 / 56–74 / 75–100).
BANDS: tuple[tuple[int, int, str, str], ...] = (
    (0, 24, "extreme_fear", "극단적 공포"),
    (25, 44, "fear", "공포"),
    (45, 55, "neutral", "중립"),
    (56, 74, "greed", "탐욕"),
    (75, 100, "extreme_greed", "극단적 탐욕"),
)


class FearGreedError(RuntimeError):
    """수집·파싱 실패. 절대 마지막 값으로 대체하지 않는다."""


@dataclass(frozen=True)
class FearGreedReading:
    observed_date: str      # KST 기준 관측일 (YYYY-MM-DD)
    fetched_at: str         # UTC ISO8601
    value: int              # 0–100
    band: str               # BANDS 의 slug
    band_label: str
    source_label: str       # 페이지가 스스로 붙인 이름
    source_url: str
    http_status: int

    def as_record(self) -> dict[str, Any]:
        return asdict(self)


def band_of(value: int) -> tuple[str, str]:
    for low, high, slug, label in BANDS:
        if low <= value <= high:
            return slug, label
    raise FearGreedError(f"0–100 밖의 값: {value}")


def _iter_ld_json(html: str):
    """`application/ld+json` 블록만 훑는다 — 표시 마크업은 건드리지 않는다."""
    pattern = re.compile(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        re.S | re.I)
    for raw in pattern.findall(html):
        try:
            yield json.loads(raw)
        except json.JSONDecodeError:
            continue


def _walk(node: Any):
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _walk(value)
    elif isinstance(node, list):
        for value in node:
            yield from _walk(value)


def extract_value(html: str) -> tuple[int, str]:
    """구조화 데이터에서 주식 지수 값을 꺼낸다. (값, 페이지가 붙인 이름)

    이름이 정확히 일치하는 `QuantitativeValue` 만 받는다. 후보가 없으면 **예외**다 —
    비슷한 다른 숫자로 대체하면 그날 원장에 조용히 틀린 값이 들어간다.
    """
    for document in _iter_ld_json(html):
        for node in _walk(document):
            if node.get("@type") != "QuantitativeValue":
                continue
            name = str(node.get("name") or "").strip()
            if name != SCHEMA_NAME:
                continue
            raw = node.get("value")
            try:
                value = int(round(float(raw)))
            except (TypeError, ValueError) as exc:
                raise FearGreedError(f"값을 수로 읽을 수 없다: {raw!r}") from exc
            if not 0 <= value <= 100:
                raise FearGreedError(f"0–100 밖의 값: {value}")
            return value, name
    raise FearGreedError(
        f"구조화 데이터에서 '{SCHEMA_NAME}' 를 찾지 못했다 — 원천 구조가 바뀌었을 수 "
        "있다. 마지막 값을 재사용하지 않고 실패로 남긴다")


def fetch(timeout: int = 20, url: str = ENDPOINT) -> tuple[str, int]:
    request = urllib.request.Request(url, headers={"Accept": "text/html"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", "replace"), int(response.status)


def read_now(*, today: Optional[date] = None, timeout: int = 20,
             url: str = ENDPOINT) -> FearGreedReading:
    html, status = fetch(timeout=timeout, url=url)
    value, name = extract_value(html)
    slug, label = band_of(value)
    return FearGreedReading(
        observed_date=(today or date.today()).isoformat(),
        fetched_at=datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        value=value, band=slug, band_label=label,
        source_label=name, source_url=url, http_status=status,
    )


# ── 원장 ──────────────────────────────────────────────────────────

def load_history(root: Path) -> list[dict[str, Any]]:
    path = root / HISTORY_RELATIVE
    if not path.is_file():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def append_reading(root: Path, reading: FearGreedReading) -> bool:
    """관측을 append-only로 기록하고, 변경된 값은 명시적 정정 리비전으로 남긴다.

    같은 값의 재시도는 건너뛰지만, 원천이 같은 날 값을 정정하면 기존 행을 바꾸지 않고
    ``supersedes``가 달린 새 행을 추가한다. 대시보드는 날짜별 최신 리비전만 읽는다.
    """
    history = load_history(root)
    same_day = [row for row in history if row.get("observed_date") == reading.observed_date]
    if same_day and same_day[-1].get("value") == reading.value:
        return False
    record = reading.as_record()
    if same_day:
        prior = same_day[-1]
        record["supersedes"] = {
            "observed_date": prior["observed_date"],
            "fetched_at": prior.get("fetched_at"),
            "value": prior["value"],
        }
        record["revision"] = len(same_day) + 1
    path = root / HISTORY_RELATIVE
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return True


def _latest_by_date(history: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Return the approved latest append-only revision for each observation date."""
    latest: dict[str, dict[str, Any]] = {}
    for row in history:
        observed_date = row.get("observed_date")
        if observed_date:
            latest[observed_date] = row
    return [latest[key] for key in sorted(latest)]


def consecutive_successful_days(root: Path, *, today: Optional[date] = None) -> int:
    """오늘(또는 마지막 행)부터 거슬러 **끊기지 않은** 관측일 수.

    빠진 날이 있으면 거기서 끊는다 — '총 몇 행'이 아니라 '연속 며칠'이 안정성 신호다.
    """
    history = load_history(root)
    if not history:
        return 0
    # **심어 둔 과거 행은 세지 않는다.** 이 숫자가 재는 것은 "우리 일일 수집이 며칠째
    # 끊기지 않았는가"이지 원장이 몇 행인가가 아니다. 시드를 세면 첫날부터 14/14 가
    # 되어 배지가 거짓말을 한다.
    live = [row for row in history if not row.get("seeded")]
    if not live:
        return 0
    seen = sorted({row["observed_date"] for row in live}, reverse=True)
    cursor = date.fromisoformat(seen[0])
    if today is not None and (today - cursor).days > 1:
        return 0   # 최신 행이 이틀 이상 낡았으면 연속이 끊긴 것이다
    streak = 0
    for item in seen:
        if date.fromisoformat(item) != cursor:
            break
        streak += 1
        cursor = date.fromordinal(cursor.toordinal() - 1)
    return streak


def projection(root: Path, *, today: Optional[date] = None) -> dict[str, Any]:
    """대시보드 페이로드용 투영. 값이 없으면 **숫자 없이** 상태만 돌려준다."""
    history = load_history(root)
    if not history:
        return {"status": "absent", "source_id": SOURCE_ID, "source_url": ENDPOINT}
    approved = _latest_by_date(history)
    latest = approved[-1]
    streak = consecutive_successful_days(root, today=today)
    # 통계 그래프가 1년을 그릴 수 있도록 260영업일까지 싣는다(약 6.5KB).
    trail = [{"d": row["observed_date"],
              "v": row.get("value_raw", row["value"])} for row in approved[-260:]]

    def _ago(days: int) -> Optional[int]:
        target = date.fromisoformat(latest["observed_date"]).toordinal() - days
        for row in reversed(approved):
            if date.fromisoformat(row["observed_date"]).toordinal() <= target:
                return row["value"]
        return None

    return {
        "status": "live",
        "source_id": SOURCE_ID,
        "source_url": latest.get("source_url", ENDPOINT),
        "source_label": latest.get("source_label"),
        "observed_date": latest["observed_date"],
        "value": latest["value"],
        "value_raw": latest.get("value_raw", latest["value"]),
        "history_days": len(history),
        "seeded_days": sum(1 for row in history if row.get("seeded")),
        "band": latest["band"],
        "band_label": latest["band_label"],
        "previous_close": _ago(1),
        "week_ago": _ago(7),
        "month_ago": _ago(30),
        "bands": [{"lo": lo, "hi": hi, "slug": slug, "label": label}
                  for lo, hi, slug, label in BANDS],
        "trail": trail,
        "stability": {"streak_days": streak, "gate_days": STABILITY_GATE_DAYS,
                      "gate_met": streak >= STABILITY_GATE_DAYS},
        "license_status": "review_required",
        "display_only": True,
    }


COMPONENTS_RELATIVE = Path("data/fear_greed/fng_components.json")


def components_projection(root: Path, *, now: Optional[datetime] = None) -> dict[str, Any]:
    """통계 탭용 — 구성요소 7종 + 같은 축의 NASDAQ.

    구성요소는 무료 공개 API의 별도 검증 snapshot을 사용한다. 현재 점수(0~100)와 그 점수를
    만든 **원자료 시계열**만 준다. 그래서 화면도 그대로 나눠 보여 준다 — 점수는 막대로,
    원자료는 스파크라인으로. 둘을 섞어 "점수 추이"처럼 그리면 없는 데이터를 지어내는 것이다.

    NASDAQ 은 우리 봉인 아카이브(NASDAQCOM)에서 붙인다. 겹쳐 보는 이유는 상관을
    **주장하려는 것이 아니라** 같은 구간을 두 눈금으로 읽게 하려는 것이다 — 어떤
    회귀도 상관계수도 계산하지 않는다.
    """
    path = root / COMPONENTS_RELATIVE
    if not path.is_file():
        return {"status": "absent"}
    payload = json.loads(path.read_text(encoding="utf-8"))
    dates = list(payload.get("dates") or [])
    # The daily composite tail does not refresh the captured component scores.
    payload["legacy_components_observed_through"] = dates[-1] if dates else payload.get("seeded_at")
    sessions = _nasdaq_sessions(root)
    tail = _daily_tail(root, dates[-1] if dates else "", sessions)
    if tail:
        # 시드 뒤의 공포·탐욕 선은 매일 원장(공개 재게시처 정수값)에서 잇는다.
        # 구성요소 원자료는 CNN graphdata 만 주고 CI 에서는 받을 수 없으므로(418) 그
        # 구간을 None 으로 비워 둔다 — 없는 값을 채워 넣지 않는다.
        payload["tail_from"] = tail[0][0]
        payload["tail_source"] = SOURCE_ID
        payload["fng"] = list(payload.get("fng") or []) + [value for _, value in tail]
        for component in (payload.get("components") or {}).values():
            component["series"] = list(component.get("series") or []) + [None] * len(tail)
        dates = dates + [day for day, _ in tail]
        payload["dates"] = dates
    payload["observed_through"] = dates[-1] if dates else None
    payload["status"] = "live"
    payload["nasdaq"] = _nasdaq_on(root, dates)
    from .fear_greed_components import projection as current_components
    current = current_components(root, now=now)
    # Keep the original headline/NASDAQ overlay, but never fall back to old
    # component scores. Their source dates/axes are independent of this overlay.
    payload.update(components=current["components"], components_status=current["status"],
                   components_refresh_policy="automatic",
                   components_observed_through=current.get("components_observed_through"),
                   components_source=current["source"], components_source_url=current["source_url"],
                   components_source_as_of=current.get("source_as_of"),
                   components_snapshot_id=current.get("snapshot_id"),
                   components_reason=current.get("reason"),
                   components_headline_at_source=current.get("headline_at_source"))
    return payload


def _nasdaq_sessions(root: Path) -> list[str]:
    """봉인 아카이브의 NASDAQCOM 관측일(= 미국 거래일) 목록."""
    try:
        from .timeseries_v2.market_archive import read_market_observations
        rows = read_market_observations(root)
    except Exception:  # noqa: BLE001
        return []
    return sorted({str(r.observation_time)[:10] for r in rows
                   if getattr(r, "series_id", "") == "NASDAQCOM" and r.value is not None})


def _daily_tail(root: Path, after: str, sessions: list[str]) -> list[tuple[str, float]]:
    """시드 마지막 날 이후의 일일 수집값을 **그 값이 반영한 미국 거래일**에 붙인다.

    일일 수집은 KST 아침에 돈다 — 그날 읽은 값은 직전 미국 장 마감을 반영한다. 그래서
    관측일(KST)보다 **엄격히 앞선** 마지막 NASDAQ 거래일에 붙이고, 같은 거래일에 두 값이
    오면(주말·휴일 재게시) 첫 값만 쓴다. NASDAQ 종가가 아직 없는 날은 싣지 않는다 —
    두 선이 같은 축을 공유해야 하므로 한쪽만 앞서 나가지 않게 한다.
    """
    if not sessions or not after:
        return []
    out: dict[str, float] = {}
    for row in _latest_by_date(load_history(root)):
        if row.get("seeded"):
            continue
        observed = str(row.get("observed_date") or "")
        index = bisect.bisect_left(sessions, observed) - 1
        if index < 0:
            continue
        session = sessions[index]
        if session <= after or session in out:
            continue
        value = row.get("value_raw", row.get("value"))
        if value is None:
            continue
        out[session] = float(value)
    return sorted(out.items())


def _nasdaq_on(root: Path, dates: list[str]) -> list[Optional[float]]:
    """각 날짜의 **그날 또는 그 이전 마지막** NASDAQ 종가. 없으면 None 으로 둔다."""
    try:
        from .timeseries_v2.market_archive import read_market_observations
        rows = [r for r in read_market_observations(root)
                if getattr(r, "series_id", "") == "NASDAQCOM"]
    except Exception:  # noqa: BLE001 — 겹치기용 보조축이 없다고 본 그래프를 죽이지 않는다
        return [None] * len(dates)
    series = sorted(((str(r.observation_time)[:10], float(r.value)) for r in rows
                     if r.value is not None), key=lambda item: item[0])
    out: list[Optional[float]] = []
    cursor = 0
    last: Optional[float] = None
    for day in dates:
        while cursor < len(series) and series[cursor][0] <= day:
            last = series[cursor][1]
            cursor += 1
        out.append(None if last is None else round(last, 2))
    return out


def write_latest(root: Path, *, today: Optional[date] = None) -> Path:
    path = root / LATEST_RELATIVE
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(projection(root, today=today), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8")
    return path
