"""내부 대시보드 — 예측 흐름 조회 사이트 (읽기 전용, 자기완결 HTML + stdlib 서버).

설계 원칙:
- 읽기 전용: 웹에서 예측 실행(forecast) 없음. 불변 파일 + SQLite 인덱스를 조회만.
- 코드 의존성 0 추가: 표준 라이브러리 http.server + 인라인 CSS/바닐라 JS.
- Pages 화면만 OFL 한글 웹폰트를 버전 고정 CDN으로 사용하며, 감사 HTML은 자기완결 상태를 유지.
- 두 모드: (1) 자기완결 스냅샷 HTML(reports/dashboard.html), (2) `--serve` LAN 서버.
- 지위: 참고 의견 (P3 게이트 전). 데이터는 공개 예측 기록 — 시크릿 미포함.
"""

from __future__ import annotations

import base64
import csv
import hashlib
import html as html_lib
import json
import re
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

from . import config, scenario as scenario_data
from .db import ingest, queries

# GoatCounter 사이트 코드 (예: "jin-investing" → https://jin-investing.goatcounter.com).
# 빈 문자열이면 분석 스니펫을 아예 넣지 않는다. 코드는 배포 페이지 소스에 공개되는
# 값이라 저장소에 커밋해도 비밀이 아니다. 집계는 GoatCounter 계정 소유자만 본다.
GOATCOUNTER_CODE = "jin-investing"

TEMPLATE = Path(__file__).parent / "dashboard_template.html"
DASHBOARD_PARTS = Path(__file__).parent / "dashboard_parts"
DASHBOARD_STYLES = DASHBOARD_PARTS / "dashboard.css"
DASHBOARD_LOOKUP_SCRIPT = DASHBOARD_PARTS / "forecast_lookup.js"
DASHBOARD_QR_SCRIPT = DASHBOARD_PARTS / "qr-creator.min.js"
DASHBOARD_SCRIPT = DASHBOARD_PARTS / "dashboard.js"
# Route-specific path arrays are loaded only when the future surface is opened.
# The shell plus summary payload must remain below this fixed ceiling.  Keep the
# binary unit explicit so feature growth is still bounded and the check is
# reproducible.
#
# ADR-002, resolved 2026-08-31 (see docs/DECISIONS.md): raised from 900 KiB.
# The blueprint's preferred option was to split payload into static JSON and
# hold the core budget, and that is what Pages does.  It cannot work for the
# standalone embed, which has no fetch: splitting there does not relocate
# content, it deletes it.  At 900 KiB the compacted shell (579 KB) plus
# non-body data (214 KB) consumed 86% of the contract before carrying any
# reasoning at all, leaving room for 18 rounds at ~6.9 KB each -- so the audit
# snapshot was dropping the very content it exists to show.  1.5 MiB carries
# one body per active question (992 KB at 29 questions) with 37% headroom, and
# still holds at 50 active questions.
#
# ADR-004, resolved 2026-10-22 (docs/DECISIONS.md): raised 1536 KiB -> 2048 KiB.
# 실측 2026-10-21: origin/main 임베드가 상한의 99.5%(여유 8.4 KB)였고 표시 항목 추가
# 10.5 KB 로 2.2 KB 초과했다. 렌더 필드 투영(EMBED_RENDERED_FIELDS 등)으로 화면이
# 읽지 않는 전송 필드를 먼저 걷어내 1,559,564 B 까지 내렸으나(99.2%), 남은 성장분은
# 등록 원장·영수증·트랙 수에 비례해 단조 증가하는 **내용**이다. 자기완결 임베드에서
# 내용을 더 걷어내는 것은 삭제이므로(ADR-002 와 같은 논거) 가드를 올린다. 다음 상향은
# 새 ADR 이 필요하며, 그 전에 투영(렌더되지 않는 필드 제거)이 소진됐음을 먼저 보여야 한다.
# 계약 선언(data/contracts/dashboard_payload.yaml budgets.embed_html_max_bytes)과 같은 값.
DASHBOARD_RAW_BUDGET_BYTES = 2048 * 1024
FUTURE_PATHS_BUDGET_BYTES = 240_000
FUTURE_PATHS_FILENAME = "future_paths.json"
# Daily representative paths are a separate lazy route so the unchanged future
# bundle budget remains meaningful as the number of daily points grows.
DAILY_FLOW_BUDGET_BYTES = 160_000
DAILY_FLOW_FILENAME = "daily_flow.json"
# 실측 2026-09-04: 라이브 statistics.json은 115,536 B로 120,000 B 가드의 96.3%였다
# (차트 27개 74.2KB + sources 21.9KB + IPO 참고 25.6KB). 여유가 3.7%뿐이라 차트 하나만
# 더해도 빌드가 실패한다. 페이로드는 이 화면이 실제로 그리는 내용이고 라우트 지연 로드라
# 크기 자체가 문제가 아니므로, ADR-002(대시보드 예산 상향)와 같은 방식으로 가드를 올린다.
# 33% 여유 = 통계 검수에서 늘어난 결론·caveat 문장과 차트 2~3개를 더 받을 수 있는 폭.
STATISTICS_DATA_BUDGET_BYTES = 160_000
STATISTICS_DATA_FILENAME = "statistics.json"
# 근거 원문(body)은 질문 상세 드릴다운의 reasoningText() 한 곳에서만 읽힌다. 첫 화면을
# 막는 data.json 에 실을 이유가 없는데 실측 398,438 B 로 base 의 44% 를 차지했고, 예측이
# 쌓일수록 단조 증가해 2026-09-15 Pages 빌드를 905,556 B 로 넘겨 배포를 깼다. ADR-002 가
# 정한 방식 그대로 — 예산을 올리지 않고 라우트 지연 로드로 쪼갠다. 지연 fetch 라 크기
# 자체가 첫 페인트를 막지 않으므로 가드는 넉넉히 두되, 자라는 것을 모르고 지나치지
# 않도록 90% 소프트 경고를 함께 받는다. 자기완결 embed 에는 적용하지 않는다 — 거기서
# 쪼개기는 내용을 옮기는 게 아니라 지우는 것이다(ADR-002).
FORECAST_BODIES_BUDGET_BYTES = 900_000
FORECAST_BODIES_FILENAME = "forecast_bodies.json"
# Raw calibration rows are an audit archive, not first-paint chart inputs.
# Preserve them losslessly in a separately bounded file as the ledger grows.
BAND_CALIBRATION_BUDGET_BYTES = 2_097_152
BAND_CALIBRATION_FILENAME = "band_calibration.json"
# 첫 화면을 막는 payload는 예산 없이 자라면 안 된다 — 실측 633KB에서 시작한다.
DATA_JSON_BUDGET_BYTES = 900_000
# 가드에 닿기 전에 보이도록 소프트 경고 임계(예산의 90%)를 둔다.
PAYLOAD_WARN_RATIO = 0.9
# V13-VOL 변동성 base rate 표면은 인라인 키 `timeseries_v13_vol` 하나(실측 2~3KB)로 실린다.
# 전용 예산 24KB(표시 설계서 §3) — 9셀·80% 대역·게이트·caveat 이상으로 자라면 빌드가 실패한다.
TIMESERIES_V13_VOL_BUDGET_BYTES = 24_000
TIMESERIES_V13_VOL_FILENAME = "timeseries_v13_vol.json"
# MTS 표시 진단(U1) 인라인 키 — 배지 ≤6 + basis 3종 접기. 실측 약 3KB(2026-11-11) — 계약 budget_bytes 와 같은 값.
MTS_DISPLAY_DIAGNOSTICS_BUDGET_BYTES = 8_000
TIMESERIES_DAILY_BUDGET_BYTES = 128 * 1024
TIMESERIES_DAILY_FILENAME = "timeseries_daily.json"
TRENDLINES_SUMMARY_BUDGET_BYTES = 16 * 1024
TRENDLINES_ASSET_BUDGET_BYTES = 256 * 1024
TRENDLINES_ASSET_IDS = ("sk-hynix", "soxx", "nasdaq", "sp500", "bitcoin", "dow", "kospi", "samsung", "nvidia", "micron", "mag7")
WANTED_SANS_CSS = (
    "https://cdn.jsdelivr.net/gh/wanteddev/wanted-sans@v1.0.3/"
    "packages/wanted-sans/fonts/webfonts/variable/split/"
    "WantedSansVariable.min.css"
)
FUTURE_DEFERRED_KEYS = (
    "scenario_v5_2", "scenario_v4_shadow", "cross_asset", "era_analog",
    "liquidity", "ai_regime", "multi_year_stress",
)

# Repeated immutable forecast headings dominate the self-contained Pages payload.
# Private-use one-codepoint tokens preserve every character while avoiding an ADR-002
# budget increase. dashboard.js expands the same ordered dictionary on read.
FORECAST_BODY_DICTIONARY = (
    "> **P1 참고 의견 — 자금 결정의 단독 근거 아님** (P3 게이트: 해소 50문항+ & Brier < 0.18 통과 전).",
    "> **P0 참고 의견 — 자금 결정의 단독 근거 아님** (P3 게이트 통과 전).",
    "## [4] Premortem — 이 예측이 크게 틀렸다면",
    "## [1] Outside View — base rate",
    "## [2] Inside View — 보정",
    "## [0] 질문 검증",
    "## [3] 분해 트리",
    "## [5] 최종 출력",
    "## [미검증] 항목",
    "## 리서치 구성",
    "| 증거 | 방향 | 조정 |",
    "| 증거 | 방향 | 평가 |",
    "|---|---|---|",
    "- **핵심 근거 3줄**:",
    "- **관찰 지표 2개**:",
    "- **핵심 근거**:",
    "- **관찰 지표**:",
    "P1 참고 의견 — 자금 결정의 단독 근거 아님",
    "P0 참고 의견 — 자금 결정의 단독 근거 아님",
    "P3 게이트 통과 전",
    "참조 클래스:",
    "최종 확률",
    "required_snapshots",
    "NOT FOUND",
    "확률", "예측", "근거", "출처", "판정", "시나리오", "시장", "기준", "해소",
    "상승", "하락", "최종", "질문", "현재", "발생", "조정", "리스크", "참조",
    "실적", "전망", "분기",
    "general(종합) + devil(데블스 애드버킷) 서브에이전트 2개 병렬 — 증거 부록:",
    "증거 부록(`_r1_evidence.md`)",
    "| ↓ | −2%p |", "| ↓ | −3%p |", "| ↓ | −1%p |", "| ↑ | +2%p |",
    "CME FedWatch", "- **직전 대비**:",
    "| ↓ | −4%p |", "| base rate | 값 |", "| ↑ | +1%p |", "| ↑ | +3%p |", "| ↑ | +4%p |",
    "가이던스", "컨센서스", "서프라이즈", "미검증", "조건부", "인상",
    # Additional repeated source phrases; append to preserve existing token identities.
    "https://advantage.factset.com/hubfs/Website/Resources%20Section/Research%20Desk/Earnings%20Insight/EarningsInsight_082826.pdf",
    "잭슨홀 연설 2026-08-28 — https://www.federalreserve.gov/newsevents/speech/warsh20260828a.htm",
    "Amazon IR, 2026-07-30; https://ir.aboutamazon.com/news-release/news-release-details/2026/Amazon-com-Announces-Second-Quarter-Results/default.aspx",
    "2026-08-28) — https://www.cnbc.com/2026/08/28/-september-fed-decision-now-a-coin-flip-as-rate-hike-odds-increase.html",
    "Premortem — 틀릴 이유 3가지",
    "2026",
    "으로",
    "다.",
    "https://nvidianews.nvidia.com/news/nvidia-announces-financial-results-for-second-quarter-fiscal-2027",
    "에서",
    "기저율",
    "https://www.marketbeat.com/stocks/NASDAQ/AMZN/earnings/",
    "3. **반대 방향",
    "https://www.bls.gov/news.release/empsit.nr0.htm",
    "변동성",
    "FactSet Earnings Insight",
    "상향",
    "매출",
    "공개 전환",
    "source:",
    "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm",
    "가능",
    "- 저장소 내부:",
    "미드텀",
    "거래일",
    "최초 공표",
    "이상",
    "확인",
    "종가",
    "경우.",
    "반영",
    "구조",
    "발표",
    "finance.yahoo.com",
    "가 아니라",
    "직전",
    "최근",
    "사이클",
    "anchor",
    "하향",
    "이며",
    "애널리스트",
    "드리프트",
    "investing.com",
    "대비",
    "헤드라인",
    "마이너스",
    "비공개 제출",
    "https://www.usinflationcalculator.com/inflation/consumer-price-index-release-schedule/",
    "이후",
    "반대",
    "https://www.chicagofed.org/research/data/nfci/current-data",
    "https://fred.stlouisfed.org/series/NASDAQCOM",
    "방향",
    "실제",
    "보다",
    "임계",
    "이므로",
    "윈도우",
    "이라",
    "상장",
    "항목",
    "까지",
    "필요",
    "그대로",
    "경로",
    "12월",
    "/api/global/us_indices/daily_prices/VIX_History.csv",
    "하는",
    "이미",
    "밸류에이션",
    "근원 PCE 3.3%",
    "자사주 매입",
    "추정",
    "연속",
    "고용",
    "26.5%는 Alphabet(지분증권 미실현이익",
    "80% CI:",
    "밑돈다 — 워크다운이 약해 **다음",
    "드로다운",
    "10월",
    "earnings",
    "cnbc.com",
    "이면",
    "회사",
    "영업이익",
    "미스",
    "비트율 86%/78%/76%, 동률 3%",
    "9월",
    "평균",
    "실업률",
    "상방",
    "메모리",
    "매파",
    "base_rates",
    "자체",
    "증거 부록:",
    "지분평가",
    "사실상",
    "공개",
    "FOMC 일정 (9/15-16, 10/27-28",
    "컨센",
    "초과",
    "하방",
    "하면",
    "표본",
    "인플레",
    "이 아니라",
    "터치",
    "이고",
    "회의",
    "유지",
    "앙상블",
    "비트",
    "2027년",
    "확정",
    "조건",
    "여부",
    "동결",
    "달러",
    "국면",
    "가격",
    "MarketBeat",
    "회차",
    "호르무즈",
    "직접",
    "이벤트",
    "불일치",
    "레짐",
    "공급",
    "가이드",
    "NFP −23,000",
    "Investing.com",
    "FRED NASDAQCOM",
    "상태",
    "3%로 **별도 집계**하므로",
    "표기:",
    "전환",
    "이력",
    "에너지",
    "스냅샷",
    "상회",
    "불확실",
    "부분",
    "다만",
    "계절성",
    "3개월",
    "않는",
    "스프레드",
    "보도",
    "최고",
    "실현",
    "산출",
    "모멘텀",
    "research general",
    "Morgan Stanley",
    "https://fred.stlouisfed.org/series/VIXCLS",
    "허들이 높아졌다**. (2",
    "결정",
    "12개월",
    "- CNBC",
    "https://www.sec.gov/cgi-bin/browse-edgar",
    "합계",
    "총이익률",
    "앵커",
    "시점",
    "수요",
    "상단",
    "나스닥",
    "기여",
    "98B)·Amazon($53.4B) 회계",
    "8월",
    "2025",
    "- NVIDIA FQ2 2027",
    "크게",
    "정점",
    "정의",
    "신호",
    "목록",
    "36%, Mag7 ex-2종목 +4.4%",
    "시카고연준 NFCI",
    "주요 동인인 직원 유동성을",
    "점도표",
    "오히려",
    "연말",
    "역사적",
    "여전히",
    "비율이 **36%**로 5년",
    "가장",
    "FactSet은 동률(tie)을",
    "78% + 종목 프리미엄",
    "7월",
    "와 정합.",
    "Forbes / Bill Stone",
    "프리모템",
    "있다",
    "없음",
    "기저효과",
    "구간",
    "ml_auto.md",
    "FOMC",
    "충격",
    "최대",
    "중앙값",
    "중복 보정",
    "정상",
    "저변동",
    "수치",
    "비둘기",
    "마진",
    "두 가지 주의를 [2",
    "데이터",
    "결과",
    "Yahoo Finance",
    "4개 메가캡 중",
    "쓰면 심각한 과대평가가",
    "11월",
    "제외 시 +10.8%, Mag",
    "이번",
    "모델",
    "급등",
    "공식",
    "경유",
    "개정",
    "약 56~58%",
    "TrendForce",
    "4개월",
    "may be a while",
    "존재",
    "잭슨홀",
    "재현",
    "재개",
    "이하로",
    "이는",
    "선거",
    "상반기",
    "부정",
    "모두",
    "만장일치",
    "되므로",
    "돌파",
    "공표",
    "2027",
    "5세션",
    "- Warsh",
    "확대",
    "허들",
    "하단",
    "폭이",
    "집계",
    "종점",
    "제공",
    "실증",
    "수준",
    # Token sequences refer only to earlier entries and decode in reverse order.
    " — https://",
    " https://www.",
    " — ",
    " https://",
    " | \ue022 | −",
    "이 ",
    "가 ",
    "\ue045-0",
    " | \ue021 | +",
    " | \ue022 | ",
    " | \ue021 | ",
    "는 ",
    "로 ",
    "은 ",
    "\ue045-",
    " | 0.",
    " | −",
    " \ue045",
    "\ue047 ",
    "의 ",
    "\ue045년 ",
    "에 ",
    "한\ue047",
    " → ",
    "을 ",
    " −",
    "\ue003 (\ue066: ",
    "**[\ue03d]** \ue0c8 ",
    "를 ",
    "| \ue0e2 | | | **",
    " \ue05d** ",
    " \ue022 ",
    " \ue021 ",
    "이\ue047",
    "\ue046 ",
    "%p |",
    " 수 있\ue047",
    "하지 ",
    "\ue004 (\ue07d별)",
    "%** (\ue08d ",
    " [\ue053 ",
    " 수 있",
    " \ue03f ",
    " 이",
    " | 0",
    " \ue03e | \ue0e9 |",
    "www.\ue092/\ue045/0",
    " 있\ue047",
    ".com/",
    "\ue049 ",
    "년 ",
    "\ue05d** ",
    "\ue03e | \ue0e9 |",
    "**[\ue03d]**",
    "했\ue047",
    "지 않",
    " \ue03a ",
    "## [4] \ue044",
    "도 ",
    " \ue03b",
    "순 \ue027 **",
    "## \ue01b \ue0f2",
    " `forecasts/\ue045/",
    " | +",
    " \ue022",
    " 약 ",
    " \ue081 | \ue018 | ",
    " \ue03f",
    ".com",
    " \ue021",
    "  1. ",
    "  2. ",
    "www.",
    "한 ",
    "/\ue045/",
    "sec.gov/Archives/",
    "federalreserve.go",
    "[\ue053 ",
    "면 ",
    " \ue098 ",
    "- \ue015: **",
    "지 ",
    "\ue02c ",
    " | \ue018 | ",
    " \ue018 ",
    " 전",
    "s/articles/",
    " \ue064 ",
    "고, ",
    " \ue01f",
    "고 ",
    "월 ",
    "\ue00c---|",
    ". **",
    " \ue03a",
    "\ue03d]**",
    " 수 ",
    "_evidence.md`",
    "release",
    " 시 ",
    "된\ue047",
    " 중",
    "), devil(\ue01b ",
    " 미",
    "\ue03f ",
    "| **",
    " 고정",
    " 있",
    " \ue071 ",
    " 시",
    " 지",
    " 약",
    " 정",
    "−2%p",
    " **−",
    "/news",
    " \ue018",
    " 사",
    "general(\ue01b ",
    " \ue05f적",
    "약 ",
    " \ue098",
    " \ue03c ",
    " `data/\ue09e/",
    "boj.or.jp/en/mopo",
    " \ue02a ",
    "%** ",
    "\ue01c \ue055",
    "일 ",
    " \ue050",
    "과 ",
)

# Public UI copy must not imply a target-price product.  Historical ledgers and
# archived model receipts remain byte-for-byte immutable; only the dashboard
# read model is normalized at the presentation boundary.
_PRESENTATION_COPY_REPLACEMENTS = (
    ("목표가격", "단일 가격 제시"),
    ("목표가", "단일 가격 제시"),
)

# 불변 기록을 그대로 전재하는 필드는 어휘 규정의 대상이 아니다.  여기까지 치환하면
# 인용된 제3자 사실(예: "Citi 목표가 $1,400→$1,150")이 개작되고, 화면과 GitHub의
# 불변 파일이 달라져 독자에게는 사후 편집으로 보인다.  규정은 사이트가 스스로 쓰는
# 문장에 적용하고, 전재 필드는 원문 그대로 둔다.
_IMMUTABLE_TRANSCRIPT_KEYS = frozenset({"body", "change_note", "notes"})


def _normalize_presentation_copy(value, *, key=None):
    """Return a JSON-compatible copy with prohibited UI wording normalized."""
    if key in _IMMUTABLE_TRANSCRIPT_KEYS:
        return value
    if isinstance(value, str):
        for source, replacement in _PRESENTATION_COPY_REPLACEMENTS:
            value = value.replace(source, replacement)
        return value
    if isinstance(value, dict):
        return {
            item_key: _normalize_presentation_copy(item, key=item_key)
            for item_key, item in value.items()
        }
    if isinstance(value, list):
        return [_normalize_presentation_copy(item, key=key) for item in value]
    if isinstance(value, tuple):
        return tuple(_normalize_presentation_copy(item, key=key) for item in value)
    return value

# ── 시나리오 흐름 데이터 (정본: reports/md/nasdaq_weekly_scenario_v3_1_1) ──
SCENARIO = {
    "asof": "2026-07-14",
    "anchor": 26107.01,
    "ath": 27093.90,
    "corr10": 24384.51,
    # 오픈웨이트 앙상블(Chronos) 연말 분위수 밴드 — 기간 질의 답변의 통계 근거
    # (정본: reports/md/nasdaq_weekly_scenario_v3_1_1 / ml_auto.md 2026-07-15)
    "bands": {"eoy_median": 27101, "eoy_50": [25501, 28632], "eoy_80": [23842, 30096]},
    "weeks": ["7/14", "7/17", "7/24", "7/31", "8/7", "8/14", "8/21", "8/28", "9/4",
              "9/11", "9/18", "9/25", "10/2", "10/9", "10/16", "10/23", "10/30",
              "11/6", "11/13", "11/20", "11/27", "12/4", "12/11", "12/18", "12/24", "12/31"],
    "paths": {
        "S1": {"label": "상승·ATH 돌파", "prob": 50, "color": "#1d5fd0", "end": 27750,
               "values": [26107, 25950, 25700, 25500, 25750, 26100, 26400, 26700, 26900,
                          27000, 26700, 26300, 25900, 25600, 25800, 26100, 26400, 26900,
                          27200, 27400, 27500, 27600, 27550, 27650, 27700, 27750]},
        "S2": {"label": "상승·ATH 미달", "prob": 16, "color": "#0f8a4c", "end": 26650,
               "values": [26107, 25900, 25650, 25450, 25650, 25950, 26200, 26450, 26650,
                          26800, 26550, 26200, 25850, 25600, 25800, 26050, 26300, 26700,
                          26950, 27120, 26900, 26750, 26650, 26600, 26620, 26650]},
        "S3": {"label": "조정·횡보", "prob": 34, "color": "#cf2f2a", "end": 25450,
               "values": [26107, 25800, 25500, 25200, 24900, 24700, 24500, 24200, 24400,
                          24100, 23900, 23850, 23800, 24000, 24200, 24400, 24600, 24900,
                          25000, 25100, 25200, 25250, 25300, 25350, 25400, 25450]},
    },
    "analog": {"label": "닷컴 아날로그 (참조선 — 시나리오 아님)", "color": "#94a3b8", "clip": 30000,
               "values": [26107, 26918, 25300, 24794, 23943, 24787, 24886, 25925, 26717,
                          27130, 26966, 25752, 25718, 27125, 25671, 26467, 27876, 29152,
                          30269, 31661, 32399, 33083, 34019, 35267, 37301, 38239]},
    "risk": ["중", "중", "중", "중", "중", "저", "중", "고", "중", "중", "고", "고",
             "고", "고", "고", "고", "고", "고", "중", "중", "저", "중", "중", "저", "저", "저"],
    "events": [
        [0, "7/14 CPI 3.5%", 0], [0.45, "7/15–16 ASML·TSMC", 1], [2.64, "7/28–29 FOMC", 0],
        [4, "8/7 고용", 1], [6.71, "8/26 NVDA", 0], [9.64, "9/15–16 FOMC", 1],
        [11.57, "9/29 미드텀 저점 중위", 0], [14.8, "10월말 빅테크", 1],
        [15.64, "10/27–28 FOMC", 0], [16.57, "11/3 중간선거", 1],
        [21.64, "12/8–9 FOMC·산타랠리", 0],
    ],
    "note": ("경로는 확률 가중 평균이 아닌 대표 예시. 리듬 근거는 미드텀 시즌성·FOMC·실적 "
             "캘린더(위상 무관). 확률은 앙상블 prob_above 규칙 상속 (DECISIONS 8-1). "
             "참고 의견 — P3 게이트 전."),
}


def _row(r) -> dict:
    return {k: r[k] for k in r.keys()} if r is not None else {}


def _rows(rs) -> list[dict]:
    return [_row(r) for r in rs]


_CHANGE_NOTE_LIMIT = 320


def _clip_note(line: str) -> str:
    """Truncate with a visible ellipsis — a quoted sentence must not end mid-word silently."""
    return line if len(line) <= _CHANGE_NOTE_LIMIT else line[: _CHANGE_NOTE_LIMIT - 1].rstrip() + "…"


def _change_note(body: str) -> str:
    """Return the round's own change reason for the Decision Journal.

    예측 파일은 회차마다 ``- 직전 대비: rN X% → rM Y% (±Z%p). 근거는 …`` 줄에 변경
    사유를 명시한다. 그 줄을 우선 찾는다 — 첫 문단을 돌려주면 항상 ``[0] 질문 검증``의
    판정기준 재진술이 나와 '왜 확률이 바뀌었나' 자리에 엉뚱한 문장이 인용됐다(검수 2차).
    """
    cleaned: list[str] = []
    for raw in body.splitlines():
        line = re.sub(r"^[>#*+\-\d.\s]+", "", raw).strip()
        line = re.sub(r"[`*_\[\]]", "", line)
        if line:
            cleaned.append(line)
    for line in cleaned:
        if line.startswith(("직전 대비", "직전 회차 대비")) and len(line) >= 18:
            return _clip_note(line)
    return _change_note_fallback(cleaned)


def _change_note_is_fallback(body: str) -> bool:
    """True when no explicit delta line exists and the note is a first-paragraph excerpt."""
    for raw in body.splitlines():
        line = re.sub(r"^[>#*+\-\d.\s]+", "", raw).strip()
        line = re.sub(r"[`*_\[\]]", "", line)
        if line.startswith(("직전 대비", "직전 회차 대비")) and len(line) >= 18:
            return False
    return True


def _change_note_fallback(lines: list[str]) -> str:
    for line in lines:
        if line.startswith("|") or len(line) < 18:
            continue
        lowered = line.lower()
        if any(token in lowered for token in ("투자 자금 결정", "p3 게이트", "question_snapshot", "required_snapshots")):
            continue
        return _clip_note(line)
    return "근거 문서에 기록된 조건을 재검토해 판단을 갱신했습니다."


def _forecast_bodies(root: Path) -> dict[str, dict[str, str]]:
    """forecast_id → 본문 텍스트 (추론 전문 — 상세 뷰용). evidence·TEMPLATE 제외."""
    import frontmatter

    out: dict[str, dict[str, str]] = {}
    fdir = root / "forecasts"
    if not fdir.exists():
        return out
    for path in fdir.rglob("*.md"):
        name = path.stem
        if name.endswith("_evidence") or name.upper() == "TEMPLATE" or "retro" in path.parts:
            continue
        try:
            post = frontmatter.load(str(path))
            body = post.content.strip()
            for index, phrase in enumerate(FORECAST_BODY_DICTIONARY):
                body = body.replace(phrase, chr(0xE000 + index))
            out[name] = {
                "body": body,
                "change_note": _change_note(post.content.strip()),
                "change_note_fallback": _change_note_is_fallback(post.content.strip()),
                "source_uri": path.relative_to(root).as_posix(),
            }
        except Exception:  # noqa: BLE001
            continue
    return out


def build_read_model(
    conn: sqlite3.Connection,
    root: Path,
    *,
    now: datetime | None = None,
) -> dict:
    """18개 질의 + registry + 예측 이력 + ml/market 이력 → 대시보드 read-model."""
    from .registry import compute_due, load_registry

    now = now or datetime.now().astimezone()
    questions = load_registry(root / "questions" / "registry.yaml")
    qmap = {q.question_id: q for q in questions}
    bodies = _forecast_bodies(root)

    # 예측 이력 — 질문별 회차 (forecasts 테이블 + 파일 본문)
    fc_hist: dict[str, list[dict]] = {}
    for r in conn.execute(
        # The browser receives only fields used by the history/detail surfaces.  The
        # database remains the complete audit index; redundant question_id and unused
        # nullable research columns would otherwise consume the static Pages budget on
        # every round.
        "SELECT forecast_id, question_id, round, forecast_ts, probability, ci80_lo, ci80_hi,"
        " method, sources_count, model, research_status FROM forecasts ORDER BY question_id, round"
    ):
        d = _row(r)
        record = bodies.get(d["forecast_id"], {})
        d["body"] = record.get("body", "")
        d["change_note"] = record.get("change_note", "")
        # 변경 사유 줄('직전 대비')이 없어 첫 문단을 발췌한 경우를 표시해, 화면이 발췌를
        # 예측자가 적은 변경 사유처럼 인용하지 않게 한다.
        d["change_note_fallback"] = bool(record.get("change_note_fallback", False))
        d["source_uri"] = record.get("source_uri", "")
        question_id = d.pop("question_id")
        fc_hist.setdefault(question_id, []).append(d)

    # 해소 결과
    resolutions: dict[str, list[dict]] = {}
    for r in conn.execute(
        "SELECT forecast_id, question_id, resolved_date, probability, outcome, brier, notes"
        " FROM resolutions ORDER BY resolved_date"
    ):
        d = _row(r)
        resolutions.setdefault(d["question_id"], []).append(d)

    # 질문 요약 (브라우저용)
    q_summary = []
    for q in questions:
        hist = fc_hist.get(q.question_id, [])
        latest = hist[-1] if hist else None
        q_summary.append({
            "id": q.question_id, "title": q.title, "domain": q.domain,
            "drivers": q.drivers, "status": q.status,
            "deadline": q.deadline.isoformat() if q.deadline else None,
            "deadline_kind": q.deadline_kind,
            "probability_space": "physical_event",
            "n_rounds": len(hist),
            "latest_prob": latest["probability"] if latest else None,
            "latest_ts": latest["forecast_ts"] if latest else None,
            # 모든 회차가 80% 구간을 기록하는데 목록·카드는 확률 한 숫자만 보여줬다(검수 2차).
            "latest_ci80": (
                [latest.get("ci80_lo"), latest.get("ci80_hi")]
                if latest and latest.get("ci80_lo") is not None and latest.get("ci80_hi") is not None
                else None
            ),
            "resolved": q.question_id in resolutions,
            # 판정기준·판정출처는 질문의 정체성이다 — 확률만 있고 '무엇을 어떻게 판정하는가'가
            # 없는 화면을 만들지 않는다. 레지스트리 원문 그대로(첫 예측 이후 변경 금지 규약).
            "resolution": q.resolution,
            "resolution_source": q.resolution_source,
        })

    # ML·시장 이력 (as-of 재구성 + 대조선) — ml_forecasts ensemble + market_implied
    ml_runs = _rows(conn.execute(
        "SELECT run_ts, question_id, prob, threshold FROM ml_forecasts"
        " WHERE model='ensemble' ORDER BY run_ts"))
    market_runs = _rows(conn.execute(
        "SELECT run_ts, question_id, prob, source FROM market_implied ORDER BY run_ts"))

    # 캘리브레이션
    gate = _row(queries.gate_status(conn))
    try:
        gate_all = _row(conn.execute("SELECT * FROM v_gate_status_all").fetchone())
    except Exception:  # noqa: BLE001
        gate_all = {}
    calibration = {
        "gate": gate, "gate_all": gate_all,
        "gate_v2": queries.gate_status_v2(conn),
        "n_excluded": queries.n_excluded_from_primary(conn),
        "curve": _rows(queries.calibration_curve(conn)),
        "brier_by_domain": _rows(queries.brier_summary(conn)),
        "domain_skill": _rows(queries.domain_skill(conn)),
        "murphy": queries.murphy_decomposition(conn),
        "rolling": queries.rolling_brier(conn),
        "shadow": queries.shadow_brier(conn),
    }
    try:
        calibration["benchmark"] = _rows(conn.execute(
            "SELECT * FROM v_benchmark_pairwise"))
    except Exception:  # noqa: BLE001
        calibration["benchmark"] = []

    # due (이번 주 할 일)
    try:
        due = compute_due(
            questions, queries.latest_forecasts(conn), queries.open_rolling_windows(conn),
            queries.resolved_forecast_ids(conn), now,
            latest_probs=queries.latest_probabilities(conn),
            ml_refs=queries.latest_ml_refs(conn, config.ML_REF_MAX_AGE_DAYS))
        due_list = [{"qid": d.question_id, "kind": d.kind, "reason": d.reason,
                     "overdue_days": d.overdue_days} for d in due]
    except Exception:  # noqa: BLE001
        due_list = []

    scenario = scenario_data.load_latest_scenario(root, SCENARIO)
    scenario["horizon_coverage"] = scenario_data.summarize_horizon_coverage(root)
    from .scenario_daily_flow_artifact import dashboard_projection as load_daily_flow_projection
    daily_flow = load_daily_flow_projection(root, scenario)
    from .scenario_v5 import load_current_candidate as load_scenario_v5_candidate
    scenario_v5 = load_scenario_v5_candidate(root, now, maximum_age_trading_days=1)
    if (scenario_v5.get("status") == "unavailable"
            or scenario_v5.get("runtime_gate", {}).get("display_eligible") is False):
        runtime_gate = scenario_v5.get("runtime_gate") or {
            "display_eligible": False,
            "reasons": [scenario_v5.get("reason") or "candidate unavailable"],
        }
        scenario_v5 = {
            "schema_version": 2,
            "status": scenario_v5.get("status", "unavailable"),
            "candidate_id": "scenario_v5_1_time_aligned_legacy_prior_v1",
            "reason": scenario_v5.get("reason") or (
                "No valid fresh Scenario V5.1 research candidate; "
                "the current V5.2 candidate or official legacy fallback remains active."
            ),
            "asof": scenario_v5.get("asof"),
            "generated_at": scenario_v5.get("generated_at"),
            "runtime_gate": runtime_gate,
        }
    from .scenario_v5_2.artifact import dashboard_projection as load_scenario_v5_2_projection
    scenario_v5_2 = load_scenario_v5_2_projection(
        root, now, maximum_age_trading_days=1
    )
    from .display_promotion import load_display_promotion
    display_promotion = load_display_promotion(root, scenario_v5_2)
    from .scenario_v4_shadow import load_shadow
    scenario_v4_shadow = load_shadow(root)
    structural_event = (
        ((scenario.get("structural_forecast") or {}).get("evidence") or {})
        .get("physical_event") or {}
    )
    if structural_event.get("question_id"):
        for row in q_summary:
            if row["id"] == structural_event["question_id"]:
                row["proximity_context"] = structural_event.get("proximity_context")
    from .event_calendar import load_event_forecasts, load_events
    calendar_events = load_events(root)
    event_forecasts = load_event_forecasts(root, now)
    from .event_consensus import load_event_consensus
    event_consensus = load_event_consensus(root, now)
    scenario_history = scenario_data.load_scenario_history(root, scenario)
    from .scenario_track import load_scenario_track
    scenario_track = load_scenario_track(root)
    legacy_context = _latest_context_run(root)
    from .era_analog import build_era_analog
    from .statistics_lab import load_innovation_cycle_current_nasdaq
    era_analog = build_era_analog(
        legacy_context,
        current_ai=load_innovation_cycle_current_nasdaq(root),
    )
    from .cross_asset import load_cross_asset, load_cross_asset_history
    cross_asset = load_cross_asset(root)
    cross_asset_history = load_cross_asset_history(root)
    from .multi_year_stress import build_multi_year_stress
    multi_year_stress = build_multi_year_stress(cross_asset)
    from .market_extensions import load_liquidity, load_scenario_tracker
    from .statistics_lab import statistics_dashboard_projection
    from .ai_capital_cycle import load_ai_regime
    from .o_entry_cohort import load_cohort_summary
    scenario_tracker = load_scenario_tracker(root)
    liquidity = load_liquidity(root)
    statistics_lab = statistics_dashboard_projection(root)
    from .dotcom_overheat import compute_index as _dotcom_overheat_index
    dotcom_overheat = _dotcom_overheat_index(root)
    from .dotcom_overheat_profile import load_profile as _dotcom_overheat_profile
    dotcom_overheat_profile = _dotcom_overheat_profile(root)
    from .dotcom_overheat_v7 import load_influence as _dotcom_overheat_influence
    dotcom_overheat_influence = _dotcom_overheat_influence(root)
    from .dotcom_overheat_v8 import compute as _dotcom_overheat_weighted
    dotcom_overheat_weighted = _dotcom_overheat_weighted(root, v5=dotcom_overheat, profile=dotcom_overheat_profile)
    from .timeseries.artifact import load_projection as load_timeseries_projection
    from .timeseries_v2.artifact import load_projection as load_timeseries_v2_projection
    from .timeseries_v5.artifact import load_projection as load_timeseries_v5_projection
    from .timeseries_v8_display import load_projection as load_timeseries_v8_projection
    timeseries_v1 = load_timeseries_projection(root)
    # An existing V8 pointer owns this surface, including its metadata-only
    # HOLD. Numbers appear only while BOTH sealed and operational gates hold;
    # only a missing V8 pointer falls back to predecessor governance. If a V5
    # pointer exists its PASS/HOLD decision owns the fallback: falling through
    # to an older model would silently hide a V5 operational failure.
    timeseries_v8 = load_timeseries_v8_projection(root)
    timeseries_v5 = load_timeseries_v5_projection(root)
    timeseries = timeseries_v8 or (
        timeseries_v5 if timeseries_v5 is not None
        else (load_timeseries_v2_projection(root) or timeseries_v1)
    )
    # MTS 감시 배지(U1) — 표시 진단 계약이 연 별도 차선. V8 카드 숫자는 위 projection 이 그대로 소유한다.
    try:
        from .mts_display_diagnostics import load_projection as load_mts_display_diagnostics
    except ImportError as exc:          # 차선 결측이 사이트 빌드를 죽이지 않는다 — 배지 0
        mts_display_diagnostics = {"schema_version": 1, "contract_id": "mts_display_diagnostics_v1",
                                   "status": f"unavailable:{type(exc).__name__}", "display_only": True,
                                   "numbers_changed": False, "auto_reforecast": False,
                                   "notice": "참고 의견, 매매 신호 아님", "basis_mixing": "prohibited",
                                   "badges": [], "live": None}
    else:
        mts_display_diagnostics = _guard_mts_display_diagnostics_budget(
            load_mts_display_diagnostics(root, timeseries=timeseries))
    # V13-VOL 변동성 base rate — 가격 카드(timeseries 슬롯)와 결합하지 않는 별도 표면.
    # 로더는 항상 dict(absent/internal/hold/live)를 돌려주고 숫자는 네 게이트·핀·빌드 시점 신선도가 전부 성립할 때만 싣는다.
    from .timeseries_v13_vol_display import load_projection as load_timeseries_v13_vol_projection
    timeseries_v13_vol = load_timeseries_v13_vol_projection(root, now=now)
    # 라이브 전진 누적 — 홀드아웃(1회 소모된 과거 표본)과 **다른 절**로 싣는다.
    # 판정은 담지 않는다(계약이 셀당 60 전에는 막는다). 예산 검사는 이것까지 포함해서 건다.
    from .timeseries_v13.live_scoreboard import projection as load_v13_live_scoreboard
    try:
        timeseries_v13_vol["live_forward"] = load_v13_live_scoreboard(root)
    except Exception:  # noqa: BLE001 — 누적 표면이 없다고 base rate 카드까지 죽이지 않는다
        timeseries_v13_vol["live_forward"] = {"status": "unavailable"}
    timeseries_v13_vol = _guard_timeseries_v13_vol_budget(timeseries_v13_vol)
    # 시장 심리 표시 표면 — 둘 다 **표시 전용**이고 확률 공간이 아니다.
    # 어떤 예측·시나리오·base rate 와도 산술 결합하지 않는다. 로더는 파일이 없거나
    # 낡으면 숫자 대신 상태만 돌려준다(absent/stale) — 마지막 값을 재사용하지 않는다.
    from .fear_greed import (components_projection as load_fear_greed_components,
                             projection as load_fear_greed_projection)
    from .vix_surface import load_projection as load_vix_projection
    market_mood = {
        "vix": load_vix_projection(root, today=now.date()),
        "fear_greed": load_fear_greed_projection(root, today=now.date()),
        # 구성요소 7종 + 같은 축의 NASDAQ — 통계 탭 전용(홈 카드는 쓰지 않는다).
        "fear_greed_components": load_fear_greed_components(root),
    }
    # 아침 8시 최신성 규칙(2026-10-07) — NASDAQ 최신 마감 종가(표시 전용, 시나리오 anchor 와
    # 별개)와 표면별 최신성 판정. 헤더·홈 카드가 '지연' 칩을 그릴 때 쓴다.
    # 판정은 **빌드 시점**에 다시 한다 — 갱신 작업이 통째로 멈춘 날에도 화면이 '지연'을 말하게.
    from .market_quotes import freshness_status, projection as load_nasdaq_latest
    market_mood["nasdaq_latest"] = load_nasdaq_latest(root)
    try:
        market_mood["freshness"] = freshness_status(root, now=now)
    except Exception:  # noqa: BLE001 — 판정 실패가 심리 카드를 죽이지 않게
        market_mood["freshness"] = {"status": "unavailable"}
    from .timeseries_daily6m.display import load_projection as load_timeseries_daily_projection
    timeseries_daily = load_timeseries_daily_projection(root, now=now)
    # 일별 전망 전진 성적(표시 전용) — 해소 원장 요약. 발행본 projection 의 identity(content_hash·
    # projection_hash)를 건드리지 않도록 별도 키로 싣는다. 해소 행이 없으면 숫자 대신 None(화면 '—').
    from .timeseries_daily6m.display import load_forward_record as load_timeseries_daily_record
    timeseries_daily_record = load_timeseries_daily_record(root)
    from .trendlines.display import load_projection as load_trendlines_projection
    trendlines = load_trendlines_projection(root)
    ai_regime = load_ai_regime(root)
    o_entry_cohort = load_cohort_summary(root)
    band_calibration_path = root / "data/scenarios/band_calibration.csv"
    band_calibration_rows: list[dict[str, str]] = []
    try:
        with band_calibration_path.open(encoding="utf-8", newline="") as handle:
            band_calibration_rows = list(csv.DictReader(handle))
    except OSError:
        band_calibration_rows = []
    band_calibration = {
        "status": "ready" if len(band_calibration_rows) >= 60 else "accumulating",
        "probability_space": "scenario_conditional",
        "source_path": "data/scenarios/band_calibration.csv",
        "observations": len(band_calibration_rows),
        "minimum_observations": 60,
        "gate_pass": len(band_calibration_rows) >= 60,
        "latest_asof": (
            band_calibration_rows[-1].get("asof") if band_calibration_rows else None
        ),
        "rows": band_calibration_rows,
    }
    method_changes = []
    try:
        method_changes = [
            json.loads(line) for line in (root / "data/method_changes.jsonl")
            .read_text(encoding="utf-8").splitlines() if line.strip()
        ]
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        method_changes = []
    try:
        defillama_monitor = json.loads(
            (root / "data/source_monitoring/defillama_stablecoins_status.json")
            .read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, TypeError, ValueError):
        defillama_monitor = {
            "status": "not_started", "consecutive_successful_days": 0,
            "required_successful_days": 14, "license_status": "review_required",
            "activation_eligible": False,
        }

    # v2 additive intelligence surfaces. Existing keys remain backward-compatible.
    from .model_registry import arena_rows
    clusters = queries.resolution_clusters(conn)
    corrections = _rows(conn.execute(
        "SELECT * FROM correction_ledger ORDER BY created_at,correction_id"))
    probability_counts = _rows(conn.execute(
        """SELECT probability_space,source_unit,COUNT(*) AS n
           FROM probability_record GROUP BY probability_space,source_unit
           ORDER BY probability_space,source_unit"""))
    db_meta = {row["key"]: row["value"] for row in conn.execute(
        "SELECT key,value FROM db_meta")}
    trust_sources = queries.source_health(conn)
    trust = {
        "sources": trust_sources,
        "index": {
            "branch": db_meta.get("branch", "미산출"),
            "head": db_meta.get("head", "미산출"),
            "source_fingerprint": db_meta.get("source_fingerprint", "미산출"),
            "schema_version": db_meta.get("schema_version", "미산출"),
        },
        "quarantine_count": sum(item["quarantine_count"] for item in trust_sources),
    }
    try:
        ledger_audit = json.loads(
            (root / "docs/generated/ledger_audit.json").read_text(encoding="utf-8"))
        trust["ledgers"] = ledger_audit.get("ledgers", [])
        trust["ledger_summary"] = ledger_audit.get("summary", {})
        trust["ledger_audit_at"] = ledger_audit.get("generated_at")
    except (OSError, json.JSONDecodeError, TypeError):
        trust["ledgers"] = []
        trust["ledger_summary"] = {"status": "audit_unavailable"}
    trust["status"] = _trust_status(trust["ledger_summary"])
    receipts = [{
        "receipt_id": "scenario:current", "label": "현재 시장 시나리오",
        "model": scenario.get("method") or "미산출",
        "dataset": scenario.get("asof") or "미산출",
        "source": scenario.get("source") or "미산출",
        "method": scenario.get("method") or "미산출",
        "limitation": scenario.get("note") or "미산출",
        "commit": db_meta.get("head") or "미산출",
        "lineage": _rows(conn.execute(
            "SELECT upstream_type,upstream_id,relation FROM lineage_edge "
            "WHERE downstream_id='scenario' ORDER BY edge_id")),
    }]
    if cross_asset.get("status") != "blocked":
        receipts.append({
            "receipt_id": "cross-asset:current",
            "label": "NASDAQ·Bitcoin·리츠·주택주 교차자산 비교",
            "model": "downside-beta-plus-conditional-offset-v1",
            "dataset": cross_asset.get("asof") or "미산출",
            "source": " · ".join(
                item.get("label", "") for item in cross_asset.get("sources", [])
                if item.get("label")) or "미산출",
            "method": "공통거래일 수정종가·하락꼬리 beta·조건부 sensitivity",
            "limitation": cross_asset.get("forecast", {}).get("semantics") or "미산출",
            "commit": db_meta.get("head") or "미산출",
            "lineage": _rows(conn.execute(
                "SELECT upstream_type,upstream_id,relation FROM lineage_edge "
                "WHERE downstream_id='cross_asset' ORDER BY edge_id")),
            "requests": cross_asset.get("receipts") or [],
        })
    asof_index = [{
        "asof": item.get("asof"), "generated_at": item.get("generated_at"),
        "snapshot_ref": f"scenario:{item.get('asof')}", "available": True,
    } for item in scenario_history]
    asof_index.extend({
        "asof": item.get("asof"), "generated_at": item.get("generated_at"),
        "snapshot_ref": f"cross-asset:{item.get('asof')}",
        "snapshot_id": item.get("snapshot_id"), "archive": item.get("archive"),
        "revision": item.get("revision"), "correction_id": item.get("correction_id"),
        "available": True,
    } for item in cross_asset_history)
    changelog = [{
        "from": previous.get("asof"), "to": current.get("asof"),
        "anchor_delta": round(float(current.get("anchor", 0)) - float(previous.get("anchor", 0)), 2),
        "scenario_probability_delta": {
            key: int(current.get("paths", {}).get(key, {}).get("prob", 0))
                 - int(previous.get("paths", {}).get(key, {}).get("prob", 0))
            for key in ("S1", "S2", "S3")
        },
    } for previous, current in zip(scenario_history, scenario_history[1:])]
    for previous, current in zip(cross_asset_history, cross_asset_history[1:]):
        def _delta(group: str, field: str) -> float | None:
            left = previous.get(group, {}).get(field)
            right = current.get(group, {}).get(field)
            if not isinstance(left, (int, float)) or not isinstance(right, (int, float)):
                return None
            return round(float(right) - float(left), 3)
        changelog.append({
            "kind": "cross_asset",
            "from": previous.get("snapshot_id"), "to": current.get("snapshot_id"),
            "asof": current.get("asof"), "correction_id": current.get("correction_id"),
            "corr_60d_delta": {
                "bitcoin_nasdaq": _delta("corr_60d", "bitcoin_nasdaq"),
                "realty_income_nasdaq": _delta("corr_60d", "realty_income_nasdaq"),
            },
            "downside_beta_delta": {
                "bitcoin_to_nasdaq": _delta("downside_beta_5y", "bitcoin_to_nasdaq"),
                "realty_income_to_nasdaq": _delta("downside_beta_5y", "realty_income_to_nasdaq"),
            },
        })

    model = {
        "meta": {
            "generated": now.isoformat(timespec="seconds"),
            "phase": gate.get("gate_p3") and "P3" or (gate.get("gate_p2") and "P2" or "P1"),
            "n_questions": len(questions),
            "n_forecasts": sum(len(v) for v in fc_hist.values()),
            "n_resolved": gate.get("n_resolved", 0),
            "cost_month": round(queries.month_cost(conn, now.year, now.month), 2),
            "public_repository_url": config.PUBLIC_REPOSITORY_URL,
        },
        "scenario": scenario,
        "daily_flow": daily_flow,
        "scenario_v5": scenario_v5,
        "scenario_v5_2": scenario_v5_2,
        "display_promotion": display_promotion,
        "scenario_v4_shadow": scenario_v4_shadow,
        "calendar_events": calendar_events,
        "event_forecasts": event_forecasts,
        "event_consensus": event_consensus,
        "scenario_history": scenario_history,
        "scenario_track": scenario_track,
        "analog_context": {
            "status": era_analog["status"],
            "migrated_to": "era_analog",
        },
        "questions": q_summary,
        "forecast_history": fc_hist,
        "resolutions": resolutions,
        "ml_runs": ml_runs,
        "market_runs": market_runs,
        "calibration": calibration,
        "due": due_list,
        "trust": trust,
        "arena": arena_rows(conn),
        "receipts": receipts,
        "asof_index": asof_index,
        "clusters": clusters,
        "corrections": corrections,
        "probability_semantics": {
            "canonical_unit": "fraction", "display_unit": "percent",
            "spaces": {
                "physical_event": "실제 사건 발생 확률",
                "risk_neutral_terminal": "옵션가격 기반 위험중립 종점 분포",
                "path_touch": "경로 중 임계값 접촉 확률",
                "scenario_conditional": "시나리오 엔진 내부 조건부 가중치",
                "reference_only": "결합 금지 참고값",
            },
            "guardrail": "서로 다른 probability_space는 산술 결합하지 않습니다.",
            "counts": probability_counts,
        },
        "changelog": changelog,
        "era_analog": era_analog,
        "cross_asset": cross_asset,
        "scenario_tracker": scenario_tracker,
        "band_calibration": band_calibration,
        "liquidity": liquidity,
        "statistics_lab": statistics_lab,
        "dotcom_overheat": dotcom_overheat,
        "dotcom_overheat_profile": dotcom_overheat_profile,
        "dotcom_overheat_influence": dotcom_overheat_influence,
        "dotcom_overheat_weighted": dotcom_overheat_weighted,
        "timeseries": timeseries,
        "timeseries_v13_vol": timeseries_v13_vol,
        "mts_display_diagnostics": mts_display_diagnostics,
        "market_mood": market_mood,
        "timeseries_daily": timeseries_daily,
        "timeseries_daily_record": timeseries_daily_record,
        "trendlines": trendlines,
        "multi_year_stress": multi_year_stress,
        "ai_regime": ai_regime,
        "o_entry_cohort": o_entry_cohort,
        "source_monitoring": {"defillama_stablecoins": defillama_monitor},
        "method_changes": method_changes,
    }
    from .read_model_contract import assert_valid
    assert_valid(model)
    return _normalize_presentation_copy(model)


def _latest_context_run(root: Path) -> dict | None:
    """ml_history 최신 kind:'context' run — 다중 시대 오버레이·레짐 (커밋 데이터, 정적 안전)."""
    try:
        from .ml.history import iter_history
        latest = None
        latest_knn = None
        for run in iter_history(root):
            if run.get("kind") == "context":
                latest = run
            elif run.get("kind") == "dualdb_model_run" and run.get("model") == "knn_analog":
                latest_knn = run
        if latest_knn is None:
            try:
                latest_knn = json.loads(
                    (root / "data/model_runs/knn_analog_latest.json")
                    .read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError, TypeError, ValueError):
                latest_knn = None
        if latest is not None and latest_knn is not None:
            latest = json.loads(json.dumps(latest))
            analog = latest.setdefault("analog", {})
            analog["model_run_asof"] = latest_knn.get("asof")
            analog["model_run_id"] = latest_knn.get("run_id")
            analog["forward_cases"] = latest_knn.get("neighbors") or []
        return latest
    except Exception:  # noqa: BLE001 — 부재 시 대시보드는 해당 패널만 생략
        return None


def load_template(*, include_qr: bool = True) -> str:
    """소스 partial을 단일 HTML shell로 조립한다.

    The standalone audit snapshot omits the optional QR encoder so the core
    read model remains inside its fixed 900 KiB budget.  GitHub Pages keeps the
    encoder and therefore preserves the customer sharing control.
    """
    shell = TEMPLATE.read_text(encoding="utf-8")
    styles = DASHBOARD_STYLES.read_text(encoding="utf-8")
    script_parts = [DASHBOARD_LOOKUP_SCRIPT.read_text(encoding="utf-8")]
    if include_qr:
        script_parts.append(DASHBOARD_QR_SCRIPT.read_text(encoding="utf-8"))
    script_parts.append(DASHBOARD_SCRIPT.read_text(encoding="utf-8"))
    script = "\n".join(script_parts)
    for marker in ("<!--STYLES-->", "<!--APP_SCRIPT-->", "<!--ANALYTICS-->"):
        if marker not in shell:
            raise ValueError(f"dashboard template marker missing: {marker}")
    # <!--ANALYTICS-->는 여기서 치환하지 않는다 — 자기완결 감사 HTML(embed)에는
    # 외부 스크립트가 들어가면 안 되므로, render_html이 pages 모드에서만 채운다
    # (WEBFONTS와 같은 규칙).
    return shell.replace("<!--STYLES-->", styles).replace("<!--APP_SCRIPT-->", script)


def _analytics_snippet(code: str | None = None) -> str:
    """GoatCounter 스니펫 — 쿠키 없는 집계 페이지뷰 카운터.

    해시 라우팅 대시보드라 기본 pathname 집계로는 모든 방문이 "/" 하나로
    뭉친다. path 콜백으로 해시(#statistics 등)를 경로에 포함시키고,
    hashchange마다 수동 카운트해 화면 단위 유입·이용 통계를 만든다.
    개인 식별 정보는 수집하지 않는다 (GoatCounter는 쿠키·핑거프린팅 없이
    referrer·국가·브라우저·경로만 집계).

    소유자 방문 제외(사용자 지시 2026-09-08): GoatCounter가 공식 지원하는 브라우저
    플래그 ``localStorage.skipgc === 't'`` 를 쓴다 — count.js의 filter()가 이 값을 보면
    초기 카운트와 우리가 hashchange마다 부르는 count() 모두 건너뛴다. 관리자 API 토큰이
    저장된 브라우저는 기본 제외이고, 관리자 화면의 토글(``gc_owner_optout`` 't'/'f')이
    우선한다. count.js보다 앞선 인라인 스크립트에서 플래그를 맞춰야 첫 페이지뷰부터
    빠진다. 브라우저 단위 제외라 다른 기기는 각자 한 번 설정해야 하고, 이미 집계된 과거
    방문은 소급 삭제되지 않는다.
    """
    resolved = GOATCOUNTER_CODE if code is None else code
    if not resolved:
        return ""
    endpoint = f"https://{resolved}.goatcounter.com/count"
    return (
        "<script>(function(){try{var o=localStorage.getItem('gc_owner_optout');"
        "if(o===null&&localStorage.getItem('gc_api_token'))o='t';"
        "if(o==='t')localStorage.setItem('skipgc','t');"
        "else if(o==='f')localStorage.removeItem('skipgc');}catch(e){}})();"
        "window.goatcounter={path:function(){return "
        "location.pathname+location.search+location.hash}};"
        "window.addEventListener('hashchange',function(){"
        "if(window.goatcounter.count)window.goatcounter.count({"
        "path:location.pathname+location.search+location.hash})});</script>"
        f"<script data-goatcounter=\"{endpoint}\" async "
        "src=\"https://gc.zgo.at/count.js\"></script>"
    )


def _future_path_checkpoints(candidate: dict) -> list[dict]:
    dates = (candidate.get("distribution") or {}).get("dates") or []
    scenarios = ((candidate.get("conditional_small_multiples") or {})
                 .get("scenarios") or {})
    if not dates or not scenarios:
        return []
    as_of = datetime.fromisoformat(str(candidate["as_of"])).date()
    observed_dates = [date.fromisoformat(value) for value in dates]
    targets = (
        ("1개월", as_of + timedelta(days=30)),
        ("3개월", as_of + timedelta(days=90)),
        ("2026년 말", date(2026, 12, 31)),
        ("2027년 말", observed_dates[-1]),
    )
    checkpoints = []
    used: set[int] = set()
    anchor_value = (candidate.get("anchor") or {})
    anchor = float((anchor_value.get("close") or 0)
                   if isinstance(anchor_value, dict) else anchor_value or 0)
    for label, target in targets:
        index = min(
            range(len(observed_dates)),
            key=lambda item: abs(observed_dates[item] - target),
        )
        if index in used:
            continue
        used.add(index)
        values = {
            key: round(float(row["bands"]["p50"][index]), 2)
            for key, row in scenarios.items() if row.get("bands", {}).get("p50")
        }
        checkpoints.append({
            "label": label,
            "date": dates[index],
            "p50": values,
            "return_from_anchor": {
                key: round(value / anchor - 1.0, 6) if anchor else None
                for key, value in values.items()
            },
        })
    return checkpoints


def split_daily_flow(read_model: dict) -> tuple[dict, dict | None]:
    """Defer the validated daily chart projection under its own fixed budget."""
    daily = read_model.get("daily_flow") or {}
    if (daily.get("deferred_paths") or {}).get("required") or not daily.get("dates"):
        return read_model, None
    base = dict(read_model)
    base["daily_flow"] = {
        key: daily.get(key) for key in (
            "schema_version", "version", "status", "asof", "anchor", "calendar_end",
            "default_end_index", "source_snapshot_id", "semantic_reference",
            "display_projection_version",
        )
    }
    base["daily_flow"]["deferred_paths"] = {
        "required": True, "loaded": False, "url": DAILY_FLOW_FILENAME,
        "failure_mode": "explicit_daily_flow_unavailable",
    }
    payload = {"schema_version": 1, "contract_id": "daily_flow_route_v1",
               "semantic_reference": daily.get("semantic_reference"), "data": {"daily_flow": daily}}
    size = len(json.dumps(payload, ensure_ascii=False, default=str, separators=(",", ":")).encode("utf-8"))
    if size > DAILY_FLOW_BUDGET_BYTES:
        raise ValueError(f"daily flow budget exceeded: {size} > {DAILY_FLOW_BUDGET_BYTES}")
    if size > DAILY_FLOW_BUDGET_BYTES * PAYLOAD_WARN_RATIO:
        print(f"warning: daily_flow.json {size}B is {size / DAILY_FLOW_BUDGET_BYTES:.1%} of its budget")
    return base, payload


def split_future_paths(read_model: dict) -> tuple[dict, dict | None]:
    """Move route-only arrays into a bounded lazy artifact without mutating input."""
    read_model, _ = split_daily_flow(read_model)
    existing = (read_model.get("scenario_v5_2") or {}).get("deferred_paths") or {}
    if existing.get("required"):
        return read_model, None
    base = dict(read_model)
    deferred = {
        key: base.pop(key) for key in FUTURE_DEFERRED_KEYS if key in base
    }
    candidate = deferred.get("scenario_v5_2") or {}
    candidate_has_paths = bool(candidate.get("conditional_small_multiples"))
    if candidate and not candidate_has_paths:
        # A projection without path arrays (candidate missing, or its content
        # integrity failed) has nothing to defer and no semantic reference to
        # match, so a deferred_paths marker would send the front end into a
        # fetch that can only fail with a misleading network-style error.
        # Keeping the (small) summary inline routes the front end to
        # renderFlow's gate-reason screen instead — no chart is substituted.
        # A closed gate WITH content ("stale_last_valid", owner-approved
        # DECISIONS.md 2026-09-02) defers normally below so the last valid
        # chart can render with its explicit disclosure.
        base["scenario_v5_2"] = candidate
    elif candidate:
        model = candidate.get("model") or {}
        base["scenario_v5_2"] = {
            "schema_version": candidate.get("schema_version"),
            "status": candidate.get("status"),
            "candidate_id": candidate.get("candidate_id"),
            "semantic_reference": candidate.get("semantic_reference"),
            "banner": candidate.get("banner"),
            "as_of": candidate.get("as_of"),
            "runtime_gate": candidate.get("runtime_gate"),
            "governance": candidate.get("governance"),
            "anchor": candidate.get("anchor"),
            "model": {
                "model_id": model.get("model_id"),
                "path_count": model.get("path_count"),
                "hard_event_mapping": model.get("hard_event_mapping"),
            },
            "path_checkpoints": _future_path_checkpoints(candidate),
            "deferred_paths": {
                "required": True,
                "loaded": False,
                "url": FUTURE_PATHS_FILENAME,
                "model_content_sha256": candidate.get("model_content_sha256"),
                "failure_mode": "summary_with_explicit_banner",
            },
        }
    era = deferred.get("era_analog") or {}
    context = era.get("context") or {}
    base["era_analog"] = {
        "status": era.get("status"),
        "context": {
            "regime": context.get("regime") or {},
            "breadth": context.get("breadth") or {},
        },
        "deferred": True,
    }
    payload = {
        "schema_version": 1,
        "contract_id": "future_paths_v1",
        "semantic_reference": candidate.get("semantic_reference"),
        "data": deferred,
    }
    payload_bytes = json.dumps(
        payload, ensure_ascii=False, default=str, separators=(",", ":")
    ).encode("utf-8")
    payload_size = len(payload_bytes)
    if candidate_has_paths:
        base["scenario_v5_2"]["deferred_paths"]["payload_sha256"] = hashlib.sha256(payload_bytes).hexdigest()
    if payload_size > FUTURE_PATHS_BUDGET_BYTES:
        raise ValueError(
            f"future paths budget exceeded: {payload_size} > {FUTURE_PATHS_BUDGET_BYTES}"
        )
    if payload_size > FUTURE_PATHS_BUDGET_BYTES * PAYLOAD_WARN_RATIO:
        print(
            f"warning: future_paths.json {payload_size}B is "
            f"{payload_size / FUTURE_PATHS_BUDGET_BYTES:.1%} of its budget"
        )
    return base, payload


def _guard_mts_display_diagnostics_budget(projection: dict) -> dict:
    """MTS 표시 진단 인라인 키 크기 가드(U1) — 초과는 빌드 실패, 90% 부터 경고."""
    payload_size = len(json.dumps(
        projection, ensure_ascii=False, default=str, separators=(",", ":")
    ).encode("utf-8"))
    if payload_size > MTS_DISPLAY_DIAGNOSTICS_BUDGET_BYTES:
        raise ValueError(
            f"mts_display_diagnostics budget exceeded: {payload_size} > {MTS_DISPLAY_DIAGNOSTICS_BUDGET_BYTES}"
        )
    if payload_size > MTS_DISPLAY_DIAGNOSTICS_BUDGET_BYTES * PAYLOAD_WARN_RATIO:
        print(
            f"warning: mts_display_diagnostics {payload_size}B is "
            f"{payload_size / MTS_DISPLAY_DIAGNOSTICS_BUDGET_BYTES:.1%} of its budget"
        )
    return projection


def _guard_timeseries_v13_vol_budget(projection: dict) -> dict:
    """V13-VOL 인라인 표면의 크기 가드 — 예산 초과는 빌드 실패, 90% 부터 경고."""
    payload_size = len(json.dumps(
        projection, ensure_ascii=False, default=str, separators=(",", ":")
    ).encode("utf-8"))
    if payload_size > TIMESERIES_V13_VOL_BUDGET_BYTES:
        raise ValueError(
            f"timeseries_v13_vol budget exceeded: {payload_size} > {TIMESERIES_V13_VOL_BUDGET_BYTES}"
        )
    if payload_size > TIMESERIES_V13_VOL_BUDGET_BYTES * PAYLOAD_WARN_RATIO:
        print(
            f"warning: timeseries_v13_vol {payload_size}B is "
            f"{payload_size / TIMESERIES_V13_VOL_BUDGET_BYTES:.1%} of its budget"
        )
    return projection


def split_forecast_bodies(read_model: dict) -> tuple[dict, dict | None]:
    """Move reasoning bodies out of the first-paint payload into a deferred artifact.

    ``forecast_history`` 의 구조화 필드(확률·구간·출처 수·회차)는 목록·차트·홈 화면이
    첫 페인트에 읽으므로 base 에 남긴다. ``body`` 만 분리한다 — 이 값은 질문 상세
    드릴다운(``renderDetail`` → ``reasoningText``)에서만 쓰인다.

    키는 인덱스가 아니라 ``forecast_id`` 다. 인덱스로 묶으면 회차가 하나 끼어들 때 본문이
    다른 회차에 붙는데, 그 오류는 화면에 아무 신호 없이 조용히 틀린다. ``forecast_id`` 가
    없는 행은 본문을 인라인으로 남긴다 — 쪼개다 잃는 것보다 무거운 편이 낫다.

    Pages 전용이다. 자기완결 embed 는 fetch 가 없어 분리가 곧 삭제이므로
    :func:`_limit_embed_inline_bodies` 가 그대로 담당한다.
    """
    history = read_model.get("forecast_history")
    if not isinstance(history, dict) or not history:
        return read_model, None
    bodies: dict[str, str] = {}
    stripped: dict[str, list] = {}
    for question_id, rows in history.items():
        carried = []
        for row in rows:
            if isinstance(row, dict) and row.get("body") and row.get("forecast_id"):
                bodies[str(row["forecast_id"])] = row["body"]
                carried.append({k: v for k, v in row.items() if k != "body"})
            else:
                carried.append(row)
        stripped[question_id] = carried
    if not bodies:
        return read_model, None
    base = dict(read_model)
    base["forecast_history"] = stripped
    # 화면이 '본문이 원래 없는 회차'와 '지연 로드 대기 중'을 구별할 수 있어야 한다.
    # 구별하지 못하면 로딩 중 상태를 '근거 원문 없음'으로 잘못 표시한다.
    base["forecast_bodies"] = {
        "required": True,
        "loaded": False,
        "url": FORECAST_BODIES_FILENAME,
        "key_field": "forecast_id",
        "count": len(bodies),
        "reason": "data_json_size_budget",
        "full_payload": "/api/data",
    }
    payload = {
        "contract_id": "forecast_bodies_v1",
        "key_field": "forecast_id",
        "bodies": bodies,
    }
    payload_size = len(json.dumps(
        payload, ensure_ascii=False, default=str, separators=(",", ":"),
    ).encode("utf-8"))
    if payload_size > FORECAST_BODIES_BUDGET_BYTES:
        raise ValueError(
            f"forecast bodies budget exceeded: {payload_size} > "
            f"{FORECAST_BODIES_BUDGET_BYTES}"
        )
    if payload_size > FORECAST_BODIES_BUDGET_BYTES * PAYLOAD_WARN_RATIO:
        print(
            f"warning: {FORECAST_BODIES_FILENAME} {payload_size}B is "
            f"{payload_size / FORECAST_BODIES_BUDGET_BYTES:.1%} of its budget"
        )
    return base, payload


def split_statistics_data(read_model: dict) -> tuple[dict, dict | None]:
    """Move statistics-only chart coordinates into an independently bounded route artifact."""
    existing = (read_model.get("statistics_lab") or {}).get("deferred_data") or {}
    if existing.get("required"):
        return read_model, None
    if "statistics_lab" not in read_model:
        return read_model, None
    base = dict(read_model)
    statistics_lab = base.pop("statistics_lab")
    if statistics_lab.get("status") != "ok":
        base["statistics_lab"] = statistics_lab
        return base, None
    base["statistics_lab"] = {
        "schema_version": statistics_lab.get("schema_version"),
        "dataset_id": statistics_lab.get("dataset_id"),
        "status": statistics_lab.get("status"),
        "generated_at": statistics_lab.get("generated_at"),
        "as_of": statistics_lab.get("as_of"),
        "cycle_alignment": statistics_lab.get("cycle_alignment"),
        "chart_count": len(statistics_lab.get("charts") or []),
        "source_count": len(statistics_lab.get("sources") or []),
        "deferred_data": {
            "required": True,
            "loaded": False,
            "url": STATISTICS_DATA_FILENAME,
            "failure_mode": "summary_with_explicit_error",
        },
    }
    payload = {
        "schema_version": 1,
        "contract_id": "statistics_route_v1",
        "data": {"statistics_lab": statistics_lab},
    }
    payload_bytes = json.dumps(
        payload, ensure_ascii=False, default=str, separators=(",", ":")
    ).encode("utf-8")
    payload_size = len(payload_bytes)
    base["statistics_lab"]["deferred_data"]["payload_sha256"] = hashlib.sha256(payload_bytes).hexdigest()
    if payload_size > STATISTICS_DATA_BUDGET_BYTES:
        raise ValueError(
            f"statistics data budget exceeded: {payload_size} > {STATISTICS_DATA_BUDGET_BYTES}"
        )
    if payload_size > STATISTICS_DATA_BUDGET_BYTES * PAYLOAD_WARN_RATIO:
        print(
            f"warning: statistics.json {payload_size}B is "
            f"{payload_size / STATISTICS_DATA_BUDGET_BYTES:.1%} of its budget"
        )
    return base, payload


def split_trendlines_data(read_model: dict) -> tuple[dict, dict[str, dict]]:
    """Bound and pin independent asset files without changing source snapshots."""
    projection = read_model.get("trendlines")
    if not projection or "details" not in projection:
        return read_model, {}
    summary = {key: value for key, value in projection.items() if key != "details"}
    assets, sidecars = [], {}
    seen = set()
    for original in summary.get("assets", []):
        asset = dict(original)
        asset_id = asset.get("asset_id")
        if asset_id not in TRENDLINES_ASSET_IDS or asset_id in seen:
            raise ValueError("trendlines asset identity invalid")
        seen.add(asset_id)
        detail = projection["details"].get(asset_id)
        if asset.get("status") in {"ready", "stale", "unverified_display"}:
            if not isinstance(detail, dict) or detail.get("asset_id") != asset_id or detail.get("status") != asset.get("status"):
                raise ValueError("trendlines ready detail missing or mismatched")
            if asset.get("status") == "unverified_display":
                if (detail.get("contract_id") != "trendlines_research_display_v1"
                        or detail.get("publication_class") != "research_source"
                        or detail.get("verified_source") is not False
                        or detail.get("numbers_visible") is not True
                        or detail.get("official_forecast_write") is not False
                        or detail.get("source_context") != "user_authorized_public_html_research"
                        or detail.get("source_identity", {}).get("rights_status") != "uncertified_research_source"
                        or detail.get("source_identity", {}).get("price_basis") != "provider_reported_ohlc_current_vintage"
                        or detail.get("adjustment_verified") is not False
                        or detail.get("historical_signals_available") is not False
                        or asset.get("publication_class") != "research_source"
                        or asset.get("verified_source") is not False
                        or asset.get("numbers_visible") is not True
                        or asset.get("official_snapshot_status") != "hold"):
                    raise ValueError("trendlines unverified research disclosure invalid")
            for key in ("snapshot_id", "as_of", "content_hash"):
                if not asset.get(key) or asset[key] != detail.get(key):
                    raise ValueError(f"trendlines detail metadata mismatch: {key}")
            payload = {"schema_version": 1, "contract_id": "trendlines_asset_route_v1", "data": {"trendlines": detail}}
            raw = json.dumps(payload, ensure_ascii=False, default=str, separators=(",", ":"), allow_nan=False).encode("utf-8")
            if len(raw) > TRENDLINES_ASSET_BUDGET_BYTES:
                raise ValueError("trendlines asset budget exceeded")
            asset["deferred_data"] = {
                "required": True, "loaded": False, "url": f"trendlines/{asset_id}.json",
                "asset_id": asset_id, "snapshot_id": asset["snapshot_id"], "as_of": asset["as_of"],
                "content_hash": asset["content_hash"], "payload_sha256": hashlib.sha256(raw).hexdigest(),
            }
            sidecars[asset_id] = payload
        assets.append(asset)
    if seen != set(TRENDLINES_ASSET_IDS):
        raise ValueError("trendlines summary must contain every registered asset")
    summary["assets"] = assets
    raw_summary = json.dumps(summary, ensure_ascii=False, default=str, separators=(",", ":"), allow_nan=False).encode("utf-8")
    if len(raw_summary) > TRENDLINES_SUMMARY_BUDGET_BYTES:
        raise ValueError("trendlines summary budget exceeded")
    return {**read_model, "trendlines": summary}, sidecars


def _reject_public_trendlines_research(model: dict) -> None:
    projection = model.get("trendlines", {})
    rows = list(projection.get("assets", [])) + list(projection.get("details", {}).values())
    if any(row.get("status") == "unverified_display" or row.get("publication_class") == "research_source"
           or row.get("contract_id") == "trendlines_research_display_v1" for row in rows):
        raise ValueError("private research price data cannot be exported through standard dashboard writers")


def _trendlines_output_path(output: Path, relative: str) -> Path:
    destination = output.resolve()
    target = (destination / relative).resolve()
    if not target.is_relative_to(destination):
        raise ValueError("trendlines output escapes the requested destination")
    return target


def _write_trendlines_sidecars(sidecars: dict[str, dict], output: Path) -> None:
    # These per-asset files are replaceable public outputs. Source receipts, engine
    # archives and ledgers are never deleted when current permission is closed.
    for asset_id in TRENDLINES_ASSET_IDS:
        if asset_id not in sidecars:
            _trendlines_output_path(output, f"trendlines/{asset_id}.json").unlink(missing_ok=True)
    for suffix in ("js", "css"):
        target = _trendlines_output_path(output, f"assets/trendlines.{suffix}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((DASHBOARD_PARTS / f"trendlines.{suffix}").read_bytes())
    for asset_id, payload in sidecars.items():
        if asset_id not in TRENDLINES_ASSET_IDS:
            raise ValueError("trendlines output asset identity invalid")
        target = _trendlines_output_path(output, f"trendlines/{asset_id}.json")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(payload, ensure_ascii=False, default=str, separators=(",", ":"), allow_nan=False), encoding="utf-8")


def _trendlines_assets_metadata(prefix: str) -> str:
    metadata = {}
    for suffix in ("js", "css"):
        raw = (DASHBOARD_PARTS / f"trendlines.{suffix}").read_bytes()
        metadata[suffix] = {"url": f"{prefix}.{suffix}", "integrity": "sha256-" + base64.b64encode(hashlib.sha256(raw).digest()).decode("ascii")}
    return "window.__TRENDLINES_ASSETS__ = " + json.dumps(metadata, separators=(",", ":")) + ";"


def split_timeseries_daily_data(read_model: dict) -> tuple[dict, dict | None]:
    """Pin one bounded daily route artifact without changing forecast history."""
    projection = read_model.get("timeseries_daily")
    if not projection or (projection.get("deferred_data") or {}).get("required"):
        return read_model, None
    if projection.get("numbers_visible") is not True:
        return read_model, None
    payload = {
        "schema_version": 1,
        "contract_id": "timeseries_daily_route_v1",
        "data": {"timeseries_daily": projection},
    }
    serialized = json.dumps(payload, ensure_ascii=False, default=str, separators=(",", ":"), allow_nan=False)
    size = len(serialized.encode("utf-8"))
    if size > TIMESERIES_DAILY_BUDGET_BYTES:
        raise ValueError(f"timeseries daily budget exceeded: {size} > {TIMESERIES_DAILY_BUDGET_BYTES}")
    if size > TIMESERIES_DAILY_BUDGET_BYTES * PAYLOAD_WARN_RATIO:
        print(f"warning: timeseries_daily.json {size}B is {size / TIMESERIES_DAILY_BUDGET_BYTES:.1%} of its budget")
    # Fits and audit comparisons travel with the detailed route payload too.
    # Keeping them in the base defeats lazy delivery when a HOLD becomes ready.
    summary_keys = {
        "schema_version", "model_id", "model_version", "status", "numbers_visible",
        "probability_unit", "probability_space", "run_id", "as_of", "anchor_date",
        "anchor", "content_hash", "projection_hash", "calendar_end_date",
        "forecast_end_date", "horizon_sessions", "path_count", "gate", "evidence",
        "predictive_validation", "exogenous_assumption", "combined_with_existing_models",
        "footnote",
    }
    summary = {key: value for key, value in projection.items() if key in summary_keys}
    summary["deferred_data"] = {
        "required": True, "loaded": False, "url": TIMESERIES_DAILY_FILENAME,
        "run_id": projection.get("run_id"), "as_of": projection.get("as_of"),
        "anchor_date": projection.get("anchor_date"), "content_hash": projection.get("content_hash"),
        "payload_sha256": hashlib.sha256(serialized.encode("utf-8")).hexdigest(),
        "failure_mode": "explicit_error_without_substitution",
    }
    return {**read_model, "timeseries_daily": summary}, payload


def _compact_embed_forecast_history(read_model: dict) -> dict:
    """Keep active latest reasoning inline and link archived rounds to source.

    Pages and API modes retain the complete read model.  The standalone embed
    has a fixed 900 KiB contract, so superseded forecast bodies are omitted
    only at this serialization boundary. Bodies for resolved questions are
    archived the same way because they are no longer an active forecast view.
    Their structured fields and immutable ``source_uri`` remain available,
    and the input model is never mutated.
    """
    history = read_model.get("forecast_history")
    if not isinstance(history, dict):
        return read_model
    resolved = {
        row.get("id") for row in (read_model.get("questions") or [])
        if isinstance(row, dict) and row.get("status") == "resolved"
    }
    compacted = dict(read_model)
    compacted["forecast_history"] = {
        question_id: [
            (
                {key: value for key, value in row.items() if key != "body"}
                if index < len(rows) - 1 or question_id in resolved else dict(row)
            )
            for index, row in enumerate(rows)
        ]
        for question_id, rows in history.items()
    }
    return compacted


def split_band_calibration_rows(
    read_model: dict, *, reason: str = "data_json_size_budget",
) -> tuple[dict, dict | None]:
    """Keep calibration gates inline and preserve every raw row in an archive.

    No browser renderer consumes these rows. The archive retains all columns,
    row order and original values, including the summary and source metadata.
    The read model, API response and immutable CSV are never modified.
    """
    band = read_model.get("band_calibration")
    if not isinstance(band, dict) or "rows" not in band:
        return read_model, None
    if not isinstance(band["rows"], list):
        raise ValueError("band calibration rows must be a list")
    payload = {
        "schema_version": 1,
        "contract_id": "band_calibration_archive_v1",
        "data": {"band_calibration": band},
    }
    raw = json.dumps(
        payload, ensure_ascii=False, default=str, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8")
    if len(raw) > BAND_CALIBRATION_BUDGET_BYTES:
        raise ValueError(
            f"band calibration archive budget exceeded: {len(raw)} > "
            f"{BAND_CALIBRATION_BUDGET_BYTES}"
        )
    if len(raw) > BAND_CALIBRATION_BUDGET_BYTES * PAYLOAD_WARN_RATIO:
        print(
            f"warning: {BAND_CALIBRATION_FILENAME} {len(raw)}B is "
            f"{len(raw) / BAND_CALIBRATION_BUDGET_BYTES:.1%} of its budget"
        )
    compacted = dict(read_model)
    archived = {key: value for key, value in band.items() if key != "rows"}
    archived["rows_archived"] = {
        "archived": True,
        "row_count": len(band["rows"]),
        "reason": reason,
        "source_path": band.get("source_path"),
        "full_payload": BAND_CALIBRATION_FILENAME,
        "url": BAND_CALIBRATION_FILENAME,
        "contract_id": payload["contract_id"],
        "payload_sha256": hashlib.sha256(raw).hexdigest(),
        "payload_bytes": len(raw),
    }
    compacted["band_calibration"] = archived
    return compacted, payload


def _write_band_calibration_sidecar(payload: dict | None, output: Path) -> None:
    target = output / BAND_CALIBRATION_FILENAME
    if payload is None:
        # This is a replaceable public output, never a source ledger.
        target.unlink(missing_ok=True)
        return
    target.write_bytes(json.dumps(
        payload, ensure_ascii=False, default=str, separators=(",", ":"),
        allow_nan=False,
    ).encode("utf-8"))


def _compact_embed_band_calibration(read_model: dict) -> dict:
    """Link unrendered rows to the lossless archive written beside the embed."""
    compacted, _ = split_band_calibration_rows(read_model, reason="embed_size_budget")
    return compacted


# Append-only governance sections keep gaining provenance columns that the UI
# never renders, so the standalone embed used to track that growth row by row.
# An explicit allowlist of rendered fields bounds the fixed 900 KiB contract
# against future column growth.  Each section below has a single consumer in
# dashboard.js and the listed fields are exactly the ones it reads; Pages
# ``data.json``, ``/api/data`` and the immutable sources keep every column.
EMBED_RENDERED_FIELDS = {
    # dashboard.js decisionJournal(): filters on kind, renders the rest.
    "method_changes": ("kind", "date", "title", "reason", "snapshot_id", "report"),
    # dashboard.js correction-card: status/field_name/old_value/reason only.
    "corrections": ("status", "field_name", "old_value", "reason"),
    # dashboard.js calendar strip + scenario event overlay.
    "calendar_events": (
        "event_id", "source_id", "source_url", "title", "date",
        "status", "kind", "time_et", "ticker",
    ),
    # dashboard.js records page: receipt.commit/dataset/limitation/model/source (+label·method).
    # `requests`(cross_asset 수집 영수증 목록, ~6 KB)·`lineage`·`receipt_id` 는 화면이 읽지 않는다.
    "receipts": ("label", "model", "dataset", "source", "method", "limitation", "commit"),
}
# Nested list sections under a dict parent — same rule, same disclosure (2026-10-21, 임베드 예산 소진 대응).
# dashboard.js trust page reads ledgers: id·path·kind·cadence·status·file_count·row_count·latest_date·
# missing_trading_days·growth_last_30d; sources: source_id·name·status·state_label·asof·license_status·
# vintage_capability·freshness_sla_hours·provider·contract·quarantine_count.
EMBED_RENDERED_NESTED_FIELDS = {
    "trust": {
        "ledgers": ("id", "path", "kind", "cadence", "status", "file_count", "row_count",
                    "latest_date", "missing_trading_days", "growth_last_30d"),
        "sources": ("source_id", "name", "provider", "status", "state_label", "asof",
                    "freshness_sla_hours", "vintage_capability", "license_status", "contract",
                    "quarantine_count"),
    },
}
# Rows the embed never renders: dashboard.js decisionJournal() filters method_changes on kind === "method".
EMBED_ROW_FILTERS = {
    "method_changes": lambda row: row.get("kind") == "method",
}


def _project_embed_rows(read_model: dict) -> dict:
    """Carry only rendered columns (and rendered rows) for append-only list sections in the embed.

    Mirrors the resolved-forecast-body and band-calibration archival: transport
    changes, information does not.  The dropped column names (and dropped row
    counts) are disclosed in ``embed_field_projection`` so a reader of the
    standalone snapshot can see what was omitted and where the complete payload
    lives.  The input model is never mutated.
    """
    projected = dict(read_model)
    sections: dict[str, dict] = {}

    def _project(rows: list, allowed: tuple, keep_row=None) -> tuple[list, dict | None]:
        kept_rows = [row for row in rows if keep_row is None or not isinstance(row, dict) or keep_row(row)]
        dropped = sorted({
            field
            for row in kept_rows if isinstance(row, dict)
            for field in row if field not in allowed
        })
        dropped_rows = len(rows) - len(kept_rows)
        if not dropped and not dropped_rows:
            return rows, None
        out = [
            {field: value for field, value in row.items() if field in allowed}
            if isinstance(row, dict) else row
            for row in kept_rows
        ]
        info = {"row_count": len(kept_rows), "kept_fields": list(allowed), "dropped_fields": dropped}
        if dropped_rows:
            info["dropped_rows"] = dropped_rows
        return out, info

    for key, allowed in EMBED_RENDERED_FIELDS.items():
        rows = read_model.get(key)
        if not isinstance(rows, list) or not rows:
            continue
        out, info = _project(rows, allowed, EMBED_ROW_FILTERS.get(key))
        if info is None:
            continue
        projected[key] = out
        sections[key] = info
    for parent, children in EMBED_RENDERED_NESTED_FIELDS.items():
        parent_value = read_model.get(parent)
        if not isinstance(parent_value, dict):
            continue
        new_parent = None
        for child, allowed in children.items():
            rows = parent_value.get(child)
            if not isinstance(rows, list) or not rows:
                continue
            out, info = _project(rows, allowed)
            if info is None:
                continue
            if new_parent is None:
                new_parent = dict(parent_value)
            new_parent[child] = out
            sections[f"{parent}.{child}"] = info
        if new_parent is not None:
            projected[parent] = new_parent
    if sections:
        projected["embed_field_projection"] = {
            "projected": True,
            "reason": "embed_size_budget",
            "full_payload": "data.json",
            "sections": sections,
        }
    return projected


# Reasoning bodies are the largest single term in the embed and they scale with
# the number of active questions, not with feature work.  Under the ADR-002
# budget they all fit -- _compact_embed_forecast_history has already dropped the
# superseded and resolved ones, so what remains is one per active question.
# This limit is now a backstop against a pathological single body rather than a
# routine cap: it sits above the active-question count so it does not bite in
# normal operation, and rounds beyond it keep every structured field and their
# immutable source_uri.  Pages data.json and /api/data keep every body.
EMBED_INLINE_BODY_LIMIT = 40


def _limit_embed_inline_bodies(read_model: dict) -> dict:
    """Inline only the newest reasoning bodies; link the older ones.

    Applied after :func:`_compact_embed_forecast_history`, which has already
    dropped superseded and resolved bodies.  What remains is one body per
    active question, which still outgrows the fixed contract as the registry
    fills.  Rounds beyond the limit keep every structured field and their
    ``source_uri``; the omission is disclosed in ``embed_body_budget``.  The
    input model is never mutated.
    """
    history = read_model.get("forecast_history")
    if not isinstance(history, dict):
        return read_model
    carried = sorted(
        (
            (str(row.get("forecast_ts") or ""), question_id, index)
            for question_id, rows in history.items()
            for index, row in enumerate(rows)
            if isinstance(row, dict) and row.get("body")
        ),
        reverse=True,
    )
    if len(carried) <= EMBED_INLINE_BODY_LIMIT:
        return read_model
    keep = {(qid, index) for _, qid, index in carried[:EMBED_INLINE_BODY_LIMIT]}
    limited = dict(read_model)
    limited["forecast_history"] = {
        question_id: [
            row if (question_id, index) in keep or not row.get("body")
            else {key: value for key, value in row.items() if key != "body"}
            for index, row in enumerate(rows)
        ]
        for question_id, rows in history.items()
    }
    limited["embed_body_budget"] = {
        "limited": True,
        "reason": "embed_size_budget",
        "inline_bodies": EMBED_INLINE_BODY_LIMIT,
        "linked_bodies": len(carried) - EMBED_INLINE_BODY_LIMIT,
        "full_payload": "data.json",
        "source_field": "source_uri",
    }
    return limited


def _trust_status(summary: dict) -> str:
    """Overall health comes from the audit that measures something; an unread audit is not health."""
    if summary.get("status") == "audit_unavailable":
        return "degraded"
    return "degraded" if summary.get("violation") or summary.get("stalled") else "ok"


def render_html(read_model: dict, mode: str = "embed") -> str:
    shell = _compact_static_bundle(load_template(include_qr=mode != "embed"))
    webfonts = ""
    if mode == "pages":
        # 관리자 게이트 문구("토큰은 goatcounter.com 외 어디로도 전송되지 않습니다")를 실제로
        # 강제하는 장치가 CSP다. 스크립트는 자기 자신과 GoatCounter 카운터, 스타일·글꼴은
        # jsDelivr(Wanted Sans), 네트워크는 자기 origin·GoatCounter·고정 BTC 일봉 파일로 제한한다.
        # 자기완결 감사 HTML(embed)에는 넣지 않는다 — 외부 호스트명이 들어가면 안 된다.
        gc_host = f"https://{GOATCOUNTER_CODE}.goatcounter.com" if GOATCOUNTER_CODE else ""
        csp = "; ".join(filter(None, (
            "default-src 'none'",
            "script-src 'self' 'unsafe-inline'" + (" https://gc.zgo.at" if gc_host else ""),
            "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net",
            "font-src https://cdn.jsdelivr.net data:",
            "img-src 'self' data: blob:" + (f" {gc_host}" if gc_host else ""),
            "connect-src 'self' https://coin-spectrum.com/api/v1/history/bitcoin.json" + (f" {gc_host}" if gc_host else ""),
            # Public read-only charts are cross-origin frames, never dashboard scripts.
            "frame-src https://esi-trade.vercel.app/chart/embed https://www.tradingview-widget.com/embed-widget/advanced-chart/ https://esi-trade.vercel.app/chart/s/" if mode == "pages" else "",
            "manifest-src 'self'",
            "base-uri 'none'",
            "form-action 'none'",
        )))
        webfonts = "\n".join((
            f'<meta http-equiv="Content-Security-Policy" content="{csp}">',
            '<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>',
            f'<link rel="preload" as="style" href="{WANTED_SANS_CSS}" crossorigin>',
            f'<link rel="stylesheet" href="{WANTED_SANS_CSS}" crossorigin>',
        ))
    shell = shell.replace("<!--WEBFONTS-->", webfonts)
    shell = shell.replace(
        "<!--OWNER_LOGIN-->",
        '<a class="admin-entry owner-login" style="right:76px;opacity:1" href="https://jins-investing-private-charts.jovial-frog-4374.chatgpt.site/#trendlines/nasdaq" rel="noreferrer noopener" target="_blank" aria-label="개인 작업공간 로그인">개인 작업공간</a>'
        if mode == "pages" else "",
    )
    shell = shell.replace(
        "<!--ANALYTICS-->", _analytics_snippet() if mode == "pages" else ""
    )
    scenario = read_model.get("scenario") or {}
    asof = scenario.get("asof") or "latest registered snapshot"
    og_title = f"Jin's Investing Prediction · {asof}"
    og_description = "조건부 시장 시나리오를 불변 기록과 함께 읽습니다. 단일 가격 제시·투자자문이 아닙니다."
    og_image = "https://sung-jinpark.github.io/Jin-s-investing-prediction/og/market-snapshot.png"
    og_meta = "\n".join((
        f'<meta property="og:title" content="{html_lib.escape(og_title, quote=True)}">',
        f'<meta property="og:description" content="{html_lib.escape(og_description, quote=True)}">',
        '<meta property="og:type" content="website">',
        '<meta property="og:url" content="https://sung-jinpark.github.io/Jin-s-investing-prediction/">',
        f'<meta property="og:image" content="{og_image}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{html_lib.escape(og_title, quote=True)}">',
        f'<meta name="twitter:description" content="{html_lib.escape(og_description, quote=True)}">',
        f'<meta name="twitter:image" content="{og_image}">',
    ))
    shell = shell.replace("<!--OG_META-->", og_meta)
    if mode == "embed":
        read_model, _ = split_statistics_data(read_model)
        read_model, _ = split_daily_flow(read_model)
        read_model, _ = split_future_paths(read_model)
        read_model, _ = split_timeseries_daily_data(read_model)
        read_model, _ = split_trendlines_data(read_model)
        read_model = _compact_embed_forecast_history(read_model)
        read_model = _limit_embed_inline_bodies(read_model)
        read_model = _compact_embed_band_calibration(read_model)
        read_model = _project_embed_rows(read_model)
        # Compact only the embedded JSON. Source CSS/JS remain readable and testable;
        # removing JSON's repeated separator spaces keeps the standalone snapshot compact.
        blob = json.dumps(
            read_model, ensure_ascii=False, default=str, separators=(",", ":")
        )
        data_script = (
            f'<script>window.__FUTURE_PATHS_URL__ = "{FUTURE_PATHS_FILENAME}";'
            f'window.__DAILY_FLOW_URL__ = "{DAILY_FLOW_FILENAME}";'
            f'window.__STATISTICS_URL__ = "{STATISTICS_DATA_FILENAME}";'
            f'window.__TIMESERIES_DAILY_URL__ = "{TIMESERIES_DAILY_FILENAME}";'
            'window.__TRENDLINES_URL__ = "trendlines/";'
            + _trendlines_assets_metadata("assets/trendlines")
            + f"window.__DATA__ = {blob};</script>"
        )
    elif mode == "pages":
        data_script = (
            '<script>window.__DATA_URL__ = "data.json";'
            f'window.__FUTURE_PATHS_URL__ = "{FUTURE_PATHS_FILENAME}";'
            f'window.__DAILY_FLOW_URL__ = "{DAILY_FLOW_FILENAME}";'
            f'window.__STATISTICS_URL__ = "{STATISTICS_DATA_FILENAME}";'
            f'window.__FORECAST_BODIES_URL__ = "{FORECAST_BODIES_FILENAME}";'
            f'window.__TIMESERIES_DAILY_URL__ = "{TIMESERIES_DAILY_FILENAME}";'
            'window.__TRENDLINES_URL__ = "trendlines/";'
            + _trendlines_assets_metadata("assets/trendlines") + '</script>'
        )
    elif mode == "fetch":
        data_script = (
            '<script>window.__DATA_URL__ = "/api/data";'
            'window.__FUTURE_PATHS_URL__ = "/api/future-paths";'
            'window.__DAILY_FLOW_URL__ = "/api/daily-flow";'
            'window.__STATISTICS_URL__ = "/api/statistics";'
            'window.__TIMESERIES_DAILY_URL__ = "/api/timeseries-daily";'
            'window.__TRENDLINES_URL__ = "/api/trendlines/";'
            + _trendlines_assets_metadata("/assets/trendlines") + '</script>'
        )
    else:
        raise ValueError(f"unknown dashboard render mode: {mode}")
    html = shell.replace("<!--DATA-->", data_script)
    if mode == "embed" and len(html.encode("utf-8")) > DASHBOARD_RAW_BUDGET_BYTES:
        raise ValueError(
            f"dashboard raw size budget exceeded: "
            f"{len(html.encode('utf-8'))} > {DASHBOARD_RAW_BUDGET_BYTES}"
        )
    return html


def _compact_static_bundle(html: str) -> str:
    """Compact authored assets while preserving JavaScript tokens and literal text."""
    def compact_style(match: re.Match[str]) -> str:
        body = re.sub(r"/\*.*?\*/", "", match.group(1), flags=re.S)
        body = "".join(line.strip() for line in body.splitlines())
        body = re.sub(r"\s*([{}:;,>])\s*", r"\1", body).replace(";}", "}")
        return f"<style>{body}</style>"

    def compact_script(match: re.Match[str]) -> str:
        # Line-leading block comments are a substantial part of this source.
        # Keep literals and inline comments intact: a regular expression can
        # contain comment-like text, but cannot start a line with bare /*.
        # Templates and their expressions are retained verbatim, including
        # nested templates and visible multi-line comment-like text.
        body = match.group(1)
        output: list[str] = []
        frames = [{"template": False, "braces": None, "regex": True,
                   "parentheses": [], "control": False}]
        index = 0
        expression_keywords = {
            "return", "throw", "case", "delete", "void", "typeof",
            "instanceof", "in", "of", "yield", "await", "else", "do", "new",
        }
        control_keywords = {"if", "while", "for", "with", "switch", "catch"}
        while index < len(body):
            frame = frames[-1]
            char = body[index]
            if frame["template"]:
                if char == "\\":
                    output.append(body[index:index + 2])
                    index += 2
                    continue
                if char == "`":
                    frames.pop()
                    frames[-1]["regex"] = False
                elif body.startswith("${", index):
                    output.append("${")
                    index += 2
                    frames.append({"template": False, "braces": 1, "regex": True,
                                   "parentheses": [], "control": False})
                    continue
                output.append(char)
                index += 1
                continue
            if char in "\"'":
                end = index + 1
                while end < len(body):
                    if body[end] == "\\":
                        end += 2
                    elif body[end] == char:
                        end += 1
                        break
                    else:
                        end += 1
                output.append(body[index:end])
                index = end
                frame["regex"] = False
                continue
            if body.startswith("//", index):
                end = body.find("\n", index)
                end = len(body) if end < 0 else end
                output.append(body[index:end])
                index = end
                continue
            if body.startswith("/*", index):
                end = body.find("*/", index + 2)
                end = len(body) if end < 0 else end + 2
                comment = body[index:end]
                line_leading = not body[body.rfind("\n", 0, index) + 1:index].strip()
                if not line_leading or any(context["template"] for context in frames):
                    output.append(comment)
                else:
                    # A newline in a comment participates in automatic
                    # semicolon insertion; an inline comment separates tokens.
                    output.append("\n" * comment.count("\n") or " ")
                index = end
                continue
            if char == "/" and frame["regex"]:
                end = index + 1
                in_class = False
                matched_regex = False
                while end < len(body) and body[end] not in "\r\n":
                    if body[end] == "\\":
                        end += 2
                        continue
                    if body[end] == "[":
                        in_class = True
                    elif body[end] == "]":
                        in_class = False
                    elif body[end] == "/" and not in_class:
                        end += 1
                        while end < len(body) and body[end].isalpha():
                            end += 1
                        output.append(body[index:end])
                        index = end
                        frame["regex"] = False
                        matched_regex = True
                        break
                    end += 1
                if matched_regex:
                    continue
            if char == "`":
                frames.append({"template": True, "braces": None, "regex": False})
            elif char == "(":
                frame["parentheses"].append(frame["control"])
                frame["control"] = False
                frame["regex"] = True
            elif char == ")":
                frame["regex"] = frame["parentheses"].pop() if frame["parentheses"] else False
                frame["control"] = False
            elif char == "{":
                if frame["braces"] is not None:
                    frame["braces"] += 1
                frame["regex"] = True
            elif char == "}" and frame["braces"] is not None:
                frame["braces"] -= 1
                if frame["braces"] == 0:
                    frames.pop()
                else:
                    frame["regex"] = False
            elif char.isalpha() or char in "_$":
                end = index + 1
                while end < len(body) and (body[end].isalnum() or body[end] in "_$"):
                    end += 1
                word = body[index:end]
                output.append(word)
                frame["regex"] = word in expression_keywords
                frame["control"] = word in control_keywords
                index = end
                continue
            elif not char.isspace():
                frame["regex"] = char in "([{,:;=!?&|+-*%^~<>"
                frame["control"] = False
            output.append(char)
            index += 1
        lines = []
        for line in "".join(output).splitlines():
            stripped = line.strip()
            if stripped.startswith("//"):
                continue
            lines.append(stripped)
        # 구분자는 **줄바꿈**이어야 한다. 공백으로 합치면 줄 끝 `//` 주석이 그 뒤
        # 파일 전체를 주석으로 삼켜, 빌드는 성공한 채 완전히 죽은 페이지가 나간다
        # (2026-09-11 실측: 주석 한 줄 때문에 DATA 가 정의되지 않아 화면이 비었다).
        # 위 루프는 **줄 전체가 주석인 것만** 지우므로 줄 끝 주석은 그대로 남는다.
        # 줄바꿈은 공백과 같은 1바이트라 압축 손해도 없고, `else` + `if` 가
        # `elseif` 로 붙는 문제도 똑같이 막는다.
        return "<script>" + "\n".join(lines) + "</script>"

    html = re.sub(r"<style>(.*?)</style>", compact_style, html, flags=re.S)
    html = re.sub(r"<script>(.*?)</script>", compact_script, html, flags=re.S)
    return "\n".join(line.strip() for line in html.splitlines() if line.strip())


def write_dashboard(conn: sqlite3.Connection, root: Path) -> Path:
    model = build_read_model(conn, root)
    _reject_public_trendlines_research(model)
    base, statistics_data = split_statistics_data(model)
    base, daily_flow = split_daily_flow(base)
    base, future_paths = split_future_paths(base)
    base, timeseries_daily = split_timeseries_daily_data(base)
    base, trendlines_assets = split_trendlines_data(base)
    base, band_calibration = split_band_calibration_rows(base, reason="embed_size_budget")
    out = root / "reports" / "dashboard.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_html(base, mode="embed"), encoding="utf-8")
    _write_trendlines_sidecars(trendlines_assets, out.parent)
    _write_band_calibration_sidecar(band_calibration, out.parent)
    if daily_flow is not None:
        (out.parent / DAILY_FLOW_FILENAME).write_text(
            json.dumps(daily_flow, ensure_ascii=False, default=str, separators=(",", ":")),
            encoding="utf-8",
        )
    if timeseries_daily is not None:
        (out.parent / TIMESERIES_DAILY_FILENAME).write_text(
            json.dumps(timeseries_daily, ensure_ascii=False, default=str, separators=(",", ":")),
            encoding="utf-8",
        )
    if future_paths is not None:
        (out.parent / FUTURE_PATHS_FILENAME).write_text(
            json.dumps(
                future_paths, ensure_ascii=False, default=str,
                separators=(",", ":"),
            ),
            encoding="utf-8",
        )
    if statistics_data is not None:
        (out.parent / STATISTICS_DATA_FILENAME).write_text(
            json.dumps(
                statistics_data, ensure_ascii=False, default=str,
                separators=(",", ":"),
            ),
            encoding="utf-8",
        )
    # V13-VOL 사이드카 — 로컬 검수용 (배포 형태는 data.json 인라인 키). reports/ 는 미커밋.
    (out.parent / TIMESERIES_V13_VOL_FILENAME).write_text(
        json.dumps(
            model.get("timeseries_v13_vol") or {}, ensure_ascii=False, default=str,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )
    return out


def _write_og_image(model: dict, target: Path) -> None:
    """Render the social preview locally; no browser, CDN or remote font required."""
    from PIL import Image, ImageDraw, ImageFont

    target.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (1200, 630), "#f2eee6")
    draw = ImageDraw.Draw(image)
    def _font(size: int):
        # 러너에 DejaVu가 없으면 예전에는 8px 비트맵 기본 글꼴로 조용히 줄어 확률·고지가 판독
        # 불가였다. 흔한 대체 글꼴을 순서대로 찾고, 마지막에도 크기를 지정한 기본 글꼴을 쓴다.
        for name in ("DejaVuSans.ttf", "Arial.ttf", "arial.ttf", "LiberationSans-Regular.ttf",
                     "NotoSans-Regular.ttf", "FreeSans.ttf"):
            try:
                return ImageFont.truetype(name, size)
            except OSError:
                continue
        try:
            return ImageFont.load_default(size=size)
        except TypeError:  # Pillow < 10.1
            return ImageFont.load_default()

    title_font, label_font, metric_font = _font(56), _font(23), _font(43)
    draw.rounded_rectangle((42, 38, 1158, 592), 30, fill="#fbf8f2", outline="#d8d0c4", width=2)
    draw.rounded_rectangle((42, 38, 62, 592), 10, fill="#27705d")
    draw.text((104, 92), "JIN'S INVESTING / PREDICTION", fill="#27705d", font=label_font)
    draw.text((104, 145), "Market paths, with provenance.", fill="#151815", font=title_font)
    scenario = model.get("scenario") or {}
    paths = scenario.get("paths") or {}
    # 라벨은 사이트의 시나리오 정의(S1 상승·ATH 돌파 / S2 상승·ATH 미달 / S3 조정·횡보)를
    # 영문으로 옮긴 것이다. 'RECOVERY'는 사이트 어디에도 없는 이름이었다.
    labels = [("S1 UPSIDE / ATH BREAK", paths.get("S1", {}).get("prob", 0), "#bf571b"),
              ("S2 UPSIDE / BELOW ATH", paths.get("S2", {}).get("prob", 0), "#c57a10"),
              ("S3 CORRECTION / RANGE", paths.get("S3", {}).get("prob", 0), "#8d2943")]
    for index, (label, value, color) in enumerate(labels):
        left = 104 + index * 320
        draw.text((left, 286), label, fill="#6c6a64", font=label_font)
        draw.text((left, 326), f"{value}%", fill=color, font=metric_font)
    draw.line((104, 433, 1094, 433), fill="#d8d0c4", width=2)
    asof = scenario.get("asof") or "latest"
    draw.text((104, 463), f"AS OF {asof}", fill="#474a45", font=label_font)
    draw.text((104, 520), "CONDITIONAL SCENARIO  ·  NOT INVESTMENT ADVICE", fill="#7a4d10", font=label_font)
    image.save(target, format="PNG", optimize=True)


def write_pages(conn: sqlite3.Connection, out_dir: Path, root: Path) -> Path:
    """GitHub Pages static bundle with a cacheable local JSON data artifact.

    CI에서 커밋된 불변 파일로 DB를 재구축(sync --rebuild)한 뒤 호출한다.
    데이터는 전부 공개 repo에 이미 존재하는 예측 기록 — 새 노출 없음.
    """
    model = build_read_model(conn, root)
    _reject_public_trendlines_research(model)
    base, statistics_data = split_statistics_data(model)
    base, daily_flow = split_daily_flow(base)
    base, future_paths = split_future_paths(base)
    base, forecast_bodies = split_forecast_bodies(base)
    base, timeseries_daily = split_timeseries_daily_data(base)
    base, trendlines_assets = split_trendlines_data(base)
    base, band_calibration = split_band_calibration_rows(base)
    out_dir.mkdir(parents=True, exist_ok=True)
    index = out_dir / "index.html"
    index.write_text(render_html(model, mode="pages"), encoding="utf-8")
    _write_og_image(model, out_dir / "og" / "market-snapshot.png")
    base_json = json.dumps(base, ensure_ascii=False, default=str, separators=(",", ":"))
    base_size = len(base_json.encode("utf-8"))
    if base_size > DATA_JSON_BUDGET_BYTES:
        raise ValueError(
            f"data.json budget exceeded: {base_size} > {DATA_JSON_BUDGET_BYTES}"
        )
    if base_size > DATA_JSON_BUDGET_BYTES * PAYLOAD_WARN_RATIO:
        print(
            f"warning: data.json {base_size}B is "
            f"{base_size / DATA_JSON_BUDGET_BYTES:.1%} of its budget"
        )
    (out_dir / "data.json").write_text(base_json, encoding="utf-8")
    _write_band_calibration_sidecar(band_calibration, out_dir)
    _write_trendlines_sidecars(trendlines_assets, out_dir)
    if daily_flow is not None:
        (out_dir / DAILY_FLOW_FILENAME).write_text(
            json.dumps(daily_flow, ensure_ascii=False, default=str, separators=(",", ":")),
            encoding="utf-8",
        )
    if timeseries_daily is not None:
        (out_dir / TIMESERIES_DAILY_FILENAME).write_text(
            json.dumps(timeseries_daily, ensure_ascii=False, default=str, separators=(",", ":")),
            encoding="utf-8",
        )
    if future_paths is not None:
        (out_dir / FUTURE_PATHS_FILENAME).write_text(
            json.dumps(
                future_paths, ensure_ascii=False, default=str,
                separators=(",", ":"),
            ),
            encoding="utf-8",
        )
    if statistics_data is not None:
        (out_dir / STATISTICS_DATA_FILENAME).write_text(
            json.dumps(
                statistics_data, ensure_ascii=False, default=str,
                separators=(",", ":"),
            ),
            encoding="utf-8",
        )
    if forecast_bodies is not None:
        (out_dir / FORECAST_BODIES_FILENAME).write_text(
            json.dumps(
                forecast_bodies, ensure_ascii=False, default=str,
                separators=(",", ":"),
            ),
            encoding="utf-8",
        )
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")  # _파일 무시 방지
    return index


# ── 서버 모드 (stdlib http.server — 읽기 전용, 라이브 재조회) ──

def serve(root: Path, host: str, port: int) -> None:
    import http.server
    import socketserver

    db_path = root / "db" / "index.db"
    shell = render_html({}, mode="fetch")  # DATA는 /api/data로 fetch

    class Handler(http.server.BaseHTTPRequestHandler):
        def _send(self, body: bytes, ctype: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            if self.path in ("/", "/index.html"):
                self._send(shell.encode("utf-8"), "text/html; charset=utf-8")
            elif self.path in ("/assets/trendlines.js", "/assets/trendlines.css"):
                filename = self.path.removeprefix("/assets/")
                mime = "text/javascript" if filename.endswith(".js") else "text/css"
                self._send((DASHBOARD_PARTS / filename).read_bytes(), mime + "; charset=utf-8")
            elif self.path.startswith("/api/data"):
                # 매 요청마다 라이브 재조회 (읽기 전용 — 새 연결, 쓰기 없음)
                conn = ingest.connect(db_path)
                try:
                    model, _ = split_statistics_data(build_read_model(conn, root))
                    model, _ = split_daily_flow(model)
                    model, _ = split_future_paths(model)
                    model, _ = split_timeseries_daily_data(model)
                    model, _ = split_trendlines_data(model)
                finally:
                    conn.close()
                body = json.dumps(model, ensure_ascii=False, default=str).encode("utf-8")
                self._send(body, "application/json; charset=utf-8")
            elif self.path.startswith("/api/daily-flow"):
                conn = ingest.connect(db_path)
                try:
                    _, daily_flow = split_daily_flow(build_read_model(conn, root))
                finally:
                    conn.close()
                body = json.dumps(daily_flow, ensure_ascii=False, default=str,
                                  separators=(",", ":")).encode("utf-8")
                self._send(body, "application/json; charset=utf-8")
            elif self.path.startswith("/api/future-paths"):
                conn = ingest.connect(db_path)
                try:
                    _, future_paths = split_future_paths(build_read_model(conn, root))
                finally:
                    conn.close()
                body = json.dumps(
                    future_paths, ensure_ascii=False, default=str,
                    separators=(",", ":"),
                ).encode("utf-8")
                self._send(body, "application/json; charset=utf-8")
            elif self.path.startswith("/api/trendlines/"):
                asset_id = self.path.removeprefix("/api/trendlines/")
                if asset_id not in TRENDLINES_ASSET_IDS:
                    self.send_error(404)
                    return
                conn = ingest.connect(db_path)
                try:
                    _, assets = split_trendlines_data(build_read_model(conn, root))
                finally:
                    conn.close()
                if asset_id not in assets:
                    self.send_error(404, "trendlines asset is on hold")
                    return
                body = json.dumps(assets[asset_id], ensure_ascii=False, default=str, separators=(",", ":"), allow_nan=False).encode("utf-8")
                self._send(body, "application/json; charset=utf-8")
            elif self.path.startswith("/api/timeseries-daily"):
                conn = ingest.connect(db_path)
                try:
                    _, daily = split_timeseries_daily_data(build_read_model(conn, root))
                finally:
                    conn.close()
                body = json.dumps(daily, ensure_ascii=False, default=str, separators=(",", ":")).encode("utf-8")
                self._send(body, "application/json; charset=utf-8")
            elif self.path.startswith("/api/statistics"):
                conn = ingest.connect(db_path)
                try:
                    _, statistics_data = split_statistics_data(build_read_model(conn, root))
                finally:
                    conn.close()
                body = json.dumps(
                    statistics_data, ensure_ascii=False, default=str,
                    separators=(",", ":"),
                ).encode("utf-8")
                self._send(body, "application/json; charset=utf-8")
            else:
                self.send_error(404)

        def do_POST(self) -> None:  # noqa: N802 — 읽기 전용 서버: 쓰기 메서드 전면 차단
            self.send_error(405, "read-only dashboard")

        def log_message(self, *a) -> None:  # 콘솔 소음 억제
            pass

    class Server(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
        daemon_threads = True

    with Server((host, port), Handler) as httpd:
        lan = " (LAN 노출 — 읽기 전용 공개 데이터만)" if host not in ("127.0.0.1", "localhost") else ""
        print(f"대시보드 서빙: http://{host}:{port}{lan}")
        print("종료: Ctrl+C")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n서버 종료")
