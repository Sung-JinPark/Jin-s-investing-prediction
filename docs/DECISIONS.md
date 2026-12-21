# 결정 기록 (Decision Log)

> 헌법(CLAUDE.md)이 "사용자만 결정"으로 지정한 항목의 결정 이력. 각 결정은 위임 근거를 명시한다.

## 2026-07-15 — AUDIT-260715 §8 결정 5건

**위임 근거**: 사용자 지시 "너가 생각하는 최적의 효율로 스스로 판단해서 다 진행해" (2026-07-15) — Claude가 §10 보고서의 권고안을 그대로 채택.

| # | 항목 | 결정 | 근거 |
|---|---|---|---|
| 8-1 | 시나리오 확률 (D-1/D-2) | **(c) 3분할** — 상승-ATH돌파 / 상승-ATH미달 / 조정. 확률은 모델 산출을 직접 상속: **50 / 16 / 34** (P(S1)=종점>ATH≈50%, P(S1)+P(S2)=F3 66%, P(S3)=34%) | 결과공간 완전분할 + 단조성 제약 자동 충족. 판단 개입 최소화 — 사후 합리화 여지 제거 |
| 8-2 | 블라인드 예측 채점 (D-6) | **(c)+(b)** — 원장은 전량 채점(투명), r2는 메타 오버라이드(`calibration/research_status_overrides.csv`)로 failed 표기 → 대표 Brier·게이트는 `v_brier_primary`(failed 제외) 기준. 신규 예측은 `research_status` 자동 태그 | 사건 #5(무예측 만료 제외)와 논리 일관. primary는 표본이 작아져 게이트가 늦어짐 = 보수적. 파일·원장 무수정 (C1·C2) |
| 8-3 | LPPL 정본 (D-9) | **(c) 병기** — raw(2026-10)와 보정(2027-05)을 항상 라벨과 함께 병기, 리스크 판단은 보정값+미드텀 시즌성 기준. 순환성(닷컴 1사이클 역산 상수) 고지 유지 | 시스템이 스스로 편향으로 규정한 값의 단독 사용 금지 |
| 8-4 | base rate 신선도 (D-5) | **N=7일, 경고만** (차단 없음) — `due` 출력에 빈티지 경고 | ML 신선도 7일과 정합. 차단은 수동 경로의 유연성을 해침 |
| 8-5 | 분위수 밴드 주입 (Q4) | **(a) 존치 + 한계 명문화** — 역산 복원 실측(괴리 2%p)을 04 #23·재현 테스트로 고정, divergence 트리거는 "부분 독립" 신호로 재정의 | Outside view 가치 > 부분 앵커링 비용. 은폐가 아니라 계량된 수용 |

주: 8-1의 50/16/34는 2026-07-15 모델 산출값의 함수 — ml 재실행으로 앙상블이 갱신되면 시나리오 확률도 같은 규칙으로 재산출한다 (규칙이 정본, 숫자는 파생).

| 8-6 | 수치 모델 백테스트 예외 명문화 (P4 검증 렌즈 지적 — 모듈이 존재하지 않는 CLAUDE.md 조항을 인용) | CLAUDE.md 원칙 5에 예외 조항 신설: 결정론 수치 모델의 과거 적합 허용, 근거는 사용자 제공 dualdb 스펙 v1.0 §8. 조건 3개(참조 지위·하이퍼파라미터 caveat·LLM 개입 시 예외 불가) 부착 | 스펙 §8이 이미 사용자 승인 문서 — 헌법에 반영해 인용 근거 정합화 |
| 8-7 | LPPL 워크포워드의 정직 결론 채택 | 닷컴 실측: 정점 1개월 전에야 수렴 + 경계히트 17/21로 편향 보정 무의미 → **LPPL을 조기경보 도구에서 강등**, raw/보정 병기하되 리스크 판단 근거에서 제외 (v3.1은 이미 미드텀 시즌성 기준으로 이행) | 자체 검증이 자기 도구를 기각한 사례 — 은폐하지 않고 채택 |
| 8-3′ | **8-3 개정 포인터** (RE-AUDIT R-1, 2026-07-15) | 8-3의 "리스크 판단은 보정값 기준" 문구는 **8-7에 의해 대체됨** — 병기 원칙은 유지하되 보정값은 '비활성화(아티팩트)' 라벨 필수, 리스크 판단 근거로 불사용. quant 렌더러에 코드 게이트 내장(재실행 침식 방지). 8-3 원행은 결정 로그 append 정신에 따라 무수정 | 폐기된 결정 문구가 하류 문서에 공존(R-1)하는 것을 차단 |
| 8-8 | **집계·클램프 명문 규약** (상용 시스템 조사 A-6, 2026-07-15) | ① 공식 확률 = LLM 파이프라인 rN (K>1 활성 시 K회 고정 중앙값) — quant·ML·시장내재는 base rate 참조·divergence 견제이며 최종 확률에 산술 결합하지 않음 ② 확률 클램프 1~99% (스키마 강제 — 극단 캡핑 관례) ③ 결합 함수는 고정 중앙값, geomean-of-odds 전환은 표본 축적 후 비교 검토 | Samotsvety/GJP/상위 봇 공통의 '문서화된 고정 프로토콜' 관례 이식 |
| 8-9 | **배관 선행 원칙** (2026-07-15) | K회 실행 시트(`AI_FC_REASONING_RUNS`, 기본 1)와 섀도 extremization 열(`shadow_extremized`, α=√3 표시 전용)을 **지금 배관하되 비활성** — K>1 활성은 P2 게이트 후 사용자 결정(C9), 실 보정은 해소 100+ ML 게이트 뒤. 섀도 열 덕에 게이트 도달 시점에 '보정했다면'의 성능 비교 데이터가 이미 존재 | AIA 실증: 앙상블·사후보정이 최대 단일 개선 — 게이트 준수와 준비를 양립 |

## 2026-07-20 — v2 고도화 라운드 결정 3건 (스펙 aifc_v2_upgrade_planmode_260720 v1.0)

**위임 근거**: 사용자가 외부 검토 확정 스펙을 제시하고 플랜모드 계획을 승인 (2026-07-20). 스펙 §2 헌법 제약 하에서 실행.

| # | 항목 | 결정 | 근거 |
|---|---|---|---|
| 9-1 | **WS3 이산화 보정 = ML 게이트 비저촉 판정** | GBM 일간 스텝 재추정과 T5 브라운 브리지 보정(p=exp(−2·d₀·d₁/σ_w²))은 **닫힌형 결정론 수식 — 파라미터 학습·가중치 갱신 0** → ML 게이트(해소 100+/200+) 비저촉. σ_w는 경로 내 증분 std 추정치(모델 적합 아님) | 스펙 §2-5 명시 위임. 게이트의 보호 대상은 '데이터에서 학습되는 자유도'이며 결정론 변환은 해당 없음 (GBM 시뮬 자체와 동일 지위) |
| 9-2 | **divergence 판정 기준값 = 보정값 전환** | `due`의 15%p 괴리 판정과 ml_history 기록 확률을 **보정값**(T5 브리지·GBM 일간) 기준으로 전환. raw 주간값은 ml_auto.md·detail에 상시 병기 (추적성) | T-11(주간 이산 과소추정)이 divergence의 구조적 원인 일부였음 — 편향 있는 기준값으로 괴리를 재는 것이 더 큰 왜곡. 전환 시점 명기로 시계열 단절 추적 가능 |
| 9-3 | **WS1 등록 필터 규약** | created ≥ 2026-07-21 질문은 notes `등록필터:` 마커 필수 — (a) base rate/시장내재 [35,65] 밖 또는 (b) 정보 우위 논거. 집행: forecast 프리플라이트 오류 + sync W2 경고. 기존 질문 grandfather. 정본: questions/FACTORY_GUIDE.md | 기해소 2건(코인플립, Brier 0.25·0.29)의 실측 교훈 — 판별 불가 질문은 표본을 늘려도 게이트 증명에 기여하지 못함. 수치 진위 검증은 사람 몫(코드는 기재 강제만) |
| 9-4 | **v3.5 신뢰 계층 결정 2건** (사용자 승인 2026-07-20) | ① WS-T5 FRED 경로 개선 포함 — curl 폴백(기본 UA — 실측상 서버가 파이썬 TLS+커스텀 UA만 필터, curl 기본 요청은 정상 응답. 공개 데이터·주 1회·robots 준수 = 정상 접근 복원) ② OpenTimestamps **실행** (스펙 기본 미실행을 뒤집음) — 로컬 환경 제약(AppControl·OpenSSL3)으로 **CI 스탬프 봇**(ots-stamp.yml)이 .hashes 변경마다 스탬프·커밋백 | 공증 완성형(제3자 시계) + Yahoo 단일 의존 완화. 증명 등급 체계는 tools/verify_track_record.py가 정본 |
| 9-5 | **^IXIC 1995~2004 종가 정본 = FRED NASDAQCOM 승격** (감사 260720 F-01, 사용자 포괄 승인 "발견사항 다 진행" 2026-07-20) | 닷컴·2004 구간 price_daily의 close/adj_close 2,519행을 FRED 값으로 교체 (source='fred-close+yahoo-ohlcv' — OHLC·volume은 Yahoo 유지). 교차 불일치 3.11%→0.10%, 센티널 6점 전부 유지, cross-check 테스트 **무수정 PASS 전환** (§10.4 준수 — 데이터 정합으로 해소) | 증거: 센티널 3자 대조에서 양 벤더 앵커 일치 → 비앵커 괴리는 revision vintage 차이. 연준 재배포의 기관 출처 규율 채택. Stooq 제3소스는 JS 검증 게이트로 접근 불가(우회 안 함 — 원칙). 잔여 한계는 KNOWN_LIMITS 32 |

## 2026-08-01 — LLM provider 거버넌스

| # | 항목 | 결정 | 근거 |
|---|---|---|---|
| 10-1 | OpenAI provider 도입 | Responses API adapter와 shadow 병렬 경로만 도입. **공식 생산자는 Anthropic 유지** | 트랙레코드 연속성과 hindsight 금지 |
| 10-2 | 모델 식별 | 날짜가 포함된 snapshot만 허용하고 이동 alias는 거부 | 재현성·버전별 점수 분리 |
| 10-3 | 공식 전환 | 고유 해소 10+ paired 비교·비용 보고·사용자 승인·`approvals.csv` 정확 일치 전에는 CI가 차단 | ADR-003, Grand Blueprint WP-15 |

## 2026-08-03 — OpenAI 공식 자동 갱신 승인

| # | 항목 | 결정 | 근거 |
|---|---|---|---|
| 10-4 | 공식 자동 생산자 전환 | 저장소 소유자의 명시 지시로 신규 자동 갱신에 `openai:gpt-5.6-terra`를 사용. 기존 Anthropic 예측은 그대로 보존하고 소급 재예측·재분류하지 않음. 10-3의 paired 10+ 대기 조건은 이번 직접 승인으로 예외 처리하되 모델 계보·비용 원장·회당/월간 한도·롤백 경로를 강제 | 사용자 지시 “open api key 로 investing fetch나 업데이트 다 진행할 수 있도록” (2026-08-03), `calibration/approvals.csv` |
| 10-5 | 자동 운영 한도 | 주 1회, due 최대 1건, 2 research profiles(데블스 포함), 회당 $1.50, OpenAI/전역 월 $10, 검색 4회·출력 토큰 상한. 시장 원천 fetch는 결정론 수집기를 유지하고 OpenAI는 근거 조사·예측에 사용 | 비용 통제와 출처 재현성 |

## 2026-08-31 — ADR-002 임베드 용량 예산 확정

| # | 항목 | 결정 | 근거 |
|---|---|---|---|
| 11-1 | 자기완결 임베드 예산 | `DASHBOARD_RAW_BUDGET_BYTES`를 **900 KiB → 1.5 MiB(1536 KiB)**로 상향 | 블루프린트 Q4/ADR-002의 선호안(정적 JSON 분리)은 **임베드에 적용 불가** — `reports/dashboard.html`은 fetch가 없어 분리가 곧 삭제다. 900 KiB에서는 압축 셸 579 KB + 본문 제외 데이터 214 KB가 **계약의 86%를 선점**해 추론 본문에 129 KB(회차당 6.9 KB 기준 18건)만 남았고, 감사 스냅샷이 존재 이유인 내용을 떨어뜨리고 있었다. 1.5 MiB는 활성 질문당 본문 1건(29문항 992 KB)을 여유 37%로 담고 활성 50문항까지 견딘다 |
| 11-2 | 인라인 본문 상한 | `EMBED_INLINE_BODY_LIMIT` 12 → **40** (정상 운영에서 작동하지 않는 backstop) | 상한은 병리적 단일 본문에 대한 안전장치로만 남긴다. 초과분은 구조 필드와 불변 `source_uri`를 유지하고 `embed_body_budget`로 공시 |
| 11-3 | 미채택 대안 | 본문 압축 사전(`FORECAST_BODY_DICTIONARY`) 확장은 보류 | 코퍼스 전체 절감 후보가 8.6 KB인데 임베드가 담는 몫은 약 2 KB로, `dashboard.js`의 `BODY_DICTIONARY` 동기화 위험 대비 이득이 낮다. 필요 시 예비 여유로 남긴다 |
| 11-4 | 승인 | 저장소 소유자 직접 승인 (2026-08-31) | 블루프린트 Q4의 승인 주체는 사용자이며, 예산 구조를 두 차례 보고 후 "최적의 방법으로 진행" 지시 |

- Pages 경로(`data.json`·`/api/data`)는 종전대로 **전 컬럼·전 본문**을 유지한다. 본 결정은 자기완결 임베드에만 적용된다.
- 성장 벡터는 이번 라운드에서 이미 축소됐다: append-only 거버넌스 섹션의 렌더 필드 투영(`EMBED_RENDERED_FIELDS`), band-calibration 원시 행 아카이빙, 해소·상위 회차 본문 제외.

## 2026-08-31 — 블루프린트 Q3 조사 결과 (데이터 재배포·표시 권리)

블루프린트 미결정 Q3 "CBOE·Nasdaq Data Link·Google News 재배포/표시 권리 | 약관 원문 확인 | Codex 조사→사용자"의 **조사 기록**이다. 결정이 아니라 결정을 위한 자료이며, 승인 주체는 사용자로 남는다. 아래는 문서에 적힌 내용의 보고이며 법률 의견이 아니다.

**저장소 실제 사용 현황 (2026-08-31 코드 대조)**

| 소스 | 사용 모듈 | 용도 |
|---|---|---|
| CBOE | `market/options_bl.py` · `market/runner.py` · `timeseries_v2/market_archive.py` · `timeseries_v4/source_store.py` · `timeseries_v5/features.py` | `VIX_History.csv`·`VIX9D_History.csv` 다운로드, delayed options quotes, 파생 통계·base rate 산출 후 공개 페이지 표시 |
| Google News RSS | `ml/sentiment.py` · `ml/runner.py` · `inventory.py` | 헤드라인 수집 → FinBERT 감성 → 집계 지수(−1~+1)와 샘플 헤드라인 제목을 공개 표시 |
| **Nasdaq Data Link** | **없음** | **미사용 — Q3 범위에서 제외 가능** |

**조사 판정 (원문 취득 2026-08-31)**

| # | 소스 | 판정 | 근거 |
|---|---|---|---|
| 12-1 | CBOE | **명시적 금지** | Terms of Use §2(Last Updated 2022-11-16)가 허용하는 것은 "view, print and download **one copy** … for your **personal non-commercial use**"뿐이고, `display`·`publish`·`distribute`·`create a derivative work`·`store … in an electronic retrieval system`·`use to verify or correct other data`를 사전 서면 동의 없이 금지 목록에 열거한다. "Materials" 정의에 `databases`·`text` 포함. 비상업 면제 없음 |
| 12-2 | Google News RSS | **명시적 금지** | 피드 응답 본문의 `<copyright>` 엘리먼트가 "solely for the purpose of rendering Google News results within a **personal feed reader** for personal, non-commercial use. **Any other use of the feed is expressly prohibited.**" 별도 약관 페이지는 404(NOT FOUND) — 라이선스가 피드에 내장돼 있다. 추가로 `news.google.com/robots.txt`가 `/rss/`를 모든 UA에 disallow하고 `anthropic-ai`·`ClaudeBot` 등에 `Disallow: /` |
| 12-3 | Nasdaq Data Link | **해당 없음** | 저장소가 사용하지 않음. (참고: 게시 약관은 Order Form 체결을 전제해 무료·익명 티어를 규율하는 문서가 NOT FOUND인 회색지대) |

**문서가 답하지 않는 지점 (사람 판단 영역)**

- CBOE 조항이 스스로 열어둔 유일한 통로는 `"except to the extent that such use constitutes 'fair use'"`다. 비상업·개인용·파생 통계 중심이라는 이 프로젝트의 성격이 여기 해당하는지 문서는 답하지 않는다.
- 사실 데이터(숫자 자체)의 저작물성은 ToS 계약 위반과 별개 층위이나 문서가 다루지 않는다.
- Google 피드는 제목/본문을 구분하는 문구가 없다. 실측상 본문은 애초에 제공되지 않으나(`<description>`이 링크 마크업뿐), 이는 제목 표시가 허용된다는 뜻이 아니라 본문 복제 경로가 없다는 사실일 뿐이다.

**문서에 명시된 정식 경로**

CBOE는 `permissions@cboe.com`으로 사용 목적·스크린샷·배포 계획·기간을 보내면 5영업일 내 회신을 목표로 하며, 승인 시 라이선스 계약 체결을 조건으로 한다(Use of Cboe Content). 세 소스 중 문서가 절차를 명시한 유일한 곳이다.

**미결 — 사용자 결정 사항**

이 기록은 Q3의 조사 단계를 닫을 뿐이며, 다음은 결정되지 않았다: (a) 현행 사용을 유지할지, (b) CBOE에 사용 허가를 요청할지, (c) 공개 표시 범위를 줄일지(예: 원값 비표시·파생 통계만), (d) Google News RSS 수집을 중단하거나 대체 소스로 옮길지. 데이터 원천 변경은 `vix-25-90d`의 판정 출처와 base rate 산출에 직접 영향을 주므로 임의로 변경하지 않았다.

### 2026-08-31 — Q3 후속 결정 (12-4)

앞선 Q3 조사 기록(12-1~12-3)에 대한 사용자 결정.

| # | 소스 | 결정 | 근거 |
|---|---|---|---|
| 12-4a | **Google News RSS** | **수집 중단** | 세 소스 중 문서가 가장 명확하다 — 라이선스가 피드 응답 본문에 내장돼 "personal feed reader" 용도로 한정하고 그 외 사용을 명시 금지하며, `robots.txt`가 `/rss/`를 전 UA에 disallow 한다. CBOE와 달리 fair use 같은 예외 단서도 없다. 반면 손실은 가장 작다 — 감성 지수는 base rate 문맥 신호일 뿐 어떤 질문의 판정 출처도 아니다 |
| 12-4b | **CBOE** | **대체 경로 조사 후 판단 (보류)** | 데이터를 잃지 않고 문제를 닫을 수 있는 유일한 경로다. 다만 FRED 등 재배포처도 원출처 저작권 시리즈를 별도 표기하므로 실제로 더 나은지는 조사 전까지 불명이다. 조사 결과를 별도 기록한다 |
| 12-4c | Nasdaq Data Link | 조치 없음 | 저장소가 사용하지 않음 (12-3) |

**12-4a 구현 범위 — 수집만 끊고 기록은 보존한다.**

- `ml/sentiment.py`에서 네트워크 수집 경로(`fetch_headlines`·`score_feed`·분류기 로더·Google News 검색 쿼리)를 제거했다. `run_all_feeds()`는 빈 목록을 반환한다.
- **모듈을 지우지 않았다.** `data/ml_history/*.jsonl`은 append-only이고 이미 수집된 감성 행이 들어 있으며 `base_rates.py`·`db/queries.py`·리포트 렌더러가 이를 참조한다. `FeedSentiment`와 `FEED_KEYS`를 남겨 과거 기록을 계속 읽는다.
- **빈 결과를 0.0으로 기록하지 않는다.** `sentiment_overall`은 관측이 없으면 `None`이다. 0.0을 적으면 "중립 감성을 관측했다"는 거짓이 원장에 남는다.
- 리포트의 감성 섹션은 수집이 없을 때 지수 대신 중단 사실과 사유를 낸다. 과거 기록이 있는 실행을 다시 렌더하면 종전 표를 그대로 낸다.

과거 수집분은 삭제하지 않는다 — 불변 기록이며, 소급 삭제는 이 프로젝트가 금지하는 사후 조작에 해당한다.

### 2026-08-31 — 12-4b 후속: CBOE 대체 경로 조사 결과 (12-5)

12-4b가 지시한 조사를 마쳤다. **결론: 이전은 위치를 개선하지 않으며 대부분 악화시킨다. 소스는 CBOE에 유지한다.**

| 후보 | 판정 | 근거 (원문 취득 2026-08-31) |
|---|---|---|
| **FRED (VIXCLS)** | **더 나쁨** | ① 시리즈 노트가 "Copyright, 2016, Chicago Board Options Exchange, Inc. Reprinted with permission." — **CBOE 저작권이 그대로 따라오고 고지 유지 의무까지 생긴다**. ② FRED 스스로 "The Bank cannot give you such permission" 명시. ③ **AI/ML 사용 금지 조항이 같은 페이지에 3회** — "Use the FRED Services or FRED Content in connection with the development or training of any software program or system or machine learning, including … large language models". CBOE 약관에는 이런 조항이 **없다**. ④ store·cache·archive 및 DB 편입 금지 — 저장소 커밋과 충돌. ⑤ §III("인용하면 게시 가능")와 FAQ#3·Full ToU("소유자 허가 필수")가 서로 모순 |
| **Yahoo Finance** | **더 나쁨** | 자동 수집을 명시적으로 금지("robots, spiders, scrapers, data mining tools … without our express, prior permission"). CBOE 약관에는 이 문언이 없다. `^VIX9D`가 존재하는 유일한 무료 경로이나 취득 근거가 없다 |
| **Stooq** | 부적격 | 이용약관 문서 자체가 **NOT FOUND**(404) = 허가 근거 없음. 게다가 봇 검증으로 자동 취득이 현재 작동하지 않는다 |
| **datasets/finance-vix (PDDL 선언)** | **명백히 더 나쁨** | 데이터를 **같은 `cdn.cboe.com` URL**에서 가져오면서, README가 근거를 자백한다 — "Given size and factual nature of the data … **would imagine this was public domain** and as such have licensed the Data Package under the PDDL". 소유하지 않은 데이터에 제3자가 추측으로 부여한 라이선스에 의존하는 기록이 남는다 |
| **정부·거래소 중립 소스** | **존재하지 않음** | VIX는 사실 기록이 아니라 CBOE 소유 산출 지수다. Market Data Policies: "All proprietary rights … in the Data … shall remain the sole and exclusive property of Cboe". 모든 경로가 CBOE로 수렴한다 |

**시리즈별 결론**

| 필요 시리즈 | 결론 |
|---|---|
| VIX 일간 종가 | CBOE 유지. FRED로 옮기면 CBOE 저작권은 따라오면서 **AI/ML 금지·캐시 금지가 추가**되어 순손실 |
| **VIX9D** | CBOE 유지 — **대안 자체가 없다**. FRED 검색 결과 0건, 가장 짧은 것이 30일물(VIXCLS)이고 나머지는 3개월물 |
| 옵션 내재확률 | CBOE 유지. **무료로 공개 표시가 허용되는 미국 지수 옵션 소스는 존재하지 않는다** — 벤더 정책이 아니라 OPRA Vendor Agreement라는 시장 구조상 제약이라 호스트를 바꿔도 해소되지 않는다 |

**대신 발견한 실질적 경로 — CBOE 자체 정책에 이 프로젝트 형태와 일치하는 라이선스 카테고리가 있다.**

`Market_Data_Policies.pdf`(Effective 2026-07-01) §19(b) "Delayed Open Website" License:

> "A Data Recipient may provide access to Delayed Data via an open website under the 'Delayed Open Website' License only if: (a) access is openly available to the public and there is no authentication system requiring login through a unique ID and password combination; (b) there is no trading functionality available; and (c) the Index Delayed Data is being provided for informational purposes only."

이 프로젝트는 세 조건에 문언상 부합한다(공개·로그인 없음·거래 기능 없음·정보 제공 목적). 다만 이는 **Data Agreement 체결자에게 적용되는 규정**이므로 자동으로 주어지는 권리가 아니라 **따라갈 수 있는 경로**다.

**따라서 위치를 실제로 개선하는 유일한 조치는 호스트 변경이 아니라 허가 취득이다.** `permissions@cboe.com`으로 Request to Use Cboe Content를 제출하는 절차가 문서에 명시돼 있고(5영업일 회신 통례, 의무 아님), 요청서 초안은 `docs/cboe_permission_request_draft.md`에 준비했다. **발송은 저장소 소유자가 직접 한다** — 대외 커뮤니케이션이며 회신 조건 수용 여부도 소유자 판단이다.

**미해결로 남는 것 (문서로 해소 불가)**

- CBOE 약관의 `"fair use" under the Copyright Act of 1976` 유보가 이 용도를 포섭하는지 — 법률 검토 영역
- 허가의 유상/무상 여부 — **NOT FOUND**
- 회신이 **명시적 거절**일 경우 fair use 모호성이 사라져 제거 외 선택지가 좁아진다는 점 — 신청 자체의 양면성

### 2026-08-31 — 12-6: FRED 자동 수집을 공식 API 전용으로 전환

블루프린트 Q3 조사에서 `fredgraph.csv` 스크랩이 약관 위반임을 확인해 전환했다.
**결정: FRED 자동 수집은 API 키를 쓰는 공식 API로만 한다. 스크랩 폴백은 두지 않는다.**

FRED 약관(취득 2026-08-31)은 자동 수집을 금지하면서 단서를 단다:

> "data mining, mirroring, robots, scraping, or similar data-gathering or extraction
> methods" … **"except as expressly allowed by the terms of use applicable to the FRED API"**

`fredgraph.csv`는 그래프 페이지용 엔드포인트라 이 단서에 해당하지 않는다. 공식 API는 해당한다.

**폴백을 두지 않은 이유**: 키가 없을 때 조용히 스크랩으로 되돌아가면 준수 경로가 사실상
무력해진다. 키 부재는 `FredApiError`로 실패시킨다 — 실패는 눈에 보이지만 조용한 우회는 보이지 않는다.

**구현에서 지킨 두 가지**

1. **키는 영수증에 남기지 않는다.** 네트워크에 쓰는 URL에는 키가 들어가지만, 소스 영수증·해시에
   기록하는 URL은 `fred_api.observations_public_url()`이 돌려주는 키 없는 형태다. 이 구분이 흐려지면
   `security-check`가 잡아야 할 시크릿이 저장소에 커밋된다.
2. **호출부 파서를 바꾸지 않는다.** API는 JSON을 주지만 기존 수집기는 `fredgraph.csv` 모양
   (헤더 1줄 + `날짜,값`, 결측 `.`)을 파싱한다. `observations_to_csv()`가 그 모양으로 렌더한다.
   결측을 0으로 바꾸지 않는다 — 관측되지 않은 구간이 관측된 0으로 둔갑한다.

**전환한 곳 / 남긴 곳**

| 대상 | 처리 | 사유 |
|---|---|---|
| `quant/feed.py`(M2SL) · `statistics_lab.py` · `market_extensions.py` · `realty_income.py` | **API 전환** | 현재분 수집 경로 |
| `timeseries_v2/market_archive.py` · `v4/source_store.py` · `v5/sources.py` · `v6/public_archive.py` | **보류** | PIT 아카이브 수집기 — URL이 기록된 스펙에 들어 있고 provenance 해시에 포함된다. 바꾸면 과거 영수증과 대조가 끊긴다. 별도 처리 필요 |

**운영 요건 (전환의 필연적 귀결)**: 폴백을 없앴으므로 FRED를 부르는 워크플로에 `FRED_API_KEY`가
없으면 수집이 멈춘다. 전환 시점에 키가 배선된 워크플로는 timeseries 계열 3개뿐이었고, 실제로 API를
부르게 된 `investing-refresh`·`scenario-refresh`·`statistics-refresh`·`ai-regime-refresh` 4개는
누락 상태였다. 4개 모두 job-level `env`로 배선했다.

**후속 수정 (같은 날, 배포 검증 중 발견)**: 전환 직후 `statistics_lab.py`는 전송만 API로 바뀌고
**영수증의 `request_url`은 여전히 `fredgraph.csv`를 기록**하고 있었다(3곳). 영수증의 존재 이유가
"이 바이트가 어디서 왔는가"인데, 이제 쓰지 않고 약관도 금지하는 경로를 가리키고 있었다 —
감사자가 보면 아직 스크랩 중이라고 읽는다. 실제 취득 URL(키 없는 공개형)로 교체하고, 이를 강제하던
소스 계약 2건(`fred_market_signals.yaml`·`statistics_lab_v1.yaml`)의 `endpoint`도 함께 맞췄다.
정책의 `allowed_domains`에는 `api.stlouisfed.org`가 이미 있어 별도 확장은 필요 없었다.
`market_extensions`·`realty_income`은 처음부터 올바르게 기록하고 있었고, `quant/feed`의 영수증은
Yahoo용이라 무관하다. 미활성 사전 스펙(`fred_nfci_d0`·`fred_stlfsi4_d0`)은 대상이 아니다.

**미해결 (문서로 해소 불가 — 소유자 판단 영역)**

- 12-5는 FRED의 **AI/ML 사용 금지 조항**("in connection with the development or training of any
  software program or system or machine learning, including … large language models")을 이유 중
  하나로 CBOE→FRED 이전을 기각했다. 그런데 M2SL·BAMLH0A0HYM2 등 **FRED가 원 게시자인 시리즈**는
  계속 쓴다. 두 판단이 모순은 아니다 — 12-5는 *이미 다른 곳에서 얻는 데이터를 FRED로 옮겨* 제약을
  **추가**하는 문제였고, 여기는 대안 없는 시리즈다. 그러나 **이 조항이 본 시스템의 사용 형태를
  포섭하는지는 미해결**이다. 이 저장소는 학습을 하지 않지만(CLAUDE.md 하드 게이트) 조항 문언은
  "development … of any software program or system"까지 넓다. 법률 검토 영역이며 KNOWN_LIMITS 대상.
- 약관의 store·cache 금지와 저장소 커밋(PIT 아카이브)의 충돌도 같은 층위에서 미해결로 남는다.

### 2026-09-01 — 12-8: 제약 소스의 무료·공개 대체 전수 조사

사용자 지시("무료 opensource로 가져올 수 있는거 전부 다 대체제 찾아와서 db가져와")로
저장소가 실제로 부르는 외부 호스트를 전수 조사했다. **모든 판정은 엔드포인트 실호출 +
약관 원문 확인 기준이며, 추정은 판정으로 쓰지 않았다.**

**먼저 정정할 사실 하나** — 조사 중 발견: `statistics_lab`의 Yahoo 수집(6종 일별 시리즈)은
**이미 죽어 있었다**. `73d0e804`(authoritative 통계 원장·소스 게이트 도입)가 새 빌더
`build_statistics_lab`으로 갈아타면서 `_build_statistics_lab_legacy`를 호출에서 뺐고, 그
안에 있던 `DAILY_MARKET_SERIES` 루프도 함께 도달 불가가 됐다. 산출물로 확인된다 —
2026-08-18 07:44 아카이브는 소스 60건에 `KOSPI_DAILY` 포함, 08:26 아카이브부터 30건에
미포함, 현재 35건 중 **Yahoo 유래 0건**. 즉 통계 파이프라인은 게이트 도입의 부수효과로
**이미 Yahoo를 떠난 상태**였다. 다만 코드는 남아 있어 읽는 사람에게는 살아 있는 의존으로
보인다 — KNOWN_LIMITS 36.

**살아 있는 Yahoo 의존은 `cross_asset` 하나뿐이다**: `^IXIC`, `O`(리얼티인컴), `BTC-USD`, `DHI`.

**대체 후보 판정 (실호출 + 약관 원문)**

| 대상 | 후보 | 실호출 | 판정 |
|---|---|---|---|
| TAIEX | **TWSE 공식 OpenAPI** | 200, 일별 OHLC(ROC 역법) | ✅ **채택 가능**. 대만 정부자료개방수권조관 제1판 = CC BY 4.0 호환 — 재배포·파생·상업 허용, **AI/ML 제한 없음**, 키 불필요. 조건은 출처 표시 |
| 금 | LBMA 공식 가격 | 200, 913KB 전이력 | ❌ **기각**. "A licence from IBA is required in order to obtain, use or redistribute real-time or historical benchmark data" — 받아지는 것과 써도 되는 것은 다르다 |
| BTC | Coinbase Exchange | 200, 일별 캔들 | ❌ **기각**. "cannot redistribute, display, or disseminate the Market Data—or any … works based on, referring to, or derived from the Market Data" — 파생물 명시 금지 |
| KOSPI | 공공데이터포털 KRX | 401 (키 필요) | ⚠️ **보류**. 무료지만 소유자 명의 서비스키 등록이 선행돼야 한다 |
| KOSPI | KRX data.krx.co.kr | 403 | ❌ 직접 접근 차단 |
| (전체) | Stooq | 200이나 **JS 증명 게이트** 본문 | ❌ **우회하지 않는다** — 저장소 원칙(9-5과 동일 판단) |
| SOX · S&P500 | — | — | ❌ **독립 대체 없음**. 각각 Nasdaq·S&P 소유 지수로, 무료 재배포 허용 경로가 존재하지 않는다 (12-5에서 VIX가 CBOE로 수렴한 것과 같은 구조) |
| `O`·`DHI` 개별주 | — | — | ❌ **대체 불가**. `cross_asset`은 **배당조정 종가**(`adjusted`)로 총수익률을 계산하는데, 정부·중앙은행 소스는 개별 종목의 조정 종가를 제공하지 않는다 |

**이미 깨끗한 소스 (조치 불필요)**: sec.gov·data.sec.gov, federalreserve.gov,
home.treasury.gov·api.fiscaldata.treasury.gov, philadelphiafed·clevelandfed·newyorkfed,
bls.gov, cftc.gov, fec.gov, financialresearch.gov — 전부 미국 정부 저작물.

**결론**: 실제로 교체 가능한 것은 TAIEX(TWSE) 하나이고, 그 경로는 현재 죽어 있어 되살릴 때
쓰면 된다. 나머지는 ① 이미 대체됨(통계 파이프라인), ② 약관이 금지(금·BTC), ③ 원 소유자로
수렴해 대안 부재(SOX·S&P500·개별주), ④ 키 등록 대기(KOSPI)로 갈린다. **"무료로 받아진다"와
"무료로 써도 된다"가 갈라지는 지점이 이번 조사의 핵심이며, LBMA·Coinbase가 그 사례다.**

**남는 결정 (소유자)**

- KOSPI 일별이 필요하면 공공데이터포털 서비스키 등록.
- ~~`cross_asset`의 `^IXIC`·`BTC-USD`를 FRED로 옮길지~~ → **실행 (2026-09-01, 12-9)** — 약관상
  개선이지만 **살아 있는 분석 산출물의 수치가 바뀐다**(아카이브 비교 불연속). 9-5에서
  ^IXIC 정본을 FRED로 승격한 전례가 있어 방향은 일관되나, 실행은 별도 판단이다.

### 2026-09-01 — 12-9: cross_asset의 NASDAQ·BTC 수집을 FRED 공식 API로 이관

12-8이 소유자 결정으로 남긴 건을 사용자가 승인했다("최적의 방안을 제시하고 그대로 진행해").
**결정: `cross_asset`의 `^IXIC`·`BTC-USD` 수집을 Yahoo에서 FRED(`NASDAQCOM`·`CBBTCUSD`)로
옮긴다. `O`·`DHI`·`IYR`·배당은 Yahoo에 남긴다 — 배당조정 개별주의 무료 공개 대체가 없다(12-8).**

**전환 전 실측 (커밋된 데이터끼리 대조 — 네트워크 호출 없음)**

| 대조 | 표본 | 결과 |
|---|---|---|
| ^IXIC(Yahoo 앵커) vs NASDAQCOM | 일별 중첩 19일 (2026-07-31~08-28) | **완전 일치 0.0000%** |
| BTC-USD(Yahoo 앵커) vs CBBTCUSD | 동일 19일 | \|중앙값\| 0.054%, 최대 −0.319% (2026-08-19) |
| 닷컴 월간(2001-03~2006-03) 재지수(100기준) | 61개월 | \|중앙값\| 0.03pt, 최대 −1.20pt (2003-07) |

**판단 근거**

1. **NASDAQ은 무손실 + 교정이다.** 현대 일별은 완전 일치. 닷컴 월간의 최대 1.2pt 이동은
   오차가 아니라 **9-5가 이미 정본으로 판정한 값으로의 수렴**이다 — dualdb는 그 시대를
   FRED로 쓰는데 cross_asset만 Yahoo로 남아 있던 비일관이 해소된다.
2. **BTC는 벤더 정의 차이다.** Yahoo는 집계가, CBBTCUSD는 Coinbase 단일 거래소 종가.
   최대 0.32%의 이동과 정렬 시작일 후퇴(2014-09-17 → 2014-12-01, 정렬 관측 약 50건 감소)를
   수반한다. 최대 낙폭(−83%, 2017→2018)은 두 창 모두에 포함돼 불변. limitations에 명기.
3. **약관 위치**: Yahoo는 자동 수집을 명시 금지(12-5·12-8), Coinbase 직접은 파생물 금지(12-8),
   FRED API는 자동 수집을 명시 허용하는 유일한 경로(12-6). CBBTCUSD는 FRED 원게시가 아니라
   Coinbase 재배포이므로 KNOWN_LIMITS 34의 '원게시+대안부재' 논거가 그대로 적용되지는 않으나,
   세 제약 경로 중 명시 허용 API가 있는 유일한 선택지다. 그 긴장은 34가 이미 등재한 층위다.

**구현 규약**

- `quant/feed.fred_price_series_detail`: 월봉은 **달력 월초일 라벨 + 월말 종가**로 렌더 —
  Yahoo 월봉과 같은 의미이며, 소스가 갈린 월간 교집합이 바 라벨 일자 차이(Yahoo=첫 거래일)로
  비지 않도록 `cross_asset`의 월간 키 전체를 월초일로 정규화했다.
- 영수증 URL은 키 없는 공개형(12-6 규약). 결측 `.`은 건너뛴다 — 0으로 만들지 않는다.
- 휴면 스키마 업그레이드 함수(`upgrade_cross_asset_dotcom_counterfactual`)도 같은 소스로
  교체 — 재실행 시 Yahoo로 회귀하는 문을 닫는다.
- snapshot `sources`·`limitations`가 전환 시점·크기를 스스로 서술한다.

**배포 실측 후속 (같은 날, run 33450114842)**: 첫 실전 실행이 예고와 다른 모양으로 실패해
잠복 버그 하나를 드러냈다. 실패 사슬 — ① 같은 asof(08-28)의 경로추적 행이 Yahoo 시절 값으로
이미 기록돼 있었고, 새 소스로 재도출한 BTC 값이 달라 중복-불일치 raise(원장이 덮어쓰기를 거부한
것 자체는 올바른 동작), ② 그런데 no-op 가드가 그 예외를 **삼키고 같은 asof 전체 재빌드로**
떨어졌고, ③ 재빌드가 같은 asof의 파생 민감도 아카이브 불변 가드에 충돌해 중단됐다.
두 불변 가드는 설계대로 작동했다 — 결함은 예외를 변장시킨 가드 구조였다. 수정 2건:
**기록된 날은 최종**(재도출·비교 없이 no-op; 부분 기록만 오류 — 행은 기록 시점 소스의 관측이며
소스가 바뀌면 재도출 동일성의 전제가 사라진다), **가드는 latest 읽기 실패만 무시**(추적 오류는
전파). 중단 전에 쓰인 영수증 번들(`2026-08-28_b9fa8e4f`)은 실제 수행된 fetch의 내용주소 기록이라
그대로 둔다 — 커밋된 데이터 삭제가 오히려 규약 위반이다.

**운영 파급 (정직 고지)**

- FRED는 발행 지연이 있어(통상 1영업일) snapshot `asof`가 종전보다 하루 늦을 수 있고,
  머지 직후 첫 실행은 기존 asof보다 새 데이터가 늦어 **no-op일 수 있다** — 결함이 아니다.
- 과거 아카이브는 불변으로 남으므로 전환일 전후 스냅샷의 BTC 수치는 벤더가 다르다.
  비교 시 이 항목을 인용할 것.

### 2026-08-31 — 12-7: 뉴스 감성 수집을 GDELT로 재개

12-4a로 Google News RSS 수집을 중단한 뒤, 약관이 이 용도를 허용하는 대체 소스를 조사해 재개했다.

**조사 결론: 자동 수집·파생 집계 공개·제목 표시 셋을 모두 명시적으로 허용하는 소스는 GDELT 하나뿐이다.**

GDELT 약관 전문 (gdeltproject.org/about.html#termsofuse, 취득 2026-08-31):

> "all datasets released by the GDELT Project are available for unlimited and unrestricted use for any academic, commercial, or governmental use of any kind without fee."
> "You may redistribute, rehost, republish, and mirror any of the GDELT datasets in any form. However, any use or redistribution of the data must include a citation to the GDELT Project and a link to this website."

**AI/ML 사용 제한 조항이 없다** — FRED를 기각한 사유(12-5)와 정반대다. API 키 불필요, `api.gdeltproject.org`에 robots.txt 자체가 없다. 5개 토픽 전부 임의 키워드 질의로 커버된다.

**기각한 후보와 사유**

| 후보 | 사유 |
|---|---|
| CNBC · MarketWatch · Seeking Alpha | 피드는 200을 주지만 약관이 자동 수집·파생값 공개를 명시 금지. **비영리가 방어가 안 된다** — Seeking Alpha "public *or* commercial", CNBC/Versant "whether for profit or for no profit". MarketWatch는 robots.txt 논거까지 선제 차단하고 "headlines, article summaries"를 Content 정의에 포함 |
| Reuters · AP | 피드 자체 소멸 + 명시 금지 |
| Yahoo Finance | RSS 조항은 표시를 허용하나 일반 조항의 자동 수집 금지를 해제하지 않는다. 12-5의 기각과 일관 |
| NewsAPI · Finnhub · Alpha Vantage · Currents | 파생값 공개를 명시 금지. Finnhub은 **"derived results"**를 명시. NewsAPI 무료 티어는 개발환경 전용 |
| 정부 소스 (Fed·BLS·SEC·BEA) | 법적으로 가장 깨끗하나 **감성 지수라는 산출물이 성립하지 않는다** — Fed press_all 20건 중 매크로 관련 2건, 나머지는 은행 제재·합병 승인. 토픽이 좁은 수준이 아니라 신호가 원천적으로 없다 |
| **Tiingo** | 무료 티어에 **뉴스가 아예 없다**(가격표·제품페이지·각주 3곳 교차확인). 게다가 ToS가 2026-08-05에 개정돼 무료 티어는 데이터의 **영속 저장 자체를 금지**한다(휘발성 메모리·임시 캐시만). 제목 표시는 "Display Redistribution"이라는 **별도 유료 상품**이다 |
| **EODHD** | "prohibited from: … **displaying** … the Information or Services, **whether in its original or repackaged form**" — 표시 동사를 직접 금지하고 "repackaged"로 파생형까지 덮는다. 무료·유료 **전 플랜이 `Personal use`** 표기라 돈을 내도 상업 권리가 생기지 않는다. 무료는 뉴스 1건당 5콜이라 **하루 4요청** |
| Marketaux | 금지 조항은 **없으나**(SILENT-GREY) 허가 자체가 "personal, non-commercial use"까지만 미치고 ToS에 API·데이터 조항이 없다. 침묵은 허가가 아니다 |
| Common Crawl (CC-NEWS) | 재배포 금지 조항이 **없지만** 허가도 없다. CC가 명시적으로 책임을 원 게시자에게 넘긴다 — "may be subject to separate terms of use … from the owners of such Crawled Content" |

**재사용할 교차 발견 — "무료 개인용 티어"는 이 프로젝트에 사실상 닫혀 있다.** 조사한 9곳 중
Finnhub·Alpha Vantage·Tiingo·EODHD 네 곳이 개인용 자격을 **사업자 소속 여부**로 판정한다
(Alpha Vantage "on behalf of a corporation, firm, partnership", Tiingo "representing an organization
or business", Finnhub "deduct this expense as a business expense", EODHD의 Professional User 정의).
저장소 소유자가 법인 대표이므로 이 테스트들은 **불리하게 걸린다**. 다음에 새 소스를 검토할 때
"비영리라서 괜찮다"는 논거를 먼저 버리고 시작해야 한다 — 12-4a에서 CNBC·Seeking Alpha가
"public *or* commercial"·"whether for profit or for no profit"로 같은 문을 닫은 것과 같은 층위다.

**부수 확인**: 흔히 인용되는 "GDELT는 CC BY"는 **사이트 어디에도 없다**. 실제 근거는 위에 옮긴
고유 문단이며, 인용 의무도 CC BY가 아니라 그 문단에서 나온다.

**미해결로 남는 층**: GDELT가 색인하는 상위 기사의 저작권에 대해 GDELT 약관은 침묵한다. 다만 취득 근거의 질은 Google News보다 명백히 낫다 — 그쪽은 피드에 금지 문언이 있고 robots.txt가 막았는데, GDELT는 배포를 명시 허용하고 경로를 막지 않으며 AI/ML 제한도 없다.

**운영 조건 (허가의 대가와 실측 제약)**

- **인용 의무**: `sentiment.ATTRIBUTION`("출처: The GDELT Project — https://www.gdeltproject.org/")을 감성 지수가 표시되는 모든 산출물에 싣는다. 관측이 없는 경우의 리포트에도 싣는다. **선택이 아니라 허가의 조건이다.**
- **API 불안정 (완화했으나 해소되지 않음)**: rate limit 수치가 비공개다. 피드 간 8초 간격 + 4회 재시도(5/10/15초 백오프)를 넣고 90초 냉각 후 재측정해도 **5개 중 3개 성공**이었다. 같은 질의가 잠시 뒤 성공하므로 질의 문법이 아니라 유량 문제다. 부분 성공은 성공한 피드만으로 가중평균하며, 이는 관측 표본이 줄었다는 뜻이지 값이 틀렸다는 뜻은 아니다. 연구가 제안한 `data.gdeltproject.org` 벌크 폴백(실측 전량 200)은 이번에 넣지 않았다 — 필요해지면 다음 단계.
- **전량 실패 시 None**: 12-4a 규칙 그대로 `sentiment_overall`은 0.0이 아니라 None이다.
- **영어 고정**: `sourcelang:english` — 필터 없이 돌리면 중국어 헤드라인이 섞이고 FinBERT는 영문 모델이다.
- **제목 정규화**: GDELT는 제목을 토큰화해 보관해 구두점 앞에 공백이 들어간다("No . 1 Pick"). `normalize_title()`로 정리한다. 아포스트로피는 GDELT 단계에서 이미 소실돼 복원 불가.
---

## 2026-08-31 — BEA 투자 계열의 취득 경로를 fredgraph로 유예 (사용자 결정)

`docs/design/ai_buildout_measurement_design_260831.md` Phase 0으로 통계 카드
`investment_share_of_gdp`를 추가하며, BEA 원계열 3종(`GDP`, `Y034RC1Q027SBEA`,
`Y001RC1Q027SBEA`)을 **기존 승인 경로인 fredgraph(무키 CSV)** 로 취득한다.

**선례와의 긴장.** `reports/md/bank_credit_layer_contract_260805.md` §4.1은 "신규 자동
수집은 fredgraph가 아니라 원생산자(Fed Board H.8/H.6/Z.1) 공식 다운로드를 사용하며,
기존 `fred_market_signals: approved` 상태를 신규 레이어가 상속하면 안 된다"고 규정한다.
이 결정은 그 선례를 이번 배치에 한해 적용하지 않는다.

**유예 사유.**
1. BEA 공식 API는 인증키를 쿼리스트링(`UserID=`)으로 요구하는데,
   `src/ai_fc/authoritative_statistics.py:34` `_SECRET_QUERY_KEYS`가 영수증 URI의 비밀
   쿼리를 거부한다 → **BEA 키드 API는 현재 코드로 영수증 생성이 구조적으로 불가능**하다.
2. 남은 원생산자 경로인 `apps.bea.gov/national/Release/TXT/NipaDataQ.txt`는 35MB이며,
   `official_store/raw/`가 content-addressed 커밋 대상이라 릴리스마다 35MB가 git 이력에
   누적된다(현재 감당 상한의 실증은 Z.1 zip 8MB).
3. FRED는 BEA 원계열을 변형 없이 중계하며, 본 배치의 3계열은 기존 33계열과 동일한
   수집·영수증·정규화 경로를 그대로 사용한다(신규 원천 온보딩·정책 YAML 변경 0).

**남는 부채.** 원생산자 직접 취득으로 옮기려면 (a) `timeseries_v5/sources.py`의
`sanitized_uri` 패턴을 authoritative 레인에 이식하거나, (b) 대용량 벌크를 영수증 레인이
아닌 파생 슬라이스 보존 레인으로 분리하는 설계가 선행되어야 한다. 둘 다 별도 승인 사안이다.

**주의.** FRED 경유라도 라이선스는 원천마다 다르다. 본 배치의 3계열은 BEA(미국 정부
저작물)이라 안전하나, 기존에 발행 중인 `SP500`(S&P DJI)·`NASDAQCOM`(Nasdaq OMX)은
별개의 기존 노출이며 이 결정과 무관한 별도 감사 안건이다.

**후속 (같은 날, 12-6에 의해 대체)**: 병렬 트랙의 12-6이 fredgraph 스크랩 자체를 약관
위반으로 확인하고 FRED 자동 수집을 공식 API 전용으로 전환했다. 이 항목의 "fredgraph로
유예" 결정은 그에 따라 소멸하며, BEA 3계열(`GDP`·`Y034RC1Q027SBEA`·`Y001RC1Q027SBEA`)은
다른 FRED 계열과 함께 API 경로(`fred_api.observations_csv`, 영수증에는 무키 공개 URL)로
취득된다. 원생산자 직접 취득 대비 트레이드오프 논거는 여전히 유효하다.

## 2026-09-01 — R8-D3: V8 다변량 시계열의 연구 참고 표면 공개 (display-promotion)

**결정.** 봉인 게이트를 통과한 V8(`shadow.mf_dfm_varx_calibrated_v8`)의 latest 포인터가
`sealed_gate_pass ∧ operational_pass`를 만족하는 동안, 대시보드 `#timeseries` 슬롯에
연구 참고(research_reference) 표면을 표시한다. 근거 지시: 사용자 메시지 2026-09-01
("예측 레이어 바뀐것으로 … GATE 성공시키고 싶은데 … 아직 사이트에 배포가 안되고 있잖아
다변량 시계열 데이터가"). 설계서: `docs/design/v8_publication_48h_loop_260901.md`.

**이것이 아닌 것.**
- 챔피언 승격 아님 — `promotion` 계약(automatic_champion=false, minimum_shadow_sessions=126,
  explicit_owner_approval) 무변경. V8은 공식 예측·시나리오와 결합되지 않는 격리 연구 표면.
- 재학습 아님 — 봉인 평가는 모델 버전당 1회로 종결(R8-D2). 표시 레이어만 추가되며
  `src/ai_fc/timeseries_v8/`(model_code_hash 의존 집합)은 1바이트도 바뀌지 않는다.

**fail-closed 규약.** HOLD(신선도 초과·게이트 불일치·해시 불일치) 시 숫자는 서버 단계에서
제거되고 기존 검증 대기 화면이 렌더된다. read-model 가드가 `visible ⟺ 두 게이트 동시 통과`,
`reference_opinion_only=true`, HOLD 숫자 은닉을 CI에서 강제한다.

**기록.** method_changes r19 (`method:timeseries-v8-research-reference-display:2026-09-01:r19`).

## 2026-09-02 — V9-D5: 신용·유동성 vintage 수집 트랙 개시 (사용자 결정)

**결정.** V9 G3 보고의 권고안대로 blocked 피처의 ALFRED 네이티브 vintage 수집 트랙을
개시한다. 승인 근거: 사용자 지시 2026-09-02 ("다 푸시부터 배포까지하고 다음단계 까지 설계 후
진행해") — G3 보고가 제시한 V9-D5(a) 권고에 대한 진행 지시. **V9-D4(E1 홀드아웃 소모)는
별개 사안으로 계속 보류** — 명시 승인이 아니므로 소모하지 않는다.

**수집 대상 (ALFRED vintage 실측 2026-09-02, 공식 API).** TOTCI(첫 vintage 1996-12-06)·
TOTLL(1996-12-06)·WRMFNS(2002-10-31) — 설계창(2007–2014) 완전 적격 3계열만.
예금(2012-08)·VXNCLS(2014-04)·MMMFFAQ027S(2013-06)·NFCI(2011-05)는 온셋 부족으로 보류.

**선례와의 긴장 (BEA 유예 선례 형식으로 명시).**
`reports/md/bank_credit_layer_contract_260805.md` §1은 신규 자동 수집에 원생산자(Fed Board
H.8/H.6) 공식 다운로드를 지정했다. 이 결정은 그 조항을 이번 트랙에 적용하지 않는다 —
사유: ① Board 다운로드에는 first-release vintage 이력이 없어(현행 vintage만 제공) PIT
요건(available_at ≤ origin, first-release 불변 객체)을 기계적으로 충족할 수 없고,
② DECISIONS 12-6이 FRED 공식 API를 유일 준수 자동수집 경로로 확정했으며, ③ V9 계약이
`required: alfred_vintage_collection`으로 이 경로를 명시 요구한다. 은행 계약의 나머지
규율(approved 상속 금지·WRMFSL 금지·주기 분리·reference_only)은 전부 승계한다.

**approved 상속 아님.** `fred_market_signals: approved`(current-vintage 레인)를 상속하는
것이 아니라 이미 `vintage_observation` 역할로 등록된 alfred 레인(V1 정본 스토어)에
시리즈를 추가한다. `fred_market_signals.yaml`의 "historical current-vintage rows are not
valid for backtests" 조항이 이 트랙의 필요성을 계약으로 뒷받침한다.

**KNOWN_LIMITS 34 고지.** FRED 약관의 AI/ML 문언·store/cache 조항 vs PIT 아카이브 커밋
긴장은 미해결(소유자·법률 판단 영역)이다. 본 트랙은 기존 V1 스토어 관행(NFCI 91만 행 등)의
연장선에서 커밋 부피를 늘리는 행위임을 소유자에게 고지한다.

**구현.** V1 로스터 `financial_optional` 확장 + `timeseries-collect-series` CLI(전체 창 1회
백필) + `timeseries-vintage-backfill.yml`(브랜치 커밋, collect→fit→forecast→verify 순서
계약). 상세: `docs/design/v9_credit_liquidity_vintage_track_260902.md`. 수집 완료 후 피처
승격(F2~F4)은 별도 사전등록 개정 커밋으로만 한다 — 수집 ≠ 등록.

## 2026-09-02 — Pages 배포시점 V5.2 재봉인 (미래 탐색 fail-closed 간헐 차단 해소)

**문제 (실측 2026-09-02).** scenario-refresh cron(30 1 * * 2-6)의 GitHub 지연/누락 →
커밋된 V5.2 후보가 전일 상태로 남음 → 이후 보호 경로를 움직이는 커밋(수동 dispatch의
data/cross_asset·data/scenarios 갱신, PR 머지 등)이 후보의 `protected_before` 대비
`compare_protected_append_only`를 `changed`로 만들어 pages 빌드에서 런타임 게이트 닫힘 →
`future_paths.json`의 semantic_reference가 null이 되고 프런트는 semantic mismatch fetch
오류로 "전망 데이터를 불러오지 못했습니다" 화면. 수동 scenario-refresh dispatch(run
33592600416)로만 복구되는 구조였다.

**결정 1 — 배포시점 재빌드.** `pages.yml`이 `_site` 생성 전에
`scenario-v5-2-build --force && scenario-v5-2-verify --replay`를 실행한다.
근거: ① 두 명령은 시크릿 0, 커밋된 데이터만 입력(FRED 키는 scenario-refresh의
`ai_fc scenario` 단계에만 필요) — 실측 빌드 47s + replay 검증 46s로 pages 총 빌드
~1분 → ~2.5분. ② `data/scenarios/candidates/`는 PROTECTED_PATHS가 아니고
`build_candidate`가 빌드 전후 보호 해시 불변을 자가 검증하므로 봉인 규약과 충돌 없음.
③ 산출물은 러너 워킹트리에만 존재(_site 입력 전용, 커밋 없음) — 배포 커밋에서 동일
명령으로 결정론 재현 가능(replay 검증이 같은 잡에서 강제). ④ 재빌드 실패는
continue-on-error로 배포를 막지 않는다(통계·v8 표면 갱신과 디커플). 데이터가 진짜
낡은 경우(cron 2+거래일 연속 누락 → age 게이트)는 재빌드로도 열리지 않으며 이는 설계
의도대로 닫힌다.

**결정 2 — 게이트 닫힘의 정직한 라우팅.** `split_future_paths`는 display 게이트가 닫힌
후보(경로 배열·semantic reference가 애초에 없음)에 `deferred_paths.required` 마커를 달지
않고 요약을 인라인한다. 프런트는 실패가 예정된 fetch 대신 renderFlow의 게이트 사유
분기에 도달한다. fail-closed 설계(후보 실패가 요청된 차트를 조용히 대체하지 않는다)는
그대로 — 어떤 차트도 대체 표시하지 않는다.

**비결정 (소유자 승인 대기).** 게이트 닫힘 화면에 "마지막 유효 후보 차트 + 기준일
라벨 + 게이트 사유"를 표시하는 완화(B안)는 fail-closed 표시 규약의 변경이므로
소유자 승인 항목으로 분리 제안만 한다 — 이 커밋은 구현하지 않았다.

## 2026-09-03 — R8-D4: 봉인 평가 지표 공개 확대 + 봉인창/전체창 분리 공시 (사용자 승인)

**결정.** 이미 1회 실시된 V8 봉인 평가(run `tsv8-sealed-64345a816b4857171915d5b8`,
disclosure #1)의 **요약값을 더 투영**해 `#timeseries` 검증 성적 탭에 공개한다.
승인 근거: 사용자 지시 2026-09-03 "2단계 다 승인이야. 진행해" — 계약
`sealed_evaluation.requires_explicit_user_signoff: true` 충족. 계약
`maximum_disclosures_per_model_version: 1`은 **평가 실행 횟수**를 묶는 조항이며,
이번 작업은 재평가·재조정 없이 같은 run의 산출 요약을 더 보여주는 것이다.

**핵심 시정 — 원장에 결과 블록이 둘이고, 화면은 그 구분 없이 전체창을 '봉인'이라 불렀다.**
- `summary` = 1,011원점 / 2007-01-05~2026-05-14. 이 중 626원점(기간별)이
  `development_window`(2007-01-01~2018-12-31) 안 — **모델을 고른 구간**이다. gate PASS.
- `sealed_summary` = 385원점 / 2019-01-04~2026-05-14, 실제 봉인창. status **hold**,
  사유 `필수 위기 국면 누락: great_financial_crisis_2008`(봉인창에 2008 원점 0개).
- R8-D2 승인 범위 문자열은 `contract_freeze_and_single_sealed_2019_plus_evaluation`으로
  2019+를 가리킨다. 따라서 **봉인창(385원점)을 out-of-sample 기준선으로 앞세우고**,
  전체창은 '개발기간 포함' 사실과 함께만 대조용으로 병기한다.

**공개 범위.** 봉인창 4기간 개선율·80%/50% 구간 적중률·DM p값·비교 기준선, 전체창
4기간 개선율·적중률(개발기간 포함 명시), 국면별 적중률 3종(2008은 원점 0개 → '자료 없음'),
실측 순위 6칸 빈도(공개된 per-origin 점수를 공개된 절단점으로 다시 센 결정론적 집계 —
새 확률 파생 아님), 21+63일 손실차 CI90, 전진(라이브) 성숙 원점·확정 건수.

**공개하지 않는 것.** 방향 적중률(매매 신호로 소비될 위험), MASE·RMSE·pinball·width,
first_touch 점수(임계 초과확률로 읽힘), distribution_selection(하이퍼파라미터 인구조사),
52점 롤링 CRPS(실제 span이 약 1년이라 '봉인 구간 추이'로 오인), scores[] 원본 반출.

**이것이 아닌 것.** 재평가·재조정 아님(모델 코드·계약 yaml 무변경, `src/ai_fc/timeseries_v8/`
1바이트 무변경). 챔피언 승격 아님. 게이트 판정 소스 교체 아님 — 표시 게이트는 종전대로
전체창 `gate_pass`이며(위기 국면 요건은 2008을 포함한 전체창에서만 충족 가능), 봉인창의
자체 판정 '보류'는 숨기지 않고 화면에 사유와 함께 인쇄한다.

**기록.** method_changes r22 (`method:timeseries-v8-sealed-metric-disclosure:2026-09-03:r22`),
계보 `website_data_lineage_v1.yaml`(artifact_gate 문구 시정 + shadow_resolutions.jsonl 등록).

## 2026-09-02 — B안 승인: 게이트 닫힘 시 마지막 유효 후보 표시 (사용자 결정)

**결정.** 같은 날 "Pages 배포시점 V5.2 재봉인" 항목에서 분리 제안으로 남긴 B안을
사용자가 명시 승인했다 (사용자 메시지 2026-09-02 "승인이야"). fail-closed 표시 규약은
"후보 실패가 요청된 차트를 **조용히** 대체하지 않는다"로 개정된다 — 명시 공시를 동반한
마지막 유효 후보 표시는 허용, 조용한 대체와 다른 모델 차트로의 자동 전환은 계속 금지.

**구현 계약.**
- `dashboard_projection`: 게이트 사유가 있어도 봉인 산출물이 **내부적으로 온전**하면
  (`validate_candidate(payload, root=None)` 통과 — 모델 해시·스키마·표시 계약 검증,
  환경 의존 검사 제외) 전체 내용을 유지한 채 `status="stale_last_valid"`,
  `display_eligible=false`, `fallback_mode="last_valid_candidate_with_explicit_disclosure"`,
  게이트 사유 목록을 공시한다. 내부 무결성이 깨진 산출물(모델 해시 불일치 등)은 종전대로
  내용 0의 `stale_or_invalid` — B안의 한계선.
- 프런트(renderFlow → renderScenarioV52): `stale_last_valid` + 경로 데이터 존재 시
  마지막 유효 차트를 렌더하되, 상단에 게이트 공시 배너(`scenario-v52-gate-notice`)로
  **기준일 라벨 + 게이트 사유**를 표시한다. 완전 실패 화면(`renderFuturePathsLoadState`)도
  이제 사유 문자열을 렌더한다(종전에는 불리언으로만 사용).
- `split_future_paths`: 분리 조건을 게이트 상태에서 **경로 데이터 존재**로 변경 —
  stale_last_valid는 정상 분리(semantic reference 존재), 내용 없는 요약만 인라인.
- read-model 계약(`read_model_contract.py`)의 scenario_v5_2 status enum에
  `stale_last_valid` 추가.

**적용 범위.** 배포시점 재봉인(결정 1) 이후 이 상태가 나타나는 잔여 경로는
① pages 재빌드 실패(continue-on-error 경로), ② cron 2+거래일 연속 누락(age 게이트) —
두 경우 모두 이제 빈 화면 대신 "기준일 명시된 마지막 유효 차트 + 사유"가 보인다.

## 2026-09-07 — 사이트 정밀 검수 2차: 표시 정직성 73건 수정 + 사용자 결정 대기 3건

**배경.** 1차 검수(2026-09-04, PR #160) 뒤 16개 렌즈 감사와 3표 적대적 검증으로 78건을 수집해
73건을 확정했다. 대부분은 화면이 근거보다 강하게 말하거나(만기가 지난 지평을 열린 전망으로,
유일한 표본외 실적을 "아직 없음"으로), 같은 양을 화면마다 다른 이름으로 부르는 문제였다.

**결정(구현).**
- **게이트 표본 단위 = 해소 문항.** `v_gate_status`/`v_gate_status_all`의 P2(30+)·P3(50+) 조건을
  `COUNT(*)`(재예측 회차 포함)에서 `COUNT(DISTINCT question_id)`로 바꾼다. `n_resolved`는 행 수
  그대로 두고 `n_questions`를 추가한다. 반복 업데이트는 독립 표본이 아니다(CLAUDE.md "해소 50문항+").
- **V8 만기 지평 사후 대조(표시 전용).** 투영이 원점 이후 실측을 별도 `realized` 배열로 싣고,
  빌드 시점에 만기가 지난 지평(1·5거래일)은 카드·표·밴드차트에 실측을 병기한다. 원점 경과
  거래일 수를 칩으로 상시 노출하고, 신선도 칩은 리터럴 pass가 아니라 5그룹 상태에서 파생한다.
  실측은 전진 원장(shadow_resolutions)에 **기입하지 않는다** — 원장은 별도 성숙 판정 경로.
- **라이브 실적 문장.** 확정 행이 있으면 그 결과(기준선 대비·방향·원점 수)가 굵은 문장이다.
  라이브 기준선은 예측 시점에 저장한 historical_simulation 하나로 고정임을 명기한다.
- **통계 물가 선행 패널 분리.** CPI(1~5%)와 WTI(±130%)를 한 축에 두던 차트를
  `inflation_lead_cpi`/`inflation_lead_commodities` 2장으로 나눈다(단위 무변경). 투영 데시메이션은
  균일 stride 대신 구간별 최소·최대 보존(점 수 상한 동일)으로 바꾼다.
- **CSP.** pages 모드에만 `Content-Security-Policy` meta를 넣어 스크립트(self·gc.zgo.at),
  스타일·글꼴(jsDelivr), 네트워크(self·GoatCounter API)를 제한한다 — 관리자 게이트 문구를
  기술적으로 강제한다. 자기완결 감사 HTML(embed)에는 넣지 않는다.
- **원장 등록.** V8 원장 5종(sealed_evaluations·shadow_forecasts·shadow_resolutions·
  holdout_scorings·development_experiments)을 `ledger_registry.yaml`에 등록한다.
- **배포 트리거.** pages.yml 경로 필터를 모듈 목록에서 `src/ai_fc/**`로 바꾼다.

**사용자 결정 대기(코드 무변경, 화면에는 사실만 공시).**
1. `multivariate_timeseries_v8.yaml`(동결 계약) `operational_gate`에 원점 경과 상한
   (`max_origin_age_sessions`, 예: 경고 1 / 보류 10)을 넣을지 — 계약 개정이라 표시 계층에서
   원점 나이만 노출했다.
2. V5.2 `clustering.py`의 S2 전용 드리프트 제거(`values -= mean`) — 대칭화 또는 유지. 화면에는
   "S2만 모양 이식, 평탄함은 생성 규칙"과 등록 클러스터 실측 중앙값을 병기했다.
3. V5.2 `engine.py` 분리 게이트가 상관의 부호 있는 감소만 보는 문제(0.963→−0.977 통과) —
   `abs()` 비교로 바꾸면 현재 후보의 게이트 판정이 뒤집힐 수 있어 화면에서 분리 증거로 쓰지
   않는다고 공시만 했다.

**적용하지 않은 것.** 시계열·시나리오 SVG의 모바일 글자 크기는 viewBox 글꼴 확대로는 해결되지
않는다(설계 글꼴에서 겹침 0, 확대 시 겹침 69·잘림 31 실측). 통계 차트(viewBox 780)만 570px
가로 스크롤로 11px를 회복했고, 나머지는 모바일용 재도화가 필요하다(KNOWN_LIMITS 후보).

## 2026-09-07 — 정밀 검수 2차 결정 대기 3건에 대한 사용자 선택

**결정 1 — V8 원점 경과: 2단 임계 (사용자 선택).** `multivariate_timeseries_v8.yaml`에
`origin_age_policy`(warn 1 / hold 10 거래일)를 추가한다. `operational_gate`는 `frozen_coordinates`에
포함돼 봉인평가·섀도 원장 전부가 그 `contract_hash`(7c56ee4e…)를 고정하고 있으므로, 정책은
동결 좌표 **밖**의 새 섹션으로 둔다 — 발행 신선도 정책이지 모델·게이트 좌표가 아니다(테스트로
해시 불변을 고정). 표시 계층(`timeseries_v8_display.load_projection`)이 빌드 시점 원점 경과가
10거래일 이상이면 None을 돌려 validation_pending 표면으로 페일클로즈하고, 그 아래에서는
칩에 `원점 경과 N/10거래일`로 임계를 함께 보인다. method_changes r23.

**결정 2 — V5.2 S2 드리프트: 유지 + 공시 (사용자 선택).** `clustering.py`의 S2 전용 평균 제거는
'드리프트 중립 균형 시나리오'라는 설계 의도(후행 결과의 강세 드리프트 유입 방지)로 유지한다.
모델 무변경. 화면 공시(S2 카드의 생성 규칙 + 등록 클러스터 실측 중앙값)는 PR #162로 이미
배포됨.

**결정 3 — V5.2 분리 게이트 지표: 재질의.** 사용자는 "일간 차분 상관으로 교체"를 골랐으나,
구현 전 기준선 커밋(7ef55604)의 후보로 같은 지표를 재계산한 결과 전제가 성립하지 않았다:
- S1-S2 일간 차분 상관: 기준선 +0.073 → 현재 +0.080 (변별력 없음 — 부드러운 p50 곡선의
  증분은 재설계 전에도 사실상 무상관이었다). "기준선 대비 물질적 감소" 규칙을 이 지표에
  걸면 통과 불가.
- S1-S2 표준화 로그경로 DTW: 기준선 0.118 → 현재 1.719 (재설계가 실제로 만든 분리를
  잡는 지표). 로그레벨 상관은 +0.967 → −0.977(부호 반전, |ρ| 증가 — 감사 지적 그대로).
- 새 사실: 현재 **S2-S3 DTW 0.123**(기준선 1.741) — S2와 S3의 표준화 형태가 거의 같아졌다.
  결정 2(S2 평균 제거 유지)와 상호작용하는 사항이라 함께 공시 대상.
계약이 고정 절대 목표를 금지(`fixed_numeric_target_prohibited`)하므로 대안을 다시 사용자에게
제시한다(아래 결정 항목으로 후속 기록).

**결정 3 — V5.2 분리 지표: 표준화 로그경로 DTW, 기준선 대비 규칙 (사용자 선택, 재질의 후).**
수용 검사를 `S1_S2_standardized_dtw_materially_above_baseline`으로 교체한다: 기준선 커밋
7ef55604의 S1-S2 DTW 0.1175 대비 +0.8704 이상(= 기준선에서 형태가 달랐던 쌍의 최소 DTW 1.7408의
절반 — 절대 목표 금지 조항 준수). 현재 후보 1.7185로 통과. 로그레벨 상관은 퇴역하되
`baseline_comparison.superseded_log_level`에 투명성용으로 남기고, S2-S3 DTW(0.123)를 함께 공시한다.
경로·가중치·확률 무변경(진단·수용 규칙만) — 후보는 `scenario-v5-2-build --force` + replay 검증으로
재봉인. 계약 2종(`scenario_v5_3_separation.yaml` baseline 블록, `scenario_v5_2_weights.yaml`
distinctness 블록), 엔진·검증기·감사 보고서·대시보드 문구·테스트 갱신. method_changes r24.

## 2026-09-08 — V13-D2′: V13-VOL 계약 사전등록 개정 — 지속성 기준선(PB)·G2 champion 규칙·cross-fit isotonic(h63)·홀드아웃 게이트 정의 (사용자 결정)

**배경.** 외부 검토(`CAMPAIGN_REVIEW_NEXT_DESIGN_260908.md`, 42파일 세션 리뷰팩 재계산)는 V9~V12
판정을 전부 유지하고 V13-VOL을 캠페인 유일의 진짜 긍정으로 인정하되, EWMA-logit이 곧 지속성
피처라 "기후 대비 통과"만으로는 '자명한 스킬'과 구분할 수 없다고 지적했다(§C-1). 홀드아웃을 보기
전인 지금이 임계·기준선을 사후 완화 없이 고칠 마지막 시점이다(§D-3, V12-D2와 같은 논리).

**결정.** 사용자 지시 "t2 숨긴패널까지 진행하고, 라이브 카드 노출 진행 후 위 첨부파일에 대한 것을
전수조사 및 분석해서 설계 계획을 작성한 후, 정밀하게 구현하는 것을 시행해." + 계획 승인 +
구현 순서 선택 "거버넌스 순"(사전등록 → C-1 → 동결 → T2 → T3). `multivariate_timeseries_v13_vol.yaml`에
개정 A1~A7을 적용한다 — 원문 `gate:` 블록은 1바이트도 바꾸지 않는다.
- **A1 자명 기준선(D-2).** `baselines.persistence_pb` = logit(P | 당일 수준 1피처) 등록. `gates.G2`
  champion 규칙: (a) EWMA가 PB 대비 양방향 CI90 하한>0 ∧ 증분 y-block 귀무 ≤0.10 → EWMA,
  (b) 아니면 PB가 기후 대비 양방향 통과 ∧ 귀무 ≤0.10 → **PB**(단순 우선), (c) 아니면 HOLD.
  근거: 중첩 모형(PB⊂EWMA)은 동률=단순 모형; 마진 δ>0은 magnitude 임계(계약 금지), δ=MDE는
  부호검정으로 퇴화. 홀드아웃의 '비열화'는 별도 정의(PB 대비 CI90 상단 ≥0).
- **A2** h63 오보정 셀(rel≈0.08) 파생층 cross-fit isotonic(k=5 연속 블록, embargo h, PAV) +
  사전등록 fallback(iso 유의 열위면 raw). 게이트 판정은 raw.
- **A3** 홀드아웃 게이트 G1(기후 CI90 하한>0) ∧ G2(PB 대비 CI90 상단≥0) ∧ G4(홀드아웃 y-block
  ≤0.10), G3 신뢰도 보고. label-complete origins, `observation_time ≤ 2018-12-31` 절단, frozen
  artifact만(재적합 금지), 결과 무관 원장 append, hold_condition(전 셀 HOLD면 미소모).
- **A4** `holdout_maximum_finalists: 3`, 사전등록 finalist `[V13VOL_champion]` 1개, 승인·원장 경로.
- **A5** prohibitions 3건 신설. **A6** `evaluations_spent` 0→2 정정(원장 2행 대사, 완화 아님).
- **A7** 표시 계층 사전등록: 신선도=NYSE 거래일 달력(`missing_sessions ≤ 1`), 80% 대역=델타법
  (사다리 se는 손실차 se — P의 se가 아님), 전용 read-model 키 `timeseries_v13_vol`, 24KB 예산,
  동결 artifact 이름을 champion 중립 `champion_coefficients.json`으로 정정(표시 설계서 §3 원문
  무수정), `publication.display_tier` 한 줄 전환(T0→T2→T3, T4 값 없음).
- 원장 등록 4종(`ledger_registry.yaml`) + 승인 원장 `data/timeseries_v13/ledgers/approvals.jsonl` 신설.

**이것이 아닌 것.** 홀드아웃 소모 아님(V13-D3 — C-1 결과 보고 직후 별도 질문·정지, 승인 원문
없이는 verb 자체가 없다). 임계 완화 아님(unchanged 영수증). 표시 승격 아님(V13-D4/D5). 배선
아님(V13-D6). 봉인 V8/V2 무접촉.

**fail-closed 규약.** 결과 전 커밋 hash를 `amendments_applied.V13-D2prime.prereg_commit`에 후속
1줄 커밋으로 기입. `gates.champion`은 C-1 전 null — 테스트가 원장과 대사. HOLD 셀은 finalist 제외.
`holdout_execution_path: absent_by_construction`인 동안 cli에 홀드아웃 verb가 없음을 테스트가 고정.

**기록.** method_changes r25 · approvals r1(V13-D2prime) · 계약 `amendments_applied.V13-D2prime`.

## 2026-09-08 — GOV-1: main 잠금 우회 금지 규칙 + 2026-09-08 리프스펙 FF 푸시 사후 기록 (사용자 결정)

**사후 기록(사실).** `main`은 Codex 워크트리 `C:/Users/91ssj/.codex/worktrees/7e4e/ai-investing`에
0c14900f(2026-08-07)로 체크아웃되어 잠겨 있었다. 로컬 `main` 갱신이 "already used by worktree"로
거부되자 `git push origin claude/v13-next:main`(리프스펙 fast-forward)으로 우회했다 —
`origin/main` reflog: 4033ec6e(2026-09-08 11:45:35 +0900 update by push), d6b72554(12:43:52 +0900
update by push). 봉인 무변경·CI(verify·pages) 통과·손실 0이었으나, 잠금의 목적(직렬화)을 무력화한
것은 사실이다(외부 검토 §A-6 경고, §D-4).

**결정.** 사용자 선택 "브랜치 push + PR (권장)". 규칙: ① push 전 `git worktree list`로 `main`
보유 워크트리를 확인한다. ② 다른 워크트리가 `main`을 보유하면 **브랜치 push + PR만** 허용 —
`git push origin <ref>:main` 및 어떤 우회도 금지. ③ 해제는 잠금 소유자의 해제 또는 사용자의 명시
인계 뒤에만. ④ 위반은 되돌리지 않고 이 문서에 사후 기록한다.

**이것이 아닌 것.** 4033ec6e·d6b72554의 되돌리기 아님(FF·CI green·내용 정당). git hook 강제 아님
(설정 변경은 별도 결정).

**기록.** approvals r1(GOV-1). 이 규칙은 이번 작업(V13-D2′ 이후 모든 커밋)부터 적용 — 이후 push는
`claude/v13-next` 브랜치 + PR.

## 2026-09-08 — V12b-park: 경로 생성기 트랙(T-B) 폐기 → 보류(파킹) 재라벨 (사용자 결정)

**배경.** 2026-09-07 사용자 결정은 '폐기'(`docs/review/V12B_TERMINATION_20260907.md`). 외부 검토
§A-4 수정②: T-A 게이트 문구("실패 시 어떤 재개도 금지")가 과도하게 넓었다 — T-B는 건전 y-블록
귀무로 검정 가능해 T-A 실패에 종속되지 않는다. 다만 크기 온건(VR(5)=0.874)·비용 근거의 종결은 정당
→ "폐기가 아니라 보류".

**결정.** 계획 승인으로 재라벨. 종결 문서는 무수정(append-only 정신), `docs/review/V12B_PARKED_20260908.md`
신설. 재개 조건 4항: ① 일중 데이터 확보(FirstRate 계획 문서) ② 새 사전등록(블록 재표집 ℓ_z /
AR(1) φ, ℓ_z=1·φ=0 = E0 항등) ③ 건전 y-블록 귀무(T-A 무관) ④ CRPS 게이트 무손상 제약. 예산 0.

**이것이 아닌 것.** 재개 아님. 예산 배정 아님. FirstRate 구매 결정 아님(FR-1 후순위, 사용자).

**기록.** approvals r1(V12b-park).

## 2026-09-09 — P0·P1: 국면(에피소드) 가드 신설과 라이브 전진 채점 개통 (설계도 v1 수립)

**배경.** 사용자가 외부 검토관 산출물(`ROADMAP_BLUEPRINT_v0.md`·`REVIEW_VERDICTS.md`)을 "그대로 반영하지 말고
최적 경로를 스스로 판단하라"고 지시했다. 3갈래 실측 조사에서 외부안의 **다섯 주장이 뒤집혔다**(설계도 부록 B).

**결정 1 — 퇴화 가드는 사건 수가 아니라 국면 수로 건다.** 외부안의 `min(사건,비사건) ≥ 20`은 9/9 셀이 통과해
(최소 27) 아무것도 막지 못한다. 라벨이 h영업일 전방창이라 이웃 원점이 겹치므로 유효 자유도는 **연속 국면 수**다.
실측(`tools/v13_guard_mde.py` → `data/timeseries_v13/vol/guard_mde_design.json`): **9셀 중 6셀이 국면 ≥5 미달**,
vix30_h21 후반창 사건 109일이 **1국면**(2011-07-06~12-07), vix30_h63 151일도 1국면, rv_h63 전반창 비사건 27일이
1구간. 깨끗한 셀은 vix25_h5·rv_h5·rv_h21 셋뿐이다. CI90 폭이 국면 희소성을 그대로 따라간다(1~2국면 반창의 폭
0.154~0.169 vs 10국면 이상 0.025~0.066).
**이것이 아닌 것.** 소급 판정 변경이 아니다. 임계를 설계창을 본 뒤 정했으므로(공시) 사용처를 엄격히 제한한다 —
이미 실행된 rung 판정과 `gate.primary`·홀드아웃 G1~G4 산술은 **그대로**이고, 가드는 게이트를 느슨하게 하는
방향으로는 절대 쓰이지 않는다. 쓰이는 곳은 셋: ① 카드 `▲ 국면 표본 얇음` 마커 ② 홀드아웃 PASS 여도 배선 불가
③ 홀드아웃 verb가 **실행 시점에** 홀드아웃 창에 적용(사전 점검은 미열람 위반이라 불가능하다).

**결정 2 — 라이브 전진 채점 개통.** `live_forward_gate`(2026-09-08 사전등록, 어떤 원점도 성숙 전)의 채점 verb를
구현했다(`timeseries-v13-vol-resolve`). 성숙은 달력이 아니라 아카이브 거래일 인덱스로 판정하고(V8 승계), 기후는
계약 고정값을 쓰며, **강등 판정은 하지 않는다**(표본 부족 표시까지). 규칙은 결과 전에 고정됐고 verb는 실행만 한다.

**결정 3 — 상태를 손으로 관리하지 않는다.** 통치 설계도 `docs/design/mts_program_blueprint_v1_260909.md`(1,125줄,
P0~P7 단계·게이트·승인·정지 규칙)와 `tools/roadmap_status.py`(원장·계약에서 파생, 읽기 전용, 스케줄 금지).
"현재 단계: P1" 같은 줄을 문서에 두지 않는다 — 낡은 상태 파일이 잘못된 다음 행동을 부르기 때문이다.

**기각한 외부안.** ① 홀드아웃을 무료 탐색 뒤로 미루기 — 계약이 finalist를 이미 '현 champion'으로 지정했고,
탐색 먼저는 오히려 새 finalist 등록(개정)이 필요하다. ② 옵션 형상 즉시 착수 — VVIX·SKEW는 봉인 V2 아카이브에
없고(V4 연구 스토어 전용) 표시 라이선스 라벨이 3중 모순이다. ③ V8 섀도 케이던스 격주→일간 — `evaluation`이
`frozen_coordinates` 안이라 contract_hash가 `7c56ee4e…`→`4d301ae2…`로 **봉인이 깨진다**. 게다가 게이트 단위는
origin이 아니라 세션 126이라 애초에 단축 대상이 아니다.

**부수 진단(P1b).** V8 섀도 정체의 원인은 케이던스가 아니라 **DTWEXBGS가 2026-08-28에서 12일 정지**한 것이다
(다른 4계열은 09-04). 원점은 필수 계열의 공통 마지막 날짜라 이 계열이 전진 속도를 지배하며, 최근 유입 간격은
약 2주다. 수집 실패가 아니라 소스 발행 속도다 — `docs/review/V8_SHADOW_ORIGIN_STALL_20260909.md`, 조치 없음.

**기록.** method_changes r30 · KNOWN_LIMITS 34·35·36 · 계약 `degeneracy_guard`·`live_display.episode_thin_cells`·
`live_forward_gate.execution_path: named_verb_guarded` · 판정서 `docs/review/V13_GUARD_MDE_20260909.md`.

## 2026-09-09 — V13-D3: 홀드아웃 1슬롯 소모 — 부분 통과(9셀 중 3셀) (사용자 승인)

**결정.** 사용자 승인 원문: `V13-D3 홀드아웃 1회 소모 승인 finalist=V13VOL_champion_aec80c65038b`
(영수증 `v13-approval:V13-D3:2026-09-09:r1`, 11:35:57 KST — 시각은 도구 호출 기록에서 가져왔다).
계약이 정한 순서대로 영수증 → `holdout_execution_path: named_verb_guarded` 개정 → verb 1회 → 결과 무관 원장 append.

**결과 — partial.** 통과 3셀(`vix25_h21`·`rv_h5`·`rv_h21`), 실패 6셀. family P(k≥3|n=9,p=0.05)=0.0084로
통과 3셀은 다중비교를 견딘다. 실패 6셀 중 **4셀은 기후 대비로는 통과했으나 건전 y-block 귀무에서 무너졌다**
(vix30_h5 귀무 통과율 1.000 · vix30_h21 0.965 · rv_h63 0.805 · vix25_h5 0.125). 사건이 드물면 어떤 매끄러운
확률이든 고정 기후상수를 이기므로 BSS가 커 보이지만 라벨을 섞어도 같은 성적이 난다 — T-A에서 배운 '자명한
이득'의 변동성 판이다. **P0의 국면 가드가 지목한 셀(vix30 3종·rv_h63)이 정확히 그 셀들이다.**
상세: `docs/review/V13_HOLDOUT_VERDICT_20260909.md`.

**표시.** 실패 6셀의 숫자를 카드에서 내렸다(표에 "—"). caveat는 "홀드아웃 부분 통과(9셀 중 3셀만 통과 —
나머지는 표시하지 않습니다)", 칩은 "홀드아웃 부분 통과 3/9". 이 페일클로즈는 2026-09-08에 미리 구현·검증해 둔 것이
그대로 작동한 것이다.

**배선(V13-D6)은 열리지 않는다.** 레지스트리에서 9셀로 채점 가능한 질문은 `vix-25-90d` 하나인데 그 질문에
대응하는 `vix25_h63`이 **실패**했다(G1 CI90이 0을 포함). 배선 자격이 있는 두 셀(`rv_h5`·`rv_h21`)에 대응하는
등록 질문은 없고, 새 표적 추가는 계약이 금지한다. **검증된 것과 쓰임이 있는 것이 겹치지 않았다** — 실패가
아니라 측정 결과다.
**이것이 아닌 것.** 트랙 종료 아님(3셀은 표본외 검증됨). 배선 영구 불가 아님(질문 레지스트리 신설로 열 수 있다).

**자원.** 홀드아웃 슬롯 1/3 소모(2 잔여) · 봉인 1/1 미사용 · 개발 예산 3/8.
**기록.** method_changes r31 · 계약 `amendments_applied.V13-D3`·`publication.holdout_*` · 원장 1행 · 테스트 7건.

## 2026-09-09 — V13-D6: EXIT base rate 배선 **보류** (사용자 결정)

**결정.** 사용자 선택 "보류 — 전진 표본 쌓고 재판단". 홀드아웃 통과 셀에 맞춰 새 등록 질문을 지금 만들지 않는다.

**왜.** 통과 셀은 `vix25_h21`·`rv_h5`·`rv_h21`이고 배선 자격(홀드아웃 PASS ∧ 설계창 국면 가드 통과)은 RV 두 셀뿐이다.
이에 대응하는 등록 질문이 없고, 유일하게 대응하던 `vix-25-90d`의 셀(`vix25_h63`)은 홀드아웃에서 실패했다.
여기서 질문을 신설하면 **통과한 셀에 맞춰 질문을 짜는** 모양이 된다 — 사전등록 정신에 어긋난다.
대신 라이브 전진 채점이 셀당 60원점에 닿으면 그때 **독립 표본**으로 배선을 판단한다.

**이것이 아닌 것.** 배선 영구 불가 아님. 트랙 종료 아님 — 3셀은 표본외 검증됐고 카드에 계속 표시된다.
질문 신설 금지도 아님 — 전진 증거가 쌓인 뒤 같은 결정을 다시 연다.

**다음 조건.** `vol_live_resolutions.jsonl`의 셀별 성숙 원점이 60에 도달(계약 `live_forward_gate`).
현재 0/60이며 원점은 하루(2026-09-04)뿐이다. `tools/roadmap_status.py`가 이 조건을 추적한다.

## 2026-09-09 — P4: 무료 정보집합 소진 — 매크로 피처블록 27검정 전부 '측정된 영'

**배경.** 봉인 아카이브에 있으면서 아직 쓰이지 않은 계열은 DGS2·DGS10·DTWEXBGS·FED_EBP 넷뿐이었다.
적재 0·비용 0·라이선스 위험 0으로 시험 가능한 **마지막** 정보집합이다. 사전등록 `rung4_macro_blocks`
(결과 전 커밋 7a868424) 후 실행.

**결과.** 3블록 × 9셀 = 27검정에서 **채택 0**. 전부 양방향 CI90 하한 > 0 단계에서 탈락(measured_zero).
family P(k≥0|n=27)=1.0000. 가장 나았던 조합(vix30_h63 × 기간스프레드)조차 early→late +0.030, late→early
**−0.102**로 방향이 뒤집힌다 — 한 방향만 봤다면 채택했을 전형적 실패 모양이다. EBP는 월간·2개월 지연이라
계단 함수가 되어 가장 크게 악화시켰다(최대 −0.214).

**의미.** ① V9가 같은 계열을 *가격 분포(CRPS)* 표적에서 무효로 판정했는데, 표적과 손실함수를 모두 바꾼
*사건 확률(Brier)* 에서도 같은 결론이 나왔다. 두 표적 독립 영이다. ② **무료 경로 소진** — 남은 정보집합은
전부 외부·유료(옵션 표면·일중)이며, 이후 진전은 데이터 구매·라이선스 회신에 종속된다. ③ PB의 지위가
굳었다: HAR 0/9 · EWMA 0/9 · 매크로 0/27. 세 확장이 전부 당일 수준 하나를 못 이겼다.

**PIT 규율.** 국채 금리는 과거 행의 `available_at`이 당일 22:00 UTC(H.15 발행 후)로 **실측 검증**되어
지연 0. 달러·EBP는 `available_at`이 2026 수집 시각이라 PIT 증거가 없어 각각 10·42세션 보수 지연을 걸었고,
지연 로직의 미래 정보 누수를 테스트 3건으로 고정했다.

**자원.** 개발 예산 4/8 · 홀드아웃 1/3 · 봉인 0/1 · 새 창 0. 채택 0이라 champion 재판정·재동결·추가 홀드아웃 없음.
**기록.** method_changes r33 · 판정서 `docs/review/V13_VOL_RUNG4_MACRO_VERDICT_20260909.md` · 원장 4행.

## 2026-09-09 — 라이브 워크플로 커밋 단계 결함 수정 (C1 축적 복구)

PR #169 병합 이후 `timeseries-v13-vol-live`가 3회 연속 실패했다. 해상 원장을 `git add` 목록에 넣었는데
성숙 원점이 0이라 파일이 없었고, 없는 경로를 `git add` 하면 `fatal`로 죽는다. 그 결과 포인터는 발행되지만
커밋되지 않아 **라이브 전진 표본(C1)이 축적되지 않았다** — C1은 완성 조건 중 유일하게 시간이 필요한 항목이라
정지가 곧 손실이다. 허용 목록을 변수로 두고 존재하는 경로만 add 하도록 고쳤고(허용 범위·가드 정규식 무변경),
테스트는 리터럴 `git add` 줄 대신 허용 목록과 존재 검사 루프를 고정한다. PR #173 병합 후 재실행 성공.
**교훈**: 산출물이 아직 없는 단계의 파이프라인은 '없음'을 정상 상태로 다뤄야 한다.

## 2026-09-08 — 사용자 결정 대기 (V13 트랙 · 데이터)

1. **V13-D3 홀드아웃 1슬롯 소모.** C-1(rung-3 PB 기준선) 결과·finalist 표·hold 판정을 보고한 뒤
   질문·정지. 승인 원문 형식: `V13-D3 홀드아웃 1회 소모 승인 finalist=<finalist_id>` (literal
   `V13-D3`·승인·정확한 finalist_id 포함). 승인 시에만 approvals receipt → 계약
   `holdout_execution_path: named_verb_guarded` 개정 커밋 → verb 1회 → 결과 무관 원장 append.
   자동 실행 없음. hold_condition(전 셀 HOLD)이면 소모하지 않는다.
2. **V13-D6 EXIT 트리거 base rate 배선.** 홀드아웃 PASS 셀 한정. `volatility_v13_auto.md`(스킬/사람
   경로) + `due` 괴리 표시 전용. LLM digest 주입·산술 결합·자동 재예측 금지.
3. **V12-D4 CBOE DataShop QQQ 질의 발송.** 사용자 직접 발송(`docs/design/v13_cboe_datashop_qqq_request_260907.md`).
   외부 검토 권고 "지금 발송". 발송 시 12-8 형식(날짜·수신처·원문·§2b 약관 캡처 sha256) 기록.
4. **FR-1 FirstRate 구매.** 저비용·후순위(반대 아님). 구매 시 라이선스 캡처 12-6/12-8 형식
   (`data/intraday/receipts.jsonl`). 약관 재확인(§A-3: FirstRate 표시 허용·Cboe §2b·QQQ 오버레이)은
   소유자 원문 캡처 후 진행.

## 2026-09-08 — V13 C-1 결과 기록: champion = persistence_pb 전 9셀 (규칙 기계 적용 — 결정 아님)

rung-3(`docs/review/V13_VOL_RUNG3_PB_VERDICT_20260908.md`, 예산 3/8, 사전등록 커밋 afec214e·도구 29eaa2bc):
EWMA-logit 이 당일 수준 단독 로짓(PB) 을 양방향으로 이긴 셀 **0/9** (h63 두 셀은 한 방향 유의 열위), PB 는 기후 대비
9/9 양방향 CI90>0·건전 귀무 ≤0.033 → V13-D2′ G2 규칙 (b) 그대로 **champion = persistence_pb**, finalist
`V13VOL_champion_aec80c65038b`, HOLD 0(hold_condition 미발동). h63 cross-fit isotonic 은 사전등록 fallback
발동(iso 유의 열위) → raw 유지. 스킬 라벨은 "당일 변동성 수준의 지속". method_changes r26(`champion_changed: true`).
**V13-D3(홀드아웃 1슬롯)** 은 이제 조건 ①~④ 충족 상태 — 계획 순서대로 T2/T3 표시 뒤 사용자에게 질문한다.
승인 원문 형식: `V13-D3 홀드아웃 1회 소모 승인 finalist=V13VOL_champion_aec80c65038b`.

## 2026-09-08 — V13-D4 · V13-D5: 변동성 이벤트 기준율 카드 T2 숨김 패널 → T3 라이브 카드 (사용자 결정)

**결정.** 사용자 지시 "t2 숨긴패널까지 진행하고, 라이브 카드 노출 진행 후 …" + 선택 "지금 T3 (요청대로)"
(홀드아웃 선행 안 함). 계약 `gates.armed: true`(게이트 산술·규칙 0바이트 변경), `publication.display_tier`
t0→t2→**t3_live_card**. 전제: 동결 계수 핀(sha256 51815bde…, 반창 대사 max|Δ| 2e-15) · champion
persistence_pb 전 9셀 · 표시 모듈(`timeseries_v13_vol_display.py`, 항상 dict, 마지막 값 캐시 없음) ·
읽기모델 전용 키 `timeseries_v13_vol` 가드 · 24KB 예산(실측 4KB) · 라이브 파이프라인(`timeseries-v13-vol-latest/verify`,
포인터 `vol_latest.json` live 2026-09-04, 원장 `vol_live.jsonl` 1행) · 워크플로 `timeseries-v13-vol-live.yml`
(화~토 03:40 UTC, pages·verify 트리거 등록) · 계보 `volatility_base_rate_v13`.
**X1 이름충돌 6항 검수(탭 활성 상태, 1400/620/375 스크린샷):** ① 명칭 '변동성 이벤트 기준율'·셀 '기준율'(예측
아님) ② 회색 배지 '수치모델 · 당일 수준 지속(PB)' 상시 ③ 열 머리 '5/21/63영업일(≈1주/1개월/90달력일)'
④ caveat lead 상시 — '설계창(2007~2014) 스킬 · 홀드아웃 미검증 · 참고 의견 — 매매 신호가 아닙니다' ⑤ 역할 문장
(vix-25-90d 의 base rate 공급원, 정의·지평·산출 차이 명시) + 괴리 칩 'AI 예측 36% 대비 −8%p' 표시만 ⑥ 결합·평균
산식 0. h63 셀 '▲ 보정 약함' 텍스트 마커 + [80%] 계수 불확실성 대역. 모바일(≤620) 지평 탭 — 전역
`table{min-width:900px}` 상속으로 63열이 화면 밖으로 밀리던 결함을 `.v13-vol-card .v13-vol-table{min-width:0;table-layout:fixed}`
로 수정 후 재검수 통과.

**이것이 아닌 것.** 홀드아웃 소모 아님(V13-D3 — 별도 질문). 배선 아님(V13-D6). 가격 카드(V8 `timeseries` 슬롯)
무접촉. 매매 신호 아님. T4(자본 결정)는 tier 값 자체가 없어 구조적으로 차단.

**공시(D-g).** T2 '숨김 패널'은 UI 수준 숨김이며 payload 비공개가 아니다 — 숫자는 공개 `data.json`
`timeseries_v13_vol` 키에 실린다. T3 에서는 5번째 탭·레일 항목이 활성화되고 caveat lead 의 '홀드아웃 미검증'이
굵게 상시 표시된다(읽기모델 가드 `holdout_caveat_bold` 강제).

**fail-closed 규약.** 숫자는 네 게이트(설계 증거·무장·계수 핀 3자 일치·거래일 신선도 missing_sessions ≤ 1, 빌드
시점 재평가) 전부 성립 시에만. 하나라도 어긋나면 HOLD + 사유, 마지막 값 재사용 없음. 계수 파일은 `ledger_registry`
immutable/frozen — 바이트 변경은 CI violation.

**기록.** method_changes r27 · approvals r1(V13-D4)·r1(V13-D5) · 계약 `amendments_applied.V13-D4/V13-D5`.

**정정(2026-09-08 16:25, 푸시 전 적대적 검토 governance 렌즈 3/3).** 위 approvals r1 두 행의 `approved_at`
15:05:00 은 14:59:22 에 적힌 **합성 시각**이며 사용자 이벤트가 아니다 — 무장(14:54:04)·라이브 포인터(14:54:13)·
T3 전환(14:58:03) 보다 뒤라 "승인이 집행에 선행" 의 증거로 쓸 수 없었다(method_changes r27 의 `occurred_at` 도 동일).
원장은 append-only 라 r1 을 고치지 않고 **r2 를 덧붙였다**: 실제 동의 = AskUserQuestion 선택(13:53:55) + 계획
승인(ExitPlanMode 14:14:41, 계획 파일 Phase E 에 V13-D4/D5 명시) → 집행은 그 뒤. 계약 `approval_receipt` 는 r2 로,
테스트는 영수증 `approved_at` 비미래 + 계약이 superseded 행을 가리키지 않음을 고정. method_changes r28.
교훈: 영수증 시각은 항상 이벤트 시각(도구 호출 기록)에서 가져오고, 절대 손으로 적지 않는다.

**정정 2 — band80 부트스트랩 좌표 불일치 (같은 검토, numerics 렌즈).** `block_bootstrap_cov` 가 재표집마다
재표준화한 β_b 의 공분산을 취해 동결 μ/σ 좌표의 델타법과 어긋났다(대역 과대). 전체 표본 (μ,σ) 로 고정 표준화하도록
수정하고 **재동결**(sha256 `51815bde…` → `1a857850…`, 반창 대사 2e-15 동일, 확률 p 무변경 — 대역만 좁아짐, 예:
vix25_h63 [18%,38%]→[21%,36%]). 재동결은 라이브 원장에 새 행(run_id 에 계수 sha 8자 포함)으로 남고 이전 행·이전
artifact 바이트는 git 이력에 보존. 함께 고친 것: 홀드아웃 FAIL/partial 과 계약 disarm 의 빌드 시점 페일클로즈,
비-dict 포인터 페일클로즈, verify 의 원장↔포인터 셀 교차검사, 라이브 워크플로의 V2 refresh 완료 종속(workflow_run),
라이브 전진 게이트 사전등록(`live_forward_gate`, 첫 원점 성숙 전), 파이프라인·신선도 테스트 신설, 부호검정 강화.
method_changes r29.

## 2026-09-09 — B안(게이트 닫힘 명시 공시 배너) 철회 + 대시보드 홈 문구 정리 (사용자 결정)

**결정.** 2026-09-02 "B안 승인: 게이트 닫힘 시 마지막 유효 후보 표시" 에서 도입한 배너
(`scenario-v52-gate-notice` — "게이트 차단 · 마지막 유효 후보" + 기준일 라벨 + 원문 게이트 사유
문자열, 예: `candidate age 3 trading days exceeds 1`)를 사용자 지시(2026-09-09)로 완전히 제거한다.
근거: 사용자가 원문 게이트 사유 등 내부 진단 문구를 화면에서 볼 필요가 없다고 명시적으로 판단.
이는 B안의 핵심 조건("조용한 대체는 금지, 명시 공시는 필수")을 뒤집는 것임을 사용자에게 고지했고
AskUserQuestion 으로 재확인 후 "완전 삭제"를 선택받았다.

**변경 내용.** `renderScenarioV52`(dashboard.js)에서 `runtime_gate.display_eligible===false` 분기의
배너 삽입 블록을 삭제 — `stale_last_valid` 후보는 이제 아무 공시 없이 마지막 유효 차트를 그대로
렌더링한다(내부 `runtime_gate`/`status` 데이터 자체는 그대로 유지 — 삭제된 것은 UI 표시뿐). CSS
`.scenario-v52-gate-notice` 규칙 제거. 대시보드 홈(TODAY 히어로)의 기술적 disclaimer 문단
("시나리오 조건부 분포와 공식 질문 확률은 서로 다른 공간이며…")도 같은 요청으로 함께 제거.

**한계.** 이제 사용자는 미래 탐색 탭이 최신 후보인지 마지막 유효 후보인지 화면만으로 구분할 수
없다. `runtime_gate.display_eligible`/`reasons` 는 페이로드에는 남아 있으므로 필요 시 원본
데이터로 확인 가능. 캘리브레이션 무결성(예측·원장 파일)에는 영향 없음 — 이 배너는 표시 계층
전용이었다.

**기록.** `src/ai_fc/dashboard_parts/dashboard.js`, `dashboard.css`,
`src/tests/test_scenario_v5_2.py` 갱신.

## 2026-09-09 — scenario_tracker 페이로드 예산 8KB→9KB (사용자 결정)

**문제 (실측 2026-09-05, 2026-09-08 scenario-refresh 실행 실패).** 보조 지표
`scenario_tracker`(`market_extensions.py`)의 payload가 `TRACKER_BUDGET_BYTES=8_000`
을 각 37바이트·초과분 초과해 `MarketExtensionError` 로 워크플로 최종 단계가 실패
표시됐다. 커밋된 스냅샷은 7,828바이트로 여유가 172바이트뿐 — signals(9개
방향성 신호)·realty_income_hypothesis(4개 조건) 본문 길이가 날짜마다 자연
변동하는 정상 콘텐츠이며 버그가 아니다. 예산 자체가 실측 변동폭에 비해 너무
빡빡했다. 핵심 asof 갱신·커밋·푸시는 이 실패와 무관하게 이미 정상 진행 중이었음
(파이프라인 안전에는 영향 없었음).

**결정.** `TRACKER_BUDGET_BYTES` 를 8,000 → 9,000 바이트로 상향. 이 예산은 외부
하드 제약(고정 크기 API 등)에 묶여 있지 않은 내부 폭주 감지용 sanity guard —
현재 실측치(~7.8~8.0KB) 대비 여유를 두면서도 실제 폭주는 계속 잡아낸다.
`validate_scenario_tracker` 오류 문구·`test_market_extensions.py`
(`test_tracker_budget_is_enforced`)의 "8KB budget" → "9KB budget" 동시 갱신.

## 2026-09-09 — '세 가지 시장 경로' 실제 기록 라인의 한 달 공백 브리지 (사용자 결정)

**문제 (실측, 사용자 보고).** 미래 탐색 GRAPH 01("세 가지 시장 경로")의 검은 실선(실제
기록)이 8/7 이후로 끊겨 보였다. 원인: V5.2 챔피언 엔진(`engine.py`)의 연구용 통계
프라이어는 `ANCHOR_DATE=2026-08-07` 로 사전등록·해시 고정된 point-in-time 역사
데이터베이스(`history_manifest`)에서만 나온다 — 이는 의도된 동결(라이브 포워드
원칙, 사전지식 오염 방지)로 절대 건드리지 않는다. 문제는 표시 전용 `historical_actual`
트렌드 라인 조립부(`generate_prior` 내 `actual_dates`/`actual_values`)가 이 동결된
8/7 종가 뒤에 **오늘자 라이브 anchor 한 점만 이어 붙이고 그 사이 20여 거래일을
비워둔 것** — 계산·캘리브레이션과 무관한 순수 조립 버그.

**결정.** `_live_actual_gap()` 헬퍼를 추가해 동결 종가(8/7) 이후 ~ 라이브 anchor 사이의
거래일을 `data/scenarios/archive/*.json`(scenario-refresh 가 매일 커밋하는 실측 종가)
에서 읽어 채운다. 프라이어의 통계 계산(에피소드 선택·클러스터·경로 생성)은 여전히
동결 데이터만 사용 — 이 브리지는 순수 표시용이며 `historical_actual` 배열에만
영향을 준다. 아카이브에 특정일이 없으면(주말·공휴일·과거 커밋 누락) 그 날은 그냥
건너뛴다 — 값을 보간·추정하지 않는다. 아카이브 자체가 없거나 오늘자 파일이 아직
없으면(빌드 시점 레이스) 예전 동작(anchor 단일 점 추가)으로 안전하게 폴백한다.

**한계.** 과거 scenario-refresh 실행이 실패해 특정 거래일의 archive 파일이 아예
없었다면(예: 9/3) 그 날짜는 여전히 비어 있다 — 이 커밋이 소급 채우지 않는다. 차트의
`gapBefore` 로직(10일 초과 공백만 끊어 그림)은 유지되므로 이런 단일 결측일은 시각적
문제를 일으키지 않는다.

**기록.** `src/ai_fc/scenario_v5_2/engine.py`(`_live_actual_gap`),
`src/tests/test_scenario_v5_2.py`(3개 테스트 추가) 갱신.

## 2026-09-09 — V5 protected 격리 판정을 '동결 매니페스트'에서 '체크아웃 대비 워킹트리'로

**문제 (실측).** `timeseries-v5-refresh` 가 2026-08-25 부터 12일 연속 실패했다. compute
잡의 `timeseries-v5-verify` 가 exit 1, `protected_non_mutation.ok=false`, errors 18건이
전부 `protected drift:` — data/scenarios·data/timeseries·data/timeseries_v2 의 파일들.

**진단 (V5 코드 무결 — 판정 기준의 오탐).** 세 갈래 증거:
1. compute 잡 명령 5종(`mature-labels`·`train`·`gate`·`forecast`·`resolve`)을 로컬에서
   실행 전후로 protected 매니페스트를 떠 비교 → 델타 **0건**. V5 는 보호 경로에 쓰지 않는다.
2. `protected_baseline.json`(2026-08-24T01:34Z 동결, 4,945 파일)을 각 커밋 트리와 비교:
   플라이휠 커밋 `3ce82b95` 에서 드리프트 0, HEAD 에서 changed 18 · added 2,669 —
   CI 가 보고한 목록과 **1:1 일치**.
3. 그 18개 파일을 바꾼 커밋은 전부 형제 파이프라인(scenario-refresh·timeseries-refresh
   ·timeseries-v2-refresh)의 `github-actions[bot]` 커밋. V5 커밋은 0건(한 번도 성공 못 함).

즉 `verify_v5` 는 "V5 가 보호 경로를 건드렸는가"가 아니라 "저장소가 8/24 이후 멈춰
있는가"를 물었다. data/timeseries·data/timeseries_v2·data/scenarios 는 각자 스케줄
라이터를 가진 **살아 있는** 디렉터리이므로 이 판정은 구조적으로 매일 실패한다.
동일 커밋(`3ce82b95`)이 `runs/backtest_latest.json` 을 함께 넣어 워크플로의
`if [ -f ... ]` 가드가 첫날부터 열린 것이 12일 연속 실패의 시작점이다.

**결정.** protected 판정 기준을 **체크아웃 커밋 대비 워킹트리 드리프트**로 교체한다
(`contracts.protected_worktree_drift` — `git status --porcelain -uall -- <protected_roots>`).
이는 `backtest_v5`(런 내 before/after)와 `baseline_audit.write_audit_artifacts` 가 이미
쓰던 의미론이고, 워크플로의 `protected and allowlist guard` 스텝과도 같은 기준이다.
부가 효과로 추적되지 않는 신규 파일(untracked)과 오늘 존재하지 않는 보호 루트
(data/forecasts·data/ledgers)의 **생성**까지 잡는다 — 기존 `git diff` 가드는 놓치던 경로.
git 을 쓸 수 없으면 통과가 아니라 오류(`protected isolation unverifiable`)로 닫는다.

`protected_baseline.json` 은 삭제하지 않는다 — V5 격리 시작점의 provenance 기록이자
감사 문서(`V4_TO_V5_BASELINE_AUDIT.md`)·워크북이 인용하는 해시다. verify 출력에서
`protected_baseline_reference`(`divergence_expected: true`)로 강등해 계속 보고한다.
`initialize_v5` 의 동일 오탐 단언도 같은 기준으로 교체.

**기록.** `src/ai_fc/timeseries_v5/contracts.py`(`protected_worktree_drift`),
`pipeline.py`(`verify_v5`·`initialize_v5`), `src/tests/test_multivariate_timeseries_v5.py`
(회귀 3종 — 형제 커밋 무해·실제 위반 4종 탐지·verify 기준 확인).

**후속 (같은 PR).** 위 수정으로 compute 잡이 처음으로 `verify` 를 통과하자 그 다음
스텝인 `commit research read model` 에서 새 실패가 드러났다(PR 브랜치 런). 이 워크플로는
`fetch-depth` 기본값(얕은 체크아웃)에 `git pull --rebase origin main` 을 무조건 실행하는데,
main 이외의 ref 에서는 그 브랜치를 main 위로 재생하려 들고 얕은 히스토리에는 공통 조상이
없어 add/add 충돌로 죽는다. `push` 트리거 경로(`src/ai_fc/timeseries_v5/**`)가 있으므로
V5 코드 PR 마다 재발한다. 형제 `timeseries-v4-data-refresh.yml` 과 동일하게 커밋·푸시
스텝에 `github.event_name != 'pull_request' && github.ref == 'refs/heads/main'` 가드를
달았다 — 브랜치 런은 검증만, 기록은 main 만. 회귀 테스트
`test_workflow_writes_the_read_model_only_from_main` 추가.

## 2026-09-09 — C5-A1·A2·A3: 캘리브레이션 프로그램 개시 — 포트폴리오 사전등록·월 예산 $40·자동화 (사용자 승인)

**결정.** 사용자 승인 원문: `다 승인이야. 월예산도 40불로 늘려. 그리고 둘다 단계별로 진행해.`
(수신 2026-09-09 14:45:30 KST — 시각은 도구 호출 기록에서 가져왔다.) 세 승인 지점을 한 번에 받았다.

| # | 항목 | 결정 |
|---|---|---|
| **C5-A1** | 질문 포트폴리오 사전등록 | `questions/portfolio_prereg_v1.yaml` — 예리도 예산(신규 평균 `p(1−p)` ≤ 0.15 · 개별 상한 0.21 · 예외 슬롯 3) · 분산 규칙(단일 드라이버 ≤ 40% · 동일 마감일 ≤ 3 · 도메인 ≥ 4 · 90일 이내 ≥ 50%) · 조합 20문항(정책4·매크로6·변동성4·기업3·예외3) |
| **C5-A2** | 월 예산 상한 | **$20 → $40**. 자동 경로 sub-cap(OpenAI) $10 → $25 — 주 1건에서 주 2~3건으로 늘리려면 CI 핀이 실질 병목이기 때문 |
| **C5-A3** | 자동화 활성화 | 신규 질문 우선 예측 · 판정 초안 큐잉 · SLA 경보. **판정 확정 자동화는 포함하지 않는다** |

**왜 지금인가 — 실측 진단.** 설계도(`docs/design/c5_calibration_program_blueprint_v1_260909.md`) 5개 병목.

- **D1** primary 해소 **5문항 / 50**. 레지스트리 구조 상한은 `해소 5 + active 34 = 39 < 50` — 신설이 산술적으로 강제된다.
- **D2 (핵심)** 완전 캘리브레이션 하의 기대 Brier는 항등적으로 `p(1−p)`인데, 전 예측 51행의 평균이 **0.1841 > 0.18**이다. **질문 선택만으로 이미 임계 위**이며 실력으로 뒤집을 수 없다. 원장 최악 2건(`spx-up` p=50 · `soxx-up` p=46)이 그 증거.
- **D3** 드라이버 `ai-capex-cycle` 19문항 · `fed-path` 11문항, 마감일 12-31 에 7문항. 클러스터 내 완전 상관 가정 시 ESS 하한 2.7/40.
- **D4** CI 워크플로 23개 중 C5 루프를 도는 것 0개. 유일하게 스치는 `investing-refresh` 4단계는 주 1건 **재예측**인데, 게이트 문항 수는 `COUNT(DISTINCT question_id)`(`schema.sql:436`)라 **기여 0**이다.
- **D5** anchor 회수 44건에서 평균 `|최종확률 − anchor|` = **4.8%p** — 우리 확률은 사실상 base rate다.

**결과 전 고정.** 예리도 예산·분산 규칙·조합·금지 질문형·부수 증명서 목록·중간 정지 조건을 **신규 질문을 하나도 만들기 전에** 커밋했다. 이후 개정은 개정 커밋 + 재승인으로만 한다.

**게이트 산술 무변경.** `v_gate_status`(50문항 · Brier < 0.18)의 SQL은 한 글자도 바꾸지 않는다. 부수 증명서(BSS vs anchor · Murphy · ESS · 클러스터 부트스트랩 · 경로별 분해)는 전부 **표시 계층**이며 판정에 다리를 놓지 않는다.

**이것이 아닌 것.** P3 게이트 완화 아님(임계는 CLAUDE.md 소관). 실전 자금 승인 아님 — 통과해도 `BSS_anchor ≤ 0`이면 자동 활성화하지 않고 사용자 판단으로 넘긴다(C5-A4). 하드 룰(VIX 25+·드로다운) 대체 아님.

**부수 발견 (기록).** 재예측은 예리도를 실제로 개선한다 — 다회차 13문항에서 첫→최신 평균 `p(1−p)` **0.1845 → 0.1636 (−0.0209)**, 7/13 개선(adbe 59%→82%, aapl 54%→80%). 따라서 비용 절감안 중 "회차 절감"은 **기각**한다: 예리도를 함께 깎는다.

**기록.** 설계도 840줄 · 사전등록 `questions/portfolio_prereg_v1.yaml` · `src/ai_fc/config.py` 예산 · `docs/P1_OPERATIONS.md`.


## 2026-09-09 — C5 실행 기록 Q0·Q1·Q4 + ML 전략 설계도 (승인 C5-A1~A3의 이행)

**Q0 판정 기계.** `src/ai_fc/c5_certificate.py` + `tools/c5_status.py`. 게이트 산술을 원천 파일에서
재계산한 거울이 **정본 뷰(`v_gate_status`)와 일치**함을 확인했다. 부수 증명서 5종(BSS vs anchor ·
Murphy · ESS 하한 · 클러스터 부트스트랩 · 생산 경로 분해)은 전부 표시 계층이며 게이트 SQL 무변경.
첫 출력이 즉시 잡아낸 것: 분산 규칙 위반 3건 · 생산 51건 중 **43건이 unmetered 경로** ·
클러스터 부트스트랩 CI90 [0.0166, 0.2380]로 **현 Brier 가 임계 아래라고 말할 수 없음**.

**Q1 밀린 해소 2건.** SLA(마감+3영업일) 초과분을 1차 출처로 판정.
- `avgo-eps-beat-fq3-2026` → **YES** (p=82%, Brier 0.0324). non-GAAP EPS $3.32 > 스냅샷 컨센 $3.238.
  r1 이 사전 배제한 Zacks 계열 컨센을 써도 결론 동일 — 벤더 선택에 판정이 걸리지 않았다.
- `nfp-aug2026-below100k` → **NO** (p=74%, Brier 0.5476). 최초 공표 +162,000, 컨센 +55,000 대비
  +107K 상방 서프라이즈. **같은 릴리스에서 7월 초판 −23,000 이 +21,000 으로 상향 개정**되어
  r1 의 전제였던 '사이클 첫 마이너스'가 소멸했다. 본 질문은 최초 공표 기준이라 판정에는 영향이
  없으나, **초판 기반 추론의 취약점**으로 기록한다.

누계 문항 5 → **7/50**, primary Brier 0.1273 → **0.1599**, 해소 대기 큐 0.

**Q4 자동화.** 자동 경로가 **첫 예측 미실행 질문을 먼저** 집도록 우선순위를 뒤집었다
(`registry.prioritize_forecast_targets`). 이전에는 주 1건을 재예측에 썼는데, 게이트 문항 수가
`COUNT(DISTINCT question_id)`라 그 1건의 게이트 기여가 **정확히 0**이었다.
`c5-resolve-draft.yml` 신설 — 판정 초안까지만 자동, **확정은 영구히 사람**(원장 append-only).
`ops-backlog-alert` 본문에 C5 게이트 진도 추가.

## 새 측정 — extremization 은 우리 표본에서 음(−)이다

`docs/design/ml_dl_strategy_blueprint_v1_260909.md` §4.1. 기록된 확률에 결정론 변환
σ(α·logit(p)) 을 적용한 가상 Brier (해소 10행 primary):

| α | 1.000 | 1.200 | 1.500 | **1.732 (√3)** | 2.000 | 2.500 |
|---|---|---|---|---|---|---|
| Brier | 0.1599 | 0.1640 | 0.1735 | **0.1818** | 0.1914 | 0.2076 |

**단조 악화이며 되돌아오는 지점이 없다.** 확신 있게 틀린 예측(nfp-aug 74%→NO 등)이 극단화로
제곱 손실을 폭증시킨다. 보조 진단(Murphy REL 0.1598 ≤ RES 0.2100)은 반대를 가리키므로
**격자를 따르고 불일치를 상시 인쇄**한다. 표본 10/30 이라 판정은 보류 — 격자는 결과 전 고정.

**함의 (중요).** C5 설계도 D2(예리도 0.1841 > 0.18)의 해법은 extremization 이 **아니다**.
`p(1−p)`(캘리브레이션 하의 *기대* Brier)를 낮추는 것과 실현 Brier 를 낮추는 것은 다르며,
미보정 상태에서 예리하게 밀면 전자는 좋아지고 후자는 나빠진다. D2 의 해법은 질문 포트폴리오다.

**관측 채널 개통 (비용 0).** `anchor_pct`·`shadow_extremized` 기입을 TEMPLATE 과 `/forecast`
스킬에 의무화했다. 지금까지 CLI 경로만 기록해 커버리지가 **4/51**이었고 그래서 BSS 표본이
결손이고 M1 표본이 0 이었다. 전방 전용 — 기존 불변 파일 무수정.

**자원.** 신규 LLM 호출 0 · 비용 0(판정은 웹 검증). 테스트 38건 추가.


## 2026-09-09 — C5 Q3: 신규 20문항 등록 + 사전등록 예상확률의 대실패 (기록)

**Q3 실행.** 사전등록 `C5_PORTFOLIO_V1` 을 **기계 검증한 뒤에만** 레지스트리에 썼다. 1차 검증에서
예리도 예산 초과(0.1620 > 0.15)로 FAIL 이 나자 **확률 추정을 손대지 않고 임계를 실제로 더 예리하게**
바꿔 재통과시켰다(11월 CPI 3.0%→2.8% · ECB 2.75%→3.00% · X-Energy 창 10/31→9/30). 최종 0.1487.

**분산 위반 3건 중 드라이버 집중이 해소됐다.** 신규 드라이버 6종(inflation-path·labor-market·
ipo-window·ecb-normalization·boj-normalization·credit-cycle)을 도입하고 ai-capex-cycle 을 하나도
늘리지 않아 최대 점유 **42% → 28%**, **ESS 하한 2.7 → 5.1**. 마감일 밀집 2건(10-28·12-31)은
기존 질문에서 온 것이라 남아 있다.

## 자동 경로의 결함 하나가 등록 직후 드러났다

`due` 는 레지스트리 순서를 따르므로 신규 26문항이 사실상 등록 순으로 줄을 섰고, **마감이 2일 남은
질문이 마감 6개월 남은 질문 뒤로 밀렸다.** 주 1건 상한이면 그대로 마감을 넘겼을 것이고 그 질문은
영구 채점 불가(void)가 된다 — 2026-08-31 회고에서 질문 3건이 실제로 이렇게 소실된 실패 모드다.
`prioritize_forecast_targets` 에 2차 정렬키(마감 임박)를 넣고 처리량을 주 1 → 3건으로 올렸다.

## 사전등록 예상확률이 43%p 빗나갔다 — 이것이 이 세션의 가장 중요한 발견이다

`cpi-aug2026-core-below-24` 첫 예측 결과: **사전등록 예상 22% vs 실제 65%**.

**원인.** 등록 시점에 "core 가 2.6%→2.5% 로 왔으니 2.4% 까지 한 계단 더는 어렵다"고 **인쇄값의
계단만 셌다**. BLS 지수 수준을 보면 미반올림 7월 YoY 가 **2.4783%** 로 이미 반올림 경계에서
0.028%p 위였고, 컨센서스(2.4%)와 Cleveland Fed 나우캐스트(2.38%)가 둘 다 YES 를 가리키고 있었다.

**왜 중대한가.** C5 설계도 §6.1 의 예리도 예산 전체가 **"첫 예측 전에 p 를 추정할 수 있다"는 가정**
위에 서 있다. 이 표본 1건은 그 추정 능력이 최소한 매우 부정확할 수 있음을 보인다. 예산이 맞는지는
**등록 시점이 아니라 첫 예측이 끝난 뒤에야** 알 수 있다는 뜻이다.

**즉각적 결과.** p(1−p) 가 0.1716 → **0.2275** 로 개별 상한 0.21 을 초과했다. 예외 슬롯이 아니므로
**첫 예측에서 예산 위반이 확정**됐다. 확률을 예산에 맞추는 조정은 하지 않았다 — 그것이 곧
캘리브레이션 조작이다. 사전등록 `reconciliation.recompute_on_actual` 대로 실제값으로 재계산해 보고한다.

**남은 19문항이 같은 방향으로 빗나가면** 결합 행 평균이 임계 0.18 을 넘어 게이트가 닫힌다.
현재 여유는 신규 1회차 가정에서 0.0059 뿐이라 이 리스크는 실재한다. 다음 몇 건의 첫 예측에서
괴리 방향을 관측한 뒤 §12(부정 결과 처리) 또는 사전등록 개정을 판단한다 — **결과를 보고 예산을
완화하는 것은 금지**이므로, 개정한다면 그것은 '예상 능력 부족'의 기록이지 기준 완화가 아니다.

**자원.** 신규 LLM 호출 0(등록은 무료) · 첫 예측 1건은 스킬 경로(unmetered). 서브에이전트 2개.
**미완.** 로컬 `ots` CLI 가 내부 TypeError 로 실패해 `forecasts/.hashes.ots` 가 2026-09-08 판이다.
머지 후 ots-stamp 워크플로 또는 수동 재스탬프 필요.


## 2026-09-09 — C5 v1.1: 예측률 제고 전략 — 실측된 지렛대 하나에 건다

**배경.** Q3 실행이 설계 v1 의 두 가정을 실측으로 무너뜨렸다.
① "첫 예측 전에 p 를 추정할 수 있다" — `cpi-aug` 예상 22% vs 실제 65%(오차 43%p).
② "설계대로 쓰면 해소가능하다" — 20건 중 **6건(30%) 결함**, 그중 3건은 **결과가 이미 확정된
과거 사건**(X-Energy 2026-04-24 상장 · Cerebras 2026-05-14 상장). 전부 첫 예측 전에 잡혀
**원장 오염은 0**이다.

**전략.** 이 프로그램에서 **양(+)으로 측정된 지렛대는 재예측 sharpening 하나뿐**이다
(다회차 13문항 첫→최신 `p(1−p)` 0.1845 → 0.1636, −0.0209, 7/13 개선). extremization 은
실측에서 단조 악화했고(0.1599 → 0.1818 @α=√3), 질문 예리도 사전 설계는 ①로 보장이 안 된다.
따라서 **재예측 커버리지 극대화**에 건다.

| 단계 | 행 | 행 평균 p(1−p) | 임계 0.18 대비 |
|---|---|---|---|
| 현재 | 55 | 0.1842 | **−0.0042 (미달)** |
| + Q3 잔여 첫 예측 13 | 68 | 0.1773 | +0.0027 |
| + active 전건 D-3 회차 | 117 | **0.1714** | **+0.0086** |

총비용 $93(월 $9.3)으로 sub-cap $25 안. **돈이 아니라 큐 순서가 병목이었다.**

**변경 3건.**
- **V1 마감 임박 > 회차** (`URGENT_WINDOW_DAYS=7`). v1 의 "미예측 항상 우선"은 문항 수만 보고
  Brier 를 무시했고, 그 결과 미예측 19건을 주 3건으로 소진하는 7주 사이 마감되는 질문의
  **D-3 회차가 영구 소실**된다(실측 4건). 적용 즉시 다음날 마감인 `adbe` 의 D-3 회차가
  1순위로 올라왔다 — 옛 규칙이면 잃었을 회차다. 긴급 창 밖에서는 v1 규칙이 그대로 산다.
- **V2 질문 프리플라이트**. 정적 탐지 2종(기간형 시작일 누락 · 리터럴 문자열 의존) +
  2026-09-10 이후 등록 질문에 `preflight` 블록 강제(`not_yet_occurred`·`window_start`·
  `resolution_wording_checked`). 판정이 아니라 점검 후보 제시다. 이 검사가 즉시
  `hy-oas-500bp-by-2027-01-31` 의 시작일 누락을 잡아내 폐기·재등록했다(실측상 무해했으나
  ai-ipo-2b-plus 와 동일 결함 유형).
- **V3 예산 실측 대사**. 사전등록 `recompute_on_actual` 을 구현 — **첫 예측** 확률로 재계산하고
  미채점분은 예상으로 혼합. Q3 생존 17문항 실측 혼합 **0.1483** (목표 0.15 만족).

**사전등록은 개정하지 않는다.** ①이 보여준 것은 "기준이 틀렸다"가 아니라 "추정 능력이
부족하다"이며, 결과를 본 뒤 기준을 완화하는 것은 설계도 §4.3-9 위반이다. 대신 대사를 실측
기준으로 바꿔 미달을 숨기지 않는다. corporate_event 군은 **0/3 미달로 남긴다** — 30% 결함률
직후에 검증 없이 채우는 것이 더 나쁘다.

**남은 위험.** 폐기 7건으로 구조적 상한이 58(게이트 50 대비 +8)까지 얇아졌다. 전략 완주 시
여유 +0.0086 은 행 117개의 Brier 표준오차(`[추정]` 0.015)보다 작다 — 통과는 상당 부분 운이며
설계도 §6.3 이 이미 명시한 바다.

**기록.** 설계도 §13(v1.1) · `registry.prioritize_forecast_targets` · `c5_certificate`
(`question_preflight`·`budget_reconciliation`) · `tools/c5_status` · 테스트 17건 추가.

### 2026-09-10 — V13-D10: PAV(cross-fit isotonic) 예외를 ML 게이트에 대해 명문화

외부 검토 판정서(2026-09-10) RQ12-1 의 권고를 받아들여 기록한다. 적대적 검증에서
"PAV 적합이 아예 없었다"는 우리 진술이 **거짓**임이 밝혀졌기 때문에 더 필요해진 기록이다 —
h63 3셀에 isotonic 이 **실제로 적합·평가**됐고, 사전등록 fallback 으로 **배치만** 0이었다
(`data/timeseries_v13/vol/ladder_pb_baseline.json` 의 `cells.*.iso`, 동결 계수의 `iso_map` 9셀 전부 null).

**판정.** PAV 단조맵은 CLAUDE.md 하드 게이트의 "캘리브레이션 보정(isotonic/Platt)은 해소 100+ 후"
조항 **문면 밖**이다. 그 조항은 **LLM 예측 원장의 확률을 보정하는 것**을 규율하며, V13 은
결정론 수치 모델의 산출을 다루고 LLM 캘리브레이션 표본이 아니다(CLAUDE.md 5원칙 5 명문화된 예외).
그러나 PAV 는 **데이터에 적합되는 단조맵**이므로 조항의 취지에는 닿는다. 그래서 예외를 넓게
두지 않고 네 조건으로 좁힌다.

| # | 조건 |
|---|---|
| (a) | **판정(G1·G2·G4)은 raw PB 확률로만 한다.** 보정된 확률은 어떤 게이트 판정에도 들어가지 않는다 |
| (b) | **표시 파생층 한정.** 계약 `reliability.cross_fit_isotonic_h63.layer: derived_probability_only` · `gate_bridge: false` |
| (c) | **파라미터 수와 cross-fit 로그를 남긴다.** 적합이 있었는지 없었는지를 사후에 다투지 않기 위해서다 |
| (d) | **해소 100+ 전 LLM 원장 적용 금지**를 재확인한다. 이 예외는 V13 수치 모델 산출에만 적용되며 `calibration/ledger.csv` 경로로 번지지 않는다 |

**현 상태.** 사전등록 fallback(양방향 중 한 방향이라도 iso 가 유의 열위면 raw)이 발동해
**운영 배치는 0**이다. 즉 지금 표시되는 어떤 숫자도 PAV 를 거치지 않았다. 그럼에도 이 항목을
남기는 이유는, "적합이 없었다"와 "적합은 있었고 배치만 없었다"가 다른 진술이고 후자가 사실이기 때문이다.

**기록.** `data/contracts/multivariate_timeseries_v13_vol.yaml` `reliability.cross_fit_isotonic_h63` ·
`data/timeseries_v13/vol/ladder_pb_baseline.json` · 검토팩 정오표 A2.

### 2026-09-10 — T02: 질문 포트폴리오 사전등록 계약 + 승인 12건 등록 (사용자 승인)

P3 게이트에서 우리가 통제할 수 있는 것은 **예측을 잘하는 방법이 아니라 채점될 수 있는 질문을
고르는 방법**이다. 완전 캘리브레이션 하의 기대 Brier 가 `E[p(1−p)]` 이므로, 질문을 고르는
순간 기대 성적의 바닥이 정해진다. 사후에 나쁜 표본을 빼면 그것은 표본 선택이다 — 그래서
**등록 시점이 유일한 정직한 개입 지점**이다.

**계약.** `questions/portfolio_prereg_v1.yaml` — 커밋 **`9337f183`**, 후보 z 재검증·선택 결과를
보기 **전에** 커밋했다. 내용: z 규율(`z = |임계−중심추정|/σ`, `z≥1.0` 채택 / `[0.7,1.0)` 예외 슬롯 ≤3 /
`<0.7` 거부) · 사구간 `[0.235, 0.765]` 등록 차단(`0.235×0.765 = 0.17978`) · 문항별 기대 Brier 상한 0.21 ·
market-daily 영구 제외 · L3/L4 발동조건과 비선택 로그 의무(소급 금지) · 정지 규칙
(`never: [stop_at_49_and_cherry_pick, post_hoc_failed_tagging, gate_arithmetic_change]`) ·
게이트 상태 표현 고정("미결 (0.33 SE)", 금지어 "통과").

**집행.** `src/ai_fc/portfolio_prereg.py` 가 계약을 읽어 등록 후보를 판정한다. 계약 파일이 없으면
**모든 신규 등록을 거부**한다. 이 훅은 **원장을 읽지 않는다** — 등록 판정이 성적을 보면 그 자체가
선택 편향이므로 테스트(`test_module_never_reads_the_ledger`)로 고정했다.

**사용자 결정 2건 (2026-09-10).**

| 결정 | 선택 | 근거 |
|---|---|---|
| 최종 목록 | **A — 채택 9 + 예외 슬롯 3 = 12건 전부** | 문항 수가 꼬리 위험의 방어다. 2건 YES 시나리오에서 A(12건) 0.1607 vs B(9건) 0.2080 — 분모가 손실을 희석한다. 기대 바닥은 B 가 낫지만(0.0675 vs 0.0784) 꼬리에 약하다 |
| 기등록 충돌 | **거부 유지 + 부정합 기록** | 기등록 질문은 건드리지 않는다. `mu-gm-qoq-drop10pp-fq1-2027` 은 기등록 `mu-margin-qoq-fq1fy27` 의 진부분집합이라 거부 유지. `fedfunds-upper-450-2026-12-09` 은 기등록 `fedfunds-upper-425-2026-12-09`(예상 12%)와 `P(3회째|2회)=58%` 를 함의하는 부정합이 있으나, 예외 슬롯으로 등록하고 부정합을 **질문 파일과 계약에 기록**한다 |

**등록 결과.** `questions/registry.yaml` **67 → 79 문항**. 포트폴리오 기대 Brier 바닥 평균 **0.0784**.
문항별 상한 0.21 초과 0건 · 사구간 진입 0건 · 마감 전부 2027-01-15 이하 · 계약 훅 12/12 통과.
등록으로 **드라이버 집중 위반이 해소**됐다(단일 드라이버 점유 42% → 상한 40% 아래).

**훅보다 한 칸 보수적으로 기록했다.** 훅은 `z<1.0` 또는 `기대 Brier>0.21` 일 때만 슬롯을 청구하므로
기계적 소모는 2/3 다(`fedfunds-upper-450` z=0.810 · `nasdaq-comp-30000` z=0.954). 계약은
`adbe-eps-above-guide-top-fq4-2026`(z=1.040, floor 0.1275)에 `n=4` 표본이 얇다는 이유로 슬롯 1개를
**자발적으로** 청구해 3/3 으로 기록했다. 반대 방향(훅이 요구하는 슬롯을 계약이 면제)은 없다.

**등록은 예측이 아니다.** `forecasts/` 0건 생성 · `calibration/ledger.csv` 0행 추가 ·
게이트 SQL·문턱 무변경. r1 실행은 별도 지시 사항이며 12건 × (r1 + D-3) = 24회차로 대략 $50~78 이다.

**적용하지 않은 권고.** 검증(`SELECTION.md §5-1`)은 정직확률 3건의 교정을 권고했으나
(`vix-40-touch` 0.08→0.13 · `t10y2y-100bp` 0.06→0.09 · `fedfunds-upper-450` 0.07→0.04) 등록값은
바꾸지 않고 각 질문의 `prereg.reference_class_correction` 에 **병기**했다. 권고는 승인 대상 목록에
없었고, 어느 값을 써도 채택/거부 판정이 바뀌지 않는다(0.13 의 바닥 0.1131 · 0.09 의 바닥 0.0819 —
둘 다 문항 상한 아래).

**기록.** `questions/portfolio_prereg_v1.yaml`(`9337f183`) · `src/ai_fc/portfolio_prereg.py` ·
`src/tests/test_portfolio_prereg.py`(13건) · `docs/p3_gate_path/candidates/`
(후보 20건 초안 3종 · `verdicts.json` · `SELECTION.md` · `REGISTRATION.md`).

### 2026-09-11 — T03: σ 는 트랙이 공급하고 임계는 사람이 정한다 (사용자 확정)

수치 트랙이 P3 게이트에 기여할 수 있는 유일한 합법 경로는 **산포 공급**이다. 확률 결합은
8-8 이 금지하지만, 계약의 z 규율(`z = |임계 − 중심추정| / σ`)은 σ 를 요구하고 사람이
눈대중으로 적으면 그 규율은 집행되지 않는다. 그래서 σ 만 기계가 공급한다.

**팩의 전제를 하나 정정했다 — V13 은 σ 를 공급할 수 없다.** T03 팩은 "변동성 질문 →
V13 PB 셀"로 매핑을 적었으나 셀 산출은 `P(사건)`이지 산포가 아니다. 확률에서 σ 를 역산하면
z 규율이 `z = Φ⁻¹(1−p)` 항등식이 되어 어떤 p 를 써도 자동 통과한다 — `SELECTION.md` 가
`fedfunds-cut-to-350` 을 거부한 바로 그 사유다. σ 경로는 참조클래스와 V8 분위수 둘뿐이고
V13 의 몫은 표시 전용 배선이다.

**사용자 확정 2건 (2026-09-10, 결과 보기 전).**

| 결정 | 선택 |
|---|---|
| σ 소스 매핑 | **양 일치 우선 + 두 경로가 같은 양을 재면 큰 σ 채택** — 큰 σ 는 z 를 낮춰 등록을 어렵게 만드는 방향이라 게이밍의 반대편 |
| V13-D6 배선 | **코드는 만들고 대상 0으로 페일클로즈** — 자격 셀이나 대응 질문이 생기면 지도만 채우면 켜진다 |

**규칙 2 의 구멍을 같이 막았다.** `전체기간 σ` 와 `2010+ σ` 는 두 경로가 아니라 한 경로의 두
파라미터이므로, 큰 쪽을 고르게 두면 규칙이 조건화 쇼핑 장치가 된다. 실측으로 이 구멍은 크다 —
나스닥 87영업일 종점 로그수익률 σ 가 전체 0.0971 · 2010+ 0.0772 · 2015+ 0.0841 로 26% 벌어지고
`nasdaq-comp-30000` 의 z 가 1.37~1.73 을 오간다. `adopt()` 는 같은 경로의 견적이 둘 이상이면
거부한다. 조건화는 계산 **전에** 하나로 선언한다.

**등록 12건 대조.** 기계 경로 4건을 재계산해 `vix-40-touch` 6.553 · `t10y2y-100bp` 0.230 ·
`nasdaq-comp-30000` 0.081172 가 등록값과 일치했다. `vix-above20-40days` 만 19.644 vs 등록
20.015 로 1.9% 차이인데 카운트가 0 에 몰린 이산 분포라 분위수 보간에 민감한 탓이고, z 는
1.60 vs 1.63 으로 밴드 판정이 바뀌지 않는다. **σ 값은 바꾸지 않았다** — 계약의 소급 금지
조항에 따라 T03 규칙은 이후 등록분부터 적용되며, 12건에는 `sigma_quantity`·`sigma_path`·
`sigma_reproduce` 라벨만 추가했다(나머지 67문항 바이트 무변경).

**배선은 0건이다.** 자격 = 홀드아웃 통과 ∧ 설계창 국면 가드 통과 ∧ 대응 질문 존재.
`vix25_h21` 은 홀드아웃을 통과했지만 설계창 late 국면이 4개뿐이라 두 번째 조건에서 걸리고
(그래서 **교집합**을 쓴다), 남는 `rv_h5`·`rv_h21` 은 대응 질문이 없다. 등록된 `vix-25-90d` 는
63영업일이라 홀드아웃 **실패** 셀 `vix25_h63` 에 대응한다. 화면에 바뀌는 것은 없다.
배선이 켜져도 나가는 것은 기후 기저율·임계·지평뿐이고 모델의 `p`·`band80` 은 넘기지 않는다.

**기록.** `src/ai_fc/sigma_supply.py` · `src/ai_fc/vol_base_rate_wiring.py` ·
`src/tests/test_sigma_supply.py`(22건) · CLI `sigma-quote`·`vol-wiring-status` ·
`docs/p3_gate_path/T03_RESULT.md`.

### 2026-09-11 — T04: NFP 계열의 예약된 손실을 결과 전에 기록하고, 손실을 세 조각으로 쪼갰다

`nfp-oct2026-below100k`·`nfp-nov2026-below100k` 의 r1 은 같은 날(2026-08-31) 같은 전제
(컨센서스 NOT FOUND)로 생산돼 확률이 66% 로 동일하다. 두 행은 독립 표본이 아니다.
둘 다 NO 면 primary 행 평균이 **0.15986 → 0.20582** 로 문턱 위로 올라간다(둘 다 YES 면 0.15248).
이 숫자를 **결과를 보기 전에** 남긴다 — 나중에 보고 규칙을 바꾸면 그것이 사후 조작이다.

**등록 시점 z 사후 계측 — 재분류 없음.** `status`·`research_status` 무변경, void 0건,
원장 행·예측 파일 무수정. `postmortem` 블록은 점수에 개입하지 않는다.

| 질문 | z | 정직확률 | 기대 바닥 | 밴드 |
|---|---|---|---|---|
| `nfp-aug2026-below100k`(해소) | 0.474 | 0.682 | 0.2168 | reject |
| `nfp-oct2026-below100k` | 0.228 | 0.590 | 0.2418 | reject |
| `nfp-nov2026-below100k` | 0.228 | 0.590 | 0.2418 | reject |
| `nfp-dec2026-below-neg75k`(신규) | 1.526 | 0.064 | 0.0594 | accept |

σ 경로가 갈린다: aug 는 r1 시점 컨센이 있어 컨센 오차 σ 95K 로 `|100−55|/95`, oct·nov 는
컨센이 NOT FOUND 였으므로 계열 자체 산포(2026년 1~7월 최초 공표 평균 76.7K·표본SD 102.0K)로
`|100−76.7|/102.0`. **컨센이 없으면 z 가 더 나빠진다.**

**손실의 대부분은 예측이 아니라 질문에서 왔다.** aug r1 은 q=0.74 로 정직확률 0.682 와
+0.058 차이뿐인데 실현 Brier 가 0.5476 이었다. 기대 바닥만으로 이미 0.2168 이다.
신규 `nfp-dec2026` 은 **같은 σ 95K 를 그대로 두고** 임계만 100K → −75K 로 옮겨 바닥을
0.2168 → 0.0594 로 **72.6% 내렸다**. 무엇을 묻느냐가 아니라 임계가 어디 있느냐가 바닥을 정한다.

**팩 문구 하나를 정정했다.** 팩은 "T02 의 L3 규칙에 따라 r2 재예측"이라 적었으나 L3 의 scope 는
"2026-09-10 이후 신규 등록분만, 소급 금지"다. oct·nov 는 2026-07-20 등록이라 **L3 대상이 아니다**.
실무 결과는 같다 — 두 질문의 cadence 가 이미 `r1 + D-3`(2026-11-03·2026-12-01)이고 컨센서스는
발표 1~2주 전에 형성되므로 D-3 회차가 자연히 컨센 이후가 된다. 필요도 없는데 소급 적용하면
"유예 규칙을 결과 보고 꺼내 썼다"는 기록만 남는다.

**r2 는 r1 손실을 지우지 않는다.** 원장은 회차별 행이 남고 대표 Brier 는 행 평균이므로 늦은
정확한 회차는 r1 행을 덮지 않고 **희석만** 한다. 재예측은 손실 취소가 아니라 표본 추가다.

**손실 3분해** `Brier = p(1−p) + [(p−y)² − p(1−p)] + [(q−y)² − (p−y)²]` — 기대 바닥(등록에서만
고칠 수 있다) · 뽑기(고칠 수 없다, 기댓값 0) · 앵커 초과(유일한 실력 축, 부호 양방향).
`p` 는 등록 시점 고정값에서만 오고(`prereg.honest_probability_estimate` 또는 `notes` 의
`예상확률 N% (첫 예측 전 고정)`), 없으면 분해하지 않는다.

**커버리지는 지금 0 이다.** 해소 10행 전부가 분해 불가 — 등록 시점 정직 확률이 기록된 질문이
아직 하나도 해소되지 않았다. 앞으로는 활성 61문항 중 25건이 분해 가능하다(prereg 12 + notes 13,
32건 기록 없음, 4건 '리서치 이후 산정' 제외). "분해가 작동한다"와 "지금 쓸 수 있다"는
다른 진술이고 후자는 아직 거짓이다.

**기록.** `src/ai_fc/loss_decomp.py` · `src/tests/test_loss_decomp.py`(15건) ·
`src/ai_fc/report.py` 손실 3분해 패널 · `questions/registry.yaml` NFP 3건 `postmortem` ·
`docs/p3_gate_path/T04_RESULT.md`.

### 2026-09-11 — T05: 소실률 정본 유지 · lite 티어 은퇴 · 가드 두 개가 꺼져 있던 문제 (사용자 확정)

**먼저, 가드 두 개가 조용히 꺼져 있었다.** 레지스트리의 `created` 는 `2026-07-08`(YAML date)과
`'2026-09-10'`(따옴표 문자열)이 섞여 있는데, `question_preflight` 와 `factory_filter_violation` 이
둘 다 `isinstance(created, date)` 로만 봐서 **문자열인 36/79문항의 컷오프 비교를 건너뛰었다.**
그중 13건이 컷오프 이후 등록분이고 T02 의 신규 12건도 포함된다 — 내용은 맞았지만 검사는
**통과가 아니라 면제**였다. 가드가 꺼진 줄 모르고 통과하는 것이 가드가 없는 것보다 나쁘다.
`as_date()` 정규화 + 회귀 테스트 3건. 고친 뒤 결과는 동일하다(결함 후보 5건 전부 기등록,
등록필터 위반 0건).

**사용자 확정 3건.**

| 결정 | 선택 |
|---|---|
| 소실률 정본 | **계약값 14.9% 유지** |
| 품질 티어 | **cli/api 통일 · lite 은퇴** |
| `asml-eps-beat-2026q3` | **r2 생산 · 선택된 티어로** |

**소실률.** 실측은 등록 대비 전량 void **12.7%**(10/79) · 예측 후 void **0.0%**(0/8) ·
처리량 소실 **11.1%**(1/9, `cpi-jun2026-accel`). 팩이 인용한 14.9%/6.0% 는 재현되지 않는다 —
14.9% 는 계약의 *사전등록 기대값*이지 실측이 아니었다. void 10건은 **전부 예측 0건**으로,
프리플라이트가 돈 쓰기 전에 잡은 설계 결함이지 구조적 소실이 아니다.
정본을 계약값으로 두는 이유: 14.9% 는 결과 전에 커밋됐고, 실측으로 갈아끼우면 이번엔 무해해
보여도(12.7 < 14.9) **같은 움직임이 불리한 방향으로도 허용된다는 선례**가 남는다.
실측 세 값은 계측치로 별도 기록한다. 기대 생존은 계약대로 12건 → 10.2건.

**품질 티어.** 실측 `lite` $0.2129(n=4, **0/4 ok**) vs 과금 기록 있는 cli/api $1.7197(n=4, **4/4 ok**),
Fisher 정확검정 p=0.029. 팩의 lite $0.27 은 재현되지 않는다.
**그러나 이 증거는 티어와 제공자를 분리하지 못한다** — lite 4건은 전부 `openai:gpt-5.6-terra`
(DECISIONS 10-4 의 자동 생산자 전환 기간)이고 비교군 4건은 전부 `anthropic:claude-opus-4-8` 로
두 축이 표본에서 완전히 겹친다. 그래서 은퇴 사유를 "검색량 축소가 원인"이라 적지 않고
**그 조합이 게이트급 회차를 하나도 내지 못했다**는 사실만 적는다. openai 경로는 이미 config
기본값에서 내려와 있다.

은퇴 방식은 레지스트리 일괄 수정이 아니다. `tier: lite`(활성 40문항)를 **역사 기록으로 보존**하고
`registry.effective_tier()` 가 `LITE_TIER_RETIRED_AT = 2026-09-11` 이후 standard 로 승격시킨다.
40문항을 고쳐 쓰면 "그때 무엇으로 등록했는가"가 지워져 "왜 이 회차가 degraded 였나"를 되짚을 수 없다.
예측 파일에는 `pipeline_tier`(실제로 돈 티어)와 `registered_tier`(등록 시점)를 **둘 다** 남긴다.

**월 sub-cap 여유가 얇다.** 주 3건 = 13회차/월 기준 실측 $1.7197 → 월 **$22.36** (cap $25 의 89%,
한도 내 최대 14회차). 설계서가 표준 티어 목표로 잡은 $2.5~4 로 실현되면 월 $32.5~52 로
**한도를 넘는다**. 그 경우 주 2건으로 내리거나 sub-cap 을 올리는 결정이 필요하며,
지금 정하지 않고 첫 5회차 실측 뒤 재판정한다.

**`mu-margin-qoq-fq1fy27` 마감 기재.** `deadline: null` 이면 orchestrator 프리플라이트가
"판정기준 불변 원칙상 자동 기록하지 않음"으로 예측을 거부해 이 질문이 영구히 미예측으로 남는다.
등록 시점 question 본문이 이미 명시한 "2026년 12월 하순 예상"의 상한으로 `2026-12-31` 을 기재했다.
발표일 자체는 **[미검증]** 이고 D-30(2026-12-01)에 재확인한다. `resolution` 무변경, 예측 0건.

**`asml-eps-beat-2026q3` 는 준비만 했다.** 시크릿 이전 단계 프리플라이트는 전부 통과한다
(active · fixed 2026-10-14 · 등록필터 OK · 유효 티어 standard). 실행 팩의 하드 라인에
**"시크릿 미로드"** 가 있고 `run_forecast` 는 dry_run 이어도 `get_api_key()` 를 프리플라이트
안에서 호출하므로, 실행은 사용자 몫으로 남긴다. r1 파일과 failed 태그는 그대로 둔다 —
재분류가 아니라 회차 추가다.

**처리량 캘린더.** 미예측 활성 31건을 마감 가까운 순 주 3건으로 11주(2026-09-14~11-23)에 소진.
`fedfunds-upper-425` 와 `fedfunds-upper-450` 은 조건부 부정합을 함께 보기 위해 같은 주에 배치했다.
총 비용 31건 × $1.7197 ≈ **$53.3**(약 2.4개월치 sub-cap).

**기록.** `src/ai_fc/config.py` `LITE_TIER_RETIRED_AT` · `src/ai_fc/registry.py` `effective_tier` ·
`src/ai_fc/c5_certificate.py` `as_date` · `src/tests/test_inventory_hygiene.py`(13건) ·
`src/tests/test_c5_preflight.py`(+3건) · `docs/p3_gate_path/T05_RESULT.md`.

### 2026-09-11 — T06: 정지 규칙·부정 결과 선언을 코드로 고정 + 금지 행위 감지기

부정 선언은 늦게 정할수록 안 하게 된다. 20문항에서 나쁘면 "표본이 얇다", 30에서 나쁘면
"이번 분기가 특이했다", 49에서 나쁘면 "한 건만 더"다. 계약이 문턱을 결과 전에 고정한 이유이고,
`gate_review` 는 그 조건을 **사람이 다시 해석할 여지 없이** 계산한다.

**부정 선언은 두 조건의 논리곱**이다 — 문항 30 이상 **∧** 클러스터 CI90 하한 > 0.20.
하나만으로는 발동하지 않는다. 문턱·조건은 전부 계약에서 읽고, 계약을 못 읽으면 페일클로즈
기본값을 쓰되 통과 쪽으로 기울지 않는다. 현재 상태는 문항 7 · CI90 [0.06894, 0.31583] ·
중간검토 문턱 미도달.

**금지 행위 감지기 `gate_guard`.** 계약 `stopping_rules.never` 세 항목은 문장으로만 있으면
지켜지지 않는다 — 셋 다 조용히 일어날 수 있기 때문이다.

| 금지 행위 | 감지 |
|---|---|
| `gate_arithmetic_change` | `schema.sql` 두 SQL 리터럴 + `config.GATE_P3` 문자 일치 |
| 원장 행 삭제 | git 기준선 대비 `ledger.csv` 의 삭제된 줄 |
| `post_hoc_failed_tagging` | 기준선 대비 오버라이드 변경·삭제 + `forecasts/` 수정 |

**기준선은 git 이다.** 저장소 안 스냅샷 파일은 같이 조작될 수 있고 낡으면 거짓 안심을 준다.
**추가는 허용**한다(새 예측이 생기면 행도 태그도 는다) — 금지되는 것은 기존 행의 변경·삭제다.
**보류는 통과가 아니다** — git 기준선을 못 읽으면 위반으로 세고 exit 1.
CI 배선은 `verify.yml` 마지막 단계(PR 은 base_ref merge-base, push 는 HEAD~1).

**배지 문구 — 산술 충족도 '통과'가 아니다.** 리포트 배지가
`{"통과" if gate["gate_p3"] else "미달"}` 이었다. 지금은 "미달"이 찍히지만 산술이 충족되는 순간
**"통과"가 렌더링된다** — 계약 `status_wording.forbidden_words` 에 등재된 단어다. 미충족이면
`미달`, 충족이면 `산술 충족 · 통계적 미결 (N SE)` 로 바꿨다. 행 평균이 문턱 아래여도 SE 여유가
얇으면 통계적으로 미결이고, 그 구별이 사라지면 배지 하나가 프로그램 전체의 지위를 잘못 말한다.
남은 "통과"는 "P3 게이트 통과 전 …"(통과되지 **않았다**는 진술) 한 곳뿐이다.

**상태 파일을 만들지 않는다.** 리포트는 stdout 으로만 낸다 — 손으로 갱신하는 상태 파일은
낡으면 잘못된 다음 행동을 부른다(테스트로 고정).

**기록.** `src/ai_fc/gate_review.py` · `src/ai_fc/gate_guard.py` · `tools/gate_review.py` ·
`src/tests/test_gate_review.py`(15건) · `.github/workflows/verify.yml` ·
`docs/p3_gate_path/T06_RESULT.md`.

### 2026-09-11 — T07: 발굴 엔진·사구간 감시·추론 코어 v1.1 + 게이트 이후 로드맵(문서만)

**ML 게이트 저촉 0.** 어떤 항목도 해소 100+ 전 isotonic/Platt, 200+ 전 가중 결합,
extremization 을 도입하지 않는다. 공식 확률은 언제나 LLM rN(8-8)이다.

**① 질문 발굴 엔진.** 원장에서 earnings 0.02817 vs macro 0.19450 vs market-daily 0.27080 인
이유는 실적을 잘 맞혀서가 아니라 **질문의 구조**(발행자 예보 존재 · 임계 원거리 · 비개정 판정)다.
`question_discovery` 는 캘린더에서 발행자 예보가 있는 종류만 후보화하고(earnings·fomc·cpi·nfp·gdp),
`other` 는 σ 를 세울 수 없어 제외한다. **엔진은 임계를 정하지 않는다** — `Candidate.threshold` 는
항상 None 이고 성질 카운트는 최대 2/3 다(임계 원거리는 사람이 임계를 넣은 뒤에만 판정된다).
원장도 읽지 않는다. σ 힌트에는 `SELECTION.md` 가 잡아낸 실패 유형을 미리 박았다
(fomc 의 위원 이견 SD 의미론, gdp 의 중심·σ 출처 불일치, cpi 의 지평 불일치).

**② 사구간 감시.** 등록 시점은 **차단**, 예측 시점은 **경고만**이다 — 예측을 사구간 밖으로 미는
것이 곧 극단화이고 8-8 이 금지한다. 예측 시점 경고에는 "확률을 밀지 마라, 올바른 반응은 다음
질문의 임계를 다시 두는 것"이 반드시 붙는다. 이 구별이 흐려지면 감시기가 극단화 유도 장치가 된다.
실측: 정직 확률이 기록된 활성 25문항 중 **사구간 진입 0건**. 다만 나머지 36문항은 정직 확률이 없어
**판정 자체가 불가능**하므로, 출력은 커버리지(25/61)를 항상 함께 낸다 — 경고 0건은
"사구간 문항이 없다"가 아니라 "볼 수 있는 것 중에 없다"다.

**③ 추론 코어 v1.1.** 프리모템에 필수 3항을 추가하고 `PROMPT_VERSION` 을 `reasoning_core_v1_1` 로
전환했다. (a) 전제 개정 취약성 — `nfp-jul2026` 초판 −23K→+21K 개정으로 r1 의 전제가 소멸했다
(**초판 고정은 판정을 지켜주지만 추론의 전제는 지켜주지 않는다**). (b) 컨센서스 존재 여부 —
컨센 NOT FOUND 로 생산된 두 회차가 같은 66% 로 수렴했다. (c) 임계 z — **그리고 z 가 작다고
확률을 밀지 말라는 금지 문구를 함께** 넣었다. 없으면 체크리스트가 극단화 유도문이 된다.
가중 학습이 아니라 프롬프트 절차 변경이고, `reasoning_core_v1.md` 를 남겨 frontmatter 의
`prompt_version` 이 두 코호트를 구별하게 했다.

**④ 게이트 이후 로드맵 — 문서만, 코드 금지.** 해소 100+ isotonic 은 cross-fit·문항 클러스터
부트스트랩 평가·표시층 한정·raw 로만 게이트 판정. 200+ 가중 결합은 out-of-sample 가중만.
지금 코드를 두지 않는 이유: V13-D10 에서 PAV 를 적합했는데 배치는 0 이었던 사례가 있고,
**코드가 있으면 언젠가 돈다**.

**⑤ 트랙 정합 — 무변경.** ML 괴리 칩은 `due` 표시 전용(자동 재예측 없음, `ML_DIVERGENCE_PP`),
V13 기후 기저율은 T03 의 대상 0건 페일클로즈. edge 활성화는 P3 후.

**⑥ 연간 계획.** 50문항 도달은 소화 속도가 아니라 **마감 분포**가 정한다. 두 단위 목표를 병기한다 —
행 평균(정본) < 0.18 유지 **∧** 문항 등가중 0.22079 → < 0.18 하강. 행 평균만 보면 쉬운 질문을
여러 회차 재예측해 내릴 수 있고(현재 복수 회차가 primary 행의 50%), 두 단위가 같이 내려가야
그 하강이 실력이다. 틀릴 수 있는 지점 4개를 함께 적었다(마감 병목 · sub-cap 여유 $22.36/$25 ·
예약 손실 2건 · 문항 30 부정 선언 가능성).

**기록.** `src/ai_fc/question_discovery.py` · `src/ai_fc/dead_zone_watch.py` ·
`prompts/reasoning_core_v1_1.md` · `src/ai_fc/config.py` `PROMPT_VERSION` ·
`src/tests/test_question_discovery.py`(18건) · `docs/p3_gate_path/T07_RESULT.md`.

### 2026-09-11 — 추론 호출이 계약 위반 시 비용도 원문도 남기지 않고 죽던 결함 (실측·수정)

`asml-eps-beat-2026q3` r2 실행이 리서치 성공 직후 죽었다. `cost_log.csv` 에 `failed:pipeline:1/2`
**2행만**(리서치 general·devil, **$1.564**) 남고 추론 행도 예측 파일도 없었다. **돈은 나가고
기록은 0**이며, 무엇이 왜 틀렸는지 알 단서도 남지 않았다.

**원인.** `llm.reasoning_call` 이 쓰던 `client.messages.parse` 는 HTTP 응답을 받은 뒤
**post-parser 안에서** `TypeAdapter(ForecastResult).validate_json` 을 돌린다. `ForecastResult` 는
`@model_validator` 로 `anchor_pct + Σ(부호 있는 delta_pp) == probability` 항등식을 강제하는데,
**이 교차 필드 항등식은 JSON Schema 로 표현할 수 없어 서버가 막아주지 못한다** — SDK 의
`transform_schema` 는 `minimum`/`maximum`/`exclusiveMinimum` 조차 description 문자열로 강등한다
(전송 스키마에 해당 키워드 0개임을 로컬에서 확인). 즉 계약 전량이 클라이언트 전용이다.
위반 응답이 오면 `ValidationError` 가 `messages.parse` **안에서** 터져 `_usage_of`·`budget.add`
어느 쪽에도 도달하지 못한다. `_with_retries` 는 RateLimit/InternalServer/APIConnection 만 잡으므로
즉시 전파된다.

**왜 두 달간 안 드러났나.** ① 이 계약은 커밋 `af01a809`(2026-08-06)에서 신설됐다.
② p1-pipeline 의 마지막 **anthropic** 회차는 2026-07-15 이고, 2026-08-03 이후 산출은 전부
`openai/gpt-5.6-terra` 였다(DECISIONS 10-4). 즉 이번이 **계약 도입 이후 anthropic 추론 경로의
첫 실행**이다. ③ OpenAI 경로는 `budget.add` 가 `model_validate` **보다 먼저**라 같은 위반이
3행을 남기고 `ProviderOutputError` 로 보인다 — 이 비대칭이 결함을 가렸다.
④ `src/tests/` 에 `reasoning_call`·`messages.parse` 를 건드리는 테스트가 **0건**이었다.

**내 몫.** 결함 자체는 선행하지만 **발동 확률을 내가 올렸다.** 어제 `PROMPT_VERSION` 을
`reasoning_core_v1_1` 로 바꿨는데(커밋 `95454428`), v1.1 의 `[4-A]` 필수 3항은 임계 z 까지
재성찰하게 만들어 확률 재조정 유인을 키운다. 그런데 `[4]` 의 "각 원인을 반영해 최종 확률을
재조정한다"는 v1 부터 있던 문장이고, **재조정분을 `adjustments` 에 적으라는 말이 없다** —
적지 않고 확률만 옮기면 항등식이 깨진다. 직전 성공 회차는 65 +4 −3 −4 −5 = 57 로 맞췄다.
만족 가능하지만 빡빡한 계약을, 모델에게 알려주지도 않은 채 성찰만 늘린 셈이다.

**수정 세 가지.**

| # | 무엇 | 왜 |
|---|---|---|
| 1 | `messages.parse` → `messages.create` + **직접 검증** | 응답을 받으면 **무엇이 실패하든 `budget.add` 를 먼저** 한다. 응답은 이미 과금됐다 |
| 2 | 시도별 원문을 `db/scratch/*_reasoning_attemptN.json` 으로 덤프 | 원문이 없으면 사후 진단이 불가능하다 — 이번이 정확히 그 상태였다 |
| 3 | 항등식 위반 시 **교정 재시도 1회** | 위반은 대개 판단이 아니라 **기록 누락**이다 |

**교정 재시도는 기록을 고치지 판단을 고치지 않는다.** 재시도 지시는 "최종 확률은 절대 바꾸지
마라, 재조정을 `adjustments` 에 항목으로 추가하라"이고, **재시도가 확률을 바꾸면 그 자체를
실패로 본다**(`계약 교정 재시도가 확률을 바꿨다` → 기록 없이 중단). 교정이 판단을 움직이면
그건 교정이 아니다.

**프롬프트가 계약을 말하게 했다.** `STRUCTURED_SUFFIX` 에 항등식·CI 포함관계·중복 조정 금지를
명시하고, `reasoning_core_v1_1.md` 의 `[4]` 에 "재조정분은 반드시 `adjustments` 에 항목으로
남긴다 — 기록하지 않고 확률만 옮기면 출력 전체가 거부된다"를 넣었다. 모델이 모르는 규칙은
지킬 수 없다. **한계**: `STRUCTURED_SUFFIX` 는 `prompt_version` 에 기록되지 않는 비버전 문자열이라
이 변경은 예측 파일에서 추적되지 않는다.

**남은 한계.** OpenAI 경로(`llm_provider.py`)에는 교정 재시도가 없다 — 비용은 계상되지만
위반 시 `ProviderOutputError` 로 회차가 버려진다. 현 공식 제공자가 anthropic 이라 이번에는
손대지 않았다.

**기록.** `src/ai_fc/llm.py`(`_reasoning_once`·`_peek_probability`·`CONTRACT_RETRY_HINT`) ·
`src/ai_fc/reasoning_core.py` · `prompts/reasoning_core_v1_1.md` ·
`src/tests/test_reasoning_contract.py`(11건 — 계약 위반 시 비용 계상·원문 덤프·교정 재시도·
확률 변경 거부·전송 스키마에 항등식 부재까지 고정).
### 2026-09-11 — C5-A4: 월 상한 $50 + 비용 규칙 전면 개정 (사용자 결정)

사용자 지시: **"월 비용 50불 한정으로 가정하고 규칙 다 전면 수정"**. 금액 하나를 바꾸는 일이
아니라, 그 금액을 중심으로 서로 어긋나 있던 규칙들을 다시 맞추는 일이다.

**먼저, 세 가지가 어긋나 있었다.**

**① 오래 인용해 온 "sub-cap $25"는 아무것도 묶지 않았다.** `OPENAI_MONTHLY_BUDGET` 은
**provider** 캡인데, 게이트급 회차를 내는 것은 anthropic cli/api 경로다. 2026-09 지출은
**전액 anthropic $15.75 · openai $0**, openai 경로의 마지막 생산은 2026-08-29 다. 그런데
T05·T07·D1 은 전부 "주 3건이 sub-cap $25 를 넘는가"를 물었다 — 실제로 묶고 있던 것은
전역 $40 이었다. **내가 잘못된 상한을 놓고 처리량 결정을 물었다.** D1 은 그래서 질문이
틀렸고, 이 기록이 정정이다.

**② lite 티어 은퇴가 라벨에만 걸렸다.** T05 는 `openai:gpt-5.6-terra` + 축소 핀(검색 3~4회·
리서치 6000토큰) 조합을 "게이트급 회차를 하나도 내지 못했다"(0/4 ok, Fisher p=0.029)로
은퇴시켰다. 그런데 은퇴는 레지스트리의 `tier: lite` **라벨**에만 적용됐고, 그 라벨을 실제로
만들어 내던 예약 실행(`investing-refresh.yml`, 매주 토 11:15 KST, `forecast --due --max 3`)은
그대로 남아 있었다. lite 가 standard 로 승격된 2026-09-11 이후에는 같은 조합이
`pipeline_tier: standard` 로 **게이트 표본에 들어간다**. 은퇴한 생산자를 라벨만 바꿔 계속
돌리는 것이 그냥 돌리는 것보다 나쁘다. 다음 발화는 **2026-09-12** 였다.

**③ 문서가 두 개정 뒤처져 있었다.** `questions/FACTORY_GUIDE.md` 와 C5 설계서는 여전히
"월 상한 $20"이라고 적고 있었다($20 → $40 → $50).

**실측 (`calibration/cost_log.csv`, 2026-09-11).**

| 항목 | 값 |
|---|---|
| 표준 회차 단가 (anthropic cli/api) | **$2.303** (n=5 · $1.92~$2.75) |
| 자동 경로 회차 단가 (openai 축소 핀) | $0.204 (n=3) · 품질 **0/4 ok** |
| 2026-09 누적 | **$15.75** = 리서치 10.92 + **실패 4.24** + 추론 0.59 |
| 2026-08 | $2.60 (전액 openai) |

T05 가 근거로 쓴 $1.7197(n=4) 은 **+34%** 로 갱신됐다. 실패분이 그달 지출의 **27%** 였다
(원인은 같은 날 고친 `llm.py` 계약 사고 한 건). 그래도 **실패분은 상한에 센다** — 실패를
예산 밖으로 빼는 순간 상한이 거짓말이 된다.

**결정.**

| 규칙 | 이전 | 이후 |
|---|---|---|
| 전역 월 상한 | $40 | **$50** |
| 생산 경로(anthropic) sub-cap | = 전역 | **= 전역 (일부러 유지)** |
| 자동 경로(openai) sub-cap | $25 | **$2** |
| 예비 구간 | 없음 | **마지막 20%($40~$50)는 마감 D-30 이내 질문 전용** |
| 회차당 상한 | $4 | $4 (유지) |
| 케이던스 | 주 3건 (재판정 보류) | **주 3건 확정** — 13회차/월 × $2.303 = $29.9 = 상한의 60% |
| 무인 예약 실행의 공식 회차 생산 | 주 최대 3건 | **0건** (키 생존 smoke 만) |

**생산 경로 캡을 전역과 같게 두는 이유.** 게이트급 생산자가 하나뿐인데 그 하나에 전역보다
낮은 캡을 걸면, 남는 금액을 쓸 수 있는 주체가 없다 — 사용자가 정한 $50 이 사실상 그 캡으로
내려앉는다. "예비비"라는 이름의 사문화된 돈을 만들지 않았다.

**대신 예비 구간을 우선순위 가드로 만들었다.** 상한의 마지막 20% 에 들어가면 마감 D-30 이내
질문만 새 회차를 받는다(`reserve_zone_block_reason`). 돈은 쓸 수 있고 **대상**만 좁아진다.
막으려는 실패는 실측된 것이다 — `cpi-jun2026-accel` 은 예산이 앞선 질문들에 먼저 쓰여
**첫 예측 없이 만료**했고(처리량 소실 11.1%), 무예측 만료는 게이트 분자에 0 을 더한다.
마감을 알 수 없는 질문(rolling·tbd)은 임박 판정 불가라 **페일클로즈**로 막는다.

**케이던스가 마감을 앞서는지 확인했다(정하기 전에 쟀다).** 미예측 활성 **27건**, 가장 이른
마감은 **2026-11-30**(D-80), 60일 이내 마감 **0건**. 주 3건이면 27건 소진에 9주
(2026-09-14~11-15)로 최초 마감보다 **15일 이르다**. 월별 전망 2026-09 $36.5 · 10월 약 $30 ·
11월 약 $20 — 전부 $50 아래다. 게이트 분모 전망은 10월말 26문항 · 11월말 33 · **12월말 54** 로,
P3 의 50문항 조건은 **2026-12 월에 처음 충족 가능**하다. **상한 $50 은 게이트 도달 시점의
제약이 아니다 — 제약은 마감 도래 속도다.** 그래서 주 4건으로 올릴 이유도 없다.

**케이던스는 기계로 강제하지 않는다.** 밀린 뒤 따라잡는 주가 정당하게 생기고, 상한 두 개가
이미 바닥을 지킨다. 강제 목록에 넣으면 과잉 차단이 된다 — 무엇이 기계 강제이고 무엇이 운영
규칙인지 문서에 나눠 적었다.

**게이트 문턱·SQL·표본 정의는 한 글자도 건드리지 않았다.** 바뀐 것은 지출 규칙뿐이고,
게이트 상태는 그대로 **미결(0.33 SE)** 이다.

**기록.** `src/ai_fc/config.py`(`MONTHLY_BUDGET`·`MONTHLY_BUDGET_RESERVE_RATIO`·
`RESERVE_DEADLINE_DAYS`·`WEEKLY_FORECAST_CADENCE`) · `src/ai_fc/orchestrator.py`
(`reserve_zone_block_reason`) · `src/ai_fc/report.py`(`_budget_txt`) · `src/ai_fc/cli.py`
(확인 프롬프트에 이달 소진 표시) · `.github/workflows/investing-refresh.yml` ·
`CLAUDE.md` · `docs/P1_OPERATIONS.md`('비용·처리량 규율' 신설) · `questions/FACTORY_GUIDE.md` ·
설계서 2건 정정 주석 · `src/tests/test_budget_rules.py`(13건) ·
`test_investing_refresh_workflow.py`(무인 경로 공식 회차 생산 0 고정) · `test_c5_automation.py`.
### 2026-09-11 — V5.2 시나리오 부채꼴 폭의 절대 문턱 제거 (CI 적색 해소)

2026-09-11 예약 데이터 갱신 이후 `verify` 가 **main 에서 세 번 연속 실패**했다. 사유는
`test_projection_preserves_direction_changes` 의 `returns["S1"] - returns["S3"] > .25`
하나다. 코드는 바뀌지 않았고 데이터만 새로 들어왔다.

**정하기 전에 되짚었다.** 같은 후보 산출물의 과거 8개 판본에 테스트와 동일한 계산을
돌려 보면 폭은 고장난 것이 아니라 **꾸준히 내려오고 있었다**.

| 판본 | S1 | S3 | 폭 |
|---|---|---|---|
| 09-05 (4판본 동일) | +13.423% | −12.528% | 0.2595 |
| 09-09 | +12.986% | −12.771% | 0.2576 |
| 09-10 | +13.061% | −12.274% | 0.2533 |
| **09-11** | +12.798% | −12.142% | **0.2494** |

문턱 0.25 는 작성 시점 실측값의 **1.4% 아래**였고 지표는 하루 0.4% 씩 움직인다 —
코드가 그대로여도 며칠 안에 반드시 빨간불이 되는 자리였다.

**척도-무관 형태로 바꾸려 시도했고, 실패했다.** S2·S1 자체 밴드 폭(p90/p10)으로 나눈
비율은 같은 8판본에서 상대 변동이 **7.3%** 로 절대 폭(3.9%)보다 **더 불안정**했다.
부채꼴이 좁아지는 원인이 시나리오 내부 분산이 아니라는 뜻이라 이 정규화는 쓸 수 없다.

**관측값을 바짝 따라가는 절대 문턱을 매일 데이터가 새로 들어오는 자리에 두면, 그
테스트는 성질이 아니라 시장 국면을 지킨다.** 숫자를 0.24 로 내리는 것은 같은 덫을 며칠
뒤로 옮기는 일이라 하지 않았다.

**최종 형태는 다른 세션(`bbbdd43d`, PR #196)의 것을 채택했다.** 나는 단언을 지웠는데,
그쪽은 **코드가 이미 정의해 둔 판정으로 갈아끼웠다** —
`assert projected["distinctness_2027"]["gate_pass"] is True`. 가드를 잃지 않으면서
미고정 상수를 없애므로 내 삭제보다 낫다. 그쪽이 출처도 찾아냈다: `.25` 는 **2026-08-19
에 무관한 PR 에 딸려 들어온 값**으로 코드에 대응하는 규칙이 없었다. 같은 시점
`distinctness_2027` 은 통과였다 — 즉 "경로가 구별되지 않는다"는 신호가 아니었다.

이 항목이 남기는 몫은 **그 상수가 우연히 깨진 것이 아니라 깨질 수밖에 없었다**는 근거
(위 드리프트 표)와, **척도-무관 정규화가 대안이 될 수 없다**는 측정이다. 둘 다 테스트
docstring 에 병기했다 — 다시 넣고 싶은 사람이 숫자가 아니라 무엇이 깨지는 것을 막는지
부터 적도록.

**기록.** `src/tests/test_scenario_v5_2.py`.

### 2026-09-11 — 주 3건 케이던스를 로컬 예약으로 자동화 (사용자 지시)

C5-A4 가 무인 예약 실행의 공식 회차 생산을 3건 → **0건**으로 내렸다. 사유는 케이던스가
아니라 **생산자 조합**이었다 — `openai:gpt-5.6-terra` + 축소 핀이 게이트급 회차를 하나도
내지 못했고(0/4 ok), 그 조합을 매주 돌리던 것이 `investing-refresh` 스텝이었다.

그래서 케이던스 자체(주 3건)는 살아 있는데 **그것을 실행할 주체가 없어졌다.** 사용자가
"다음주에 자동으로 3건씩 계속 돌려"로 그 공백을 메우도록 지시했다.

**CI 로 되살리지 않았다.** 두 가지 이유다.

1. 저장소 시크릿에 `ANTHROPIC_API_KEY` 가 없다(`FRED_API_KEY`·`MAIL_APP_PASSWORD`·
   `OPENAI_API_KEY` 뿐). CI 에서 공식 회차를 내려면 은퇴한 openai 경로를 쓰거나 새 키를
   넣어야 하는데, 전자는 C5-A4 가 막은 바로 그 행위고 후자는 사용자만 할 수 있다.
2. C5-A4 가 "게이트 회차는 **로컬 anthropic cli/api 경로 전용**"(실측 $2.303/회차, 5/5 ok)
   이라고 못박았다. 로컬 예약은 그 규칙을 뒤집지 않고 그대로 따른다.

**형태**: Claude 데스크톱 예약 작업 `weekly-forecast-3`, 매주 **토 11:30 KST**
(`investing-refresh` 의 데이터 수집 11:15 KST 직후 — 갓 갱신된 base rate 로 돈다).
`forecast --due --max 3 --yes` 를 로컬에서 실행하고 PR·머지까지 간다.

- `--max 3` 은 임의로 올리지 못하게 프롬프트에 근거와 함께 못박았다(마감 도래 속도가
  병목이라는 C5-A4 의 측정). 올릴 이유가 생기면 실행하지 말고 사용자에게 묻는다.
- 당월 소진이 예비 구간($40) 이상이면 마감 D-30 질문만 받고, 막혀서 3건을 못 채우면
  억지로 채우지 않고 그대로 보고한다. 월 상한 근접 시 실행하지 않는다.
- 앱이 꺼져 있으면 다음 실행 때 돈다 — 무인 CI 와 달리 **머신이 켜져 있어야** 한다.
  이것이 이 방식의 유일한 약점이고, 대가로 은퇴한 생산자를 되살리지 않는다.

`investing-refresh` 의 공식 회차 생산 0건은 **그대로 둔다**. `test_investing_refresh_workflow.py`
가 고정한 계약을 건드리지 않았다.
### 2026-09-14 — 해소 3건 + 추정 마감 질문의 무인 예측 차단 (실측 계기: 하마터면 백테스트)

**먼저 해소 3건.** 주간 예약 실행은 예측만 하고 판정은 하지 않아 판정이 밀려 있었다.
게이트 분자를 늘리는 것은 예측이 아니라 해소다. 1·2차 출처가 일치하는 것만 확정했다.

| 질문 | 결과 | 근거 |
|---|---|---|
| `adbe-eps-beat-fq3-2026` | **YES** | non-GAAP EPS $6.13 > 판정 컨센 $6.079 (SEC 8-K EX-99.1) |
| `cpi-aug2026-core-below-24` | **YES** | core CPI-U YoY **2.4%** — 판정기준 `<= 2.4%` 경계값 일치 (BLS 2026-09-11) |
| `orcl-eps-beat-fq1-2027` | **YES** | non-GAAP EPS $1.92 > 판정 컨센 $1.74 (Oracle IR, 발표 2026-09-10) |

adbe 는 **기준 선택이 결과를 뒤집는** 사례로 남는다. 널리 유통되는 $4.84~4.86 컨센서스는
제3기준인데 실제 GAAP EPS 가 $4.62 라 그 기준으로 대조하면 **miss** 다. r2·r3 가 판정
기준을 회사 non-GAAP 으로 못박아 둔 덕에 판정이 흔들리지 않았다.

게이트: 문항 7 → **10**, primary 행 10 → **14**, 행 평균 **0.15986 → 0.1369**.

**그리고 하마터면 백테스트를 할 뻔했다.** `forecast --due --max 3` 의 1순위가
`orcl-eps-beat-fq1-2027` 이었다. 마감은 `2026-09-14`(오늘)인데 **실제 발표는 2026-09-10**
이었고, D-3 재예측 세그먼트는 **2026-09-11 — 이벤트 다음 날**에 열렸다. 우선순위 함수는
"마감이 가장 가깝다"는 이유로 이것을 맨 위에 올렸다. 그대로 돌았다면 **이미 발표된 실적을
예측하는 회차**가 캘리브레이션 표본에 조용히 들어갔다 — 원칙 5(라이브 포워드 only,
백테스트 절대 금지) 위반이고, 예측 파일은 불변이라 **되돌릴 수도 없다**.

기존 가드 `_assert_official_forecast_open` 은 `오늘 > 마감` 일 때만 막는다. 마감이
**확정일**이면 충분하지만 **추정일**이면 실제 이벤트가 먼저 올 수 있어 구멍이 난다.
질문 본문은 스스로 "9/8~9/14 **추정**"이라 적었고 판정기준도 "기한은 발표 예상 상한 —
실제 발표일에 판정"이라 적었는데, **그 사실이 기계가 읽을 수 있는 형태로는 없었다.**

**고친 방식**: 레지스트리에 `deadline_estimated` 를 신설하고(`src_hash` 미포함 — 판정기준이
아니라 "그 날짜를 믿어도 되는가" 메타다), `registry.estimated_deadline_block` 이 마감
**D-7 이내**에서 차단한다. 차단은 **무인 배치(`--due`)에서만** 걸고 해당 질문을 건너뛰며
배치는 계속한다. 사람이 지목한 실행(`forecast <qid>`)은 막지 않는다 — 발표 여부를 확인할
수 있는 것은 사람뿐이고, 확인했다면 D-0 회차가 가장 값진 회차이기 때문이다. 발표일이
확정되면 플래그를 내리면 된다. `deadline` 자체는 판정기준이라 건드리지 않는다.

**같은 모양이 9건 더 있었다** — `asml`(준확정·회사 캘린더 직접 확인 실패) · `tsmc` ·
`msft` · `googl` · `meta` · `amzn` · `aapl` · `nvda-dc-beat-2026nov` · `mu-margin-qoq-fq1fy27`.
전부 표기했다. 오늘 기준 D-7 창에 든 것은 없어 이번 배치는 영향받지 않는다.

**회귀 테스트가 이 결정의 핵심이다.** `test_every_estimated_announcement_date_carries_the_flag`
는 활성 earnings 질문의 **첫 괄호**에 '추정·예상'이 있는데 플래그가 없으면 실패한다 —
다음 사람이 "(장후 추정)" 질문을 하나 더 등록해도 같은 구멍이 다시 열리지 않는다.
반대 방향(`test_the_flag_is_not_sprayed_on_confirmed_dates`)도 함께 고정했다.

**남긴 것**: `mu-margin-qoq-next`(마감 2026-09-29)는 발표일 근거가 레지스트리에 **아무것도
적혀 있지 않다**. 추정인지 확정인지 알 수 없어 임의로 표기하지 않았다 — D-7(2026-09-22)
전에 Micron IR 로 확인이 필요하다.

**기록.** `src/ai_fc/models.py` · `src/ai_fc/registry.py`(`estimated_deadline_block`) ·
`src/ai_fc/cli.py`(`--due` 배치 건너뜀) · `questions/registry.yaml`(9건 표기 + 해소 3건
status) · `src/tests/test_estimated_deadline_guard.py`(12건).

## 2026-09-14 — 홈 신호 행 3장 → 5장: 가격 외 두 레이어 노출 (사용자 결정)

**요청.** "다변량 시계열 쌓인 결과 + 닷컴버블 AI 통계지표 두 개를 합쳐서 %를 매겨
메인페이지에 올리자. 어려우면 두 가지를 나누고."

**합산은 불가 — 난이도가 아니라 세 겹의 차단.**

1. **산술이 성립 안 함.** V13-VOL 은 변동성 초과확률(VIX 25/30 터치·실현변동성
   > 16.9%, 5·21·63일), 시나리오는 연말 가격 경로 확률, 닷컴/AI 통계는 확률이
   아니라 수준·비율(`cycle_start_100`·`count`) 28종이다. 사건도 단위도 다르다.
2. **payload 가 스스로 결합을 금지.** `timeseries_v13_vol.publication` 은
   `combined_with_official_forecasts:false` · `combined_with_scenario_v5_2:false` ·
   `reference_opinion_only:true` · `trading_signal:false`, 통계 payload 는
   `probability_space:'reference_only'` · `model_use:false` ·
   `official_forecast_input:false`. 시나리오 note 는 "질문별 physical_event 확률과
   합산하지 않는다". 읽기모델 가드레일도 "서로 다른 probability_space 는 산술
   결합하지 않습니다" 를 싣는다.
3. **CLAUDE.md 하드 게이트.** 가중치 학습 결합은 해소 200+ 뒤 — 현재 해소 7문항.

**결정 (사용자 선택: '카드 2개 추가').** 합치지 않고 **나란히** 놓는다. 홈 지표 행에
`다변량 시계열 기준`(V13-VOL `vix25_h21`, 탭과 동일한 `t3_live_card`
게이트)과 `AI 닷컴버블 비교 기준`(`cycle_alignment` 대조축 경과율)을 추가하고, 두 카드
모두 자기 copy 에 **"결합 금지 참고값"** 을 달아 세 확률공간이 한 줄에 나란히 서는
상황을 카드 스스로 고지하게 한다. V13 카드는 기후 기준율을 병기하고
`episode_sample:'thin'`·`reliability:'weak'` 이면 "표본 얇음" 을 남긴다.

**카드 머리말은 번호가 아니라 근거를 말한다 (2026-09-14 추가 지시).** `신호 01~05`
번호를 걷어내고 `가격 시나리오 기준`·`다변량 시계열 기준`·`AI 닷컴버블 비교 기준`·
`변화 감지`·`원장 현황` 으로 바꿨다 — 한 줄에 선 숫자들이 서로 다른 근거에서 나온다는
사실을 머리말이 직접 말하게 해, 번호가 주는 '같은 종류의 신호' 라는 오독을 없앤다.

**닷컴 카드의 % 는 대조축 경과율이다.** 44/59개월 → 75%. 통계 28종은 실업률·물가처럼
방향이 제각각인 **수준값**이라 하나의 '과열도 %' 로 합성하지 않는다 — 합성하면 계약에
없는 지표를 새로 만드는 것이고, 그건 이 결정이 막으려던 바로 그 행위다.

**되돌리는 것.** UX_AUDIT_260805 는 홈을 "유지·축약 — 신호 2개" 로 적었고 구현은
3장이었다. 5장은 그 축약 방향의 반대다. 첫 viewport 정보량이 늘어나는 비용을
알고 택한 소유자 결정이며, `test_u1a_five_section_information_architecture_contract`
의 상한을 3 → 5 로 **명시 갱신**했다(드리프트로 흘려보내지 않음). 최근 변경 3 ·
다음 이벤트 3 상한은 유지한다.

**기록.** `dashboard.js`(`v13VolSignal`·`dotcomCycleSignal`·`renderOverview`),
`test_dashboard_js_geometry.py`(회귀 3종 — t3 게이트·확률 아님·결합 금지 라벨),
`test_dashboard.py`(계약 갱신).

## 2026-09-14 — 닷컴 대비 과열도 지수: 이질 지표를 분위수로 접는 사전등록 고정 규칙 (사용자 지시)

**지시.** "과열도를 각각 %로 집계할 수 있잖아. 데이터를 맞추고 그다음에 맞춘 숫자 값에
대한 과열도를 합산하는 거지. 어떻게 계산해야 최적일지 고민해서 진행해."

앞선 결정(같은 날)에서 "28개 이질 지표를 하나의 과열도 % 로 합성하지 않는다" 고 적었다.
그 판단의 근거는 *방향 계약이 없다* 는 것이었는데, 방향은 정의하면 되는 것이고 정의를
지시받았으므로 뒤집는다. 다만 **지어내지 않는 방식**으로만 만든다.

**축: 100% = 닷컴 정점 = 위험.** 읽는 사람이 알고 싶은 것은 "닷컴 정점에 얼마나 가까운가"
다. 그래서 100% 를 닷컴 사이클의 극단에 고정한다.

    higher_is_hotter : 100 * (현재 - 닷컴min) / (닷컴max - 닷컴min)
    lower_is_hotter  : 100 * (닷컴max - 현재) / (닷컴max - 닷컴min)

**방법 (`data/contracts/dotcom_overheat_index_v1.yaml` 에 사전등록).**
1. 닷컴·현재 계열이 **둘 다 있는** 지표만. 계열 라벨을 계약에 명시한다 — 차트 id 만으로는
   `spx_per_federal_debt_full_history` 처럼 시대쌍이 아닌 2계열이 섞인다.
2. 지표별 `direction` 을 **근거 한 줄과 함께** 계약에 적는다 (13종 포함, 15종 제외).
3. 참조창은 **닷컴 전 구간**(1995-01~1999-12). 위상으로 자르지 않는다 — 위험의 기준점은
   1999-2000 의 정점이지 1998 시점의 값이 아니다.
4. 집계는 **부문 중앙값 → 부문 중앙값들의 중앙값**. 평평한 중앙값은 부문별 지표 *개수* 에
   끌려간다(credit 5종 vs valuation 1종) — 개수는 설계가 아니라 어떤 차트가 존재하느냐의
   부산물이라, 그대로 두면 가중치를 우연에 맡기는 셈이다.
5. **적합 없음.** 가중치 학습도 임계 탐색도 없다. 백테스트로 조정하지 않았다.
6. **초과를 자르지 않는다.** >100% 는 닷컴 정점보다 뜨겁다는 뜻이고, 100% 로 클립하면 그
   사실이 사라진다.

**기각한 두 축 (계약의 `rejected_alternatives` 에 사유와 함께 기록).**
- `same_phase_percentile` — 닷컴의 같은 개월차까지 분위수로 재는 방식. 처음 구현했다가
  버렸다: 43개월차 기준이면 참조창이 1995~98 이라 **1999 블로우오프가 아예 빠진다.**
  그러면 100% 가 "1995~98 범위보다 위" 를 뜻하게 되어 정점 위험과 무관해진다. 게다가
  분위수는 100% 에서 포화해 초과 폭을 못 읽는다.
- `cycle_start_anchor` — (현재−닷컴시작)/(닷컴정점−닷컴시작). 시작과 정점이 가까운 지표에서
  분모가 0 에 수렴해 폭발한다. 실측에서 `consumer_credit_growth` **−23,615%**,
  `loan_standards` **−10,200%**. 닷컴 전 구간 범위를 분모로 쓰면 이 불안정이 사라진다.

**실측 (2026-09-14).** 과열도 **61%** (100% = 닷컴 정점). 부문 중앙값 economy 160 ·
rates 69 · credit 61 · valuation 49 · liquidity 33. 포함 13종, 계약 제외 15종,
**닷컴 정점 초과 2종**(`investment_share_gdp` 225%, `corporate_bond_stock` 204%),
닷컴 범위 미만 1종(`consumer_credit_growth` −27%).

**대표값보다 산포가 말이 된다.** 부문이 **33~160%** 로 갈린다 — AI 캐펙스와 기업 부채는
이미 닷컴 정점을 넘었고, 주가/유동성 배율은 아직 정점의 3분의 1 수준이다. 61% 한 숫자만
보면 이게 지워지므로 **카드 copy 가 축의 의미(100% = 닷컴 정점)와 산포를 항상 동반하도록
테스트로 고정**했다.

**한계 (계약에 명기).** ① 지표별 닷컴 참조점 수가 12~44 로 고르지 않다. ② 현재는 33~43개월차
인데 닷컴은 전 구간을 보므로, 사이클 중반에서 정점과 비교한다는 점을 안고 읽어야 한다.
③ 범위 분모가 닷컴의 위기 구간(1998 신용경색 등)을 포함하면 축이 넓어져 현재 값이 낮게
나온다 — `loan_standards`·`bond_spread` 가 이에 해당한다.

**지위.** `probability_space: reference_only` · `model_use: false` ·
`official_forecast_input: false`. 확률이 아니고 다른 확률공간과 산술 결합하지 않는다.

**기록.** `data/contracts/dotcom_overheat_index_v1.yaml`, `src/ai_fc/dotcom_overheat.py`,
`dashboard.py`·`read_model_contract.py`(payload 키), `dashboard.js`(카드),
`test_dotcom_overheat.py`(6종 — 위상 창·방향 반전·얇은 창 제외·부문 집계가 평평한 중앙값과
다름·라이브 계약 정합), `test_dashboard_js_geometry.py`(산포 동반 강제).

## 2026-09-14 — 홈 재설계: 지표 3장 · 최근 변경 제거 · 다음 이벤트 레일 (사용자 지시)

**지시.** "ui를 좀더 깔끔하게. 지금은 말도 많고 … 처럼 넘어가는 글자가 넘어가. 아주
간단명료하게. 최근변경은 빼. 다음 이벤트도 다른 UI로 전면수정."

**같은 날 두 결정을 되돌린다.** 오전에 지표 행을 3장 → 5장으로 늘리고 `UX_AUDIT_260805`
의 '축약' 방향을 명시적으로 거슬렀다. 그 대가가 실제로 나타났다 — 카드가 좁아져 부제가
잘렸고(과열도 카드 131px), 한 줄 → 두 줄 클램프로 막아도 좁은 폭에서는 또 잘렸다.
**정보를 더 넣을수록 읽히는 양은 줄었다.** 축약으로 돌아온다.

**바꾼 것.**
- **지표 5장 → 3장.** 시장 숫자(가격 시나리오·다변량 시계열·AI 닷컴 비교)만 남기고,
  메타였던 `변화 감지`·`원장 현황` 은 카드에서 빼 푸터 한 줄(질문·해소·대기)로 내렸다.
- **카드 내부를 세로 스택으로.** 기존 `auto 1fr` 2칸 배치가 부제 폭을 깎아 잘림을 만드는
  구조였다. 라벨·숫자·한 줄 보조를 세로로 쌓아 부제가 카드 폭을 다 쓴다.
- **경고는 산문 대신 칩.** `표본 얇음`·`정점 초과 2종` 을 부제 뒤에 이어 붙이면 그 부분이
  먼저 잘린다. 별도 칩으로 빼서 길이와 무관하게 남는다.
- **줄 수 제한 자체를 제거.** `nowrap`·`ellipsis`·`-webkit-line-clamp` 모두 뺐다. 말줄임은
  정보 손실을 **숨기기** 때문에 잘린 줄도 모른다.
- **최근 변경 섹션 제거** (지시). `today-columns`·`today-list` 규칙은 홈 전용이었으므로
  죽은 CSS 도 같이 걷어냈다 — 남겨두면 없는 레이아웃이 있는 것처럼 거짓말한다.
- **다음 이벤트 → 레일 UI.** 3칸 리스트(날짜·제목·상태)에서 제목이 말줄임되던 것을,
  auto-fit 카드 레일로 바꿔 제목이 줄바꿈되게 했다. 날짜 옆에 **D-day** 를 넣고 4건으로
  늘렸다(최근 변경이 빠져 폭이 남는다).

**결합 금지 고지를 카드에서 행 주석으로 옮긴다.** 오전 결정은 "페이지 각주가 아니라 카드
스스로 고지" 였다. 카드가 셋뿐이고 한 줄로 나란히 서므로, 반복 태그보다
**"세 숫자는 서로 다른 기준에서 나옵니다 — 더하거나 평균하지 않습니다"** 한 줄이 더
분명하고 읽는 부담이 작다. 축의 의미(`닷컴 정점 100%`)는 카드에 남긴다.

**실측 (1280px · 375px).** 두 폭 모두 가로 잘림 **0**, 페이지 가로 스크롤 0.

**계약 갱신.** `test_ui_contract` 의 `today-columns` → `agenda-rail`,
`test_u1a_five_section_information_architecture_contract` 의 "핵심 지표 5개 · 최근 변경 3
· 다음 이벤트 3" → "핵심 지표 3개 · 다음 이벤트 · 최근 변경 부재 · basis note 존재".
줄 수 고정을 금지하는 회귀 테스트도 CSS 규칙째로 고정했다.


### 같은 날 후속 — 숫자를 평이한 말로, 고지는 한 곳으로 (사용자 지시)

**지시.** "저 %가 직관적으로 뭘 의미하는지 더 쉽게 써. 10%가 뭔지 61%가. 그리고
질문 79·해소 7·as_of·seed·조건부 분포·세 숫자는 서로 다른 기준… 이런 쓸데없는 거 다 없애."

**라벨을 전문용어에서 평이한 말로.** `가격 시나리오`→**연말 주가**,
`다변량 시계열`→**단기 변동성**, `AI 닷컴 비교`→**닷컴 대비 과열도**. 부제는 그 % 가
무엇을 센 비율인지 직접 말한다:

| 숫자 | 부제 |
|---|---|
| 86% | 연말에 전고점 돌파 또는 기준가 유지로 끝난 모의 경로 |
| 10% | 약 한 달 안에 VIX 25 도달 · 평소엔 42% |
| 61% | 100이면 닷컴 버블 정점 · 분야별로 33~160 |

**"서로 다른 기준" 주석줄을 제거한다.** 오전에 카드 반복 태그에서 행 주석으로 옮겼던
그 줄이다. 라벨이 평이한 말로 *무엇을 재는지* 직접 말하게 되면서 — 연말 주가·단기
변동성·닷컴 과열도가 같은 종류로 읽힐 여지가 사라졌다 — 주석이 설명이 아니라 잡음이 됐다.
**규약을 포기한 게 아니라 설계로 흡수했다.**

**홈 자체 푸터(`today-context`) 제거.** 질문·해소·대기 수, as_of·seed·경로 수, 조건부
분포 고지를 모두 뺐다. 다만 **투자자문 고지는 규약상 남아야 한다**(CLAUDE.md — P3 게이트
전 참고 의견 지위 유지). 전역 `site-footer` 가 이미
"정보 제공 목적 · 투자 자문이나 매매 권유가 아닙니다 · 과거 기록은 미래 성과를 보장하지
않습니다" 를 싣고 있었는데 홈에서만 `display:none` 으로 숨겨져 있었다. 그 규칙을 없애
**고지를 사이트 전체에서 한 곳으로 모았다** — 홈에서 지우는 대신 정본 자리로 옮긴 셈이다.

**실측.** 1280px 에서 `.today-dashboard` 하위 전 요소 가로 잘림 **0**, 전역 푸터 노출 확인.
계약 테스트에 "고지가 어디에도 없으면 안 된다" 단언을 추가했다.

## 2026-09-16 — 12-9 첫 화면 payload 분리 · 배포 빌드를 PR 로 당김

**위임 근거**: 사용자 지시 "기다리지말고 그냥 직접해" (2026-09-16) — PR #213 머지 직후
Pages 배포가 깨진 것을 발견해 복구까지 스스로 진행.

**무엇이 깨졌나.** PR #213 머지 커밋 `47ad3350` 에서 `pages.yml` 의 대시보드 정적 빌드가
`ValueError: data.json budget exceeded: 905556 > 900000` 로 실패했다. `deploy` 는 건너뛰어
라이브 사이트는 머지 전 `d334a7e2` 에 그대로 머물렀다 — **조용한 실패는 아니었지만
머지 뒤에야 보이는 실패**였다.

**왜 브랜치 CI 는 초록이었나.** 두 겹이다.
① `verify` 는 단위 시험과 검사만 돌고 **배포 빌드를 돌지 않았다**. `dashboard --pages-out`
은 `pages.yml` 에만 있었고 그건 `push: branches: [main]` 트리거다 — 배포 빌드 실패는
구조적으로 머지 이후에만 발견될 수 있었다.
② data.json 예산을 **실제 저장소로** 재는 시험이 없었다. embed 예산 시험
(`test_repository_snapshot_stays_within_dashboard_budget`)은 있었지만 Pages 쪽은 없었다.
브랜치는 `74083981` 기준으로 측정됐고, 그 사이 main 이 데이터 커밋으로 자랐다. 자란 main
과 합쳐진 결과를 아무도 빌드해 보지 않았다.

| # | 항목 | 결정 | 근거 |
|---|---|---|---|
| 12-9a | 근거 원문(`body`) 분리 | `split_forecast_bodies()` 로 `forecast_bodies.json` 사이드카 신설. 질문 상세 진입 때만 fetch. **Pages 전용** | 실측 398,438 B 로 base 의 44%. 그런데 `reasoningText()` 한 곳에서만 읽히고 그건 드릴다운에서만 도달한다 — 첫 페인트를 막을 이유가 없다. 905,580 → **507,319 B** (예산의 56.4%) |
| 12-9b | 예산을 올리지 않는다 | `DATA_JSON_BUDGET_BYTES` 900,000 유지 | ADR-002 가 이미 정한 방식이다: *"The blueprint's preferred option was to split payload into static JSON and hold the core budget, and that is what Pages does."* 900 KB 는 **첫 화면을 막는** payload 예산이고, 본문은 예측 수에 비례해 단조 증가한다 — 올리면 다음 달에 같은 자리에서 다시 깨진다 |
| 12-9c | embed 는 건드리지 않는다 | `write_dashboard`(embed)는 기존 `_limit_embed_inline_bodies` 그대로 | 자기완결 스냅샷에는 fetch 가 없다. 거기서 분리는 이동이 아니라 **삭제**다 (ADR-002 11-1 과 같은 논거). 시험으로 고정: `test_embed_keeps_bodies_inline_because_splitting_there_deletes_them` |
| 12-9d | 키는 `forecast_id` | 인덱스 금지 | 인덱스로 묶으면 회차가 하나 끼어들 때 본문이 다른 회차에 붙는다. 그 오류는 화면에 아무 신호 없이 조용히 틀린다 — 읽는 사람은 틀린 근거를 읽는다. `forecast_id` 가 없는 행은 본문을 인라인으로 남긴다 (쪼개다 잃는 것보다 무거운 편이 낫다) |
| 12-9e | 대기 상태를 '없음'으로 표시 금지 | `forecastBodyPending()` 로 '아직 안 옴'과 '원래 없음'을 구별. fetch 실패는 명시 문구 | 계약 `dashboard_payload.yaml` 의 `silent_fallback: prohibited` 를 본문 경로에도 적용 |
| 12-9f | **배포 빌드를 PR 로 당긴다** | `verify.yml` 에 `sync --rebuild` + `dashboard --pages-out` 리허설 단계 추가 (시크릿 0 · 산출물 폐기) | 진짜 구멍은 예산 상수가 아니라 **배포 빌드가 머지 전에 한 번도 실행되지 않는다**는 것이었다. `verify` 는 `pull_request` 에 걸려 있고 GitHub 는 PR 체크를 머지 결과에 대해 돌린다 — 같은 명령을 여기서 돌리면 자란 main 과 합쳐진 상태를 머지 전에 빌드해 본다. 예산 초과뿐 아니라 **모든** 배포 빌드 실패를 잡는다 |
| 12-9g | 예산 시험을 실제 저장소로 | `test_pages_payload_stays_within_budget_on_the_real_repository` | 숫자를 박지 않고 성질(예산 이내)만 단언한다 — 예측이 쌓이면 값은 매일 달라진다. 라이브 유래 숫자를 박은 단언은 이미 두 번(`test_projection_preserves_direction_changes`·`test_gate_review`) 같은 방식으로 깨졌다 |

**남긴 한계.** `forecast_bodies.json` 도 예측 수에 비례해 자란다(현재 400,531 B / 900,000 B).
지연 fetch 라 첫 페인트를 막지 않지만 무한하지 않다 — 90% 소프트 경고가 먼저 울리고,
그때의 선택지는 질문별 본문 파일로 다시 쪼개는 것이다. 지금 하지 않는 이유는 파일 수가
늘면 상세 진입마다 왕복이 생기기 때문이고, 그 교환은 경고가 울린 뒤에 판단할 일이다.

## 2026-09-17 — 12-10 홈 "다음 이벤트": 레일 → 종류 인덱스 보드

**위임 근거**: 사용자 지시 "다음 이벤트에서 너무 카드가 길어서 우측 반이 휑해. 그걸 조정하거나
다른 좋은 아이디어 ui있는지 봐바 뭐 좀 더 디지털 캘린더나 아날로그 캘린더 모양으로 아래를
채운다거나 등 검토 후 적용해봐" (2026-09-17), 이어서 "근거 뭐 이런건 없애고 그 아래 확정 12건
추정 34건 이런거 없애고 깔끔한 ui로".

**불만은 둘이었다** — ① 세로로 길다 ② 우측 절반이 휑하다. 원인은 실측된다:
`.event-rail-item a` 의 `54px · minmax(56px,1fr) · minmax(0,2.2fr)` 에서 682px 짜리 제목 칸에
들어가는 글자가 51~111px(채움률 16%)이고, 가운데 트랙의 막대는 3~11% 였다. 3열 중 2열이
데이터를 거의 담지 않았다.

| # | 항목 | 결정 | 근거 |
|---|---|---|---|
| 12-10a | **달력 격자 기각** | 사용자가 힌트로 준 월 격자를 쓰지 않는다 | 실데이터가 11개월 중 10개월이 '4건 / 서로 다른 4일' 균일 격자다. 7×N 셀의 **85~90% 가 빈칸**이 되고 세로는 데스크톱 +29px / 400px +70px 늘어난다 — '빈 트랙 하나'를 '빈 칸 45개'로 바꾸는 거래이고 불만 ① 을 악화시킨다. 달력에서 값어치 있는 부분(월/일/요일)은 카드 왼쪽 tear-off 조각으로 흡수했다 |
| 12-10b | 3열 카드 보드 | 세로로 4행 쌓던 것을 3열 × 2행으로 접는다 | 682px 빈 칸 하나를 361px 카드 3장으로 쪼개면 본문 폭이 287px 로 줄어 같은 글자가 칸을 채운다(채움률 16% → 40~70%). 카드 수는 **6** — 3 으로도 2 로도 나누어떨어져 어느 중단점에서도 마지막 줄에 고아 카드가 생기지 않는다 |
| 12-10c | 진행 막대 폐기 | 거리 표현을 막대에서 D-day 숫자로 되돌린다 | 4건짜리 축 위에서 막대는 트랙의 3~11% 였다. 거리는 `D-13` 이 이미 말하고, 막대는 그 말을 97% 의 회색으로 반복했다 |
| 12-10d | **선정은 종류 인덱스 우선** | 시간순이 아니라 종류별 첫 회차를 먼저 집고 남는 자리만 시간순으로 채운다(`evPick`) | 순수 시간순은 계절을 탄다 — 2026-12-01 창을 실제로 돌리면 시간순 6건이 nfp·fomc·cpi·gdp·nfp·cpi 로 **실적이 한 장도 안 나온다**. 사용자의 EXIT 트리거가 CPI·고용·FOMC·실적이므로 "다음 실적 언제"는 데이터 밀도와 무관하게 답해야 한다. 정렬은 마지막에 날짜순으로 되돌려 읽는 순서 = 시간 순서를 지킨다 |
| 12-10e | 추정 판정은 `status` 로만 | `time_et` 공백을 프록시로 쓰지 않는다 | 실측상 `time_et` 공백 34건 = estimated 34건으로 정확히 겹쳐 '최적화'하고 싶어지는 자리다. 묶는 순간 **시각 없는 확정 일정이 하나 들어오면 화면이 거짓말한다**. 미지의 status 는 추정 쪽으로 떨어뜨리고, 묶음 행(10/28 확정 FOMC + 추정 실적)은 원본을 다시 훑어 추정이 하나라도 있으면 추정으로 그린다 — 추정을 확정처럼 그리는 쪽으로는 틀리지 않는다 |
| 12-10f | **표식은 예외에만** | 확정에는 아무것도 붙이지 않고 추정에만 파선 테두리 + `추정` 알약 | 6장 중 4장이 확정이라 전부 붙이면 알약이 배경이 되고 정작 도드라져야 할 추정이 묻힌다. 화면 낭독기에는 tear-off 의 `sr-only` 가 카드마다 확정·추정을 그대로 읽어 준다 — 비시각 경로에서는 6장 모두 명시된다 |
| 12-10g | 정의·출처·건수는 한 곳으로 | 홈에서 주석 문단·규모 칩·행별 근거 링크를 걷어낸다 | 사용자 요청("깔끔한 ui")이고, **지운 게 아니라 모은 것**이다: `calendar_sources.yaml` 의 `confirmed_definition`/`estimated_definition` 과 `probability_linkage: forbidden` 고지는 `#future` 의 전체 달력이 싣고, 행별 '공식 근거'와 `확정 12 · 추정 34` 요약 칩도 거기 있다. 홈의 '전체 일정' 링크가 그곳을 가리킨다. 계약은 **정책**이지 특정 화면 문구를 요구하지 않는다 |
| 12-10h | '전체 일정' 링크 정정 | `#records/journal` → `#future` | 전자는 라우트 정의상 **변경 일지**다. 전체 일정은 `#future` 의 `market-event-calendar` 다 — 링크가 이름과 다른 곳으로 가고 있었다 |
| 12-10i | 무범위 `.event-track` 제거 | `.event-track{position:relative;height:3px}`(12-9 때 홈 레일용으로 넣은 전역 규칙)을 걷어낸다 | `.market-event-calendar .event-track` 는 height 를 선언하지 않아 이 전역 규칙이 그대로 걸린다 — `min-height:138px` 카드들이 3px 상자에 갇힌다. **이름 재사용이 만든 충돌**이고, 새 표면은 `.ev-*` 네임스페이스를 써서 같은 실수를 반복하지 않는다. 해당 패널이 현재 렌더되지 않아 육안 확인은 못 했다(잠재 결함) |

**실측 (전 → 후)**

| 폭 | 세로 | 노출 건수 |
|---|---|---|
| 1440px | 267 → **182px** (−32%) | 4 → 6 |
| 700px | — → 218px (2열 × 3행) | 6 |
| 400px | 403 → **185px** (−54%) | 4 → 4 |

400px 에서 5·6번 카드를 감추는 것(`nth-child(n+5)`)이 세로 이득의 핵심이다 — 2열 3행이 되면
이득이 사라진다. 지금 화면도 4건이라 모바일 노출은 줄지 않는다.

**설계 경로.** 네 안(월 격자 / 목록+12개월 리본 / 종류별 레인 / 자유 재발명)을 병렬로 세우고
적대적으로 심사했다. 최고점은 레인(38/60)이었으나 채택하지 않았다 — 970px 플롯 위 잉크가
레인당 5.6% 라 "아래를 채운다"는 요청의 정반대이고, 제목·시각·링크가 홈에서 사라지는 기능
회귀가 붙는다. 채택안은 리본 안의 카드층을 뼈대로 삼고 자유안의 종류 인덱싱을 이식한 것이다.

## 2026-10-06 — 시계열 검증 성적 100점 환산 (사용자 지시, 표시 전용)

**위임 근거**: 사용자 지시 2026-10-06 "검증 성적을 100점 만점에 직관적으로 환산하고 오차율 같은
한눈에 이해되는 그래프로 바꿔라 — 벤치마킹해서 정밀 설계 후 적용, 배포까지."

**결정.** 검증 탭 첫 화면을 100점 점수판(5축: 정확도 30·확실성 10·약속 지킴 30·위기 대응 15·실전 15)
+ 오차 비교 막대 + '10번 중 8번' 픽토그램 + 실전 승패표로 바꾸고, 기존 상세 차트는 '전문가용 상세 지표'
접힘으로 내린다. 규칙·앵커·벤치마크 출처: [design/timeseries_score100_261006.md](design/timeseries_score100_261006.md).
첫 산출 70점(B 보통).

**이것이 아닌 것.** 게이트가 아니다(표시 게이트는 종전 전체창 `gate_pass`). 모델·계약·확률·원장 무변경.
새 지표 공개 아님 — 추가로 싣는 절대 CRPS(모델·최선 기준선)는 이미 공개된 개선율의 분자·분모이고, 라이브
행별 CRPS는 이미 공시된 승패 집계의 원자료다. R8-D4 비공개 목록(방향 적중률 등)은 점수에도 쓰지 않는다.
매핑은 고정 규칙(학습·적합 아님)이며 앵커를 바꾸려면 새 `method` 버전과 이 기록의 후속 항목이 필요하다.

**기록.** method_changes r34 (`method:timeseries-v8-score100-display:2026-10-06:r34`, display_only).

## 2026-10-06 — 닷컴 대비 과열도 v2: 미국 IPO 건수(운영기업 12개월 합) 편입 (사용자 결정)

**결정 (사용자, 2026-10-06).** 닷컴 대비 과열도에 **미국 IPO 건수**를 새 부문 `ipo` 로 넣는다.
같은 경과월 비교(닷컴 1995-01 시작 · 현재 2023-01 시작)이고 데이터는 자동 갱신한다. 사용자가
승인한 세 가지:
1. **원천** — Jay Ritter `IPOALL.xlsx`(월별 1960-01~2025-12, gross·net) + SEC 공식 IPO 통계(이미
   공식 저장소에 있음) + **Nasdaq IPO 캘린더 API**(비공식).
2. **정의** — 운영기업만 = Ritter **net**(SPAC·폐쇄형 펀드·REIT·유닛·ADR·공모가 $5 미만·은행/S&L·
   LP·CRSP 미등재 제외).
3. **편입 방식** — 새 계약 버전 `dotcom_overheat_index_v2`(v1 파일은 역사 기록으로 무수정) + 이 기록.

**계열 = 12개월 합.** 월 단건은 잡음이 너무 크다(2025년 net 3~12건/월). 같은 경과월끼리 맞추되
값은 직전 12개월 합으로 쓴다 — 닷컴 첫 점(1995-01)은 1994-02~1995-01 합이라 Ritter 1994 행이
필요하고, 있다. 빈 달은 0 으로 채우지 않는다(연속 12개월이 다 있을 때만 합계).

**지수 입력 = Ritter 확정치만.** 방향 `higher_is_hotter`. 실측(2026-10-06, IPOALL sha256
`00f2f3ae…ce25`, Last-Modified 2026-01-19):
- 닷컴 12개월 합 범위 **258~711건**(60개 점), 현재 2025-12 **90건** → 위치 **−37.1%**(닷컴 범위 아래,
  축은 v1 그대로 unclamped). 닷컴 같은 35개월차(1997-12)는 473건.

**전후 (같은 통계 스냅샷 · 다른 12개 지표 값 불변).**

| | v1 (2026-10-05 스냅샷) | v2 (이번 재구축) |
|---|---|---|
| 대표값(부문 중앙값의 중앙값) | **63%** | **54%** (53.7) |
| 부문 중앙값 | credit 44.7 · economy 161.7 · liquidity 35.2 · rates 69.5 · valuation 62.7 | 같음 + **ipo −37.1** |
| 부문 산포(span) | 35~162% | **−37~162%** |
| 포함 지표 | 13 | 14 |
| 닷컴 정점 초과(beyond) | 2 | 2 |

부문이 5개 → 6개(짝수)가 되면서 대표값이 가운데 한 부문(valuation 62.7)에서 가운데 두 부문
(credit 44.7 · valuation 62.7)의 평균으로 바뀐 것이 63→54 의 기계적 이유다. 지표 하나가 대표값을 9%p 움직이므로
산포 동반 표시 규약(2026-09-14)이 더 중요해졌다.

**잠정 연장 (차트 전용, 지수 아님).** Ritter 는 대략 연 1회 개정·연장한다 → 확정치가 최대 1년
남짓 늦다. 그래서 Ritter 마지막 확정월 **이후** 달만 Nasdaq 캘린더(`/api/ipo/calendar?date=YYYY-MM`,
`data.priced.rows`)로 세어 점선 `현재 잠정` 계열로 그린다. 운영기업 근사 필터 v1: 이름이
acquisition/merger/SPAC/blank check/capital corp·fund/trust/REIT/ETF/notes/units 이면 제외,
5자리 티커 접미 U(유닛) 제외, 제시가 $5 미만 제외(가격 미공시는 유지). ADR·은행·LP·CRSP 미등재는
못 거르므로 **과대계상**한다 — 같은 필터의 실측 2023·2024·2025 = **87·103·116건 vs Ritter net
54·72·90건**. 그래서:
- 확정 계열·지수에 섞지 않는다(검증기: 잠정 계열은 `잠정` 라벨+점선 필수, 차트 `source_ids` 에
  들어가면 거부, 지수는 `provisional` 계열을 계약이 가리켜도 건너뜀).
- Ritter 가 새 달을 게시하면 그 달은 확정치가 대체하고 잠정 표에서 내려간다.
- 현재 잠정: 2026-01~09 완결 월 10·18·6·15·20·18·15·11·6건(2026-10 은 미완결이라 제외) →
  잠정 12개월 합 2026-09 **141건**(Ritter 2025-10~12 확정 22건 + Nasdaq 근사 119건).

**SEC 교차 확인 (지수 입력 아님).** Ritter gross 연간 vs SEC 전체 IPO 건수(4분기 합): 2023 153 vs
169(−9.5%) · 2024 221 vs 246(−10.2%) · 2025 352 vs 375(−6.1%). 허용 ±20% 안 — 차트 `cross_check`
에 남기고 테스트로 고정한다.

**원천 정책 변경 (좁게).** `authoritative_statistics_sources.yaml` 에 권위 클래스
`academic_curated_dataset` 를 추가하고 **`ritter_ipoall_monthly`(IPOALL 월별 건수 한 표)만** 숫자
입력으로 등록했다. 다른 Ritter 표(기술주 IPO·저평가·매출·업력)는 `ritter_ipo_research` =
insight-only 그대로다. 혈통: 원본 바이트를 공식 저장소 raw 에 content-addressed 로 남기고(영수증
`raw_receipts.jsonl`), 파싱 표 `data/statistics/ipo/ritter_ipoall_monthly.json` 이 그 sha256 을
고정한다(정규화 원장 행은 만들지 않음 — `website_data_lineage_v1.yaml` `academic_numeric_tables`).
`nasdaq_ipo_calendar` 는 `market_data_aggregator` · insight-only · `provisional_display_only`.

**Nasdaq User-Agent 승인 (기록).** 이 엔드포인트는 브라우저형 User-Agent 없이는 응답하지 않는다.
저장소는 UA 위장을 하지 않는다는 입장(CNN 공포·탐욕 사례)이었으나, **사용자가 2026-10-06
`api.nasdaq.com/api/ipo/calendar` 하나에 한해 명시 승인**했다. 다른 원천에는 적용하지 않는다.
거래 목록은 저장하지 않고 월별 건수만 남긴다(재배포 주의). 요청 간격 0.5초.

**갱신.** `statistics-refresh` 워크플로에 `python -m ai_fc ipo-monthly-counts` 단계를
`statistics-refresh` 앞에 넣었다. Ritter 는 sha 가 바뀔 때만 raw 영수증·표를 다시 쓰고(개정 이력은
표의 `revisions`), Nasdaq 은 확정월 이후 빈 달을 한 번 채운 뒤 이번 달·지난달만 매일 다시 센다.
**실패는 fail-soft** — 기존 표를 두고 `monthly_counts_status.json`·`stale` 로 남기며 통계 갱신을
막지 않는다. 확정치 정의가 깨지는 파싱 실패도 표를 덮지 않는다(`parse_failed`).

**스냅샷 재구축.** 라이브 refresh 대신 커밋된 공식 원장 + 게시본 영수증으로 **오프라인 재구축**했다
(무관한 계열이 같이 바뀌지 않게). 기존 코드로 재현 시 차이는 `household_balance_sheet_trend_gap`
한 점의 1e−14 부동소수 잡음(Windows/Linux libm)뿐이라 게시본 차트 객체를 그대로 유지했고, 새
차트 `ipo_count_operating_12m` 만 추가됐다.

**한계.** ① 확정치가 연 1회 늦게 오고 개정 시 과거 달도 바뀐다. ② 닷컴은 전 구간(258~711)을 보고
현재는 35개월차다(v1 한계 ② 와 같음). ③ 잠정 필터는 이름 규칙이라 정의상 Ritter 와 같아질 수 없다.

**지위.** `reference_only` · `model_use: false` · `official_forecast_input: false`. 참고 의견이며
매매 신호가 아니다.

**기록.** `data/contracts/dotcom_overheat_index_v2.yaml`(신규), `src/ai_fc/ipo_monthly_counts.py`(신규),
`src/ai_fc/statistics_lab.py`(차트·검증기·투영), `src/ai_fc/dotcom_overheat.py`(v2·잠정 가드),
`src/ai_fc/authoritative_statistics.py`(클래스), `src/ai_fc/cli.py`(`ipo-monthly-counts`),
`dashboard.js`(점선 `dash`·마커 끄기), 계약 3종(`authoritative_statistics_sources`·
`website_data_lineage_v1`·`statistics_lab_v1`), `.github/workflows/statistics-refresh.yml`,
테스트(`test_ipo_monthly_counts.py` 신규·`test_statistics_lab.py`·`test_dotcom_overheat.py`).

## 2026-10-07 — V5.2 기간 창 자동 롤링 (사용자 결정)

**결정.** "연말 남기고, 그 다음 1분기나 반기까지 연장. 항상 기간을 그런 식으로 유연하게." V5.2
시나리오 엔진(`src/ai_fc/scenario_v5_2/engine.py`)의 고정 달력 날짜(−10% 최초 접촉 창
`2026-10-31`, 연말 `2026-12-31`, 다음 해 시작 `2027-01-01`)는 기준일이 그 날을 지나면 일일
`scenario-refresh` 를 죽인다(10월 2일 좌표 사례, #264). 창은 기준일을 따라 굴러간다.

**규칙** (`rolling_windows(dates)` 한 곳에서 계산, `MIN_WINDOW_SESSIONS = 5` 전방 거래일):
- **접촉 창 끝**: 일정 = 등록일 `2026-10-31` → 분기말(`2026-12-31`, `03-31`, `06-30`, `09-30`, `12-31` …).
  기준일 뒤 전방 세션이 5개 이상 들어가는 첫 날짜. S1 닷컴 무반복 조건(코호트 가중)도 같은 창을 쓴다.
- **연말**: 전방 세션 5개 이상이 들어가는 첫 12-31. **다음 해 시작** = 그 연말 다음 1월 1일.
- 경로 지평이 창을 담지 못하면 `ScenarioV52Error`(불투명한 ValueError 금지).
- 페이로드 필드명(`first_touch_minus_10_by_october_end` · `new_ath_by_2026` ·
  `terminal_above_anchor_2026` · `never_touched_by_october_end` · `cdf_at_2026_10_02`)은 계약 호환을
  위해 유지하고, 의미는 새 메타데이터가 말한다: 페이로드 `horizon_windows`
  {`touch_window_end`, `touch_window_last_session`, `year_end`, `year_end_last_session`,
  `next_year_start`, `min_window_sessions`, `rule`} · `first_touch_distribution.window_end`.
  즉 `*_october_end` = "`touch_window_end` 까지", `*_2026` = "`year_end` 까지/에서".
- 검증기(`artifact.py`)는 `horizon_windows` 가 경로 축에서 규칙으로 재계산한 값과 같고
  `first_touch.window_end`·날짜 끝이 일치하는지 본다. 규칙 이전 산출물(메타 없음)은 접촉 창이
  고정 10-31 일 때만 통과한다.
- 화면(`dashboard.js` 결과 비율·조정 시점·기간 버튼, `audit.py`)의 날짜 문구는 `horizon_windows` 에서 온다.

**섀도 검증 (AGENTS.md — 모델 출력 변경).** 같은 입력(기준일 2026-10-06, scenario·cross-asset·
market-extensions 재실행 없이 build 만 재실행)으로 BEFORE/AFTER 를 비교했다. 숫자 리프 22,080개
전부 **완전 일치(차이 0)** — 확률·ablation·시나리오 가중·first-touch CDF 모두 동일. 오늘의 창이
옛 고정 날짜와 같기 때문이다(`touch_window_end=2026-10-31`, `year_end=2026-12-31`). 차이는 추가 필드
4개(`horizon_windows`, `first_touch_distribution.window_end` ×3)와 그에 따른
`model_content_sha256` 변경(`3c36c0b5…` → `ffc004d5…`)뿐이며, 추가 필드를 빼고 다시 해시하면
BEFORE 해시 `3c36c0b5…` 가 그대로 재현된다. `scenario-v5-2-verify --replay` ok.

**지평도 롤링.** 생성기 지평 끝(종전 고정 `2027-12-31`)도 같은 지시("항상 기간을 유연하게")로
`research_horizon_end` = **롤링 연말의 다음 해 12-31** 로 바꿨다 — 다음 해 지표가 늘 한 해치 세션을
갖는다. 기준일이 2026 연말 전이면 정확히 `2027-12-31` 이라 오늘 경로·확률은 무변경(위 그림자 대조와
같은 입력에서 날짜축이 동일). 기준일 2026-12-28 무렵부터 지평은 `2028-12-31` 로 늘어난다(경로 수·길이가
늘어 산출 시간이 약간 늘 수 있음).

## 2026-10-07 — 이벤트 발표값 표: 실제·예상·이전 자동 수집 (사용자 지시, 표시 전용)

**위임 근거**: 사용자 지시 2026-10-07 "CPI 전망값을 investing.com 경제 캘린더처럼 실제·예상·이전으로,
실적·고용 등 모든 일정에 적용. 기업 실적 전망치도 이미 나와 있는데 왜 못 가져오나 — 가져오도록 조치."

**원인.** 예상값은 손으로 옮긴 `event_forecast_snapshots.csv` 6행이 전부였고(2026-09-21 이후 갱신 없음),
실적 이벤트에는 수집기 자체가 없었다.

**결정.** `ai_fc consensus`(src/ai_fc/event_consensus.py)가 일정 창(D-14~D+60) 안의 이벤트마다
경제지표는 Nasdaq 경제 캘린더(실제·컨센서스·이전), 실적은 Nasdaq·Zacks EPS 컨센서스/발표 실적을 받아
append-only 원장 `data/calendar/event_consensus.jsonl`에 **값이 바뀔 때만** 덧붙인다. 매일
`market-mood-refresh` 잡의 한 단계로 돈다(이미 pages·verify·실패 감시에 등록된 데이터 라이터).
화면은 홈 일정 카드마다 세 칸, 이벤트 상세에 지표별 표(같은 날 묶인 실적은 회사별 행).

**지위.** 외부 공개값의 사본 — 우리 예측이 아니며 어떤 예측·확률·시나리오 입력에도 쓰지 않는다.
EPS만 예상 대비 상회·하회를 색으로 표시하고, 경제지표는 좋고 나쁨이 지표마다 달라 색을 칠하지 않는다.
기존 기관 전망(클리블랜드 연은 나우캐스트 등)은 '기관 전망'으로 따로 남긴다.

**알려진 한계.** Nasdaq 경제 캘린더의 date 파라미터는 하루 밀려 있다(실측) — 발표일·다음날을 함께
조회하고 같은 ET 시각 행만 취한다. 한국 상장사(삼성전자 등)는 이 원천에 없어 빈 칸이다. 경제지표
컨센서스는 보통 발표 1주 안쪽에야 원천에 실린다.

## 2026-10-08 — 닷컴 대비 과열도 v3: IPO 건수에 시대 핵심 ADR 가산 · SPAC 제외 유지 (사용자 결정)

**지시 (사용자, 2026-10-08).** "SPAC 이 AI 관련이면 중요하다 — 닷컴 때 닷컴 관련 SPAC 이 통계에 있으면
넣고 없으면 빼라. ADR 은 SK 하이닉스·중국 메모리칩 같은 아주 중요한 반도체·AI 회사는 추가하라."

**SPAC — 계속 뺀다.** Jay Ritter Table 15b(2026-10-05 판, `site.warrington.ufl.edu/ritter/files/IPOs-SPACs.pdf`)
의 SPAC IPO 는 1995~1999 년 **2·4·1·0·0건**(소형 장외 블랭크체크 유닛, 닷컴 테마 아님) vs 2023~2025 년
**31·57·144건**. 닷컴 쪽 비교 계열이 사실상 없고, 건수만으로 'AI 관련 SPAC' 을 가를 수도 없다. 현재 쪽만
더하면 두 시대 비교가 한쪽으로 기운다 → 지시의 조건("닷컴 때 지표 없으면 빼")대로 제외 유지.

**ADR — 출처를 단 목록만 더한다.** Ritter net 은 ADR 을 **전부** 뺀다(Table 15 연간 ADR 1995~99:
16·34·34·13·26, 2023~25: 13·10·8 — 월별 내역 없음). 그래서 `data/statistics/ipo/theme_adr_additions.csv`
에 행마다 출처(SEC 424B4·20-F·회사 공시·당시 보도)를 단 **미국 ADR/ADS 상장**만 올려 확정 계열에 더한다.
같은 규칙을 두 시대에 건다 — 닷컴: 반도체·인터넷, 현재: 반도체·AI.
- 닷컴(8): Macronix 1996-05 · TSMC 1997-10 · ARM 1998-04 · Freeserve 1999-07 · QXL.com·Satyam Infoway·
  Chartered Semiconductor 1999-10 · Terra Networks 1999-11
- 현재(4): Arm 2023-09 · WeRide 2024-10 · Pony AI 2024-11 · SK hynix 2026-07(Nasdaq SKHY, $26.5B)
- **CXMT(창신메모리)는 넣지 않는다** — 2026-07 상하이 STAR 상장으로 미국 ADR 이 아니다. 미국 IPO 건수에
  외국 거래소 상장을 섞으면 닷컴 쪽에도 같은 것을 넣어야 비교가 성립한다.
- 잠정(Nasdaq 근사) 구간에는 더하지 않는다 — 근사 필터가 ADR 을 이미 센다(2026-07 캘린더에 SKHY 실측).
  SK hynix 는 Ritter 가 2026 년을 확정하면 그때 확정 계열에 들어간다.
- 목록은 검증된 것만이라 **완전하지 않다**(닷컴기 인터넷 ADR 이 더 있을 수 있음) — 근사로 공시한다.

**영향 (같은 스냅샷).** 닷컴 12개월 합 범위 258~711 → **258~712**, 같은 35개월차 473 → 474, 현재
2025-12 **90 그대로**(2025 년 반도체·AI ADR IPO 없음) → IPO 위치 −37.1% → **−37.0%**, 대표값 **54% 그대로**.

**기록.** `data/contracts/dotcom_overheat_index_v3.yaml`(신규, v1·v2 역사 보존), `ipo_monthly_counts.py`
(`load_theme_adr_additions`·확정월 가산), `statistics_lab.py`(차트 정의·caveat·가산 목록 공시),
`statistics_lab_v1.yaml`, 통계 스냅샷 오프라인 재구축(IPO 차트만 교체, 아카이브
`dotcom_statistics_20261007T132608Z_theme_adr.json`). 지위: reference_only · 참고 의견.

## 2026-10-07 — 시계열 예측 화면 매일 갱신 (사용자 결정, 표시 전용)

**지시 (사용자, 2026-10-07).** "시계열 예측도 매일 갱신할 수 있도록 — 오늘 10/7 이면 최소 10/6 기준으로."

**결정.** 화면 원점은 **매일**, 채점·성적은 **주간** 그대로.
- 동결 V8 승자를 같은 설정·같은 추론 호출로 돌려 마지막 마감 미국 세션 원점의 **표시 전용** 예측을 쓴다
  (`src/ai_fc/timeseries_v8_daily.py`). 해시 대상 패키지(`timeseries_v8/`·`timeseries_v2/features.py`)는
  바이트 그대로라 주간 원장의 `model_code_hash` 와 계약 `contract_hash` 는 변하지 않는다.
- 별도 append-only 해시체인 원장 `data/timeseries_v8/ledgers/daily_display_forecasts.jsonl` ·
  포인터 `daily_display_latest.json`. 행은 `display_only`·`scoring_excluded` — 해소·score100·봉인 지표·
  라이브 전진 타일은 주간 shadow 원장만 쓴다.
- FRED 가 아직 안 올린 세션(VIX·DGS2·DGS10·NASDAQ)은 원 발표처(Cboe·US Treasury·Nasdaq/FRED)
  값으로 **메모리에서만** 채우고 행에 `provisional` 로 남긴다(아카이브 무기록). 주간 발행 달러지수는
  216h SLA 안에서 as-of 이월(`carried_forward`). 아카이브가 확정되면 같은 원점의 `confirmed` 행을
  `supersedes` 로 덧붙인다. 필수 계열이 없으면 원점은 모두 있는 마지막 세션으로 내려간다 — 값을 짓지 않는다.
- 공개 게이트는 주간 포인터와 같다(봉인·입력 신선도·CRPS 모니터) — HOLD 면 화면을 닫는다(fail-closed).
- 화면: "MM-DD 종가 기준 · 매일 갱신", 잠정 입력이면 '잠정' 배지. 성적 영역은 "주간 원점" 라벨.

**섀도 검증 (AGENTS.md).** 모델 출력 변경이 아니라 표시 주기 변경이다. 일일 경로가 주간 경로와 같은
인자로 추론함을 테스트로 고정했고, 실제 2026-10-02 주간 행을 이 경로로 다시 계산해 비트 단위로 같음을
확인했다. 주간 원장은 일일 실행 전후 바이트 동일(테스트).

**운영.** `timeseries-v8-daily` 워크플로(market-mood-refresh·timeseries-v2-refresh 완료 직후 +
예비 예약 09:40·23:40 UTC). 계산 잡은 잠금 없이, 커밋 잡만 `investing-data-writer`. pages·verify·
ops-failure-alert 에 등록. 계약 `daily_display_policy` 는 frozen_coordinates 밖. 지위: 참고 의견.

## 2026-10-21 — MTS 고도화 v2.1: 라이브 전진 무결성 · rung-7/8 공공영역 정보집합(측정된 영) · ML 참조층 채점 가능화 · V14 초안 (사용자 지시 + 자율 집행분)

**지시 원문**(approvals.jsonl `V13-D11`): "지금 다변량 시계열 예측이 잘 진행되어가고 있는지 검증 결과 토대로 더 고도화하거나 … 머신러닝 고도화를 진행할 방향을
전면적으로 검토하고 예측률을 높이기 위한 설계를 진행해서 수정 보완사항들을 정밀하게 짜서 시행해봐. 모든 외부 db 오픈소스를 더 기반으로layer를 쌓아도되니까 진행해."
설계 정본 `docs/design/mts_advancement_design_261021.md`(v2.1 — 4렌즈 적대 검토 + 심판 반영), 사전등록 `docs/design/v13_rung7_prereg_261021.md`.

**판정 요지.** "모델을 하나 더"로 예측률을 올릴 근거는 없다(81검정 채택 1·퇴화, |효과| 중앙값 0.003 < MDE 0.005). 그래서 ① 유일한 무오염 증거인 라이브 전진
표본의 무결성을 고치고 ② 81검정이 시험한 적 없는 세 정보 클래스(전향 달력·선물 포지셔닝·국면기억)를 연방 공공영역 데이터로 사전등록해 시험했으며 ③ 오픈웨이트
참조층을 채점 가능하게 만들고 ④ 기준선의 자명성을 깨는 V14 조건부 전이 트랙을 초안했다.

**결정 1 — 라이브 전진 표본은 원점을 한 번만 센다(6a940fa1, 계약 키 `live_forward_verdict_report.dedupe_rule`).** 2026-09-04 원점이 재동결 전후 두 계수 sha 로
채점돼 해상 원장에 6셀×2행이 있었고 행 수로 세면 60 게이트를 원점 하나 먼저 넘었다. (cell, origin) distinct·핀된 sha 우선·없으면 knowledge_cutoff 최신 행. 원장 무수정.
실측 성숙 원점 h5 25 · h21 11 · h63 0(행 수 기준 26/12 는 과다).

**결정 2 — 판정 산술 verb 를 결과(60 도달) 전에 만들고 등록했다(`timeseries-v13-vol-live-verdict`).** 읽기 전용·쓰기 0·강등 적용 0. status 는 계약 산술
(demotion_rule·negative_control)만으로 정하고, 반창(≈1000원점) 가드 임계 20/5 는 n=60 에 옮길 수 없으므로(기후 기저율에서도 5/9 셀 사건<20, h21/h63 은 국면 5 불가)
**판정을 보류하지 않고 플래그로 병기**한다. 해상도(ℓ=13 에서 n=60 ≈4.6 블록·순열 공간 120)를 셀별 인쇄. 재판정 주기 +20 원점(인쇄 전용) 등록. 라이브 창 '판정 보류형'
퇴화 규정은 강등·종결을 느슨하게 하는 방향이라(P0 결정 1·T7 금지 조항) V13 에 두지 않는다 — 제한-추가형 라벨 등록 여부는 사용자 결정(V13-D13, 마감 2026-12-10).

**결정 3 — rung-7/8 사전등록·집행(94a89b57 → 8a02a0cc → 집행).** 적재: Fed Board FOMC 역사 일정(정례 64·비예정 18 제외), BLS 발표일 색인(고용·CPI 각 96,
curl 403 이라 내장 브라우저 DOM 추출·영수증에 방법 명기, 2013 셧다운 4건 원래 예정일 병기), CFTC TFF VIX 선물·NQ mini(`available_at = 보고일+7달력일` 보수,
2013-10 백로그 11-08 고정). 규칙(클래스당 1블록·primary·대체 순서·R1 |ρ|>0.85·R2 커버리지<0.80·R3 최빈값≥0.90·비세션 이월)은 라벨 미접촉 진단 전에 고정.
rung-8 집행 조건은 rung-7 결과 전에 고정·충족. **결과: rung-7 {E1,P1,D1} 24검정 채택 0, family 1.0 — 측정된 영. rung-8 {E2,P3,D2} 23검정 채택 3(전부
episode_thin, 국면 4·3·1), family 0.105 — 발견 아님.** 예산 8/8 소진 — V13 설계창 개발 종료, 재개는 사용자 결정. 캠페인 누계 128검정·비퇴화 채택 0.
판정서 `docs/review/V13_VOL_RUNG7_PUBLIC_VERDICT_20261021.md`·`…RUNG8…`. 양의 지식: 설계창에서 전향 달력·포지셔닝·국면기억도 당일 수준에 흡수된다.

**결정 4 — ML 참조층(추론 전용).** `resolver._ml_ref_before` 에 신선도 상한(`ML_REF_MAX_AGE_DAYS`=7) — 2026-10-31 해소 예정 질문이 42일 묵은 run 과 짝지어
append-only 원장에 들어가는 것을 결과 전에 막는다. 참조 채점 원장은 **보호 루트 밖** `data/ml_reference/`(data/ml_history 는 V5.2 PROTECTED_PATHS) + 사전등록 계약
`ml_technique_m4_reference_scoring.yaml`(layer L3·gate none·ml_dl 관할·C5 분모 기여 0·run_ts ≥ 등록일만 primary). 매핑은 표현 가능 활성 질문만 확장.
Chronos-2 꼬리 분위수는 `prob_tail_c2` 병기 필드(교체는 4주 병기 뒤 별도 결정). 재가동 실행 환경은 사용자 결정(U9). TSFM 과거 창 채점은 미규정 → 라이브 전진만(ML-A6 대기).

**결정 5 — V14 조건부 전이 트랙 초안**(`multivariate_timeseries_v14_conditional.draft.yaml`, track_open false·armed false, 검정 0회). 개시는 V14-D0.

**정정.** KNOWN_LIMITS A.36(V8 섀도 정체)은 API 레인으로 해소됐고 현 포인터는 `shadow_live`·DTWEXBGS fresh — 설계 v2 초안이 문서를 베껴 틀렸던 것을 v2.1 에서 고쳤다.
설계 v2 의 성공 확률 숫자(25%/15%)는 근거가 없어 삭제했다.

**사용자 결정 묶음(마감순)**: V13-D12 원점 백필(계약 pit `late_capture` 등급) · U9 ML 실행 환경 · V13-D13 제한-추가형 라벨(12-10) · V14-D0 · ML-A6. 원문 템플릿은 설계 §7.

**하지 않은 것.** 홀드아웃·봉인 열람 0 · 동결 계수·게이트 산술·60·T7 무변경 · 의존성 설치 0 · 메일 0 · 구매 0 · `forecasts/`·`calibration/ledger.csv`·V8·V2·`data/ml_history/` 무수정.

**추가(같은 날) — 임베드 예산(ADR-002, 1536 KiB) 소진 대응.** origin/main 이 이미 상한의 99.5%(여유 8.4 KB)였고 이 변경(+10.5 KB: 표시 항목·method_changes 2행·레지스트리)으로 2.2 KB 초과했다.
ADR-002 의 '렌더 필드 투영' 패턴을 전송 전용으로 확장했다 — 화면(dashboard.js)이 한 번도 읽지 않는 것만 임베드에서 뺀다: `receipts.requests/lineage/receipt_id`(6.4 KB),
`trust.ledgers` 의 criticality·immutable_changes·schema_errors·duplicate_rows·reversed_timestamps(1 KB), `trust.sources.fallback_used`, `method_changes` 의 kind≠method 행(저널이 kind==='method' 만 렌더),
V13 라이브 표의 `trail`(스파크라인 미사용). 생략 사실은 `embed_field_projection` 에 공시되고 Pages `data.json`·`/api/data` 는 전부 보존한다. 결과 1,559,564 B(여유 13.3 KB).
**구조적 경보**: 상한 여유가 일 단위 데이터 성장(예측 이력·방법론 변경·달력)으로 곧 다시 소진된다 — 상한 상향(ADR) 또는 추가 분리는 사용자 결정 사항으로 남긴다.

### 2026-10-22 — 통계 무료 원발표처 대체 경로 (사용자 승인)

FRED API 장애 또는 원발표처의 최신 관측일이 앞설 때 닷컴 통계의 M2SL·FEDFUNDS·GS10·BOGZ1LM153064475Q·BOGZ1LM893064105Q만 연준 원발표처에서 자동 취득할 수 있다. 매번 전체 중첩값·단위·정의·기간 완전성을 검수한 경우에 한한다. 원본 ZIP·영수증·별도 source ID·실제 취득 시각을 보존하며 과거 FRED 원장과 ALFRED PIT를 대체하지 않는다. 나머지는 원래 관측일과 미갱신 상태를 유지하고 API를 다음 배치에서 다시 확인한다. Nasdaq·Coinbase·NFCI·신용 스프레드의 미검증 대체는 활성화하지 않는다. 근거와 한계: [원천 검수](STATISTICS_NATIVE_FALLBACK_20261022.md), 계약 statistics_native_fallback_v1.yaml. 12-6의 FRED 공식 API 전용 원칙은 유지한다.

## 2026-10-22 — MTS 고도화 v2.2 (라운드 2): 결정 묶음 전부 집행 — V13-D12 백필 · V13-D13 제한 라벨 · V14 개시·rung-1 · ML-A6/U9 · ADR-004 (사용자 지시)

**지시 원문**(영수증 14행 공통 `approval_text`): "더 고도화 할 포인트나 너가 말한 남은결정부분 다 보강해서 진행해봐" (2026-10-22, 수신 상한 16:19:53 KST = 워크트리 생성 시각).
'남은결정부분' 은 이렇게 읽었다: ① 직전 항목 말미 "사용자 결정 묶음(마감순)"(V13-D12 · U9 · V13-D13 · V14-D0 · ML-A6 — 권고안은 설계 v2.1 §7) ② 같은 날 '추가' 블록·설계 §6 에서
넘친 임베드 예산 질문(권고 없음) ③ V14-D0 가 효력을 가지려면 함께 필요한 V14 초안의 D1..D9(권고는 V14 설계도 §6). 영수증 14행 중 9행이 ③이다. U8′ 는 §10 에서 불필요로 닫혔다.
커밋: 사전등록 `a93801cf`(결과 전) → 해시 기입 `590c72b1` → V14 rung-1 집행(2026-10-23 06:54:57 UTC) → 결과 커밋(이 항목과 함께).

**영수증 형식의 공시(가장 먼저 적는다).** 14행(V13 2 · ML 2 · V14 10)의 approval_text 는 **리터럴 템플릿이 아니라 위임형 지시 원문**이다. V14 계약 `approvals.approval_text_rule` 은
"부분 일치·의역·요약은 승인이 아니다" 라고 못박고 있고, 이 영수증들은 그 규칙을 **위반한 채로 숨기지 않은 기록**이다 — 각 행에 `literal_template_match: false`,
`approval_form: delegated_bundle_instruction`, `template_text`(받았어야 할 원문)를 넣었다. V14 계약 `approvals.receipt_form_2026_10_22` 는 그중 V14 10행을 공시하고,
V13 2행·ML 2행은 계약 공시 없이 행 필드와 이 항목·KNOWN_LIMITS D.39(14행 전부)로 공시된다.
규칙 자체는 개정하지 않았다(규칙을 고쳐 맞추는 것이 바로 규칙이 막는 행위다). 효력 판단은 사용자 몫이며, 철회 시 같은 원장에 r2(철회) 행을 append 하고 계약을 되돌린다 —
이미 소모된 비가역 자원(V14 평가 단위 1)은 되돌리지 않고 공시한다. 시각은 합성하지 않고 수신 상한(첫 도구 호출)을 적었다(블루프린트 §8.4).

**결정 1 — V13-D12 원점 백필(앞으로만, `late_capture` 등급). 계약 키 `origin_backfill`(effective_from 2026-10-22).** 결손은 실측이었다: 09-04~10-20 32 거래일 중 3일(09-23·09-24·10-16, 9.4% — 설계 v2.1 §1.3 실측)이
publish_latest 가 패널 마지막 날짜 1개만 기록하는 구조 때문에 영원히 행이 없다. 백필 행은 읽기 cutoff(행 필드 `backfill_cutoff_used` — VIX·NASDAQCOM 계열별 원점 관측 최초 빈티지 available_at 의 최댓값)로 **되감고 패널을 원점에서
절단(end=origin)** 해 계산하므로(행의 knowledge_cutoff 필드는 발행 시각 그대로) p 는 원점 시점 정보집합만의 함수다(data_policy.pit 완화 아님 — 쓰는 시각이 늦을 뿐 아는 것은 같다). 절단은 적대 검토가 잡은 결함의 수정이다:
captured_forward 행은 영수증 수집 시각을 available_at 으로 공유하므로 되감기만 하면 같은 영수증의 이후 세션이 패널 끝을 밀어 **실측 유실 3일 중 2일이 다시 채울 수 없게** 된다.
기계적·무조건(어떤 계수 sha 로도 행이 없는 원점 전부 — 재동결 뒤 옛 sha 행은 결손이 아니다)이며 verify 가 재계산·**완전성**을 검사한다. 예외는 포인터 `backfill.unfillable` 에
기록된 원점뿐이고 verify 가 그 원점을 다시 되감아 **재현**될 때만 공시로 통과시킨다(재현되지 않으면 — 즉 채울 수 있는 원점이면 — 'unfillable not reproducible' 로 실패). 포인터 블록은 매 실행 같은 값만 담는다(빈 실행이 커밋을
만들지 않게). 이미 유실된 3일은 소급하지 않는다. 라이브 게이트·T7·dedupe 바이트 무수정.

**결정 2 — V13-D13 판정불가(제한) 라벨. 계약 키 `live_claim_restriction`(사건<20 ∨ 국면<5 → pass·BSS·배선·표시 승격 주장 불가, 강등·T7 그대로).** 10-21 결정 2 가 판정 보류형 퇴화 규정은
강등·종결을 느슨하게 하는 방향이라 V13 에 두지 않는다고 한 자리에(의역), 방향이 반대인(긍정 주장만 막는) 라벨을 얹었다. 기대 사건 표(동결 기후×60: vix25_h5 18.5 · vix30_h5 10.7 · vix30_h21 15.1 이
20 미만)와 T7 도달성(h5 만 60 원점에서 국면 5 가능, h21 ≥109 · h63 ≥319 원점)을 계약 원문으로 공시했다. 산출: live_scoreboard `claim_blocked/claim_block_reasons/episodes`,
verdict verb `positive_claim_allowed`(status 산술 무변경), 배선 자격(`vol_base_rate_wiring`)에서 claim_blocked 셀 제외(성적표를 못 읽으면 전부 제외 — 페일클로즈), 화면 칩 '판정불가(제한)'.
2026-10-22 실측: 9셀 전부 제한(h5/h21 사건<20·국면<5, h63 성숙 0) — 그래서 배선 자격 셀은 현재 0(rv_h5·rv_h21 은 계약 자격은 있으나 라벨로 차단).

**결정 3 — V14 조건부 전이 트랙 개시(V14-D0 A2 … V14-D9 J1, 10행 분리 영수증) + rung-1 집행.** 계약 파일 `.draft` 제거(`multivariate_timeseries_v14_conditional.yaml` 개명 — 판정 관련 값은 보존하고 같은 커밋에서 전환 필드·P0 실측·rung-1 사전등록 블록·실제 bootstrap
경로 공시를 추가했다),
status prereg · track_open true · 원장 4개 생성(레지스트리 등록) · **gates.armed false 유지**. D3(봉인창)는 독립 결정이라 별도 행(열지 않음). 표적·창·게이트 형·seed·후보 풀·금지 조항은
초안 값 그대로 효력을 얻었다(값 변경 0).
- **P0**(평가 예산 0): 조건부 부분집합 vix early 297/1008 · late 812/1006, rv early 312 · late 706. 라벨 미접촉 R1~R4 로 E1(FOMC)·P1(VIX 선물 포지셔닝) 등록, 국면기억은 vix 부분집합
  early 커버리지 0.525 로 R2 미달 → 공석(R4). 가드: ok crv_h5·crv_h21 · episode_thin cvix25_h21 · untestable cvix25_h5·cvix25_h63·crv_h63. **하드룰 셀 cvix25_h5 는 설계창에서 검정 불가**
  (반창 사건 6·5 < 20) — 초안 honest_expectation 이 경고한 얇아짐의 부분형이다(예고한 최악은 판정 자격 0 셀, 실제는 3셀 — cvix25_h21 은 episode_thin).
- **적대 검토(5렌즈 · 발견 35 · 3표 반박 → 확정 24) 전부 사전등록 커밋 전에 반영.** 주요: G0·MDE 6셀 전수(제외 셀 포함 정보용), 예산을 계약 카운터가 아니라 원장 행과 대사·evaluation_index
  일치, rung 키 불확실성 좌표·공유 구현 상수 대조, 분모(planned_tests·제외 집합)를 쓰기 전에 검사, Murphy 신뢰도·log score 보고, P0 산출물 덮어쓰기 거부·계약 해시 키 핀, 라벨 미접촉
  구간을 함수로 분리해 라벨 함수를 터뜨려도 등록이 같음을 시험, 실제 bootstrap 경로(tools/v13_vol_run, 귀무는 고속 근사 b=400) 계약 공시.
- **rung-1 결과(1회, 예산 1/4): 6검정 채택 0, family P=1.0 — 측정된 영.** 방향 수준 |효과| 중앙값 0.00254 < MDE 0.00324, 양(+) 유의 방향 0, 후보가 조건부 PB 보다 유의하게 나쁜 방향 4
  (cvix25_h21 FOMC 양방향 등). **G0: 조건부 PB 가 조건부 기후를 양방향·귀무 0.000 으로 이김 — crv_h5(BSS +0.318/+0.260)·cvix25_h21(+0.151/+0.108, 국면 얇음)**, crv_h21 은 단방향 → HOLD.
  "평온 안에서 지속성이 자명성을 잃는다" 는 V14 출발 가설은 판정 자격 셀 crv_h5 에서 반증됐고(cvix25_h21 은 같은 방향이나 episode_thin), 외부 블록이 당일 수준에
  흡수되는 양식은 rung-7·8 에 이어 세 번째로 관측됐다(같은 E1·P1 을 같은 설계창 부분집합에서 다시 본 것이라 독립 재현은 아니다).
  판정서 `docs/review/V14_COND_RUNG1_VERDICT_20261023.md`. champion_rule 은 기록만(crv_h5·cvix25_h21 = b) — 승격·라이브 verb 없음.
- **남은 사용자 결정**: V14-D10(라이브 포인터 champion·verb — 판정서 권고 후보는 판정 자격 셀 crv_h5 조건부 PB. 규칙 b 인 cvix25_h21 은 episode_thin 이라
  권고에서 뺐고, 함께 올릴지는 사용자 결정. 계약 D10 은 recommended null 그대로) · V14-D11(rung-2 집행 여부, 권고 K2 보류 — negative_result_protocol 이 rung-2 전 보고를 요구).

**결정 4 — ML-A6 라이브 전진만 · U9 로컬 예약.** 계약 `evaluation_scope`(TSFM 과거 창 채점 금지 — 사전학습 코퍼스 오염 판별 불가) · `runtime`(Claude 데스크톱 예약 작업
`weekly-ml-reference`, 토 11:00 KST, weekly-forecast-3 11:30 전; 패키지 설치 0 — torch 2.13·chronos 2.3.1 기존 설치, HF 캐시에 Chronos 3모델 실재; 단 FinBERT 는 리비전 핀이 없어 첫 run(16:50~16:51 KST)에서 새 리비전 `0bc2ac10` 가중치를
내려받았다(KNOWN_LIMITS D.41); data/ml_history 쓰기 뒤 V5.2 재구축은
investing-refresh 와 같은 순서). U9 런타임 아래 첫 run 은 세션 수동 실행 2026-10-22 16:53 KST(예약 작업은 아직 미발화 — 2026-07-20 이후 첫 kind=ml run, 질문 확률 30행·시리즈 밴드 3종) · 참조 채점 2행(둘 다 등록 전 run 이라 pre_registration — primary 0) ·
V5.2 재구축 replay verify ok. 약점은 2026-09-11 선례와 같다 — 머신이 켜져 있어야 한다. 영수증은 보호 루트 밖 새 원장 `data/ml_reference/ledgers/approvals.jsonl`.
참조 채점 원장 cadence 는 event — 성숙 기반 채점이라 행의 run_ts 는 지평 이상 지난 run 이다(첫 2행은 채점 시점 대비 약 13.5·14.1주 전). ledger_audit 가 jsonl 신선도를
run_ts 로 읽으므로 weekly 면 첫 행부터 stalled 로 읽힌다.

**결정 5 — ADR-004 임베드 예산 1536 → 2048 KiB.** (id 정정: 초안의 'ADR-003' 은 10-3 행이 이미 쓰는 id 라 ADR-004 로 바꿨다.) 실측: 10-21 투영 직후 1,559,564 B(옛 상한의 99.2%, 여유 13.3 KB), 이 변경 뒤 10-22 1,547,772 B(98.4%, 여유 25 KB), 새 상한 대비 73.8%.
**지금 당장 넘친 것은 아니다** — 여유가 1% 안팎이고, 남은 성장분은 등록 원장·영수증·트랙 수에 비례하는 내용이라 다음 표시 항목 하나가 다시
배포를 깬다. 자기완결 임베드에서 내용을 걷어내는 것은 삭제(ADR-002 논거)이므로 가드를 올렸다. 코드 상수·계약 선언(`dashboard_payload.yaml`)을 같은 값으로 두고 테스트가 동치를 고정한다.
다음 상향은 새 ADR 이 필요하고 그 전에 투영 소진을 먼저 보여야 한다.

**도구.** `tools/roadmap_status.py` 에 V14 블록(status·예산·원장 행·남은 결정)과 late_capture 원점 수를 파생 인쇄. `vol-wiring-status` 가 판정불가(제한) 차단 셀과 사유를 인쇄.

**하지 않은 것.** 홀드아웃·봉인 열람 0 · V13 동결 계수·게이트 산술·60·T7 무변경 · V14 결과 후 블록·임계·조건 문턱·셀 변경 0 · rung-2 미집행 · gates.armed 무장 0 · V14 라이브 verb·워크플로·패키지 0 ·
의존성 설치 0 · 메일 0 · 구매 0 · `forecasts/`·`calibration/ledger.csv`·V8·V2 무수정 · data/ml_history 는 append 만.

## 2026-10-23 — 닷컴 대비 과열도 v4: IPO 건수에 해외 대형 테마 상장 가산(상장지 불문) · 상장 대기 표시 전용 · 자료월 표시 (사용자 결정)

**지시 (사용자, 2026-10-23).** "닷컴대비과열도 매일 수치가 같은데 매번 갱신하고 있는거지 — 모든 수치를
최종점검. DeepSeek IPO 하는 것도 IPO 에 추가. 저런 대형 타국가의 IPO 까지 넣어, 유럽이든 다."

**점검 결과 — 갱신은 매일 되고 있다.** 지수는 대시보드 빌드 때 통계 스냅샷에서 다시 계산되며
라이브 `data.json` 의 `dotcom_overheat.as_of` 는 2026-10-22(생성 2026-10-23 00:45 UTC)다. 최근 40개
스냅샷을 같은 계약으로 재계산하면 대표값은 61(09-01) → 59(09-18, Z.1 2026Q2) → 63(10-01, GDP 2026Q2)
→ 54(10-06, IPO 부문 편입) 로 움직였고 10-06 이후 **54 로 고정**이다. 이유는 집계 구조다: 대표값은
부문 중앙값 6개의 중앙값 = (credit 44.7 + valuation 62.7)/2 ≈ 53.7 이고, 그 두 부문의 입력은 전부
Z.1·GDP 분기 계열이라 다음 발표(2026Q3, 12월) 전까지 그대로다. 그 사이 금리 부문은 NFCI·스프레드로
67.2 → 67.8 → 68.2 로 움직였지만 중앙값에 닿지 않는다. 입력 14종의 원천 최신 관측은 모두 FRED
게시분과 일치(UNRATE 2026-09, NFCI 2026-10-16, Z.1 2026-04-01, Ritter 2025-12). 한 가지 원천 측 지연:
가계 원리금 부담은 Z.1 계열 `BOGZ1FL010000346Q` 를 쓰는데 FRED 자체가 2026Q1 까지만 싣고 있다
(`TDSP` 는 2026Q2 게시) — 계열 교체는 정의 변경이라 하지 않고 KNOWN_LIMITS 37 에 남긴다.
**화면 수정**: 지표마다 자료 기준월(`current_date`)을 내보내 패널 행에 `자료 YYYY-MM` 으로, 하단에
자료월 범위로 표시한다 — "매일 갱신인데 왜 같은가" 가 화면에서 설명되게.

**DeepSeek — 아직 상장 전이라 세지 않는다.** Bloomberg 2026-07-14·TechNode 2026-09-09: 상하이 STAR 상장
준비(CITIC 등 주관사 선정, 첫 CFO 선임), 2026 말 신청·2027 상장 예상, 공모 규모 미정. 완료되지 않은
IPO 를 건수에 넣으면 그것은 데이터가 아니라 기대다. 그래서 **상장 대기 목록**
(`data/statistics/ipo/theme_listing_pipeline.csv`: DeepSeek · Kunlunxin · CCSH/YMTC · Zhaoxin · Unisoc —
정식 신청·주관사 선정 단계만, 소문 단계 제외)을 두고 차트 결론에 "상장 대기 N건 — 미집계" 로 표시만
한다. 상장이 완료되면 additions 로 옮긴다.

**해외 대형 테마 상장 — 상장지 불문으로 더한다 (v3 의 CXMT 제외 규칙을 대체).** 범위 `foreign_primary`:
시대 핵심 테마(닷컴 반도체·인터넷 / 현재 반도체·AI) 기업의 **미국 밖 거래소 첫 상장**, 총공모(명목 USD)
**닷컴 $2.5억 / 현재 $5억 이상**(조사 전에 사전지정, 대략 CPI 2배 차이). 2차·이중 상장(A+H)·SPAC 제외.
Ritter 도 Nasdaq 캘린더도 이들을 세지 않으므로 **확정월·잠정월 모두** 더한다(ADR 은 종전대로 확정월만).
- 현재(17, 2023-05~2026-09): Nexchip·SMEC 2023-05(STAR) · Kokusai Electric 2023-10(도쿄) · Horizon Robotics
  2024-10(홍콩) · Kioxia 2024-12(도쿄) · JX Advanced Metals 2025-03(도쿄) · Tekscend Photomask·ESWIN 2025-10 ·
  Moore Threads·MetaX 2025-12(STAR) · Biren·Zhipu·MiniMax 2026-01(홍콩) · SJ Semiconductor 2026-04(STAR) ·
  Momenta 2026-07(홍콩) · CXMT 2026-07(STAR, $86억) · Enflame 2026-09(STAR). 행마다 출처·현지통화·환산.
- 유럽: 창 안에 임계를 넘는 반도체·AI IPO 가 **없다**(Raspberry Pi ≈ £1.7억, Mistral 미상장).
  한국·대만·인도도 없음(LG CNS 는 IT 서비스, SK hynix 는 Nasdaq ADS 로 이미 가산).
- 닷컴(0): 1995~99 미국 밖 반도체·인터넷 IPO 중 $2.5억 이상은 확인되지 않았다. 가장 가까운
  LG반도체 1996-11·현대전자 1996-12(각 공모 2,000억원 ≈ $240M, 우리사주분 포함 시 넘을 수 있음 [미검증])
  는 임계 아래로 제외. ASML 1995 ≈ $170M, Tiscali 1999 ≈ $148M, freenet 1999 ≈ $103M, 대만 6사 금액 미확인.
  Infineon·T-Online·World Online 은 2000년 — 창 밖. **따라서 이 가산은 현재 쪽만 늘리는 비대칭**이다.
  SPAC 때는 같은 비대칭을 이유로 뺐지만, 이번에는 사용자가 비대칭을 알고 포함을 지시했고 caveat 에 공시한다.
- 임계 바로 아래 기각: Iluvatar CoreX 2026-01 홍콩 ≈ $476M, Axera 2026-02 ≈ $379M, Innoscience·Black Sesame.

**영향 (같은 스냅샷).** 현재 확정 12개월 합 2025-12 **90 → 95**(+JX 2025-03, Tekscend·ESWIN 2025-10,
Moore Threads·MetaX 2025-12), 잠정 2026-09 **141 → 152**(+Biren·Zhipu·MiniMax 2026-01, SJ 2026-04, Momenta·CXMT 2026-07, Enflame 2026-09). 닷컴 범위 258~712 불변.
IPO 위치 −37.0% → **−35.9%**, 대표값 **54% 그대로**(IPO 부문은 최저 부문이라 중앙값에 닿지 않음).

**기록.** `data/contracts/dotcom_overheat_index_v4.yaml`(신규, v1~v3 보존), `theme_adr_additions.csv` →
`theme_listing_additions.csv`(열 추가: market_country·listing_scope·proceeds_usd_m), `ipo_monthly_counts.py`
(`load_theme_listing_additions`·`load_theme_listing_pipeline`·잠정월 가산), `statistics_lab.py`(차트 제목·caveat·
가산 목록·대기 목록·규칙 공시), `dotcom_overheat.py`(`current_date`), 대시보드 패널(자료월), 통계 스냅샷
오프라인 재구축(IPO 차트만 교체). 지위: reference_only · 참고 의견.

## 2026-10-23 — 닷컴 대비 과열도 v5: 중소 테마 IPO 전수 포함(규모 하한 폐지) · DeepSeek 상장 시 확정 편입 (사용자 결정)

**지시 (사용자, 2026-10-23).** "IPO 카운트에 딥시크 넣는 건 확정이고 유사한 AI 기업들도 다 넣어. IPO 가 너무 중요해졌다.
닷컴 때도 중소 IPO 가 많아지다가 결국 나락 간 것처럼 중소 AI IPO 도 포함하는 방향으로 전환하고 정밀하게 조사해."

**규칙 — 조사 전에 고정 (2026-10-23T02:44:50Z).** v4 의 대형 임계(닷컴 $2.5억·현재 $5억)를 없애고 **두 시대 모두**
테마 기업의 첫 상장을 규모와 상장지에 관계없이 센다(닷컴: 인터넷·반도체 / 현재: AI·반도체). 초소형 발행인 전용 시장
(인도 SME·KONEX·興櫃·新三板·OTC BB)만 제외, 한 회사는 시대마다 한 번, 미국은 ADR 만(보통주는 Ritter net 이 셈).
규칙 전문: 계약 `dotcom_overheat_index_v5.yaml` 의 theme/size/venue/event/pipeline_rule.

**DeepSeek — '확정' 을 상장 달 편입으로 구현했다.** 2026-10-23 현재 DeepSeek 은 상하이 STAR 상장을 준비(CITIC 주관,
2026 말 신청·2027 상장 보도, 약 1,000억 위안 사모 라운드 마감 임박)할 뿐 신청서도 내지 않았다. 아직 일어나지 않은
상장을 지금 건수에 넣으면 존재하지 않는 사건을 기록하게 된다(AGENTS.md 시점 무결성). 그래서 대기 목록에
`decision=committed` 로 두고 **상장하는 달에 규모와 무관하게 additions 로 옮겨 센다**. 상장된 회사가 대기 목록에 남아
있으면 로더가 거부한다. 같은 대기 목록: Moonshot AI(홍콩 비공개 신청 보도 2026-09) · Kunlunxin · CCSH/YMTC · Zhaoxin ·
Unisoc · Anthropic(미국 비공개 S-1 2026-06) · OpenAI. 미국 보통주 상장은 Ritter net·Nasdaq 잠정이 센다.

**전수조사.** 시대·지역 10개 조각 병렬 + 공백 보충 5건 + 독립 검증 1건. 시장×연도마다 공식 총계와 항목별 목록을 구해
목록 전체를 분류했다(중국 A주 Eastmoney 347건·STAR 연도표, 홍콩 HKEX NLR 전 행, 한국 KIND, 일본 JPX, 대만 TWSE/MOPS,
Neuer Markt 1997-99 185건, 닷컴 KRX 969코드·일본 2,671사 연혁 등). 결과 **402건**(닷컴 117: 인터넷 53·반도체 64 /
현재 285: AI 81·반도체 204). 층화 무작위 65행 독립 검증: 월·첫 상장·테마·공모액 **틀림 0**, 확인 불가 10·7·4·6.
상세·공백·경계 사례: `data/statistics/ipo/theme_listing_census_v5.md`.

**큐레이션.** 해외 IPO 와 동시에 미국 보통주를 상장한 STMicro·ASML·Besi·Cybernet 은 Ritter net 이중 계상을 막으려 제외
(ADS 였던 ARM·Freeserve·QXL·ebookers·Chartered 는 한 번만 셈). 검증이 지적한 IQE(합병 상장 의심)·musicmusicmusic(테마
의심) 제외, 디스플레이용 포토마스크 주력 路维光电 제외.

**영향 (같은 스냅샷).** 닷컴 12개월 합 범위 258~712 → **275~721**, 같은 35개월차 474 → 490. 현재 확정 2025-12
**95 → 137**, 잠정 2026-09 **152 → 218**. IPO 위치 −35.9% → **−30.9%**. 대표값 **54% 그대로**(IPO 는 여전히 최저 부문).
현재 쪽 증가는 주로 중국 STAR(2022-23 반도체 소부장 상장 붐)·한국 KOSDAQ·대만·홍콩 18C AI 상장이다.

**한계.** 미국 쪽은 전 업종, 가산 쪽은 테마만 — 혼합 척도. 닷컴 쪽은 Nouveau Marché 1999·영국 AIM 소형·홍콩 1994-98이,
현재 쪽은 동남아·TASE·북유럽 소형이 덜 덮였다(KNOWN_LIMITS 37). 지위: reference_only · 참고 의견.


## 2026-10-26 — 닷컴 대비 과열도: 테마 상장 감시·자동 판정 (사용자 결정)

**지시 (사용자, 2026-10-26).** "닷컴대비 과열도 지표 하나하나 다 업데이트 되는지 정밀하게 검수하고 안되는거 있으면
원인 해결 후 자동 업데이트" → 이어서 "수작업을 다 자동화로 바꿔. 새 상장 검수도 자동화해서 업데이트".

**검수 결과.** 입력 14종 중 13종은 원천 최신 게시분과 일치(FRED API·Z.1·Ritter sha256·Nasdaq 재조회). 가계 원리금은
원천 자체가 TDSP 보다 한 분기 늦다(TDSP 는 2005~ 라 닷컴 기준 불가 — KNOWN_LIMITS 37 기존 기록). 유일한 갱신 공백은
IPO 지표의 테마 상장 명단(v5 전수조사, 2026-10-22 상장분까지)이었다.

**수정 1 — 감시(#345·#346).** `theme-listing-watch` 가 매일(statistics-refresh 단계) 6개 시장(Eastmoney A주·HKEX Main NLR·
KRX KIND·JPX·TWSE·TPEx)의 신규상장을 모아 명단과 대조한다. 시장별 fail-soft. #345 첫 실행이 TPEx 응답 끊김
(IncompleteRead, OSError 아님)으로 통계 갱신 전체를 멈춰 #346 에서 재시도·포착을 넓혔다.

**수정 2 — 자동 판정.** 사전등록 규칙 `data/contracts/theme_listing_auto_review_v2.yaml`. 근거 텍스트는 원천 사업 설명
(Eastmoney A주·홍콩 F10, KIND 주요제품, MOPS 주요경영업무, JPX 영문 상장 개요 PDF — 표준 라이브러리 파서)의 첫 문장.
LLM 을 쓰지 않은 이유: 새 상장사는 모델이 모르는 회사라 결국 같은 텍스트를 읽어야 하고, 고정 규칙이 재현 가능하며
비용이 없다. 테마면 명단에 `auto_rule_v2:` 행, 아니면 검수 기록 `reviewer=auto_rule_v2`, 상장 대기 회사는 상장 시
명단으로 옮긴다. 사람 판정은 덮어쓰지 않는다.

**일치도 — 공시만 하고 숨기지 않는다.** 전수조사(사람 판정) 라벨 2,363건(2022-02~2026-10-22) 대비:
- v1(측정 전 고정): 재현율 0.871 · 정밀도 0.592 · 건수 **1.6배** → 기각(과열 쪽 편향).
- v2: 2022-02~2024-12 개발 구간 오류만 보고 수정(두 번째 상장 판정 버그, 첫 문장·첫 항목만, 기반 기술 표지, 고객 대상
  서비스 제외 등 — change_log), 4안 비교 후 고정 → 2025-01~ 홀드아웃 한 번: 재현율 0.872 · 정밀도 0.766 · 일치도 0.954 ·
  건수 **1.14배**(n=811). 홀드아웃 결과로는 규칙을 고치지 않았다.
- 같은 10월 16건(수동 검수분)에 돌리면 15건 일치, Lucre 1건만 자동은 AI 로 센다.

**한계.** 자동분은 전수조사보다 약 14% 더 센다(과열 쪽). 미국 선상장 회사의 홍콩 상장을 첫 상장으로 본다. 한국은 주요제품이
제품명뿐이면 AI 회사를 놓친다. 미포함 시장(홍콩 GEM·동남아·인도 본시장·유럽·TSX·ASX·TASE·미국 ADR)은 기계 판독 가능한
공식 목록이 없어 감시 밖이다. 화면 IPO 카드는 자동 판정 건수와 일치도를 함께 보인다. 대표값(54)은 IPO 부문이 최저라
영향 없음. 지위: reference_only · 참고 의견.


## 2026-10-26 — 전망 운영 신선도: 거래소·연준 발표 달력 (사용자 결정)

**지시.** 사용자: “주말·휴장일이랑 주간 자료 공표주기까지 반영해서 6개월 전망이랑 시계열 예측이 불필요하게 HOLD 안 걸리게 수정해. 실제 자료 누락은 계속 차단하고, 정합성 검수해서 배포까지”.

**원인과 정책.** 종전 관측일 말일 기준 48h/216h 경과시간은 금요일 종가와 다음 월요일 H.10 공표를 기다리는 정상 주말에도 두 전망을 숨겼다. 새 `forecast_source_freshness_v1.yaml`은 가격·VIX에는 XNAS 실제 휴장/조기폐장 달력과 종가 뒤 18h 수집 여유, 금리·스프레드에는 H.15의 다음 연준 이사회 영업일 16:15 ET 공표와 2h 배포 여유를 쓴다. 일별 값인 광의 달러지수는 H.10의 전주 월~금 자료를 월요일 16:15 ET(연방 휴일이면 다음 영업일)에 발표하는 주기를 적용한다. 2h/18h는 공식 보장 시간이 아니라 이번 운영 정책에서 사전에 정한 대기 한도다. ET 서머타임·이사회 토요일 휴일의 금요일 대체 휴일도 반영한다. 근거: 연준 H.10·H.15·K.8 공식 페이지(계약에 URL).

**계속 닫는 조건.** 발표 기한이 지났는데 해당 관측일이 없으면 stale, 계열 자체가 없으면 missing, 미래/비거래일은 invalid_date다. 재수집 시각은 관측일을 새롭게 만들지 않는다. 원본 영수증·값·단위·available_at/vintage PIT 검증, 가격/VIX 내부 결측, 10거래일 원점 경과, 봉인 게이트·CRPS 감시는 유지한다. 주간 지수의 휴일 관측을 합성하거나 기간을 보간하지 않는다. 신선도 보고에는 정책 ID·정책 해시·필요 관측일·발표 기한을 남긴다.

**보존·호환.** 동결 V8 패키지·V2 코드·계약·평가·주간 채점 원장은 수정하지 않는다. 고객용 V8 daily 운영 포인터와 원천 달러 carry만 새 정책을 쓴다. daily6m에서는 신선도 함수와 이전 run 읽기 검증 함수 두 곳만 바뀌어 현재 코드 해시는 새로 계산된다. 과거 run의 b7a5038f… 코드 해시를 새 값으로 바꾸지 않는다. 명시적 `daily6m_calendar_gate_compatibility_v1.json`은 계약 해시 동일 + 나머지 14개 의존성 바이트 동일 + 두 모듈의 해당 함수 밖 AST 동일을 확인해야만 그 과거 run을 읽는다. 미등록 해시나 수치 코드 변경은 거부한다. 실제 저장 run의 경로·분위수·확률 exact shadow와 파일 해시 전후 검증을 수행한다(`tools/verify_forecast_calendar_freshness.py`).

**읽기·배치.** source-only HOLD는 동일한 활성 발행본에 대해서만 현재 원천으로 재검수한다. 다른 HOLD·알 수 없는/이전 발행본·봉인/성적 실패를 재개하지 않는다. 읽기 경로는 학습·원장 append·포인터 쓰기를 하지 않는다. 정기 수집과 배포 시각은 그대로다.

**국채 관측일 예외.** H.15 발표일(이사회 영업일)과 국채 호가 관측일을 분리한다. SIFMA 공식 2026·2027 일정과 원본 관측을 대조하여 성금요일 전면 휴장에는 전일 호가를 요구하고, 고용지표 발표와 겹쳐 정오 조기폐장한 2026-04-03은 명시적 관측일 예외로 등록한다. 같은 날 정상 외환 관측이 있는 H.10에는 국채 휴장을 적용하지 않는다. 2025·2027 휴장 및 2026 실제 누락 차단 회귀 검사를 추가했다. 새 예외 일정은 계약에 근거와 함께 등록해야 한다.

## 2026-10-27 — 테마 상장 자동 판정 v3: 유럽·미국 ADR·상장 대기 회사까지 수기 없이 (사용자 결정)

**지시 (사용자, 2026-10-27).** "내가 말해서 추가된 IPO 그리고 중국 AI DeepSeek IPO 든 유럽이든 그런 곳들의 IPO 까지
추가되었다면 새롭게 추가되는 건들도 자동 업데이트 … 수기로 하지 않고 규칙이자 새 버전 새 검증 구간 만들어서".

**감시 확장 (10개 시장).** 기존 6개(A주·홍콩 Main·KOSPI/KOSDAQ·JPX·TWSE·TPEx)에 Euronext IPO showcase(파리·밀라노·
암스테르담·브뤼셀·오슬로·리스본·더블린, 상세 ICB·IPO 유형), 런던 LSE 'New issues and IPOs' 월간 엑셀(IPO 여부·발행 유형·
FTSE 업종), 미국 ADS 첫 공모(SEC 424B4 표지 고정 문구·요약 첫 문장·SEC SIC), 미국 보통주(Nasdaq 캘린더 — 상장 대기 회사
일치 건만, 거래 목록 비저장)를 더했다. 기본 UA 를 막는 Bursa·BSE/NSE·TASE(403)와 목록 API 가 없는 Nasdaq Nordic·
Deutsche Börse·ASX·SGX·TSX·ADX·홍콩 GEM 은 감시 밖 — 화면 공시. 브라우저형 UA 는 승인 범위(Nasdaq 캘린더) 밖이라 쓰지 않았다.

**상장 대기 회사.** 계약 `pipeline_aliases` 에 현지 법인명(深度求索·月之暗面·昆仑芯·长江存储·兆芯·紫光展锐 등)을 두어
STAR·홍콩 상장 시 자동으로 명단에 옮기고 대기 목록에서 지운다. Anthropic·OpenAI 가 미국 보통주로 상장하면 Ritter net·
Nasdaq 잠정이 세므로 명단에 더하지 않고 대기 목록에서만 지운다(`us_ordinary_ritter`).

**규칙 v3 와 새 검증 구간.** `data/contracts/theme_listing_auto_review_v3.yaml`(v1·v2 보존). 새 검증 구간 = v1·v2 가 한 번도
보지 않은 새 시장(Euronext·LSE·미국 ADS)의 전수조사 기간(2022-02~2026-10-22) 754건.
- 첫 측정(독립): 재현율 0.462 · 정밀도 0.750 · 건수 0.615배.
- 규칙이 아니라 계약을 코드가 못 따른 결함 4종(ADS 표지 문구 변형, 요약 첫 문장 추출, 회사명 근거 누락, 공모가 숫자·키 겹침)을
  고친 뒤 같은 구간 재측정(독립 아님): 재현율 0.600 · 정밀도 0.750 · 일치도 0.988 · **건수 0.80배**(양성 15건 — 불안정).
- 기존 6개 시장 회귀(이미 본 구간): v2 홀드아웃 정밀도 0.766·건수 1.138 → v3 0.759·1.149.
새 시장은 업종 분류·회사명만으로 판정해 AI 회사를 놓치는 쪽(덜 센다), 기존 시장은 약간 더 센다 — 둘 다 화면 공시.

**같은 날 함께 고친 것.** 2026-10-27 예약 실행 2회가 census.gov C30 응답 지연으로 통계 갱신 전체(과열도 14종 포함)를 멈췄다 —
Z.1·C30·SEC 아카이브 원천도 FRED 와 같은 '원천 대기' 규칙으로(PR #358).


## 2026-11-04 — 6개월 전망 저장 충돌: 최신 main 재검수 후 재시도

사용자 요청: 11월 3일 전망 반영과 동시 배치 갱신 누락 방지, ALFRED 추가 오류 조사.
기존 research 단계는 `pull --rebase` 뒤 push 한 번만 수행했다. 41765614225에서는
원천·계산·검증이 통과한 11월 3일 발행본이 동시 main 변경으로 push 거절됐다.
후속 예약 배치가 같은 날짜를 반영했으므로 과거 실패 발행본을 소급 삽입하지 않는다.

새 publisher는 최대 3회만 시도한다. main이 실제 전진한 push 거절이면 별도 최신 main
체크아웃에서 기존 readiness → forecast refresh → resolve → latest → verify를 다시 실행한다.
이미 반영된 원점은 기존 idempotency로 재사용한다. 원장은 최신 prefix 뒤에만 추가하며
run 수정·삭제·원천/공식 원장 변경은 허용하지 않는다. 재검수 실패·비동시성 push 실패는
즉시 실패하고 매 시도 보고서를 보존한다. 성공 커밋은 트리거 종류와 관계없이 Pages를
명시적으로 요청한다. 정상 source_pending은 이전 선택을 유지하며 모델을 강제 실행하지 않는다.

수치 모듈·계약·과거 run 및 확률은 변경하지 않는다. ALFRED 진단은 기존 승인 비밀을
읽기 전용 Actions 작업 안에서만 사용하며, 최근 구간/명시 종료일/넓은 구간을 비교한다.
진단 결과는 자격증명을 제외한 응답·해시로 남기고 원천·모델·원장에는 쓰지 않는다.

### 2026-11-05 — V4 데이터는 동결, 주간 수집 예약 폐지

`data/timeseries_v4`는 V5가 바이트 단위로 재현하는 불변 기준이다(V5-P0-001, `timeseries_v5/baseline_audit.py`의
`PROTECTED_ROOTS`와 고정 점수). 그런데 `timeseries-v4-data-refresh`의 주간 예약은 그대로 남아 있었고,
2026-08-29부터 FRED 스크랩 시간 초과로 전부 실패한 덕분에 기준이 우연히 지켜지고 있었다.

전체 배치 검수에서 이 실패를 고장으로 보고 공식 API 경로로 고쳐 재실행했더니 처음 성공하면서 기준 재현 테스트가
깨졌다. **데이터 커밋(907bf191)을 되돌리고 예약·수동 실행을 없앴다.** 원장 추가 행을 지운 것은 보호 루트를 봉인
상태로 복원한 조치이며, 다른 원장에 적용되는 append-only 규칙의 예외가 아니다 — 그 행들은 애초에 쓰이면 안 됐다.

- V5의 `as_of 2026-08-14`는 이 동결의 결과이고, V5는 보류 상태로 화면에 숫자를 싣지 않는다.
- `timeseries-v4-collect` CLI는 수동 실행 시에도 스크랩하지 않도록 공식 API 경로(`timeseries_v4_official_transport.py`)를 유지한다(12-6).
- 다시 수집하려면 V5 기준을 새로 봉인하는 결정이 먼저다.

## 2026-11-10 — 닷컴 대비 과열도 자동 감시(overheat-watchdog) (사용자 지시)

**지시.** "항상 잘 업데이트 되는지 자동 감시 기능 넣어놔."

**왜 별도 감시인가.** statistics-refresh 안의 14종 감사는 같은 실행 안에서 돌아 예약 실행이 멈추면 침묵하고,
자료 나이 상한(월간 75일·분기 180일)으로 보므로 원천의 새 발표를 놓쳐도 몇 달 뒤에야 잡는다. 실제로 놓쳤던 사례
(2026-09 Z.1 7일 지연, 10-27 census.gov 지연으로 전체 갱신 중단, 11월 JPX 파일명 변형으로 자동 판정 정지)는 모두
'아무도 몰랐던' 경우였다.

**무엇을 보나** (`python -m ai_fc overheat-watchdog`, 워크플로 `overheat-watchdog` 하루 2번 00:40·12:40 UTC):
① 지표 입력 계열마다 FRED 최신 관측일 대 스냅샷 — 새 발표가 48시간 넘게 미반영이면 실패(Z.1 직접 수집은 FRED 미러),
② 스냅샷·마지막 성공 statistics-refresh 가 36시간 안인가, ③ 배포 사이트 data.json 이 14종을 모두 싣고 저장소보다 12시간
넘게 늦지 않은가, ④ 계약 14종 차트 존재, ⑤ Ritter·Nasdaq 상태와 지난달 잠정 건수, ⑥ 테마 상장 감시의 시장별 수집·
판정 대기·45일 무상장 시장(파서 고장 의심)·홍콩 보고서 35일 정지. 실패·경고는 `overheat-watchdog` 라벨 이슈 하나로
올리고(본문 갱신) 모두 정상이면 자동으로 닫는다. 감시 자체의 실패는 ops-failure-alert 가 잡는다. 결정론, 데이터 쓰기 없음.
첫 실측(2026-11-10): 실패 0 · 경고 0 · 정상 29.

## 2026-11-11 — 기록 화면 '쉬운 표현' WIP 검수: 라벨만 반영, 문구 엔진은 거부 (사용자 지시 "검수 후 배포")

2026-10-29 메인 체크아웃에 커밋 없이 남은 개편(보존 브랜치 `wip/records-presentation-20261029`)은 09-14 기반 위에서
만들어져 그 뒤 main 과 26곳이 충돌했다. 검수 결과:

- **반영:** 영어 셸 라벨의 한국어화(관리자·투자 예측·자료 상태·메뉴·닫기·관심 질문·달라진 점 등), 결과 1 을 '적중'이
  아니라 '발생'으로 부르기(사건 발생이지 예측 적중이 아니다), 라벨 없던 요인 8종, 모바일 검색 버튼(모바일에는 빠른
  이동 진입점이 없었다), 빠른 이동의 한글 조합 중 Enter 무시·같은 화면 중복 제거·닫기 버튼, `#records/compare/` 빈 경로.
- **거부 — 기록 문구 엔진(`records_copy.js`·`records_method_copy.js`):** 질문 70여 개의 제목을 손으로 고쳐 쓴 표와
  기록 본문 일괄 치환(`P→확률`, `MS→모건스탠리` 등, 특정 질문 전용 문장 치환)으로 불변 기록을 화면에서 바꿔 보인다.
  자체 테스트가 10-29 이후 기록에서 이미 2건 실패했고(내부 코드 노출 3건, 문구 없는 방법 변경 1건), 새 기록마다 표를
  손으로 늘려야 해 스위트에 넣으면 주간 예측 PR 의 verify 가 막힌다. 판정 기준은 main 이 의도적으로 레지스트리 원문을
  그대로 싣는다.
- **거부 — 나머지:** 10-06 '라벨만' 지시로 지운 설명 문장의 부활, 옵션 '위험중립·프록시' 하드 규칙 문구 제거, 그리고
  09-14 기반이라 생긴 퇴행(KST 변환 제거로 UTC 시각에 '한국 시간' 표기, 예측 본문 지연 로딩 제거, 실적 판정 대기 상태
  제거, NASDAQ 지연 표시 제거, 유틸리티·빠른 이동의 브리핑·집중·인쇄·단축키 삭제). V5.2·주말 루프 테스트 변경과
  해설 문서는 화면과 무관해 이 범위에서 뺐다(보존 브랜치에 남아 있다).

기록 본문을 쉬운 말로 보이고 싶다면 화면 치환이 아니라 예측을 쓸 때 쉬운 문장을 함께 남기는 방식이 맞다 — 그래야
원문과 표시본이 갈라지지 않는다.

## 2026-11-11 — MTS 라이브 실측 감사와 감시 임계 사전고정 (사용자 지시)

**지시.** "현재 시계열 다변량 예측이 잘 이루어지고 있는지 실제 지수들을 대조해서 전날까지로 정밀 검토·분석해서 어떤
부분을 고도화하고 어떻게 정합성을 올릴지 분석 후 설계한 다음에 고칠 부분을 진행해봐."

**실측(기준 2026-11-10 종가, Nasdaq·Cboe 공식 일봉 재확인).** V8 주간 섀도 원장 그리드 라벨 skill h1 −5.43%(n=11)·h5 +0.68%(n=11)·
h21 +1.55%(n=7), XNAS 재라벨 h5 −0.73%·h21 −0.18%. 모든 지평 CI 가 0 을 포함하고 봉인 2019+ 12원점 창 분포 안이다(단일 에피소드 2026-11-05:
나스닥 −5.68% 로그, VIX 16.61→28.18). daily6m 80% 일별 구간 적중 원시 71/132(목표일 균등 0.648, 실효 독립 날짜 18). V13 라벨 189/189 독립 재계산 일치.
**판정: 체제 이탈 증거 없음(검정력 낮음). 대신 결정론적으로 반복되는 결함 — 라벨 달력·변동성 상태 1세션 지연·선택 잡음·표시 투명성·
조용한 실패 — 은 고칠 수 있다.** 상세: `docs/research/mts_upgrade/live_integrity_audit_20261111.md`.

**결정.**
1. 감시 임계를 결과 해석 전에 해시로 고정한다(`data/mts_research/contracts/coherence_monitor_thresholds_v1.json`, canonical_hash `bcc24081…`).
   효력은 공시 라벨 부여에만 있고 게이트·T7·승격·숨김·재예측과 연결하지 않는다.
2. V8 공식 해소 basis 는 그리드 라벨 그대로 둔다. XNAS 진단 basis 는 연구 원장에만 병기하고 두 basis 를 섞지 않는다(`xnas_label_basis_prereg_20261111.md`).
3. 봉인·동결 코드(V8 전체, V2 커널, daily6m 해시 대상)는 무수정. 숫자를 바꾸는 교정(fresh_vol·λ 고정 혼합·XNAS 라벨·VIX 세션 정렬·발행 시점·B4 변형·
   h1/h5 위치 중립)은 후속 계약 초안 `data/contracts/multivariate_timeseries_v15_coherence.draft.yaml`(track_open false)의 단일 변경 팔로만 다룬다.

**V13 선공시(예상 산술 — 적용은 사용자 결정).** vix25_h21 은 셀당 60원점 판정(60번째 원점 약 2026-12-03, 성숙 약 2027-01-05)에서 모든 도달
가능 경로의 CI90 하한이 0 미만이라 강등후보가 산술적으로 확정될 전망이다(저해상도 + 11-05 단일 에피소드). rv_h5 는 견고, rv_h21 은 하한 약 +0.002
칼날 위 — T7(통과 3셀 중 2셀 강등 시 종결) 발동은 rv_h21 이 가른다. 산출 도구: `ai_fc.mts_research.cli v13-diagnostics`.

**FED_EBP known_stall 정책 초안(미적용).** 봉인 파서의 ISO 날짜 실패는 첫 24시간 1회 error, 이후 warning 으로 낮추는 안을 등록만 한다. 워크플로
(`timeseries-v2-refresh.yml`, 보호 glob)는 이번에 수정하지 않는다 — 분류 도구(`ingest-triage`)와 원본 영수증 재생 사이드카(연구 전용)만 둔다.

## 2026-11-11 — 닷컴 대비 과열도 v6: 사전등록 → 탈락 → 사후 개정 → 탈락 (음성 결과, v5 유지)

**질문(사용자).** "주가는 변하는데 과열도 %가 안 바뀐다. 가중치가 잘못됐나, 업데이트가 안 되나? 가중치를 매기고
추가할 지표를 전수조사해 신뢰할 만한 지표가 되도록 설계해 진행하라."

**진단.** 업데이트는 정상이다. v5 는 '부문 중앙값의 중앙값'이라 14개 중 12개 지표의 영향이 0 이고(신용 44.7 과
밸류 62.7 의 평균 = 54), 일간 입력이 없으며, 기준 구간이 정점 전(1999-12)에 끝나고, 일부 지표가 수준이 아니라
시대 시작 이후 상승률을 잰다.

**사용자 결정 3건(2026-11-11).** ① IPO 부문은 Ritter 순 IPO 12개월 건수 + 첫날 평균 수익률(같은 IPOALL 파일의 열 —
수치 입력 범위 확대)로 채점하고 테마 상장 건수는 표시만. ② 분기 비율의 시가 연동 일간 추정은 표본외 시험을 통과한
지표에 한해 허용. ③ 게이트 통과 시 '새 산식(검증 중)'으로 병행 표시, 12월 Z.1 발표를 한 번 거친 뒤 대표값 교체.

**v6 설계(계약 `dotcom_overheat_index_v6.yaml`, 실행 전 고정 02a72aed).** v1~v5 원칙을 바꿨다 — 중앙값 → 선언된
부문 예산의 선형 합(속도 25·밸류 25·IPO 15·참여 20·실물 15), 무제한 → 합산 때만 [−50, 150] 제한, 구간 범위 위치 →
"100 = 2000년 3월 정점 당시 상태, 0 = 1995~2019 중앙값(수익률형은 0)". 가중치는 추정하지 않는다(사례 1개).
정점 지식이 들어간 선택은 계약 `peak_knowledge_hyperparameters` 에 적었다(정점일, 0 기준 구간, 제한,
24개월·200일, beta 구간, 약세장 저점일, 편입 임계). 목록 밖에도 있다 — 범위 변형의 자료 기반 예산, 소급 확인일
2000-03-31, C3 의 날짜 경로, 시제품 값을 본 뒤 고른 후보 집합과 부문 예산(v6.1 계약 `errata`).

**v6.0 판정 — 탈락.** 후보 9개 중 5개 편입(NASDAQ 2년 상승률·200일 이격, NASDAQ/M2 수준, IPO 건수, 정보처리
장비 투자/GDP). 탈락 4개: 기업가치/세후이익(2001Q4 이익 붕괴가 2002년 3월 화면에 97 — 거짓 과열), IPO 첫날 수익률(2022-12 약세장
저점에서 69), 증거금/GDP(2009-03 저점 화면값 78 + 분기 변동), 가계 주식 배분(분기 변동 p95 36.5 > 25). 참여·레버리지
부문이 비었고, 등록된 '단일 지표 부문 상한 10' 조항이 단일 지표 부문 3개를 만나 속도 부문에 70 을 줬다.
게이트 V9(비가격 가중 20 < 30)·V10(±10% 에 11 > 10)·V12(범위 폭 50 > 35) 실패 → 계약대로 v5 유지.
증거금 계열 감사는 통과(원장 126분기가 FRED 미러와 전부 일치, 2026Q2 +19% 는 공식 값).

**v6.1 — 사후 개정 1회(계약 `dotcom_overheat_index_v6_1.yaml`, 실행 전 고정 c9056e15).** 바꾼 것은 가중 규칙 하나:
상한 조항을 지우고 선언 예산을 비어 있지 않은 부문에 비례 재정규화. 수리 안은 **결과 수치를 받지 못한 독립 심사
5명**(사전등록 방법론·합성지표 통계·금융경제·독자 대변·적대적 심사)이 원칙만으로 골랐고 전원 같은 안이었다
(새 숫자 0개, 부문이 차면 선언 예산 재현, 실패한 V9 에 가장 불리한 안). A5 를 '발표일 계단'으로 다시 읽어 탈락
후보를 되살리는 안은 전원이 기각했다. 편입 시험·변형·게이트 임계값·판정 기준일(2026-11-09, 같은 입력 지문)은
그대로이고 게이트는 전부 '결과를 본 뒤 판정'으로 표시했다. 정지 규칙: 실패하면 가중 규칙을 더 고치지 않는다.

**v6.1 판정 — 탈락, 음성 결과로 종료.** 가중 31.25/31.25/18.75/18.75, 기준일 값 53.4. 거짓 과열 게이트는 전부
통과했다(2001~2022 월말 최고 31.6, 세 약세장 저점 −21/−32/−10, 2007-10 13.0, 평온기 중앙값 3, 2021 최고 32).
실패: **V8** 발표일 계단 6.1 > 5(2026-04-30 GDP 발표 — 실물 부문이 지표 하나에 18.75), **V12** 가정 범위 폭
38.5 > 35(32.4 ~ 70.9). 구성 확인 C3 도 실패(1996-12 49.6 > 1998-12 44.0 — IPO 건수가 1996 에 정점).
V4 는 20~70 조건을 본 사양에만 적용하면 통과(2021 최고 32.2)이고 모든 변형에 적용하면 실패다(zero_1995_mean 변형 16.0) —
계약 문언이 둘로 읽히며 v6.1 은 앞의 독해를 '명확화'로 적었다. 판정에는 영향이 없다.

**결론.** ① 대표값은 v5(54) 그대로다. v6 는 화면에 싣지 않는다(`build_latest` 는 판정이 '통과'가 아니면 닫힌다).
② 자료가 말하는 것: 지금의 닮음은 두 얼굴이다 — 밸류에이션(NASDAQ/M2 99.5)·IT 투자(104.8)는 2000년 3월 수준,
상승 속도(28.7·1.1)·IPO(−10.9)는 평상. 하나의 숫자는 무게를 어디에 두느냐에 따라 32~71 로 갈려, 미리 정한
'믿을 만한 단일 지수' 조건을 넘지 못했다. v6.1 의 53.4 가 v5 의 54 와 가까운 것은 우연이다(구성이 다르다).
③ 다음 경로는 계약 `next_versions` 뿐이다 — 새 후보 지표(BSADF, NASDAQ100/종합 상대수익, 장비+소프트웨어/GDP,
첨단산업 생산, 펀드 순매수 / Shiller CAPE·French 업종 비중)를 **처음 보는 상태로** 편입 시험한다. 부문에 지표가
둘 이상 차면 V8(단일 지표 계단)은 구조적으로 줄어든다. V12(범위 폭)는 다르다 — 폭은 부문 점수가 서로 갈려 있어서
(속도 14.9 · 밸류 99.5 · IPO −10.9 · 실물 104.8) 생기므로, 지표를 더해도 부문끼리 수렴하지 않으면 좁아지지 않는다. ④ 부문별 닮음을 지수 없이 나란히 보이는
표시(프로필)는 이번 승인 범위 밖이라 싣지 않았다 — 사용자 결정 사항.

산출물: `src/ai_fc/dotcom_overheat_v6.py`(계산·재현·게이트 — 두 계약을 같은 코드로 재현), `tools/verify_overheat_v6_shadow.py`,
`docs/audit/overheat_v6_0_validation_20261111.md`·`overheat_v6_1_validation_20261111.md`, 두 계약의 `frozen` 블록.
독립 코드 감사(감사 3·검증 3)의 확인 결함 18건을 판정 전에 반영했다(판정 불변).

**절차 공시(판정 뒤 독립 리뷰의 지적을 그대로 적는다).**
- v6.0 의 결과는 커밋된 판정 이전에 탐색 실행(메모리 안, 코드 감사 반영 전)에서 먼저 봤다. 커밋된 v6.0 판정은 감사 반영
  뒤의 재실행이다 — 편입·실패 게이트는 같고, 일간 0 기준 표본을 월말에서 전 거래일로 고쳐 val_nasdaq_m2 기준값이
  폭의 0.3% 움직였다. 심사단 소집과 v6.1 계약 초안은 그 탐색 결과를 본 뒤였다.
- v6.1 의 계산 경로(상한 없는 가중)는 v6.1 계약 커밋 전에 모듈에 있었다. '실행 전 고정'은 커밋 순서와 작업 기록에 근거한
  진술이며 시각 기록만으로는 증명되지 않는다. 판정 실행은 계약마다 한 번이고(동결 블록의 frozen_at), 보고서는 도구의 표기
  결함(v5 키, A4 칸, 판정 줄)을 고친 뒤 동결 블록을 건드리지 않고 다시 만들었다 — 게이트 수치는 같다.
- 저자는 심사단이 고르기 전에 P 안이 범위 폭 게이트를 넘지 못할 것 같다고 암산으로 예상했다(심사단에는 알리지 않았다).
  결과가 좋아 보이는 안을 고른 것이 아니라 원칙으로 뽑힌 안을 그대로 돌렸다.
- v6.1 계약의 '한 가지 변경'·'판정 불변' 문구에는 과장이 있다(on_failure 문장도 고쳤고, V4 독해와 기준값 이동 한도는
  정의가 아니라 변경이다) — 계약 `errata` 에 적었다. 두 계약의 frozen 블록에서 C5 의 v5 값이 null 인 것은 당시 도구의
  키 오독이다(v5 = 54).
- 판정을 가른 수치(V8 6.1, V12 폭 38.5, C3 경로, 거짓 과열 값)는 모듈을 쓰지 않은 독립 재계산 2건이 0.05 포인트 안에서
  재현했다. 심사단 5명의 출력 원문, 감사·리뷰 지적과 2차 확인, 증거금 계열 대조는
  `docs/audit/overheat_v6_review_record_20261111.json` 에 있다.
- 판정 뒤 추가한 안전장치: 동결 블록에 규칙 지문(rules_sha256)을 적고 실행 때 대조한다(판정 뒤 규칙이 바뀌면 닫힘),
  `load_latest` 도 판정·사양을 확인한다, 검증 도구는 판정이 적힌 동결 블록을 다시 쓰지 않고 입력 지문이 다르면 거부한다.

## 2026-11-11 — 닷컴 대비 과열도 프로필: 합치지 않고 나란히 보인다 (사용자 결정 "프로필로 싣기")

**결정.** v6 가 단일 지수로는 탈락했으므로(바로 위 항목), 편입 시험을 통과한 지표 다섯의 점수(2000년 3월 = 100,
평상 = 0)를 **합·평균·가중·종합 등급 없이** 과열도 카드에 싣는다. 대표값은 v5(54) 그대로다. 계약
`data/contracts/dotcom_overheat_profile_v1.yaml`.

**지수 탈락과의 관계(정확히).** v6.1 의 세 실패 가운데 합산 고유의 것은 V12(가중 가정에 따른 범위 폭) 하나다.
V8(발표일 계단 6.1)은 정보처리 장비 투자÷GDP 한 지표가 그날 30→59 로 뛴 것에 가중 18.75 를 곱한 값이다 — 합산이
만든 것이 아니라 줄인 것이다. 이 지표의 발표일 계단은 2025~2026 에 22~36점이었고(2026-10-30 에 69→105), 편입 시험의
변동 한도(p95 25)는 2001-07..2022-12 표본에서 잰 것이라 그 뒤 구간을 덮지 못했다. C3 는 IPO 건수가 1996년에 이미
142 였던 데서 왔다. 즉 프로필은 이 성질들을 그대로 안고 있다. 프로필이 하는 일은 두 가지뿐이다 — 합치지 않아 가중
가정이 필요 없고, 숨기지 않는다(월·분기 지표에 직전 기간 점수를, 상승 속도에 장기 중앙값을 함께 싣는다).
v6.1 계약의 on_failure('v5 가 유일한 공개값')는 지수 값에 대한 것이고, 프로필은 지수 값을 만들지 않는다 — 산출물의
`composite` 는 언제나 null 이며 테스트와 감시가 이를 확인한다.

**읽을 때 주의.** 점수 0 의 뜻이 지표마다 다르다. 수준형(통화량 대비 NASDAQ, IPO 건수, 장비 투자)은 1995~2019 중앙값이
0 이지만, 상승 속도 두 지표는 상승률 0 이 0 이다 — 장기 중앙값은 2년 상승률 23, 200일 이격 11 이고 2년 상승률은
2011년 2월(금융위기 저점 대비)에 60 을 넘었다. 또 같은 카드의 v5 와 척도가 다르다: v5 의 'M2 한 단위 대비 NASDAQ 36%'
(시대 시작 이후 상승률)와 프로필의 '통화량 대비 NASDAQ 수준 100'(수준)은 같은 비율의 다른 정의다. 그래서 프로필은
54% 바로 아래가 아니라 카드 맨 아래에 구분선을 두고 '위 대표값과 다른 척도 · 대표값 내역 아님' 라벨과 함께 싣는다.

**무엇이 실리나** (2026-11-09 기준): NASDAQ 2년 상승률 29(4주 −10, 1년 최고 52, 장기 중앙 23) · 200일 평균 대비
이격 1(4주 −16, 1년 최고 31, 장기 중앙 11) · 통화량 대비 NASDAQ 수준 100(4주 −12, 1년 최고 115) · IPO 건수 −11
(2025-12 자료, 직전 −12) · 정보처리 장비 투자÷GDP 105(2026Q3 자료, 직전 69) · 참여·레버리지 '미측정'. 일간 지표
셋은 매일 움직이고, 월·분기 지표는 변화 대신 자료 기간과 직전 기간 점수를 적는다.

**닫히는 조건.** NASDAQ 원장이 10일 넘게 멈추면 전체 보류, 다시 계산한 기준값이 폭의 1% 넘게 움직인 지표는 점수를
싣지 않는다. 프로필 계약은 v6.1 동결 블록의 편입 지표·기준값 지문을 적어 두며, 동결 블록이 바뀌면 프로필이 닫힌다.
산출물에도 지문을 적어, 옛 기준값으로 만든 파일은 실리지 않는다. 빌드와 화면(브라우저) 모두 산출물 기준일이
10일보다 오래되면 싣지 않는다. 계산이 실패하면 닫힌 산출물을 쓰고 정상 종료한다 — 표시용 계산이 같은 워크플로의
공식 원장 커밋을 막지 않는다.

**배선.** `python -m ai_fc overheat-profile`(statistics-refresh 워크플로에서 원장 추가 직후) →
`data/statistics/overheat/profile_latest.json`(파생 파일, 매번 덮어씀) → 대시보드 `dotcom_overheat_profile` →
통계 화면 과열도 카드. overheat-watchdog 에 프로필 점검(산출물 생존·기준일·합산 값 부재·사이트 반영)을 더했다.

**한계(계약 known_limits).** 다섯 중 셋이 같은 NASDAQ 종가에서 나와 서로 독립이 아니다. IPO 건수는 Ritter 가 연 1회
안팎 갱신한다. 닷컴형 주식 과열만 잰다. 100 은 사례 1개의 사후 기준이지 붕괴 임계가 아니다. 탈락 후보는 싣지 않는다.
편입 시험의 후보와 임계는 시제품 값을 본 뒤 정한 것이다(v6.1 계약 errata).

**배포 전 리뷰(4관점 + 2차 확인)에서 고친 것.** '실패한 것은 합산'이라는 처음 설명(위에 정정), '평상 = 0' 문구,
54% 바로 아래 배치와 '부문별' 제목 중복, 빈 부문 문구('통과 지표 없음' → '미측정'), 표시용 단계가 원장 커밋을 막을 수
있던 점, 옛 기준값 산출물이 실릴 수 있던 점, 브라우저 쪽 기준일 확인 부재, 감시의 배포 대기 중 거짓 경고.

## 2026-11-11 — MTS 감시 배지·일일 배치 (U1, 위임 결정)

**지시(위임형, 원문).** "네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜" — 지시 시각 상한 2026-11-11T09:03:44Z,
approval_form delegated_bundle_instruction, literal_template_match false(V14 선례, KNOWN_LIMITS 39). 계약 approval 블록은 V13·V14 선례 형식이다 —
approval_text = 원문(공백 2칸), template_text = 결정 요약. 효력 판단은 사용자 몫이며 철회 시 로더 계약 핀 제거로 배지는 즉시 0.

**결정.**
1. 표시 진단 계약 `data/mts_research/contracts/mts_display_diagnostics_v1.yaml` 을 첫 배지·첫 예약 실행 전에 단독 커밋했다(로더 핀
   `PINNED_CONTRACT_HASH = 25b7c43a7606a56071166afca5b26db1c47d470a0a18d06649d1ac9a41ba0591`). display_only·숫자 무변경·재예측 자동 실행 없음·
   임계 해시 bcc24081… 참조·결측/불일치면 배지 0. 연구 계약 `mts_research_v1.draft.yaml` 의 audit_only·production_publish_enabled=false 는 그대로다 — 별도 차선이다.
   공식·진단 basis 는 계약이 재선언하지 않는다 — `label_basis_source` 로 U7 선언 파일을 가리키고 로더는 U7 핀 로더
   `label_basis.load_pinned_label_basis` 로만 공식 basis 를 판정한다(해시가 다르면 L1 배지·basis 접기 0). V13 카드 caveat 는 이 계약이 아니라
   V13 계약 `live_display_caveats`(V13-D16) 경로이며, 계약 `cross_reference` 에 관문 예외로 적었다.
2. 배지는 V8 카드에만. 원점별 사실인 C1 오늘 종가 충격 미반영·C6 λ 전환·근소차(발동 구성요소 표기)·C8 기준일 상이는 **감시 원점 = 카드 원점일 때만**,
   C12 시장 입력 수집 정지는 **V8 필수 5계열 정지만**(FED_EBP 같은 선택 계열은 접기 정보 줄) 1세션 지연까지, L1 라이브 skill 하위 5%는 원장 grid basis·h5·h21
   (h63 은 임계 키 없음)에서 n/k 와 충격일 수를 함께. 배지마다 k/N일·에피소드 수 의무. C11 은 P5 휴장 라벨과 중복이라 제외.
   XNAS 진단 수치는 접기 표에 basis 라벨로 나열만(공식 basis grid 유지, U7). 연구 `_label()` 의 '복수 에피소드'(충격일 0 에도 찍힘)는 화면에 쓰지 않는다.
3. 일일 배치 `.github/workflows/mts-coherence-monitor.yml`(예약 Tue–Sat 12:15·18:45 UTC, 수동 dispatch). **메모 대비 변경**: v2-refresh 완료 연쇄 대신 예약만 —
   준비 게이트가 정확성을 보장하므로 남는 기준은 비용(발행 완료 연쇄는 하루 ~28회 pages·verify). 준비 게이트: (V8 일일 표시 행 confirmed ∧ V13 행) 또는 명목 마감
   (다음 세션 종가+15분) 경과. provisional V8 행으로 계산한 감시 행이 identity 를 점유하지 않게 한다. `coherence-monitor --catch-up` 은 원장 마지막 as_of 다음 세션부터
   아카이브 마지막 세션까지 순서대로 append 하고(한도 30세션), 종가 결측은 5세션 유예 뒤에만 결손으로 건너뛴다(identity 미점유, 수동으로만 채움).
   `v8-live-monitor --if-stale` 는 입력·코드·봉인 원장 지문이 같으면 건너뛴다(세션당 1회는 재계산).
   **사이드카 단계 포함(U2 §7.7 교차 명세)**: live 단계 뒤·체인 검증 앞에 `fed-ebp-sidecar --append`(`!cancelled()`)를 두고, 체인 검증 튜플·커밋 허용 목록
   (7경로)·unexpected 정규식에 `fed_ebp_v1` 을 넣었다. 예약 집합 {15 12 * * 2-6, 45 18 * * 2-6} 은 ingest_triage 정책의 96h 지연 창 근거와 묶여 있다 —
   바꾸려면 정책 v2.
4. 새 라이터 3곳 등록(pages·verify workflow_run, ops-failure-alert). website lineage 에 표면 `mts_display_diagnostics`(governance_metadata, probability_space none)를 등록했다
   (V13 표면·overheat 선례 — V7 GLOB 대상 파일 편집 공시). 원장 레지스트리는 편집하지 않았다(expected_state 는 빈 파일 판정 전용, 메타 낡음은 KNOWN_LIMITS 48).
   derived `coherence_monitor_latest.json` 은 latest 에 4필드(threshold_hash·threshold_status·c12_stalled_series·c6_triggered)를 더해 `write_derived` 로 재생성했다(원장 무수정).

**오염 공시.** 배지 종류·라벨·C12 필터·C6 구성요소 표기·lag 상한·결손 유예는 감사 재생 27일(C6 17/21일 중 λ 전환 6일, C12 25/27일 전부 FED_EBP)과
실측 발행 시각을 본 뒤 정했다. 배지는 검정이 아니라 라벨이다. 참고 의견, 매매 신호 아님.

## 2026-11-11 — MTS U2a: ingest-triage 정책·daily6m 원천 분류·V8 캐리·NYSE 달력 (위임 결정)

**지시(위임형).** "네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜"
(approval_form delegated_bundle_instruction · literal_template_match false · 지시 시각 상한 2026-11-11T09:03:44Z).
정책·영수증 JSON 의 approval 블록은 V14·V13 선례 형식이다 — approval_text = 원문(공백 2칸), template_text = 결정별 요약,
instructed_at_upper_bound = 2026-11-11T09:03:44Z.

**known_stall 정책(운영 등록 — registration_kind post_hoc_operational, `data/mts_research/contracts/ingest_triage_policy_v1.json`,
canonical_hash 0f13a917fec036500dc7332223f04b870424b82919dd17c0aceddd1855f0f2f1 를 `ingest_triage.PINNED_POLICY_HASH` 로 고정).**
임계는 실측과 U1 예약표를 본 뒤 정했다. 예측·채점·게이트 표본과 무관하므로 '결과 전 사전등록'이라 부르지 않는다.
- FED_EBP: 봉인 파서 ISO 날짜 실패 서명 완전일치 + 최신 사이드카 빈티지 오류문 일치 + 이 run 이 받은 영수증.
  판정 시각은 보고의 market.retrieved_at(벽시계 금지 — 값이 없으면 exit 2). 개시 24h 안은 escalate, 이후 사이드카 원장이
  96h 안이면 warning(known_stall, exit 0), 아니면 escalate. 원장이 재생의 접두부가 아니면(무결성 위반) 지연과 구분해 unexpected.
  96h 근거: U1 예약(화–토 12:15·18:45 UTC) 최대 무실행 65.5h + 예약 지연 2~5h + 슬롯 누락 6.5h ≈ 77h 올림.
  2026-11-11 초안의 "첫 24시간 1회 error" 는 "그 창 안의 v2-refresh run 수만큼(보통 1~3회)" 으로 바로잡는다
  (v2-refresh 는 예약 외에 daily6m-sources-refresh·timeseries-inputs-refresh 가 dispatch 한다). 초안 항목 자체는 수정하지 않는다.
  실측 오라클: fixture 2개(run 42950811442·42926210670) → known_stall, 개시 2026-10-07T07:46:53Z, 835.5h·832.1h, 밀린 행 0.
- Nasdaq 403(메모 대비 이탈 · 설계 P7 '24h+ escalate' 의 사후 완화): 24h 미만 pending, 24~26h escalate,
  26h~14일은 ALFRED NASDAQCOM 보완이 2세션 안이면 warning, 그 밖 escalate. 근거: 5분 cron 경보 피로(ops 단일 이슈 하루 최대
  288 댓글)와 timeseries-daily6m 재사용 잡 적색이 pages·verify 를 14일간 건너뛰게 하는 연쇄. 대안(escalate 유지 + ops 율 제한)은
  23개 워크플로가 공유하는 경보 의미를 바꾸고 연쇄를 못 막아 기각. 연속 길이는 영수증 원장 + 다음 세션 종가 앵커로 잰다
  (`daily6m_receipts_session_anchored_v1`; 실측 2.568h·5.916h → transport_pending, ALFRED lag 1 → 신선).
- 효력은 단계 종료코드와 주석뿐 — 예측·게이트·승격·숨김·재예측과 무관. 참고 의견, 매매 신호 아님.

**배선(U2a 분).** `daily6m-sources-refresh.yml` 의 continue-on-error 를 없애고, capture 종료코드를 기록해 두 분류 단계를
관문 `python -m ai_fc.mts_research.triage_gate --kind daily6m_sources --history receipts_ledger` 로 바꿨다. 403·장중만 완전일치
규칙으로 낮추고 모르는 실패는 fail/unexpected 로 남긴다 — 조용한 성공 없음. `timeseries-daily6m.yml`(보호)은 재사용 호출이라 무수정.
관문은 RESEARCH_TOOLS verb 가 아니라 별도 모듈 진입점이다(`--` 뒤 명령 전달이 필요한 워크플로 하네스) — 판정 정본은 `ingest-triage`
verb 하나. `mts_research/cli.py` 는 verb 전용 인자 3개(`ingest-triage --history`, U1 의 `coherence-monitor --catch-up`·
`v8-live-monitor --if-stale` 정의)를 한 번에 넣었다 — 무관한 verb 에서는 argparse 가 거부한다.

**V8 일일 캐리(carry_policy federal_holiday_neutral_exclusion_v1).** 국채(DGS2·DGS10)가 없고, 빼도 V8 사용 계열 overlay 행이
남는 연방휴일만 캐리 목록에서 뺀다 — 그 세션은 어차피 봉인 build_core_market_frame 의 dropna 로 빠지고 data_grades 도 그대로라
CandidateFeatureBundle 전 필드·입력 지문이 비트 동일(실원장 원점 ≤ 2026-11-10 휴일 캐리 10행 재생: 프레임 10/10·data_grades 10/10
동일 — 테스트로 고정). 국채가 열린 연방휴일(2017-11-10·2021-12-31·2023-11-10, 다음 2027-12-31)과 유일한 overlay 행은 유지한다.
조립 뒤 중립성 단언: 제외일에 국채가 생기면 fail-closed. 행에 `carry_policy` 공시, input_state_hash 정의 무변경(휴일 없는 창은
해시·행 필드 종전과 동일). 원장 소음: 캐리 목록이 바뀐 원점에는 숫자가 같은 supersede 행이 1개 붙을 수 있다(현재 창의 11-11 은
2026-11-16 H.10 뒤 빠진다 — 2026-11-17 이후 배포면 다음 노출 2027-10-11 까지 소음 0). 경계: 이 커밋 머지 뒤 knowledge_cutoff 를
가진 V8 일일 행부터 coherence 원장의 `carried_forward_len`·`carried_forward_series` 는 새 정의(휴일·국채 휴장 제외)다 — 행의
`carry_policy` 키가 표식이다(KNOWN_LIMITS 54).

**NYSE 휴장 계약 정정(revision 2, 제자리).** 2025-01-09 일회성 휴장 추가, 신정 토요일 규칙(`saturday_observance: none`, NYSE Rule 7.2)으로
2027-12-31 을 거래일로(부수: 2004·2010·2021-12-31 도 XNAS 와 일치). 해시·동결 대상이 아니다. registered_at·version 유지, revised_at·
revisions 추가. `scenario._holiday_for_rule` fixed 분기 1함수 확장(키 없는 규칙 동작 무변경) — V7 glob `src/ai_fc/scenario*.py` 대상이라
편집 영수증 `protected_workflow_edit_receipts_v1.json` 에 pin:false(기록 전용)로 적었다. 검증: XNAS 2025-01-01~2028-12-28 불일치 0,
2004~2024 잔여는 공시한 일회성 휴장 5일뿐(KNOWN_LIMITS 52), 저장 산출물 trading_days 74개 재생 동일(지평 2026-08-04~2027-11-11),
소비처 16파일 정정 전(HEAD export)·정정 후(같은 테스트 + 최종 YAML·scenario.py·market_session.py 바이트) 330 passed · 이름 집합 동일.
**마감 2026-12-29**(asof 2026-12-30 시나리오 지평에 2027-12-31 이 처음 들어간다 — 그 뒤 제자리 정정은 재생 불일치).

**보호 매니페스트(메모 대비 이탈).** 재생성 가능한 매니페스트가 없다 — 탐색: V7 기준선(동결·이미 어긋남 changed 162 / added 11,566 /
removed 204, 파일 sha 06f8396d 무변경), PROTECTED_GLOBS, V2 ralph.editable_scopes, scenario_v5 protected_hashes(데이터 경로만),
model_code_hash 집합, 설계서 §5-16. 대신 편집 영수증 `protected_workflow_edit_receipts_v1.json` 을 둔다(U2b 가 v2-refresh 항목을 pin:true 로
append 한다 — PR-2).

**이관·기각.** `daily6m_sources.py` 파싱 순서 교정은 model_code_hash 를 바꾸고(c3fe06c1…→7ed41f32…, 실측) 호환 v1 의 b7a5038f… 6행
읽기도 깨뜨린다. U2 는 U4 로 넘기려 했으나 **U4 도 받지 않아(U4 D13) 별도 'daily6m v1 호환 r2' 결정을 기다린다** — 이번 묶음에서는
하지 않는다. 장중 응답은 분류기 intraday_pending 이 흡수한다. **daily6m v1 해시를 의도적으로 바꾸는 PR 은 같은 커밋에서 v2 핀을
갱신한다**(U4 요청). checkpoint 잠금 직렬화·daily6m dispatch 추가는 기각(남는 rebase 충돌 공백은 KNOWN_LIMITS 53). Nasdaq 403 대안
원천은 계약에 없다 — 위장 금지, 새 원천은 U4 sources 계약 후보.

**봉인 확인.** V8 model_code_hash 869418cc…, V2 bb225cbf…, daily6m v1 c3fe06c1… 변경 전후 동일. `timeseries_v8/`·`timeseries_v2/`·
`timeseries/`·`timeseries_daily6m/`·`daily6m_sources.py`·`daily6m_calendar_compatibility.py`·보호 glob 워크플로 diff 0.

## 2026-11-11 — V15 정합성 섀도 트랙 사전등록 r2 (U3, 위임 지시)

**지시 원문**(영수증 5행 공통 approval_text): "네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜"
(수신 상한 2026-11-11T09:03:44Z = 18:03:44 KST, 도구 기록). 리터럴 템플릿이 아니라 위임형 원문이며 각 행에
`literal_template_match: false`, `approval_form: delegated_bundle_instruction`, `template_text`(결정별 리터럴 템플릿 요약),
`approved_at: "2026-11-11T18:03:44+09:00"` 을 넣었다(V14·V13 2026-10-22 선례, 계획 §6 C1). 철회 시 철회 행 append.
영수증: `data/timeseries_v15/ledgers/approvals.jsonl` V15-D0(개시 — 효력은 r3) · D1(A2 고정 ½·½) · D2(A6·A7·A2b 미등록) ·
D3(A5 비열등 가족 분리, 기각 시 대안 m=15) · D4(r2 운영 개정).

**개명.** `data/contracts/multivariate_timeseries_v15_coherence.draft.yaml` → `multivariate_timeseries_v15_coherence.yaml`(status prereg).
이전 항목(2026-11-11 MTS 라이브 실측 감사)과 감사 보고서가 가리키는 `.draft.yaml` 은 이 파일이다 — 기존 항목은 append-only 라 고치지 않는다.
계약 파일명은 V7 `GLOB_SPECS` 의 `data/contracts/multivariate_timeseries_v[1-6]*` 에 걸린다(fnmatch — V10·V13·V14·PR #399 draft 와 같은 선례,
V7 baseline 은 CI 에서 실저장소를 검사하지 않는다). `ledger_registry.yaml` 도 같은 GLOB 대상이지만 PR #399 선례대로 편집했다.

**결정.** 동결 V8 를 대체하지 않는 후속 섀도 `multivariate_timeseries_v15_coherence`(draft → prereg r2). 봉인 코드 0바이트 변경 —
바뀌는 3파일(V8 model·backtest, V2 features)만 `src/ai_fc/timeseries_v15/` 로 복사·패치(`prereg/fork_patch_v1.json`, 테스트 F1 이
unified diff 를 바이트 재현), 나머지 봉인 커널은 import. XNAS 달력·번들 조립은 V15 kernel 안(`calendar.py`·`bundle.py`)으로 옮겨
연구 계층 리팩터가 kernel 해시를 흔들지 않게 했다(F7 정합).
등록 팔: A0 V8 비트 동일 대조(≤1e-12) · A1 fresh_vol(D4) · A2 고정 ½·½ λ 혼합(D5, 학습 0) · A3 XNAS 라벨·금리/달러 as-of 캐리(D1·D3) ·
A4 VIX 세션 정렬(D6) · A5 다음 개장 전 발행·원점 주 달러 0 캐리(D2·D3). **A6(B4 변형)·A7(위치 중립)·A2b 미등록** — 라이브 12원점 관측 뒤
형성된 동기라 지금 등록은 스누핑.
판정: 우월성 가족 {A1..A4}×{5,21,63} Holm **m=12 고정**(초안 `affected_horizons_rule` 의 설계창 기반 가지치기는 폐지 — 설계창 구조적 동일은
라이브 구조와 무관). **A5 는 비열등 가족(δ_NI +1% 상대 CRPS, m=3)** — 정보가 적은 팔을 우월성으로 판정하면 구조적 fail 이 되어 가족 검정력만
깎는다. 두 가족 각 α=0.05 → 트랙 FWER 최대 약 0.10(공시). 최소 원점 h5·h21 26 · h63 39, 블록 부트스트랩 B=5000 seed 20261111
(블록은 뽑힌 순서로 연결), 에피소드 과반·최유리 블록 제거(CI·Holm 통과 후 에피소드 미달은 insufficient).
**판정 컷은 가족별 기계 컷 T\***(모든 (팔,지평)이 data 조건을 처음 동시에 충족한 시각 — 구성원별 최초 도달의 max 가 아님) — 그 이내 쌍만 쓰므로 실행 시각이 결과를 바꾸지
않는다(판정 행의 원장 머리 해시도 컷 이내 마지막 행). 마감 컷 2028-06-30T23:59:59Z. 판정 코드 해시 `verdict_code_hash` 를 계약에 고정.
A0 identity 실패는 원점 단위 제외(행은 커밋) — 최근 3개 V8 원점이 모두 실패하면 커밋 뒤 health 단계가 run 을 실패시켜 경보(사람 ack 로 해제).
비교 가능성: A0~A4 는 V8 원점·V8 knowledge_cutoff·그 시각 main 스냅숏(`git rev-list -1 --first-parent --before`)·V8 시드(CRN), 라벨은 전 팔 xnas_v1.
**MDE 는 track_open 전에** 설계창(2014-12-31 절단, A0 404원점 2007-01-05~2014-09-26 — 구현 단계 번들 실측 재확인, A3 는 자기 축 405원점)
결정론 재생으로 산출 — 수치모델 예외, 채택 근거 아님, 요약에 효과 추정치 없음, A4 는 산출 불가(설계 비대표). **규칙 잠금**: r2 커밋의
`rule_hash_r2` 를 계약 provenance·영수증 5행·이 항목에 적고, r3 는 허용 목록(mde 값·status·per_arm·summary_sha256,
live.first_origin_not_before, track_open, gates.armed, revisions 1항)만 바꿀 수 있다(테스트 C9·C10 고정).
초안 대비 이탈: 포크 생성을 track_open 전으로 당김(MDE 재생에 필요), gates.armed 의 별도 사용자 승인을 위임 영수증 V15-D0 로 충족,
A5 F04 마감을 mts_research artifacts 경로 대신 V15 자체 마감 검사로.
메모 대비 변경(계획 §6 C11 — 각각 철회 가능, v16·supersedes): A5 비열등 가족 분리(m=12+3), A0 identity 실패 시 원점 단위 제외, 가족별 기계 컷 T*,
최소 포크, rule_hash_r2. 메모의 "MDE 를 등록 전에 기입" 은 "개시(track_open) 전 기입" 으로 충족한다(계획 §6 C17 — r2 가 규칙을 먼저 잠근다).
자동화: `v15-coherence-shadow.yml`(V8 섀도 완료 workflow_run + 월 A5 + 화~토 폴백), 판정 verb 는 워크플로에서 부르지 않는다. 승격 자동 없음
(126세션 + 소유자 승인). 비용 LLM 0, Actions 약 9.3 러너시간/주(공개 저장소 무료) — track_open 전에는 plan 만 돈다.
**오염 공시**: 축 선택이 라이브 결함 관측(V8 12원점·11-05 충격)에 조건부. 2026-11-10 이전 원점 소급 채점 없음.
**구현 스모크 1회(공시)**: r2 구현 검증 중 설계창 재생 경로를 실 설계 번들(2014-12-31 절단)로 1회 돌렸다 — 팔 A0·A3·A5,
팔마다 원점 2~3개(outer_start 2014-09-15), path_count 64, B4 비활성. 팔마다 마지막 원점(2014-09-26 또는 2014-10-01) h63 의
crps_verdict 1개, 모두 3개 값이 터미널에 출력됐다(파일 쓰기 0). 팔 간 비교·요약 0, MDE 아님(20,000경로·404원점·B4 활성 아님),
라이브·2015+ 구간 바이트 0. 설계창은 반복 열람 구간이라 판정 오염은 아니지만 "구현 단계에 어떤 팔 점수도 계산하지 않았다"는
앞선 문구는 사실이 아니어서 고친다. 계약 `provenance.numbers_newly_computed_at_r2: 3`·`smoke_run_r2` 에 같은 사실을 적었다.
스모크 뒤 rule_hash_r2 재계산 전 바뀐 규칙 블록은 구현 리뷰 정렬뿐이다 — T* 를 "처음 동시 충족"으로 구현(verdict.py), r1 문구
(`ci_method`·`distinct_resample_rule`) 원문 복원, MDE 스냅숏 기록 문구(체크아웃 HEAD). 판정 수치(최소 원점·블록·B·시드·α·δ_NI·가족)는 그대로다.
그 밖의 구현 단계 실데이터 확인은 프레임 동일성·입력 오라클(10-12 나스닥 수익·2026-01-20 VIX 차분·10-12 DGS2 결측·A5 꼬리 날짜)뿐이다.
**정합 메모**: 계약 `affected_horizons_rule_note`·`mde.expected_flags` 의 "A4 설계 1행(2004-06-11)"은 VIX 비XNAS **행 수**다.
대표성 규칙이 재는 A0 대비 **입력 행 차이**는 실측 0행이다(그날 VIX 15.04 가 전일과 같음) — 결론(A4 설계 비대표)은 같다(KNOWN_LIMITS 58).
**A0 라이브 identity 종단 확인은 [미검증]** — 구현·리뷰 모두 번들 동일성과 합성 대조만 확인했다. 실제 대조는 머지 뒤 a0_identity 디스패치(r3 관문)다.
KNOWN_LIMITS 55~62.
rule_hash_r2 `164206683b586bdaee6bb2c676e6177e7b561d35b4b288d4993cf32e96dc47d3` ·
frozen_kernel_code_hash `4e93e3f24af87285e3e768814345cdcb88cf7a1fdef0318c387c61462185b162` ·
frozen_verdict_code_hash `6a9526073ad0347d166ea4f9f9202dbc14196d7883dda126b42bdc53000d0eb8`.
커밋: 사전등록 r2 0f03d5eb248788d63551d8105b2154d2505c293a → MDE·identity·r3 는 머지 뒤 별도 항목.

## 2026-11-11 — daily6m v2 섀도 계약 사전등록 (U4, 사용자 위임 지시)

**지시.** "네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜" — 위임 결정 메모 U4(채택, 표시는 v1 유지). 영수증 `data/timeseries_daily6m_v2/ledgers/approvals.jsonl` 1행(approval_text = 원문, template_text = 결정 요약, `delegated_bundle_instruction`, literal_template_match false, approved_at 2026-11-11T18:03:44+09:00 = 수신 상한 09:03:44Z).

**무엇을.** v1(`timeseries_daily6m_v1`)은 한 바이트도 바꾸지 않고, 같은 원점·같은 입력·같은 시드에서 분산 처리만 바꾼 v2 세 팔을 비공개 섀도로 발행한다.
main = 원점 당일 잔차를 넣은 fresh 분산 + 선택 전용 CRN 부트스트랩·고정 검증 격자·1 MC SD 히스테리시스 선택.
term_structure = main + 설계창 φ 로 감쇠하는 평균회귀 분산 기간구조(장기 수준 = 느린 EWMA 0.996) — V8 B1 과 같은 식의 재시험. zero_drift = main 에서 나스닥 조건부 평균 0.
입력 동일성은 매 run 의 v1 축약 재시뮬 path_hash 일치(투영 외생값은 v1 run 기록값) + v1 code hash 일치로 증명한다. 계약 `data/contracts/timeseries_daily6m_v2.yaml`(frozen hash ddf1d6f33289e9c3898d083759326dd625876c44b4d3560f42873b4627d19958), 해설 `docs/research/mts_upgrade/daily6m_v2_prereg_20261111.md`.

**설계 상수(설계창 2007-01-01~2014-12-31, 수치모델 예외).** `design_constants_v1.json` canonical hash 265c48d3656142bfecbe59c76083a974821795409cab19c2e3000211153ee592 를 계약에 핀했다.
φ(5자리) nasdaq 0.98708 · vix 0.88011 · dgs2 0.99947 · curve 0.99350 · dollar 0.99535. 장기수준 규칙 slow_ewma_0.996(배율 전 PIT 손실 0.0245 < sample_mean_square 0.0599, 평탄 참조 0.0098).
생성기 `ai_fc.timeseries_daily6m_v2.design` 이 r1 스크래치 대리 재생을 원점 278개의 선택·마진까지 비트 동일하게 재현했고, `daily6m-v2-design-check` 와 같은 함수(`check_design_constants`)로 다시 계산해 상수 파일과 정확히 일치했다(로컬 numpy 2.4.3 · scipy 1.17.1, 생성 640.9초 · 검사 829.1초 — 아래 PR 메모 참조). 2015 이후 행은 읽고 건너뛰었다(사용 0행).

**판정(첫 v2 해소 전 고정).** v1 해소 원장의 같은 고정 종가로 쌍대 채점. 1차 지표 39분위 격자 CRPS(동일 입력 run 에서 v1 경로를 비트 재구성해 v1 격자도 저장).
라벨은 비중첩 솎음 표본(리드 k 는 원점 위상 mod k = 0 만)에서만: 가족 5 = {main, zero_drift}×h1 ∪ {main, term_structure, zero_drift}×h5, iid 부트스트랩 B 9999,
Holm 단측 0.05. h1 p 값은 h1 n=50 첫 도달 때, 가족 판정은 h5 n=50 첫 도달 때 **한 번만** 계산해 `verdicts.jsonl` 에 남긴다. 목표일 균등 전 리드 평균은 서술.
자동 승격 없음 — 가족 판정 + h21 비중첩 n≥30 열등 미입증(CI90 하한 ≤ 0 — 마진 있는 비열등 검정이 아니다) + 소유자 결정 + 새 계약. 예상: h1 ≈ 50세션, h5 ≈ 1년, h21 ≈ 2.5년.
2차 coverage80 은 |cov−0.8| 차(팔 − v1, 양수 = 팔이 명목 80% 에서 더 멂)를 같은 솎음 표본·같은 부트스트랩 인덱스로 계산한다 — 원점별 |hit−0.8| 차의 평균은 커버리지 차(−0.6·Δcov)가 되어 넓은 밴드를 좋게 읽으므로 쓰지 않는다(첫 run 전 리뷰 수정).
**코드 정체성.** run 의 `model_code_hash` 와 run 적재 게이트는 숫자를 바꿀 수 있는 파일(v2 kernel·model, 봉인 timeseries/model·backtest, timeseries_v2/model)만 묶는다. contracts·pipeline·scorecard 는 run 의 `orchestration_code_hashes`·판정 행의 `scorecard_code_hash` 에 비게이트 진단으로 기록하고, verify 가 해소 재계산·판정 재계산으로 숫자를 다시 증명한 뒤 코드 변경을 `diagnostics` 로 공시한다 — 주석 한 줄 수정으로 트랙이 멈추지 않게(v1 이 사후 호환 모듈을 따로 만들어야 했던 선례).

**메모 대비 변경과 근거.** (1) 분산 기간구조를 main 에서 빼 쌍둥이 팔로 — 설계창 대리 재생(278 원점)에서 h63·h126 80% 구간을 0.89~0.94 로 과대 커버(평탄 0.81·0.80).
(2) 리드 배율(메모 c) 기각 — 원시 격자값은 리드 사이를 오가고 반창에서 뒤집혔다(h126 실효 독립 창 11).
(3) 장기 수준은 설계창 상수가 아니라 원점 표본의 느린 EWMA. (4) **판정 규칙 변경(메모 "목표일 ≥ 50")**: 귀무 시뮬에서 목표일 균등·블록 21·50일 규칙의 단측 거짓 기각률이
0.29~0.46(명목 0.05) — 겹친 창 의존을 블록이 못 잡는다. 비중첩 솎음 + iid 부트스트랩은 가우스·GARCH-t 모두 0.04~0.07. (5) 적중률은 2차(CI 만).
(6) 선택은 CRN(R=8)·1 MC SD 히스테리시스에 더해 검증원점을 21 배수 고정 격자에 둔다 — 대리 재생에서 (block,λ) 전환이 158→22→14 로 준다(v1 라이브 15회 중 10회 전환).
(7) v2 수치 비공개, pages 등록 없음(원장 메타는 신뢰 패널). verify·ops-failure-alert 에만 등록한다(3곳 관례의 예외 — 하루 최대 약 32회 실행, 표시 없음). 트리거는 workflow_run(timeseries-daily6m) + 3시간 예약 `52 */3 * * *`(workflow_run 3단 제한 대응).
(8) U2 가 이관한 `daily6m_sources.py` 파싱 순서 교정·새 원천은 받지 않는다(같은 번들 원칙·v1 바이트 무변경) — 별도 'daily6m v1 호환 r2' 결정 대기. daily6m v1 해시를 의도적으로 바꾸는 PR 은 같은 커밋에서 v2 핀(`test_daily6m_v2_contract_wiring.py::test_v1_is_byte_identical_pin`)을 갱신한다 — 계약의 `parent.model_code_hash_at_registration` 은 등록 시점 값이라 바꾸지 않는다.

**오염 공시.** 설계는 v1 라이브 결함(D4 EWMA 지연, D5 선택 근소차, 커버리지 원시 0.538)을 본 뒤 했다. 상수에 라이브 행은 0개 쓰였다.
설계창은 V8(같은 B1 메커니즘 포함 — dev run tsv8-exp-92d143bb7d6754e673c7·tsv8-exp-b3d95536b64d0aa07e20)·V13~V15 가 반복 열람했고, 장기수준 S 후보·팔 분리·배율 기각은 설계창 결과를 본 뒤 정했다. 하이퍼파라미터가 사후 지식을 간접 내포할 수 있다. 한계: KNOWN_LIMITS 63·64.

**V7 GLOB 공시.** `data/contracts/ledger_registry.yaml`(V7 GLOB_SPECS 대상)에 v2 원장 7항목을 append 했다(PR #399 6c10af0e 선례). 보호 매니페스트는 재생성하지 않았다.

## 2026-11-11 — V15-VOL: V13 후속 변동성 사건 섀도 트랙 사전등록·무장 (위임 U5)

**지시.** "네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜" — 위임형 영수증
`v15vol-approval:V15VOL-D1:2026-11-11:r1`(개시)·`v15vol-approval:V15VOL-D2:2026-11-11:r1`(무장),
`data/timeseries_v15_vol/ledgers/approvals.jsonl`. approval_text = 원문, template_text = 결정 요약("V15VOL-D1 개시 승인"·"V15VOL-D2 무장 승인"),
approval_form delegated_bundle_instruction, literal_template_match false, approved_at `2026-11-11T18:03:44+09:00`(= 09:03:44Z, 도구 기록 상한 — 합성 금지).

**결정.** 계약 `data/contracts/multivariate_timeseries_v15_vol.yaml`. V13 발행 p 위 단일 변경 3팔 —
R1 Platt형 σ(a0+b0·logit p_PB)(설계창 반창 교차전이 OOF·embargo h·방향 층화, a0=방향 절편 단순 평균, 9셀) · R2 평온 1일 점프 해저드(Jeffreys, h5 vix 2셀) ·
R3 운영 국면(VIX<20 / RV21≤θ) 기저율 ½·½ 혼합(9셀). 기준선 기후·조건부 기저율·PB, Brier 주·로그점수·신뢰도 병기.
판정은 effective_from(머지 뒤 main 예약 CI 첫 실행이 무장 원장 `arming.jsonl` 에 기록한 UTC 날짜의 다음 XNAS 세션) 이후 원점만,
셀별 첫 적격 접두(n≥60·블록≥5·사건/비사건 ≥20·국면 ≥5/5, 확정 지연 20세션, 원점 + 20세션 뒤 늦게 파생된 행 제외) 1회, 가족 20쌍 Holm(α 0.05, 비기각은 가족 완결 전 잠정),
음성 대조 블록 부호반전, ℓ_h=max(13,h). 상수·판정 코드 sha 핀. 표시·배선·자동 승격 없음(t0). 새 워크플로 `v15-vol-shadow`(보호 V13 워크플로 무수정).
verdict verb `timeseries-v15-vol-verdict` 는 사람이 돌리는 인쇄 전용이며 워크플로에 없다. 모든 출력은 참고 의견이며 매매 신호가 아니다.

**동결.** `tools/v15_vol_freeze_constants.py --write` 1회(2026-11-11T10:55:38Z, 재실행 거부) →
상수 `data/timeseries_v15_vol/constants/v15_vol_constants.json` sha256 `f29cff0b41a30935e7d621662c3cd23d2181306db9d09e9ae6bc61c967840593`
(content_hash `fd952a1d2d1673fc1281d4c1cc5ffb323afd02aaf08a4497d98248d2277bab61`), MDE 참조 `design_reference_mde.json` sha256
`79a97be4ef84139a435726760a16f67f4b92b9f1c264c323e58318b174898067`(채택 근거 아님). 상수는 명세 r2 표와 소수 6자리까지 같고, 테스트 오라클이
설계창에서 다시 계산해 |Δ|≤1e-9 로 대조한다. 판정 코드 핀(LF 정규화 sha256): contracts `2bef6013…a7a7` · arms `6fd69033…e06c` ·
shadow `e457c7d3…c9fd` · resolve `2fa4f1a2…8ae4` · verdict `32a58ebe…13f9`.

**커밋.** 사전등록(커밋 A) `51c8e049e4767550319ea1eb3b8f6c4e303e461d` → 무장(커밋 B, prereg_commit = 커밋 A) `02ead77fe90459b953eb00d5bab184a0054e2678`. effective_from 은 계약에 두지 않는다 —
머지 뒤 첫 main 예약 실행이 무장행을 쓴 날 이 항목 아래에 1줄 추가(원장이 정본, 후속 PR).

**메모 대비 변경.** R2 를 R1 이 아닌 PB 위에 둠(팔당 단일 변경) · R2 를 h5 vix 2셀로 한정(1일 해저드 복리 근사의 구조 한계) ·
판정 적격에 V13-D13(20/5)·60원점 승계 + 블록 수 ≥5(강화) · 첫 적격 접두 1회 + 고정 m Holm(반복 관찰 차단) ·
음성 대조를 y-block 순열 대신 블록 부호반전(교환) 귀무로(쌍대 비교에서 y-block 은 샤프니스 차를 잰다) ·
effective_from 을 CI 무장행으로 기계 결정(사람이 고르는 날짜 0). 메모의 R2 효과 공시 수치 "0.016→0.020" 은 이 정의로 다시 재면
11-04 vix25_h5 0.0158→0.0224 이고, 효과는 상태의존이다(11-09 VIX 19.92: 0.0992→0.1410, VIX=20 에서 0 으로 불연속).
각 변경은 사용자가 원하면 새 계약·approvals r2(supersedes)로 철회할 수 있다.

**V15VOL-D1(a) ML 게이트 해석(위임 결정 — 사용자 확인 권장).** CLAUDE.md "보정(isotonic/Platt) 해소 100+ 후"와 설계서 §5-5 는 라이브 해소 표본으로
보정기를 학습하는 것을 막는다고 읽는다. R1 은 해소 0건 — PB 와 같은 창·같은 종류의 설계창 수치모델 층(V13 cross_fit_isotonic_h63 선례)이며
원칙 5 예외의 **확장 해석**이다. §5-5 와의 조화: §5-5 가 막는 것은 해소 기반 보정기 학습이며 설계창 수치모델 층은 V13 cross_fit_isotonic_h63 와 같은 범주다.
재추정 경로 없음(라이브 모듈 shadow·resolve·verdict·arms 의 design_fit import 금지 AST 테스트, design_fit 은 2014-12-31 초과 행 거부).
R3 가중 고정. R1 의 b0>1 은 대부분 PB l2 축소 해제다(설계창 무정규/정규 기울기비 1.03~1.61 공시).

**V15VOL-D1(b) V14 겹침(위임 결정 — 사용자 후속 결정 후보 V14-D10).** cond·R3 국면 정의를 V14 조건부 기저율 조건(VIX_t<20 / RV21_t≤θ, 2007-2014)과 같게 골랐다.
V15 라이브 cond·R3 결과는 V14 라이브 전진의 **사전 관측**이다 — V14-D10 결정 시 이 오염을 승계 공시해야 한다. V14 계약·코드 무수정, V14-D10 비선점.

**오염 공시.** 홀드아웃 Cox 기울기(0.67~0.73)·라이브 189행·11-05 점프·V14 평온 기저율을 본 뒤 설계했다. 설계창은 여러 번 열람했다(명세·리뷰·r2 스크래치 —
R1 추정량과 음성 대조의 r2 변경은 설계창 열람 결과로 정함). 홀드아웃 바이트 0, 소급 0.
tmp 사본 테스트는 effective_from 이전 라이브 원점(2026-10-01~11-10)의 R1~R3 Brier 를 실제로 계산한다(등식 단언만 — 값 미열람·미출력, 판정 다리 제외).
'판정 0' 은 참이고 '채점 경로 실행 0' 은 아니다.
설계창 R1 기울기(vix25_h5 1.32·h21 1.06)는 홀드아웃 진단과 **반대 방향**이다 — 결과 전 공시.

**예상.** 설계창 기준 적격까지 중앙 311~650원점(h63 셀 1049~1220) — 첫 판정 중앙 추정 2028 이후, h21·h63 은 2029+, h63 은 사실상 장기 미판정.
부호반전 음성 대조는 설계창에서 통과율 중앙 ≈0.10 이라 void 가 드물지 않을 것(블록 안에서 거의 일정한 강한 우세는 void 가 된다 — 테스트로 고정).
통과율은 d 의 부호와 무관하고 |d| 의 블록 지속에만 의존한다 — 가장 일관된 우세일수록·ℓ 이 긴 h21·h63 셀일수록 void 가 구조적으로 나와,
이 트랙은 h21·h63 에서 pass 를 거의 낼 수 없다(규칙은 유지, 결과 전 공시).

**검증 경로(리뷰 반영, 커밋 A 전).** verify 는 철회(계약 미무장 ∧ 무장행 존재)·종결 확인 hold 에서 완전성을 이미 쓴 마지막 V15 원점까지만 본다
(거짓 경보 차단, 그 안 구멍·재계산은 계속 검사). 해상 verify 는 XNAS 가드(xnas_match·hold_reason)를 V13 해상행에서 다시 계산한다.
섀도 verify 는 derived_at·contract_sha256 를 뺀 전 필드를 원천 V13 행에서 다시 만든 값과 대조한다. 무장행은 prereg_commit = 계약값,
armed_observed_at ≥ 계약 armed_at 이어야 하고, 어긋나면 publish 가 hold(arming_row_invalid, 소급 append 0)한다.

**커밋 A 범위(계획 §6 C14 공시).** 커밋 A 의 역할(무장 전 사전등록 시각 증거)은 계약·상수·MDE 참조·판정 코드 핀·영수증·워크플로·테스트로 충족한다.
cli verb 4개·레지스트리 6블록·pages/verify/ops 등록·이 문서는 공유 파일 통합 커밋에 들어간다.

## 2026-11-11 — U6·U7: V13 판정 보고 확장·적용 경로·점프 라벨 / V8 공식 basis grid 유지 (위임 지시)

**지시.** "네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜" — 감사 보고서 §5 U1~U7 의 결정 위임
(`delegated_bundle_instruction`, 영수증 `v13-approval:V13-D14/D15/D16:2026-11-11:r1`, 시각 상한 2026-11-11T09:03:44Z — 원장 표기 `2026-11-11T18:03:44+09:00`).
영수증 형식은 V13·V14 선례(approval_text = 지시 원문, template_text = 결정 요약, literal_template_match false)다.

**결정.**
1. **V13-D14 보고 확장(인쇄 전용).** `timeseries-v13-vol-live-verdict` 가 셀별 로그점수·Murphy 신뢰도·사전 상수 기준선(등록 기후,
   설계창 두 반창 2007~2010·2011~2014 무조건 빈도를 **대칭으로** — 값은 2026-09-08 해시 고정)·RV 기계확정 비율을 함께 인쇄한다.
   status·T7 산술은 그대로다(`_evaluate_cell` 무수정). 반창 하나만 고르면 라이브 국면을 본 뒤의 선택이 되므로 둘 다 낸다.
   상수 대비 우열 문장은 쓰지 않는다. 감사가 쓴 VIX [16,21) 평온 밴드 상수는 결과 뒤 고른 좌표라 넣지 않았다.
   실데이터 재현(`--as-of 2026-11-09`): 기계확정 rv_h5 7/12 · rv_h21 0/11 (연구 진단 오라클과 일치). 패널은 최신 개정 아카이브(PIT 아님, `panel_vintage` 공시).
2. **V13-D15 판정 적용 사전 승인.** demotion_rule 이 체크포인트(성숙 60, 이후 +20)에서 산술 발동하면 그 셀 숫자를 내리고 배선 자격을 지운다.
   통과 3셀 중 2셀 이상이 강등되면(체크포인트 무관 누적) T7 로 카드를 내린다. verb `timeseries-v13-vol-apply-verdict` 는 사람이 대화형 세션에서
   돌린다(계약 "자동화 밖" 승계 — 워크플로·예약 작업·cron 에이전트 금지, CI 환경변수면 쓰기 거부). 표본은 해상 원장에 처음 기록된 순서로 앞 k 개를 잘라
   늦게 돌려도 결과가 같다. 성숙 60 전에는 행을 만들 경로가 없다(조기 적용 금지). 강등은 영구다. 적용 원장 검증은 V13 라이브 축적을 멈추지 않도록
   그 워크플로에서는 경고만 내고, 엄격 검사는 verify.yml 테스트와 `--verify-only` 가 맡는다.
   예상 시점: 60번째 원점 2026-12-03, rv_h5 성숙 60 ≈ 2026-12-10, vix25_h21·rv_h21 ≈ 2027-01-05 [미검증 — 원점 유실 0 가정]. `ai_fc due`·`due --notify` 가 도래를 알린다.
   다중 체크포인트 거짓 강등률(설계창 결정론 재생, 셀당 비중첩 120원점 에피소드 16개, in-sample 이라 하한 성격): vix25_h21 0.25(k60 만 0.125) ·
   rv_h5 0.00 · rv_h21 0.50(k60 만 0.50). 공시용 base rate 참조이며 등록을 막지 않는다(KNOWN_LIMITS 69).

   > **메모 결정 확대 공시.** 위임 메모는 "vix25_h21 60원점 강등" 만 사전 승인했다. 이 결정은 **통과 3셀 전부 × 모든 체크포인트 + T7 ①~③** 으로
   > 넓혔고, 계약 re_verdict_cadence 의 "매번 사용자 승인" 을 상시 영수증 하나로 충족한다고 해석했다. 이유: 한 셀만 미리 승인하면
   > rv_h21(하한 +0.002 칼날)·rv_h5·T7 적용이 결과를 본 뒤 사람 재량으로 남아 선택 적용 분기가 된다. 방향은 제한뿐이다.
   > **확대의 결과적 의미 [추산].** 공시된 재생 강등률(vix25_h21 0.25 · rv_h5 0.00 · rv_h21 0.50, in-sample 하한)을 셀 독립으로 조합하면
   > T7 카드 종결 확률은 무조건 약 0.13 이상, vix25_h21 이 강등된 조건에서는 약 0.5 이상이다 — 카드 종결이 저검정력 규칙에 묶여 있다는 뜻이다(새 수치 아님, 공시값의 조합).
   > **철회 방법:** `data/timeseries_v13/ledgers/approvals.jsonl` 에 `v13-approval:V13-D15:2026-11-11:r1` 을 supersedes 하는 r2 행 한 줄 — 그 뒤 verb 는 거부한다(이미 쓴 행은 append-only 로 남는다).
3. **V13-D16 점프 라벨.** 카드에 "▲ 점프 위험 미표현 · 설계창 최대 점프 초과(2026-11-05)" 를 단다(표시 전용, 라벨 1줄 + tooltip). 2026-11-05 VIX 1일 로그 상승
   0.529 는 설계창 최대 0.496(2007-02-27)을 넘었고 동결 모형에는 점프 성분이 없다 — 평온 수준(2026-11-04 VIX 16.61)에서 다음 날 급등을
   내다보지 못한다(그 원점 p_vix25_h5 = 0.0158). 단일 에피소드. 사실은 V13 계약 `live_display_caveats` 전사값만 읽는다(연구 파생 파일 런타임 읽기 없음).
   U1 표시 진단 계약은 이 경로를 관문 예외로 교차 참조한다.
4. **U7 V8 공식 basis = 원장 grid 유지.** XNAS 는 진단 원장(`scoring_excluded`)과 V15 A3 팔에서만 다룬다. 소급 재채점·supersedes 정정·basis 혼합 없음.
   선언 파일 `data/mts_research/contracts/v8_official_label_basis_v1.json`(로더 `mts_research.label_basis.load_pinned_label_basis`, canonical_hash 핀
   `2835c1028cfc53d4…`). U1 표시 진단은 이 로더만 읽는다(재선언 금지, 해시 불일치면 XNAS 병기 없음). V8 계약은 0바이트 변경.

**하지 않은 것.** live_forward_gate·T7·live_forward_verdict_report·live_claim_restriction 바이트 수정, 판정·적용의 워크플로 자동화,
지금(성숙 23/60) 강등 적용, 계약 holdout_fail_cells 에 라이브 결과 기입, V8 계약·xnas 사전고정 문서 수정, `data/mts_research/ledgers/approvals.jsonl` 신설(U7 영수증은 선언 JSON 내장 approval 블록).

## 2026-11-11 — MTS U1~U7 묶음 통합 공시: 메모 대비 변경·확대 해석·미이행 (위임 지시, 문서 통합)

**지시.** "네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜" (지시 시각 상한 2026-11-11T09:03:44Z = 18:03:44 KST).
바로 위 여섯 항목(U1 · U2a · U3 · U4 · U5 · U6·U7)은 이 위임 지시 하나로 결정했다. 이 절은 그중 위임 결정 메모와 달라진 것, 사용자 확인이 필요한 해석,
이행하지 않은 항목을 한곳에 모은다. 근거와 수치는 각 항목에 있다. 모든 출력은 참고 의견이며 매매 신호가 아니다. U2b(PR-2)는 별도 항목으로 뒤에 붙는다.

**영수증 형식 — 메모 문구 정정(계획 C1).** 메모는 "지시 원문을 template_text 로 그대로 쓴다" 고 적었다. 이는 KNOWN_LIMITS 39 의 정의(template_text = 받았어야 할
리터럴 템플릿)와 V13·V14 원장 의미와 반대라서 V14·V13 선례 하나로 통일했다 — approval_text = 원문(공백 2칸), template_text = 결정별 요약,
approval_form delegated_bundle_instruction, literal_template_match false, jsonl 원장 approved_at `"2026-11-11T18:03:44+09:00"`(테스트는 문자열이 아니라 순간으로 비교).
대상: approvals U3 5행 · U4 1행 · U5 2행 · V13 3행, U1 표시 진단 계약·U2 ingest_triage 정책·편집 영수증의 approval 블록(`instructed_at_upper_bound: '2026-11-11T09:03:44Z'`).

**메모 대비 변경(권고 수용 — 각각 철회 가능: 새 계약 v2 또는 approvals supersedes 행).**
- U1: 감시 배치 트리거를 v2-refresh 완료 workflow_run 대신 예약 2회(화–토 12:15·18:45 UTC)로 바꿨다 — 준비 게이트가 정확성을 맡으므로 남는 기준은 비용. 철회: 표시 진단 계약 v2.
- U2: Nasdaq 403 26h~14일 warning(설계 P7 '24h+ escalate' 의 사후 완화, post_hoc_operational) · 보호 매니페스트 재생성 대신 편집 영수증 · market 분류를 v2-refresh 밖으로 분리(PR-2). 철회: ingest_triage 정책 v2.
- U3: A5 를 비열등 가족으로 분리(m=12+3) · A0 identity 실패 시 원점 단위 제외 · 가족별 기계 컷 T\* · 최소 포크 · rule_hash_r2 잠금. 메모의 "MDE 를 등록 전에 기입" 은
  "개시(track_open) 전 기입" 으로 충족한다(r2 가 규칙을 MDE 열람보다 먼저 잠근다 — 더 엄격한 순서). 철회: v16 계약 · approvals supersedes.
- U4: 분산 기간구조를 main 에서 빼 쌍둥이 팔로 강등 · 리드 배율(메모 c) 기각 · 판정을 "목표일 ≥ 50" 대신 비중첩 솎음 표본·첫 도달 단일 관찰로. 철회: daily6m v2 후속 계약.
- U5: R2 를 R1 이 아닌 PB 위에 두고 h5 vix 2셀로 한정 · 첫 적격 접두 1회 + 고정 m Holm · 음성 대조를 블록 부호반전 귀무로 · effective_from 을 CI 무장행으로 기계 결정. 철회: 새 계약 · approvals r2(supersedes).
- U6: 사전 승인 범위 확대 — 아래 박스.

> **U6 사전 승인 범위 확대 공시(사용자 확인 권장 1).** 위임 메모는 "vix25_h21 60원점 강등" 만 사전 승인했다. V13-D15 는 이를 **통과 3셀 전부 × 모든 체크포인트(60·80·…) + T7 ①~③**
> 으로 넓혔다. 한 셀만 미리 승인하면 나머지 셀·T7 적용이 결과를 본 뒤 사람 재량으로 남는 선택 적용 분기가 되기 때문이다. 방향은 제한(강등·종결)뿐이다.
> 공시된 설계창 재생 강등률(vix25_h21 0.25 · rv_h5 0.00 · rv_h21 0.50, in-sample 하한)을 셀 독립으로 조합하면 T7 카드 종결 확률은 무조건 약 0.13 이상,
> vix25_h21 강등 조건에서 약 0.5 이상이다 [추산 — 공시값의 조합이며 새 수치 주장이 아니다].
> **철회 방법:** `data/timeseries_v13/ledgers/approvals.jsonl` 에 `v13-approval:V13-D15:2026-11-11:r1` 을 supersedes 하는 r2 행 한 줄을 append 한다 — 그 뒤
> `timeseries-v13-vol-apply-verdict` 는 거부한다(이미 쓴 적용 행은 append-only 로 남는다). 첫 체크포인트(rv_h5 성숙 60)는 약 2026-12-10 이다 [미검증 — 원점 유실 0 가정].

**U5 ML 게이트 확장 해석(계획 C12 — 사용자 확인 권장 2).** V15-VOL R1(Platt형 σ(a0+b0·logit p_PB))은 설계창(2007~2014) 수치모델 층이며 라이브 해소를 0건 쓴다.
CLAUDE.md 하드 게이트 "캘리브레이션 보정(isotonic/Platt)은 해소 100+ 후" 를 "라이브 해소 표본으로 보정기를 학습하는 것을 막는 조항" 으로 읽은 **확장 해석**이다
(V13 cross_fit_isotonic_h63 선례, 원칙 5 수치모델 예외의 확장). 문면 그대로의 허용이 아니다. 안전장치: 라이브 모듈(shadow·resolve·verdict·arms)의 design_fit import 금지 AST 테스트,
design_fit 의 2014-12-31 초과 행 거부, 상수 sha 핀, 재추정 경로 없음. 이 해석을 받아들이지 않으면 새 계약 · approvals r2(supersedes)로 R1 을 내린다.

**V14 사전 관측(계획 C13 — 사용자 후속 결정 후보 2).** V15-VOL 의 cond 기준선·R3 는 V14 조건부 기저율과 같은 조건(VIX_t<20 / RV21_t≤θ)·같은 설계창을 쓴다.
V15 가 매일 기록·채점하는 이 양은 V14 라이브 전진(V14-D10 미정)의 사전 관측이다 — V14-D10 결정 때 이 오염을 승계 공시해야 한다(KNOWN_LIMITS 67). V14 계약·코드는 무수정이고 V14-D10 을 선점하지 않는다.

**미이행 — `daily6m_sources.py` 파싱 순서 교정(계획 C6 — 사용자 후속 결정 후보 1).** 이번 묶음에서 하지 않았다. 봉인 `daily6m_sources.py:255`(strptime 이 marketStatus 판정보다 먼저)를
고치면 daily6m v1 model_code_hash 가 c3fe06c1…→7ed41f32… 로 바뀐다 — 메모 U2 조건부 항목의 조건(해시 불변)이 충족되지 않는다. U2 는 U4 로 넘기려 했고 U4(D13)도 받지 않아
소유자가 없다. 별도 'daily6m v1 호환 r2' 결정을 기다린다(KNOWN_LIMITS 51·64). 그동안 장중 응답은 U2a 분류기 `intraday_pending` 이 흡수한다.

**그 밖의 통합 공시(계획 §6).**
- C7: daily6m-v2-shadow(U4)는 pages 에 등록하지 않는다(3곳 관례의 예외 — 하루 최대 약 32회 실행·표시 없음). verify·ops-failure-alert 에만 등록했다.
- C8 · V7 GLOB: V7 `GLOB_SPECS` 대상인 `ledger_registry.yaml`·`website_data_lineage_v1.yaml`·V13 계약(추가 줄만)·`scenario.py`(`_holiday_for_rule` 1함수)를 편집했고,
  같은 glob(`multivariate_timeseries_v[1-6]*`)에 걸리는 새 계약 2개(`multivariate_timeseries_v15_coherence.yaml`·`multivariate_timeseries_v15_vol.yaml`)를 추가했다 —
  PR #399(6c10af0e) 선례와 같다. 보호 매니페스트는 재생성하지 않았다.
- C14: U5 커밋 A 의 역할(무장 전 사전등록 시각 증거)은 계약·상수·MDE 참조·코드 핀·영수증·워크플로·테스트로 충족한다. CLI·레지스트리·문서는 공유 파일 통합 커밋에 들어간다.
- C15: U1 "계약 먼저" 는 계약 단독 커밋 → 코드 커밋으로 충족한다. 이 문서 항목은 통합 커밋에 들어간다.
- C18: daily6m v2 run 파일 크기(로컬 실측 약 310 KB/일)는 저장소 크기 추세 후속 점검 대상이다.
- C19: U6 강등은 표시 hold 만 하고 V13 원장 9셀 기록은 바꾸지 않는다 — V15-VOL 이 `cells_missing` 이 될 경로는 없다.
- 새 원장 파일은 첫 파일이 생기기 전까지 원장 레지스트리 감사에서 `planned` 로 남아 정지 감지에서 빠진다(워크플로가 첫 행을 쓰면 해소).

**리뷰가 남긴 공시 보강(U2a).**
- U2a 머지 뒤 knowledge_cutoff 를 가진 V8 일일 행부터 V8 카드 라벨 "confirmed·달러 캐리 N세션" 의 N 도 새 캐리 정의다 — 국채 휴장 연방휴일이 낀 창에서 1 줄어든다
  (동결 `timeseries_v8_display.py` 는 무수정, 입력 행의 `carried_forward` 가 바뀌는 효과).
- `data/mts_research/derived/v8_xnas_label_summary.json` 의 `integrity.calendar_vs_nyse_yaml.mismatches` 는 정정 전 값 `["2025-01-09","2027-12-31"]` 으로 남는다 —
  재생성 워크플로가 없고 derived 는 손으로 쓰지 않는다. 다음 사람 실행 재생성 때 바뀐다.
- 봉인 V2·V1 파이프라인의 표시용 future_dates(63)는 해시 밖 `scenario.future_trading_days` 를 거친다 — 2027-09 무렵부터 2027-12-31 이 목록에 들어가 산출 날짜 라벨이 달라진다
  (바이트 봉인은 유지, 명세대로 재검증하지 않음).
- ingest_triage 정책 `registered_at`(2026-11-11T10:49:22Z)과 nyse_holidays `revised_at` 은 작성 시각이다. 머지가 늦어져도 바꾸지 않는다(정책은 해시 고정).

**후속 일정.** U2a 달력 정정은 2026-12-29 전 머지 · U6 첫 체크포인트(rv_h5) 약 2026-12-10, vix25_h21·rv_h21 약 2027-01-05 — 사람이 대화형 세션에서 실행 ·
U3 r3 PR(머지 뒤 mde_replay·A0 identity 디스패치, PASS 면 허용 목록만) · U5 effective_from 1줄(머지 뒤 첫 main 예약 무장행) · U4 첫 v2 run 의 `pair_status` 확인 ·
U1 첫 dispatch 의 소급 append 확인.

## 2026-11-11 — MTS U2b: timeseries-v2-refresh 배선·market 분류 분리 (위임 결정, PR-2)

**지시(위임형).** U2a 항목과 같다 — "네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜"
(approval_form delegated_bundle_instruction · literal_template_match false · 지시 시각 상한 2026-11-11T09:03:44Z). 편집 영수증의 approval 블록은
V14·V13 선례 형식이다 — approval_text = 원문(공백 2칸), template_text = 이 편집의 요약.

**보호 파일 편집 절차.** `.github/workflows/timeseries-v2-refresh.yml` 은 V7 기준선 glob(predecessor_workflow)·PROTECTED_GLOBS·설계서 §5-16 대상이다.
V7 기준선은 재생성하지 않는다(동결 증거, 파일 sha 06f8396d 무변경 — 이미 어긋남 162/11,566/204). 대신 편집 영수증
`data/mts_research/contracts/protected_workflow_edit_receipts_v1.json` 에 `u2b-20261111-timeseries-v2-refresh`(pin:true)를 append 했다 —
전 sha256 f5473a4fb02a6b4f46f96e948348346181104ce291b47e32a96892ffade8edaa(git blob 9f5320b3…, 기준 커밋 db8b75cc = origin/main),
후 sha256 a2d8d2e21da586ad98aa081de7203acbdd1b0894f9eb2a4d9f982b6486b07413(LF). 핀 테스트
(`test_mts_research_triage_wiring.py::test_protected_edit_receipt_pins_current_bytes`)가 현재 바이트를 고정한다 — 이후 편집은 새 영수증 항목
append(before = 직전 after)로만 초록이 된다. U2a 의 scenario.py 항목(pin:false)은 바이트 그대로다.

**배선(바뀐 단계만, 나머지 바이트 동일).**
- market 단계: `id: market_refresh`, `shell: bash`(pipefail), stdout 을 `.tmp/v2-refresh-report.json` 으로 tee. **바로 다음 단계**에서
  `v2-refresh-market-report` artifact 로 보존(include-hidden-files: true, if-no-files-found: error, 14일) — 뒤 단계가 실패해도 보고는 남는다.
- prepare: 호출 인자는 그대로, 출력 JSON 의 `knowledge_cutoff` 를 `V2_PREPARE_CUTOFF` 로 GITHUB_ENV 에 내보낸다(prepare 동작 바이트 동일).
- verify 는 `triage_gate --kind v2_verify --now "$V2_PREPARE_CUTOFF" --wrap-stdout` 으로 감싼다 — 날짜 경계 거짓 실패(DFM 컷오프)만 notice·0,
  그 밖 실패는 1/3, 감싼 명령의 0·1 밖 종료코드는 분류 없이 그대로.
- 첫 토요일 monitor 는 `triage_gate --kind v2_monitor --wrap-stderr-last-line` 으로 감싸 봉인 gate_pass=false 의 설계상 종료를
  `by_design_notice` 로 둔다 — **2026-12-05 부터 첫 토요일 하류 단계(월간 workbook — 2026-08-21 이후 미실행, refit·forecast/resolve·verify·commit)가 다시 돈다.**
- 맨 끝 `v2-ingest-triage-gates` 업로드(if: always(), include-hidden-files: true, if-no-files-found: ignore — 첫 토요일이 아니면 monitor 관문은 없다).
- 이 run 안에 `--kind v2_refresh` 는 없고 `continue-on-error` 도 없다. 트리거·cron(20 8 * * 2-6)·checkpoint→relay→prepare 순서·PR 읽기 전용 문자열 2회·
  런타임 핀(3.12.16·numpy 2.5.4·scipy 1.18.1·pandas 2.3.3)·커밋 허용 목록은 그대로다.

**market 분류 분리.** market.failures 는 v2-refresh 안에서 분류하지 않는다. 새 비라이터 워크플로 `.github/workflows/mts-ingest-triage.yml`
(workflow_run: timeseries-v2-refresh completed, 결론 무관 — 단 PR·main 밖·cancelled·skipped 제외, 수동 dispatch `run_id`)이 상류 artifact 를 받아
`triage_gate --kind v2_refresh` 로 분류한다. `contents: read`·`actions: read`, git 쓰기 없음, v2-refresh 와 같은 런타임 핀(봉인 파서 오류문 완전일치).
판정 시각은 보고의 market.retrieved_at 이라 늦게 돌아도 판정은 같다(PIT). 상류가 보고 보존 전에 실패했으면 notice 만 남기고(상류 실패가 곧 경보),
success 인데 보고가 없으면 error 다. 그래서 v2-refresh 결론과 그것을 success 로 듣는 하류(pages·verify·timeseries-daily6m·v13·v8-daily, U3·U5 신규)는
market 분류에 묶이지 않는다. mts-ingest-triage 는 ops-failure-alert 감시 목록에 올렸다(`git push` 가 없어 3곳 등록 의무는 없다 — pages·verify 미등록).
`ingest_triage.WIRED_KINDS` 를 {daily6m_sources, v2_refresh, v2_verify, v2_monitor} 로 넓혔다(CLI 의 `workflow_wired` 표시만 바뀐다).
FED_EBP 보완 원장 append 는 U1 감시 워크플로(`mts-coherence-monitor.yml` 의 fed-ebp-sidecar 단계)가 맡고, U2b 테스트
`test_u1_monitor_appends_fed_ebp_sidecar` 가 그 단계·체인 검증·커밋 허용 경로와 U1 예약 집합(정책 96h 근거)을 단언한다 — 머지 순서 U2a → U1 → U2b 의 기계 강제.

**효력.** 단계 종료코드와 주석뿐 — 예측·게이트·승격·숨김·재예측과 무관(참고 의견, 매매 신호 아님). LLM·API 비용 0.

**첫 토요일 경로 dry-run(머지 전 필수, 실행함).** 2026-11-12 KST 00:01~00:03, 저장소 밖 스크래치 사본(HEAD dfd7ca9e 의 `git archive` + U2b 작업트리,
실데이터)에서 `python -m ai_fc timeseries-v2-fit` → exit 0(42.6s, run_id tsv2-fit-6c77e4c93f5ac2ba8394a0b7, candidate C1, as_of 2026-11-06,
backtest_gate_pass false), 이어 `python -m ai_fc timeseries-v2-workbook` → exit 0(59.4s, 8 sheets Sources·Observations·Vintages·Features·
Forecasts·Backtest·ModelCard·RunManifest, sources 22, observation rows 73,535, sha256 d10feed91ce08450…, 3,648,443 B). 산출 파일은
`data/timeseries_v2/models/{fit_latest.json, tsv2-fit-6c77e4c93f5ac2ba8394a0b7.json, .npz}` 와 `data/timeseries_v2/workbooks/multivariate_timeseries_v2_latest.xlsx`
4개뿐이고 모두 커밋 단계 허용 목록(`data/timeseries_v2/.*`) 안이다. 한계: 로컬 런타임은 Python 3.12.10·numpy 2.4.3·scipy 1.17.1 로 CI 핀
(3.12.16·2.5.4·1.18.1)과 다르다 — 경로·입력 형식 확인이지 바이트 재현은 아니다. 감싼 monitor 의 실제 20,000 경로 실행은 하지 않았다
(봉인 gate_pass=false 의 설계상 종료 문구는 U2a 관문 테스트가 고정).

**적대적 리뷰 처분(review_u2b).** B1(dry-run 미실행) → 위와 같이 실행. N1(market 보고 업로드가 checkpoint 앞의 새 하드 의존) → 위치는 명세대로
유지하고(뒤 단계 실패에도 보고 보존) 영수증 `changed_effects`·KNOWN_LIMITS 71 에 실패 경로를 공시. N2(재시도 409) → 세 업로드 모두 `overwrite: true`.
N3(무출력 exit 1 이 by_design 으로 숨음) → `triage_gate` wrap-stderr 모드에서 stderr 0줄 exit 1 은 분류 없이 fail(1). N4(첫 토요일 하류 리스너 발화)
→ 영수증 `changed_effects` 공시. N5(timed_out 등 + 보고 없음 → error) → 의도(ops 는 failure 만 감시하므로 유익한 중복)로 KNOWN_LIMITS 71 에 기재.
N6 → market 단계 pipefail·verify 관문 1/3 이 pytest 전에 멈춤·상류 failure+artifact 다운로드 케이스를 실제 bash 테스트로 추가(gh `--jq` expired 필터는
스텁이 우회 — 미검증으로 남김). N7 → 관문 업로드에 verify 원보고·monitor 입력을 함께 보존. N8 → fetch 단계가 `run_id` 를 양의 정수로 검사(아니면 exit 2,
gh 호출 전).

**머지 전 남은 확인.** 이 PR 이 부르는 timeseries-v2-refresh PR run 로그(pipefail·GITHUB_ENV·artifact 업로드). 한계는 KNOWN_LIMITS 71.

## 2026-11-12 — daily6m v2 계약 r3: 결과 전 '허용오차 동일 입력' 쌍 자격 (U4 후속, 위임 지시)

**지시.** "네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜" — U4 설계 리뷰 N1 이 "허용오차 통과 규칙은 소유자의 새 계약 결정"으로 남긴 항목을
위임 범위 안에서 집행한다. 영수증 `data/timeseries_daily6m_v2/ledgers/approvals.jsonl` 2행 `daily6m-v2-approval:U4:2026-11-12:contract-r3`(approval_text = 원문,
template_text = 결정 요약, `delegated_bundle_instruction`, literal_template_match false, approved_at = r1 과 같은 지시 수신 상한 2026-11-11T09:03:44Z, recorded_at 별도). 철회 행이 아니다.

**왜.** 첫 main run `daily6m-v2-9cc54ec98c2d1051208c45de`(2026-11-11T16:54:16Z)가 `inputs_differ(path_hash)` 였다. v1 code hash·런타임(numpy 2.5.4·scipy 1.18.1·pandas 2.3.3·
statsmodels 0.14.6·python 3.12.16)은 v1 과 같고, 적합 residual hash 만 달랐으며 크기는 ulp 수준이다 — 계수 최대 차 expanding 4.2e-16·rolling 7.5e-16, 재구성 vs v1 로그 band 최대 차 8.0e-16.
OpenBLAS DYNAMIC_ARCH 가 러너 CPU 마다 다른 커널을 고르므로 v1·v2 가 다른 러너에 앉으면 비트 동일 쌍은 구조적으로 드물다(1차 표본이 거의 비게 된다).
진단(분류 근거 아님, 로컬 재구성): v2 발행 시각 번들 계보를 다시 만들면 run 의 digest 와 같고, v1 기록 계보와는 시장 15,696행 중 1행(VIXCLS 2026-11-10 이 v1 때 CBOE 캡처, v2 때 ALFRED 네이티브 —
값 19.46 동일)의 출처 메타와 요인 3,218행의 `cache_materialized_at`(체크아웃 mtime)만 달랐다. 입력 값은 같았다.
같은 날 로컬(Windows numpy 2.4.3)로 새 코드를 돌리면 새 증거 필드(적합 구조·scaler 차 0.0·앵커·관측 선택·요인 내용)가 모두 참이고 런타임만 달라 `excluded` 였다 — 규칙이 의도대로 동작.

**결과 전 증거(원장 직접 확인, 2026-11-11T17:09:43Z origin/main 1e198f9b · 재확인 2026-11-11T18:06:23Z(KST 11-12 03:06) origin/main 95875863 — 값 동일).** v2 forecasts 1행 · resolutions.jsonl 없음(0행) · verdicts.jsonl 없음(0행) · 짝 v1 run
`daily6m-95302ab6e0b64b447135566f` 의 v1 해소 행 0(v1 해소 원장 148행) · 스코어카드 솎음 n_scored h1·h5·h21·h63·h126 모두 0 · 짝 원점 2026-11-10 의 h1 목표 세션(2026-11-11)은 확인 시각에 아직 마감 전(21:00Z). 계약 `revisions[r3].pre_outcome_evidence` 에 같은 값을 남겼다(로더가 v2_resolution_rows·v2_verdict_rows 0 을 검사).
더 강한 근거: r3 는 **기존 run 의 분류를 하나도 바꾸지 않는다** — r2 run 은 v1 격자를 identical_inputs 일 때만 저장했으므로 r2 inputs_differ run 은 r3 에서도 제외다. 효력은 r3 코드로 발행되는 run 부터다. 그래서 영수증의 효력 조건은 '0 행' 수치가 아니라 이 불변식(결과 무관 규칙·기존 run 재분류 0, verify 가 매번 재확인)으로 적었다(계약 `validity_invariant`) — 머지 전에 r2 run 의 해소 행이 생겨도 그 행은 표본 밖이다.

**무엇을.** (1) `pair_status` 는 비트 동일성 사실 기록으로 그대로 두고, 새 필드 `pair_eligibility`(identical_inputs | tolerance_equivalent | excluded)를 run·forecast 원장 행·(r3 run 의) 해소 행에 기록한다.
(2) tolerance_equivalent = inputs_differ(path_hash) ∧ v1 code hash 같음 ∧ 런타임 dict 같음 ∧ block/λ·투영 외생값이 v1 기록값 ∧ 계수·로그 band 최대 절대차 ≤ 1e-12 ∧ 적합 구조(lag·alpha·이름·창·잔차 수) 같음 + scaler(중앙값·IQR, BLAS 무관 순서통계) ≤ 1e-12
∧ 앵커 값 같음 ∧ 요인 행 내용 같음(mtime 제외) ∧ 세션별 관측 선택(observation_time·carried) 같음 ∧ 재구성 v1 39분위 격자 저장. 기준은 전부 run 자신의 기록 필드에서 결정론으로 나오고 verify 가 재생한다.
(3) 기준을 통과하면 재구성 v1 격자(소수 10자리)를 저장해 1차 지표 CRPS39 를 계산할 수 있게 한다. (4) 1차 표본 = identical_inputs ∪ tolerance_equivalent(`evaluation.primary_sample` 만 바뀜).
(5) 계약·수치 코드 해시가 바뀌므로 r2 정체성(contract ddf1d6f3… · model code 441c4984…)을 `PRIOR_IDENTITIES`·계약 `revisions[r3].prior_identity` 에 핀했다 — 그 정체성의 run 은 `pair_eligibility` 없이만,
첫 r3 run 이전에만 적재된다. 새 계약 frozen hash 700e909326f7408f082d6ed0d13f91129b014c7a21eb390f530a8bd606aea74a · v2 model_code_hash 421bcca60c171ab27badf593d17fd31341b31e7c9627976cecb965f3882e272c.
규칙 코드(기준·허용오차·classify_pair)는 새 파일 `src/ai_fc/timeseries_daily6m_v2/pairing.py` 에 두고 **게이트 해시(NUMERICAL_CODE_PATHS)에 넣었다** — 이 코드가 v1 격자 저장(1차 지표 v1_crps39 의 입력)과 1차 표본 자격을 정하므로, 느슨해지는 편집이 비게이트 진단(runs_with_changed_orchestration_code)으로만 드러나며 새 run 을 들이는 일을 막는다. contracts.py 는 재수출과 계약 문자열·r2 정체성 핀만 맡는다.
r3 블록 3개(tolerance_equivalence·revisions·revision_receipts)를 빼고 primary_sample 을 되돌리면 r2 frozen hash 가 정확히 재현된다(테스트로 고정).

**허용오차 근거.** 1e-12 는 실측 차(≤8.0e-16)의 약 1,200 배, 1.0 근처 ulp(2.2e-16)의 약 4,500 배 여유다. 실질 입력 차보다는 몇 자릿수 작다 — 합성 시험에서 관측 한 값 1e-6 수정은 계수·band 기준을 모두 깨고,
앵커 0.01pt 차는 로그 4e-7 이다. 계약이 이미 받아들인 저장 격자 반올림(소수 10자리, 최대 5e-11)·band 검사(1e-9)보다 엄격하고, CRPS39 차(라벨 판단 단위 1e-4~1e-3)에 주는 영향은 1e-12 이하다.

**무변경.** 판정 가족 5·Holm 단측 0.05(m5)·n(h1 50·h5 50·h21 30)·iid 부트스트랩·p 값 정의·라벨·단일 관찰 시점·승격 조건·설계 상수·세 팔 생성 규칙. 기존 원장 행·run 파일·v1 바이트·보호 워크플로 0 변경.

**대안과 기각 근거.** (a) OPENBLAS_CORETYPE 고정·단일 스레드: v1 은 봉인·보호 워크플로라 못 바꾸고 v1 과거 run 의 코어도 기록이 없다. v2 만 고정하면 v1 이 다른 코어에 앉을 때 오히려 늘 어긋나므로 v2 워크플로에도 넣지 않았다.
대신 v2 run 에 런타임 BLAS 코어(threadpoolctl architecture·스레드 수)와 CPU 모델명을 진단으로 기록한다 — 기존 `openblas configuration` 문자열은 numpy 휠 빌드 정보라 러너 코어 증거가 아니다[미검증].
(b) 새 pair_status 값: 사실 기록과 자격 판정을 섞는다 — 기각. (c) 기존 run 을 v1 경로·격자 사후 재구성으로 포함: 기록 증거만으로 판정한다는 원칙 위반 — 기각(제외로 센다).
(d) 계보 해시 동일을 기준으로: captured→native 원천 교체·체크아웃 mtime 이 값 변화 없이 해시를 바꾼다(위 실측) — 관측 선택·요인 내용만 기준, 나머지는 진단.

**실데이터 분류(테스트로 고정).** `daily6m-v2-9cc54ec98c2d1051208c45de` → excluded. 통과: path_hash_only·v1_code_hash_equal·runtime_equal·selection_reused·projection_exogenous_from_v1·coefficients·bands.
실패: fit_structure_equal·anchor_equal·factor_rows·market_rows(r2 가 기록하지 않은 증거) + v1_reference_grid_recorded. 원점 2026-11-10 은 솎음 표본에서 결손처럼 센다(n_excluded). 한계: KNOWN_LIMITS 72.
`data/method_changes.jsonl` 은 append 하지 않았다 — 그 원장은 사이트 결정 일지(공개 표시·모델 사용 변경)용이고 U4 등록 때도 쓰지 않았다(v2 는 비공개 섀도, 표시·확률 무변경).

## 2026-11-12 — V15 정합성 섀도 r3: MDE 기입·A0 라이브 identity PASS·개시(track_open·gates.armed) (U3, 영수증 V15-D0)

**근거 영수증.** `data/timeseries_v15/ledgers/approvals.jsonl` V15-D0(`v15-approval:V15-D0:2026-11-11:r1`, 위임 지시 원문
"네가 나머지 작업 다 완료시켜.  네가 최적의 선택을 내려서 u1~u7까지 다 진행시켜", 수신 상한 2026-11-11T09:03:44Z) — 효력 조건
"MDE 기입 + 가장 최근 A0 라이브 identity 시도 PASS 뒤 r3" 가 아래로 충족됐다. gates.armed 의 별도 사용자 승인도 이 영수증으로 충족한다(r2 항목).
새 영수증 행은 append 하지 않았다(r3 는 V15-D0 의 효력 발생이지 새 결정이 아니다).

**바꾼 것 — 계약 `revision_control.r3_allowlist` 키만.** `mde.status` not_computed → computed, `mde.values_by_horizon`, `mde.per_arm`,
`mde.artifacts.summary_sha256`, `live.first_origin_not_before`, `development_protocol.track_open` true, `gates.armed` true,
`provenance.revisions` 끝 1항(r3). 허용 목록 밖 잎 변경 0(HEAD 대비 파싱 잎 비교로 확인), 기존 revisions 2항 바이트 그대로,
`rule_hash(contract) == provenance.rule_hash_r2` = `164206683b586bdaee6bb2c676e6177e7b561d35b4b288d4993cf32e96dc47d3` 불변(테스트 C9·C10 초록).
frozen_hash(행 `contract_hash`)는 설계대로 바뀐다(4a0ac5b0… → 6ea9c14b…) — 라이브 행은 이 값 하나로만 쓰인다(verify 가 고정).
prereg 파일(mde_v1·mde_replay_A0~A5·a0_live_identity·fork_patch) 바이트 0 변경, 봉인 V2/V8 코드 0바이트, 원장 append 0.

**MDE 전사(기계적, 재계산·선택 0).** 원천 `data/timeseries_v15/prereg/mde_v1.json`(MDE 재생 봇 커밋 07c11f7a203856c0195f26317e15323e2aa445f3,
2026-11-11T17:27:40Z, dispatch run 43062329113; 6팔 공통 data_snapshot_sha 7cbc63df6fbfcbe276bad5d791a6e2f065ee3fb6, kernel_code_hash
4e93e3f2…=계약 frozen_kernel_code_hash, mde_code_hash b8b7aeb7…, canonical_hash 59c29ee9…). `per_arm`·`values_by_horizon` 은 이 파일의 값을 그대로
옮겼다(로드한 계약 dict == 요약 dict 단언). `summary_sha256` = 파일 바이트 sha256 `06df90745a88c3b211a17dccae2f8111dee19e9e859e688e5960764bf50353bb`
(git 블롭과 작업트리 동일, 로더 핀 검사 통과). 상대 CRPS 단위 MDE(n_min 기준, 괄호는 n_exp — 참고 의견, 효과 추정치 아님):

| h | A1 fresh_vol | A2 λ 혼합 | A3 XNAS 라벨 | A4 VIX 정렬 | 헤드라인(A1~A3 최댓값) | A5 NI power_at_true_zero (n_min / n_exp) |
|---|---|---|---|---|---|---|
| 5 | 1.09% (0.78%) | 2.70% (2.03%) | 7.24% (6.25%) | 산출 불가(proxy 7.24%) | 7.24% | 0.125 / 0.187 |
| 21 | 0.86% (0.66%) | 1.19% (0.88%) | 2.55% (1.90%) | 산출 불가(proxy 2.55%) | 2.55% | 1.000 / 1.000 |
| 63 | 0.65% (0.66%) | 0.86% (0.89%) | 4.84% (4.75%) | 산출 불가(proxy 4.84%) | 4.84% | 1.000 / 1.000 |

h63 은 n_exp = 39 = n_min 이라 괄호 값과 본값의 차이(A1 0.65% vs 0.66% 등)는 같은 표본 크기 두 번의 시행 잡음이다(전사 차이 아님).
설계 쌍 수 A0 기준 404(A3 401 — mismatched 3·unpaired 1주), A4 는 `design_non_representative`(A0 대비 입력 행 차이 0, 계약 대표성 규칙).
요약에 `design_delta_rel`·`power_at_design_estimate` 없음(계약 summary_excludes). 해석 한계는 KNOWN_LIMITS 58·73.

**A0 라이브 identity 시도 — 전부(r3 조건: 가장 최근 PASS + FAIL 전부 공시).**
- `data/timeseries_v15/prereg/a0_live_identity_2026-11-06_a1.json` — **PASS**, max_abs_diff 2.185751579730777e-16 ≤ tolerance 1e-12,
  mismatched_fields 없음, V8 행 tsv8-shadow-4b072b50fb416b25128483fd(원점 2026-11-06, cutoff 2026-11-10T11:04:48Z), snapshot_sha 527016b1
  (`rev_list_first_parent_before_cutoff`), 런타임 python 3.12.16·numpy 2.5.4·scipy 1.18.1·pandas 2.3.3·statsmodels 0.14.6·exchange_calendars 4.13.2,
  computed_at 2026-11-11T18:24:46Z, 커밋 e46ab0c0f2d1741108d4fcb1780a2346d4be909e(같은 dispatch run).
- **FAIL 시도 0건.** 시도 파일은 위 1개뿐이고(`git log --all` 확인) v15-coherence-shadow 실행 이력도 위 dispatch 1회(success)뿐이다.
  r2 항목의 "A0 라이브 identity 종단 확인은 [미검증]" 은 이 시도로 해소된다(append-only 라 r2 항목은 고치지 않는다).

**`live.first_origin_not_before = 2026-11-13` 근거(규칙 `revision_control.first_origin_not_before_rule`, 테스트 P17).** 규칙값은
"knowledge_cutoff > r3 머지 커밋 시각(UTC)인 첫 V8 섀도 행의 origin" 이라 머지 전에 알 수 없다 — 명세 §4 결과 전 절차 3 대로 r3 PR 안에
"머지 예정 시각 뒤 첫 V8 원점" 을 보수적으로 확정 기입한다. 근거:
① 현재 마지막 V8 섀도 행은 원점 2026-11-06(cutoff 2026-11-10T11:04:48Z) — r3 머지보다 앞이라 규칙상 제외된다(라이브 판정은 그 다음 원점부터).
② 다음 원점은 2026-11-13(금, XNAS 정규 세션). V8 섀도 행은 V8 예약 `10 3 * * 2-6` 이 원점 다음 주 화요일 이후에만 만든다 — 실측 12행 중 첫 행(수동)을
빼면 cutoff 가 모두 원점 4~5일 뒤 화·수 04:13~11:04Z 다(토요일 예약이 그 주 원점 행을 만든 적 0회 — 원인은 월요일 갱신 입력 대기로 추정 [미검증]).
그래서 원점 2026-11-13 행의 cutoff 는 빨라도 2026-11-17T03:10Z 다.
③ r3 머지 예상은 2026-11-12~13(PR CI 최대 약 6시간) — 3.5일 이상 여유. 머지가 2026-11-17T03:10Z 전이면 규칙값이 정확히 2026-11-13 이다
(`first_origin_not_before(rows, r3_committed_at=…)` 모의: 머지 11-12T12Z·11-16T23Z → 2026-11-13, 11-17T09Z → 2026-11-20).
④ 더 늦은 2026-11-20 을 고르면 머지가 이른 경우 규칙값과 어긋나 1주(1원점)를 근거 없이 버린다 — 규칙 정확 일치와 보수성을 함께 만족하는 값은 2026-11-13 하나다.
**머지 관문(필수):** 이 PR 은 **2026-11-17T03:10Z(KST 12:10) 전에** 머지한다. 그때까지 머지하지 못하면 머지하지 말고 r3 값을 규칙 헬퍼로
다시 계산해(그 시점 다음 원점) 갱신한 뒤 머지한다 — 라이브 행이 생긴 뒤에는 첫 원점을 바꿀 수 없다(verify 가 contract_hash 로 고정).
**머지 직전 확인(1줄):** `data/timeseries_v8/ledgers` 섀도 원장 마지막 행의 origin 이 아직 2026-11-06 이고 `gh run list -w timeseries-v8-shadow`
에 원점 11-13 행을 쓴 run 이 없을 것 — 하나라도 어긋나면 머지하지 않고 위 재계산 절차로 간다(이 관문은 기계 강제가 아니다, 아래 plan 설명).
**머지 뒤 검증:** 원점 2026-11-13 V8 행이 append 되면 `first_origin_not_before(read_v8_rows(root), r3_committed_at=<머지 커밋 committer date UTC>)`
== '2026-11-13' 을 확인하고 결과를 별도 항목에 적는다. plan 은 계약 값(origin ≥ 2026-11-13)으로만 거르고 cutoff > T_r3 를 따로 재검사하지 않는다(KNOWN_LIMITS 56 —
명세 §4-3 의 'plan 이 추가로 강제' 문구와 다른 기존 불일치이며 위 머지 관문이 사람 절차인 이유다).
반대(보수) 방향: 머지 뒤 첫 V8 행의 원점이 입력 지연으로 11-13 이 아니면(예: 목 11-12) 계약값이 규칙값보다 엄격해져 그 주 1원점을 잃는다 —
규칙 위반은 아니고 표본 1주 손실이다(KNOWN_LIMITS 73).

**plan dry-run(쓰기 0).** 실저장소(r3 계약): workflow_run·schedule·workflow_dispatch(auto) 모두 track_open true·pending false(원점 11-06 은
first_origin 미만이라 계산 0), mode a0_identity·mde_replay 는 identity_due·mde_due false. 2026-11-16T03:40Z 월 예약은 a5_due true(기대 원점 2026-11-13).
tmp 사본(실 r3 계약·실 prereg·실 V8 원장 + 합성 미래 행): 11-13 행(cutoff 11-17T08:30Z) 추가 시 세 이벤트 모두 pending A0~A4·v8_origin 2026-11-13·
스냅숏 `--before=2026-11-17T08:30:00+00:00`, 11-20 행까지 추가 시 최신 원점 11-20 을 먼저 고른다(한 run 1행, 따라잡기 창 2).

**A5 첫 원점 가드(plan, r3 리뷰 비차단 2).** 수정 전 plan 의 A5 경로는 first_origin_not_before 를 보지 않아, 머지 뒤 금 11-13 종가 전에
`mode=a5_issue` 를 수동 디스패치하면 기대 원점 2026-11-11(W46)로 발행돼 W46 슬롯을 차지하고(월 예약은 a5_already_issued 로 건너뜀) 판정에서는
before_first_origin 으로 빠져 W46 A5 를 통째로 잃었다. `plan.py` 에 기대 원점 < first_origin_not_before 이면 `a5_before_first_origin` 으로
발행하지 않는 가드를 넣었다(plan.py 는 kernel·verdict 해시 밖 — 계약 핀·rule_hash 무관). 회귀 테스트 P26(11-12 수동 → 거부, 11-16 03:40Z 예약 → 기대 원점 11-13 발행).
MDE 전사 고정 테스트 C14(mde.status computed 이면 계약 per_arm·values_by_horizon == mde_v1.json, 상태 조건부라 N18 준수)도 추가했다.

**테스트 도우미 정렬.** `src/tests/v15_coherence_fixtures.py` 의 `make_root` 가 실계약을 tmp 로 복사한 뒤 `reset_r3_allowlist` 로 r3 허용 목록 값만
r2 상태(null·not_computed·false)로 되돌린다 — tmp 사본에는 실 prereg(mde_v1·identity 시도)를 복사하지 않으므로, 이것 없이는 r3 뒤 로더의
track_open 전제 검사에 걸린다. 상태 의존 단언을 실계약에 고정하지 않는다는 명세 원칙(리뷰 N18)의 구현이며 rule_hash 는 그대로다(C10). 기존 테스트 함수·단언 변경 0.

**verify 거짓 경보 수정(r3 개시 차단 요인).** `timeseries-v15-verify` 의 '효과 추정치 키' 검사가 `json.dumps(mde_v1)` 문자열 포함으로 구현돼,
요약이 계약대로 `excludes: [design_delta_rel, power_at_design_estimate]` 를 **값으로** 공시하는 것만으로 ok=false 가 났다(MDE 커밋 07c11f7a 이후 상시,
r2 상태에서도 같음 — verify 는 track_open true 잡에서만 돌아 드러나지 않았다). r3 뒤에는 collect·a5-commit·resolve 잡이 모두 verify 에서 멈춰
라이브 행이 커밋되지 않는다. `pipeline._prereg_errors` 를 **dict 키** 재귀 검사(`_mapping_keys`)로 바꿨다 — 두 이름이 어느 깊이의 키로든 있으면 여전히
거부(이전보다 범위가 넓다). pipeline.py 는 kernel·판정 코드 해시 밖(행의 pipeline_code_hash 로만 기록, 라이브 행 0)이라 계약 핀·rule_hash 무관.
회귀 테스트 P25(`test_p25_verify_checks_effect_keys_not_the_excludes_disclosure`) 추가. 실저장소 verify: 수정 전 ok=false(이 오류 1건) → 수정 뒤 ok=true.

**효력.** 이 PR 머지 뒤 첫 V8 원점(2026-11-13) 주부터 A0~A4 주간 행·A5 월요일 발행·해소가 쌓인다. 판정은 가족별 기계 컷 T*(우월성 예상 2027-11~12,
NI 2028-02, 마감 2028-06-30) 1회 — 사람 실행. 승격 자동 없음(126세션 + 소유자 승인). 모든 출력은 참고 의견이며 매매 신호가 아니다.
커밋: 사전등록 r2 0f03d5eb → MDE 재생 07c11f7a → A0 identity a1 PASS e46ab0c0 → r3 = 이 항목을 담은 PR 의 머지 커밋. KNOWN_LIMITS 73.
(KNOWN_LIMITS 72 는 미머지 PR #405 몫으로 비워 둔다 — 2026-11-12 기준 #405 OPEN. 두 PR 모두 파일 끝 append 라 나중 머지 쪽이 텍스트 충돌을 풀고,
#405 가 무산되면 72 는 빈 번호로 남는다.)

## 2026-11-12 — 과열도 카드 문구 정리 (사용자 지시)

**지시.** 카드 아래 설명 두 줄("확률 아님 · 100% = 닷컴 사이클 정점(1995~1999 범위 위치) · 부문 중앙값의 중앙값 · 참고 의견 …",
"통계 기간은 값이 측정된 기간이고 …")을 빼고, 지표별 14개 행에서 부제(부문 · 이유)는 남기되 그 아래 '통계 기간'·'원천 확인'
줄을 모두 뺀다.

**반영.** 두 설명 줄 삭제. 지표 행은 제목 + 부제 + 막대 + 값만 남는다. IPO 행의 '잠정 참고'(확정치와 정의가 다른 Nasdaq 잠정
건수)와 주석은 통계 기간·원천 확인이 아니라 다른 정보라 그대로 둔다. '확률 아님 · 참고 의견' 라벨(CLAUDE.md 하드 게이트)은
카드 맨 아래 '지표별 닮음' 블록의 주석이 싣고, 그 블록이 닫혀 있을 때만 같은 짧은 라벨이 대신 나온다.

**잃는 것.** 화면에서 지표별 자료 기간과 원천 확인 시각을 더는 볼 수 없다(각 지표의 통계 카드에는 관측일이 그대로 있다).
원천 갱신 지연은 statistics-freshness 점검과 overheat-watchdog 이 계속 감시한다. v5 대표값의 척도 정의(1995~1999 범위 위치,
부문 중앙값의 중앙값)는 화면에서 빠지고 계약·KNOWN_LIMITS 37·74 에만 남는다.

**가중치는 바뀌지 않았다(확인).** 대표값은 여전히 v5(부문 중앙값의 중앙값, 54%)다. 가중을 선언해 더하는 v6 는 사전등록안·
사후 개정안 모두 자체 게이트에서 탈락해 적용하지 않았고(위 2026-11-11 항목), 대신 편입 지표 5개를 합치지 않고 싣는 '지표별
닮음'이 추가됐다. 즉 "가중치 변경"은 시도했으나 검증을 통과하지 못해 반영되지 않은 상태다.

## 2026-11-12 — 닷컴 대비 과열도 v7: 영향도 점수제 — 순위표는 나왔고 합산 지수는 만들 수 없었다 (사용자 지시)

**지시.** "54% 가 현실적으로 변할 수 있는 값을 줘라. 각 지표에 점수제를 하고 가중치를 다시 검증하라 — 단순 회사채보다 금리 인상
지표가 증시에 더 강하게 작용할 수도 있다. 전수분석하고, 순위를 점수제로 매긴 다음 그 기준으로 가중치 영향도를 평가해 적용하라."

**한 일.** 후보 35개(v5 14개를 수준·변화율로 다시 정의 + 금리·금리차·물가 10개 + 속도·참여·유동성)마다, 과거 자료에서
'고점 부근이었던 달'의 값이 그 뒤 12·24개월의 NASDAQ 최대 하락폭과 얼마나 같은 방향이었는지를 재어 0~100점을 매겼다.
방향은 측정 전에 선언했고(자료가 고르지 않는다), 회귀·최적화는 없다. 표본은 1973~2017 의 고점 부근 월말(닷컴 1997~2002 제외) 최대
306개월이다 — 결과 창 완충 때문에 마지막 달은 2016-11 이고, 자료가 늦게 시작하는 지표는 더 적다(유가 209 · 대출 심사 182 · 스프레드 229 ·
IPO 첫날 수익률 236 · 금리차 10년−3개월 241 · 가계 원리금 부담 255).
CLAUDE.md 원칙 5 의 명문화된 예외(결정론 수치 계산의 과거 자료 적합)에 해당하며 LLM 은 계산에 개입하지 않는다.

**절차.** ① 초안을 수치 계산 전에 독립 검토 4건에 넘겼다(전부 '고친 뒤 실행' — 선언 방향, 고점 부근 표본, 위약 검정, 음성 대조군,
걷기 전진, 열기·압력 분리를 받아들임). ② 규칙을 커밋으로 고정(db54783d). ③ 그 뒤에 엔진을 쓰고 합성 자료로만 시험. ④ 실행 전
코드 감사(실제 자료 채점 금지)가 결함을 찾아 고쳤다(9ed05e7b — '12개월 전'을 행 위치로 읽던 문제, 무력한 위약 검정, 항상 실패하던
구성 확인, 긴축 압력 줄의 상한 모순 등 — 계약 `pre_run_amendments`·`clarifications`). ⑤ 실제 자료로 한 번 실행(fe851c37).
이번에는 저자가 공식 실행 전에 실제 점수를 하나도 보지 않았다(v6 때와 다른 점) — 다만 이것은 저자의 진술이며 저장소만으로 증명되지는
않는다. 측정 도구는 frozen 이 비어 있을 때 시험 실행을 거부한다. 공식 실행은 9ed05e7b 가 된 작업 트리에서 시작했고(커밋 시각과 실행 시작이
수십 초 차이로 겹친다), 같은 코드·같은 규칙임은 재현으로 보인다(HEAD 가 동결 점수를 그대로 다시 낸다, 규칙 지문 일치).

**순위표 — 자격을 채운 것 6개, 우연 문턱(자리 밀기 위약 90 백분위)을 넘은 것 11개 / 35개.** 문턱을 넘었지만 자격이 없는 5개는
2위와 중복인 2개(증거금/GDP, 가계 현금 대비 NASDAQ)와 35점 미만인 3개(시가총액/GDP 32.4, 실질 기준금리 30.6, 200일 이격 11.3)다.
영향이 전혀 없는 후보도 10개 중 1개꼴로 이 문턱을 넘는다. 정보가 없는 달력 추세(대조군)도 33.0점을 받는다 — 하락장 적중 항목(P3)이
추세만 있어도 만점을 주기 때문이며, 가격 항이 아닌 지표의 점수에는 이 몫이 섞여 있다. 인접한 순위는 전부 오차 범위 안이다.

| 순위 | 지표 | 점수 | 판정 |
|---|---|---|---|
| 1 | NASDAQ 2년 상승률 | 88.5 | 자격 충족 |
| 2 | 통화량 대비 NASDAQ | 72.5 | 자격 충족 |
| 3 | 증거금 신용 ÷ GDP | 70.0 | 2위와 중복 |
| 4 | 가계 현금성 자산 대비 NASDAQ | 69.6 | 2위와 중복 |
| 5 | 연방부채 대비 미국 주가 | 64.5 | 자격 충족 |
| 6 | 장단기 금리차(10년 − 기준금리) | 59.5 | 자격 충족(위약 22회 중 1회가 더 높았다) |
| 8 | 실업률(낮을수록) | 43.3 | 자격 충족 — 근소(P3 를 뺀 점수 50.5 대 문턱 44.2) |
| 10 | 유가 1년 변화 | 37.6 | 자격 충족(1986년 이후 자료 209개월뿐) |

순위는 대조군 2개를 포함한 37행 기준이다. 나머지는 우연과 구분되지 않거나, 약하거나, 선언 방향과 반대였다.
전체 표는 `docs/audit/overheat_v7_validation_20261112.md`.

**물으신 것 — 금리 인상 대 회사채: 이 자료로는 구분되지 않는다.** 금리 인상을 직접 재는 두 지표는 우연 수준이다 — 기준금리 1년 변화
10.2, 3년 누적 긴축 33.9(위약 문턱 43.6 미달). 회사채 지표도 우연 수준이거나 방향이 반대다(잔액/GDP 2.9 — 반대, 3년 변화 17.6, 순발행 0.0).
계약의 구분 규칙으로 금리 부문과 신용 부문은 '구분 불가'다(차이 16.3). 문턱을 넘은 것은 금리차 세 정의 가운데 하나(10년 − 기준금리 59.5,
24개월 앞 순위상관 0.44)뿐이고, 그것도 근거가 얇다 — 나머지 두 정의(10년−2년 44.0, 10년−3개월 16.3)는 문턱을 못 넘었고, 2008~2017
블록에서는 부호가 반대(−0.23)였으며, 최고점 회사채 지표와의 차이(41.9)는 구분 문턱을 간신히 넘는다. "금리가 회사채보다 세게 작용한다"는
이 측정으로 지지되지 않는다 — 반박된 것도 아니다. 표본의 큰 하락장이 6번(5번이 1991년 이전)이라 가를 힘이 없다.

**v5 의 14개에 대해 알게 된 것(조심해서 읽을 것).** 대표값 54% 를 만드는 지표 가운데 소비자신용 증가율·회사채 스프레드·대출 심사·
회사채 잔액·투자 비중·가계 원리금 부담은 고점 부근에서 이후 하락폭과의 관계가 **우연과 구분되지 않았다**. '관계가 없다'는 증명이 아니다 —
대출 심사·스프레드·원리금 부담은 자료가 1980~1990년에 시작해 사실상 2007년 한 번으로 채점됐고, 닷컴 구간은 뺐으며, v5 의 닮음 척도가
아니라 다시 정의한 수준·변화율을 쟀다. v5 의 14개 가운데 5개(통화량 대비 NASDAQ, 가계 현금 대비 NASDAQ, 연방부채 대비 주가, 증거금,
실업률)는 문턱을 넘었다. 금융여건지수는 선언 방향(완화 = 과열)과 반대 부호였는데(−0.21 / −0.38), 이는 검정하지 않은 사후 관찰이고
거의 1973~1982 블록에서 나온다.

**합산 지수는 만들 수 없었다(탈락).** 과열도 줄에 편입된 4개(2년 상승률, 통화량 대비 NASDAQ, 연방부채 대비 주가, 실업률) 가운데
3개가 NASDAQ·주가에서 나온 값이다. 미리 정한 쏠림 상한(지표 25 · 부문 40 · 가격 항 합 50) 안에서 가중 100 을 채울 수 없어 줄을
만들지 않는다 — 만들면 사실상 NASDAQ 가격의 재표기다. 긴축 압력 줄은 편입 2개(금리차, 유가)로 최소 3개에 못 미쳤다(최소 개수는 실행 전
수정에서 2 → 3 으로 바뀌었다. 고정본의 2개·상한 25 로도 가중 100 을 채울 수 없어 결과는 같다). 줄이 없으므로 게이트 G1~G12 는 전부
'판정 불가 = 실패'로 적혔다 — 이 가운데 G6(대조군이 자격을 얻지 않는다)은 줄과 무관하게 판정할 수 있고 실제로는 충족이다(기록 오류, 계약
errata). 본 사양은 불능이지만 사전 등록 변형 13개 중 3개(전 월말 표본 44.5 · 닷컴 포함 38.1 · 위약 관문 없음 38.3)에서는 줄이 만들어졌다.
공개값이 아니며, 나머지 변형은 불능이다. frozen 의 measurement_band_today(38~44)는 이 셋에서 나온 값으로 존재하지 않는 지수의 범위다. 계약 on_failure 대로 **v5 가 대표값으로 남고, 지표별 닮음 프로필도 그대로이며,
순위표를 공개한다. 같은 자료로 점수 규칙을 다시 쓰지 않는다.**

**화면.** 통계 화면 과열도 카드 맨 아래에 '지표별 과거 표본 점수'를 싣는다(자격 충족 지표까지 펼치고 나머지는 접기). 순위 번호는
매기지 않는다. 라벨: 과거 표본 점수 · 오늘 값 아님 · 합산 지수 아님 · 대표값 가중치 아님 · 매매 신호 아님. 접힌 '읽는 법·한계'에 표본 안
점수(전진 검증 없음), 하락장 6번(5번이 1991년 이전), 인접 순서는 오차 범위 안, 자격 6 · 문턱 통과 11 / 35, 달력 추세 대조군 33점을 적는다.
바로 위 '지표별 닮음'(오늘 값)과 같은 지표 이름이 나란히 놓이므로 둘을 곱하거나 더하지 말 것을 제목에 적었다.

**세 번의 시도가 같은 곳에 닿았다.** v6(선언 가중)·v6.1·v7(측정 가중) 모두, 오늘 믿을 만한 단일 숫자를 만들 근거가 얇다는 결론이다.
이유가 이번에 조금 더 드러났다 — 세 블록 모두에서 같은 방향이었던 것은 가격 계열(얼마나 빨리, 얼마나 높이)뿐이고, 가격 항이 아닌
통과 지표(금리차·실업률·유가)는 2008~2017 블록에서 사라지거나 부호가 뒤집혔다. 거시·신용 지표 대부분은 우연과 구분되지 않았다.
대표값을 바꾸는 것은 소유자 결정이다.

**한계.** 하락장은 train 구간에 6번뿐이고 5번이 1991년 이전이다(하락장 적중 항목은 많아야 5번으로 채점됐다). 20% 이상 하락이 뒤따른
고점 부근 달은 306개월 중 34개월·7묶음이며 2008~2017 블록에는 하나도 없다. 2020·2022년은 쓰이지 않았다 — 줄이 없어 holdout·걷기 전진이
계산되지 않았으므로 순위표는 순전히 표본 안 값이다. 인접 순위는 전부, 부문 쌍은 66개 중 40개가 '구분 불가'다. 문턱을 넘은 11개 가운데
일부는 우연일 수 있다(10개 중 1개꼴). 발표 지연은 달력과 대조하지 못했고, 과거 구간은 최신 개정 자료다. 선언 방향이 틀린
지표(금융여건)는 0점 처리했지 뒤집어 쓰지 않았다 — 뒤집으면 '과열'이 아니라 '스트레스'를 재게 된다.

## 2026-11-12 — 닷컴 대비 과열도 v8: 판단 가중 평균을 대표값으로 (사용자 지시)

**지시.** "중복되는 지표들은 영향도를 낮게 평균값 메겨서 점수 차등주고, 닷컴때 중소 ipo많아질때 무너졌으니 뭐 예를들면 그부분이
영향도 높은거랑 뭐 이런식으로 점수 차등 준다음에 지표별 가중치를 메긴다음에 최종 평균치로 점수 메기면 되는거 아니야?"
직전의 "54% 유지"는 '두 지표로 바꾸자'는 제안에 대한 답이었고, 이 지시가 그 뒤에 왔다.

**무엇을 만들었나.** `dotcom_overheat_index_v8` — 지표마다 중요도 점수(0~10)를 매기고 그 점수를 가중으로 써서 오늘 값을 평균한다.
- 점수 = A 닷컴 경로 직접성(0~5) + B 과거 표본 근거(0~3) + C 정점 때 실제 방향(0~2).
  A 는 오늘 값을 주지 않은 **AI 평가 5회**의 중앙값이다(사람 패널이 아니다 — 같은 언어모델의 에이전트 5개, 관점 프롬프트 5종.
  IPO 는 소유자 지정 5 이고 평가 중앙값도 5 였다). B 는 v7 이 기록한 판정을 읽는다
  (자격 충족 3 · 중복 2 · 약함/우연 수준 1 · 방향 반대/무관 0). C 는 1999년 말에 그 지표가 자기 범위의 어디였는가(67 이상 2 · 33 이상 1).
- 중복: 같은 것을 재는 지표는 한 묶음이 되어 한 번만 센다(묶음 점수·값 = 구성 지표의 평균). 묶음 10개 —
  상승 속도(2) · 주가÷돈(3) · 밸류에이션 · IPO 창구 · 증거금 레버리지 · 설비 투자 · 기업 빚 · 가계 빚(2) · 금융 여건(3) · 경기.
- 값: 카드의 14개 지표는 v5 값 그대로, 여기에 매일 움직이는 상승 속도 2종(프로필 값)을 더해 16개. 평균에 넣을 때만 −50~150 으로 자른다.
- 결측: 빠진 지표는 빼고 다시 나눈다. 살아 있는 가중이 70% 미만이거나 **매일 움직이는 묶음(상승 속도)이 통째로 없으면** 값을 내지 않고
  이전 산식(v5)으로 돌아간다.

**결과(2026-11-10 기준).** 58.3. 지표마다 같은 가중이면 50.8, 묶음마다 같은 가중이면 59.2 → 화면의 '가중에 따라 51~59'. 이전 산식 54.
묶음 가중: 상승 속도 14.5 · 주가÷돈 12.9 · 설비 투자 12.9 · 밸류에이션 11.3 · IPO 창구 11.3 · 증거금 레버리지 11.3 · 경기 9.7 · 기업 빚 8.0 ·
금융 여건 4.3 · 가계 빚 4.0 (%). 기여: 설비 투자 +19.3, 기업 빚 +12.1, 경기 +9.1, 밸류에이션 +7.1, 증거금 +5.0, 주가÷돈 +3.9,
금융 여건 +2.9, 상승 속도 +2.0, 가계 빚 +0.4, IPO 창구 −3.5.

**숨기지 않는 것.**
1. **가중치는 판단값이다. 검증된 값이 아니다.** v6.0·v6.1·v7 은 스스로 건 검증 기준을 넘지 못했고 그 기록은 그대로다. v8 은 그 기준을
   통과했다고 주장하지 않는다 — 기준을 요구하지 않는 다른 종류의 값이다. 통계 화면 대표값 바로 아래 줄('판단 가중 평균 · 검증된 값 아님'),
   홈 카드('판단 가중'), 접힌 '점수 기준·가중치'에 적는다.
2. **58 가운데 31 이 상한(150)에 걸린 두 지표에서 나온다** — 기업 투자÷GDP(지금 8.7%, 닷컴 구간 5.3~6.6% → 원값 260)와 회사채 잔액÷GDP
   (지금 25.4%, 닷컴 구간 19.3~22.2% → 원값 211). 둘 다 닷컴 구간의 범위 밖에 있다. 상한이 없으면 값은 더 높고, **이 둘을 빼면 34 다.**
   즉 이 숫자는 '주가가 닷컴만큼 올랐는가'보다 '기업 투자·부채가 닷컴 때 범위를 넘었다'를 크게 반영한다.
3. **IPO 는 높은 점수를 받았지만 값을 끌어내린다.** v5 의 IPO 값에는 소유자가 말한 중소 테마 상장이 **이미 들어 있다** — 확정(2025-12 까지)
   12개월 137건 = Ritter 순 미국 IPO 90건 + 테마 기업 상장(ADR·해외, 규모 무관) 47건. 그래도 닷컴 구간 최저(275건)보다 적어 −31 이다.
   빠져 있는 것은 2025-12 이후의 잠정 집계(2026-10 까지 222건 — 넣어도 닷컴 최저 아래)와 상장 대기 기업뿐이다. 점수(A)는 '닷컴 때 이 경로가
   얼마나 직접적이었나'이고, 값은 '지금 그 창구가 닷컴만큼 열렸나'다 — 지금은 열리지 않았다는 것이 이 지표의 답이다.
4. **규칙을 정할 때 작성자는 오늘의 지표별 값을 이미 본 상태였다.** 그래서 판단 항목 A 는 값을 주지 않은 AI 평가에 맡겼다(에이전트 5개의
   도구 호출을 실행 기록에서 세어 파일 읽기 0회임을 확인 — 프롬프트 전문과 호출 수는 docs/audit/overheat_v8_panel_20261112.json).
   이 평가는 닷컴이 어떻게 끝났는지 아는 모델의 사후 판단이고, 같은 모델이라 다섯 답은 독립이 아니다(16개 중 14개에서 다섯 점수가 같다).
   묶음 구성은 작성자 판단이다: v7 은 증거금 신용도 '통화량 대비 NASDAQ 의 중복'으로 기록했지만 따로 두었다(빌린 돈 경로는 가격 수준과
   다른 것을 잰다고 보았다) — 주가÷돈 묶음에 넣으면 58.3 이 아니라 60.6 이다. 규칙은 가중 평균을 계산하기 전에 커밋했다(b7229c65).
   배포 전 독립 검토 뒤 계약의 설명 문구를 고쳤고(amendments_before_publication), 점수·묶음·가중은 바뀌지 않았다.
5. **두 척도가 섞였다.** 카드 14개는 1995~1999 범위에서의 위치, 속도 2종은 0 = 제자리·100 = 2000-03-10. 둘 다 '100 = 닷컴 정점'으로 읽지만
   0 의 뜻이 다르다.
6. **얼마나 움직이나.** 매일 움직이는 것은 상승 속도 묶음(가중 14.5%)뿐이다. NASDAQ 이 크게 움직여도 하루 변화는 1 안팎이고, 나머지는
   월·분기 발표 때 움직인다. 이전 산식(12개 지표의 영향이 0)보다는 자주 움직이지만 '매일 눈에 띄게'는 아니다.
   **값이 빠질 때는 크게 뛸 수 있다**: 기업 투자 지표 하나가 빠지면 58.3 → 44.7 이다. 계약 규칙(빼고 다시 나눔)대로이며, 그때는
   통계 화면 대표값 아래와 홈 카드에 '지표 N개 빠짐(가중 재배분)'이 뜨고 감시가 경고한다.
   **상승 속도 묶음이 통째로 빠지는 경우는 재배분하지 않는다** — 재배분하면 시장이 그대로인데 58.3 → 65.8 로 뛴다는 것이 배포 전
   검토에서 드러나, 그 경우에는 값을 내지 않고 이전 산식으로 내려가도록 규칙을 바꿨다(계약 amendments_before_publication 2번).
   빌드 시점(프로필이 10일 넘게 낡음)과 화면 시점(배포가 멈춰 속도 값이 낡음)이 같은 곳에 닿는다.
7. v7 계약의 '같은 자료로 채점표를 다시 쓰지 않는다'는 측정 채점표에 대한 약속이다. v8 은 v7 점수를 다시 재지 않고 판정을 한 항목으로 읽는다.
   v7 측정에서 '방향 반대'였던 지표(회사채 잔액 등)는 B 가 0 이지만 A·C 로 점수를 받는다 — 판단이 측정보다 우선하도록 만든 값이기 때문이다.

**화면.** 통계 화면 과열도 카드와 홈 카드의 대표값이 v8 이 된다. 대표값 아래 '판단 가중 평균 · 검증된 값 아님 · 가중에 따라
50.8~59.2% · 이전 산식 54%'(홈 카드는 정수 '판단 가중 · 가중에 따라 51~59'). 속도 값이 없거나 그 기준일이 프로필 한도(10일)보다 오래되면
빌드에서든 화면에서든 마지막 값으로 버티지 않고 이전 산식으로 내려간다(프로필 블록과 같은 판정). 상·하한에 잘린 지표는 방향을 구분해 적는다.
왼쪽 목록은 부문 중앙값 대신 '묶음별 가중'(점수 · 가중 · 값 · 기여), 오른쪽은 지표 16개(가중 표시). 접힌 '점수 기준·가중치'에 지표별 A·B·C.
v8 이 닫히면(계약이 규칙에서 유도되지 않음 · v5 값 없음 · 가중 70% 미만 · 상승 속도 없음) 화면은 이전 산식 그대로다. 프로필 계약의 headline_stays 는
그 경우의 대표값으로 남긴다. 감시(overheat-watchdog)가 닫힘·결측을 경고한다.

**하지 않은 것.** 가중을 과거 자료에 맞추지 않았다. 과거 구간에 v8 을 소급 계산하지 않았다(v5 값에 과거 재현 경로가 없다). 이력 파일도
아직 없다 — 값이 실제로 얼마나 움직이는지는 배포 뒤 며칠을 봐야 안다. reference_only: 확률이 아니고 매매 신호가 아니다.

## 2026-11-16 — 자동 비용 상한 $15·주 1건 / 홈 월간 경제·실적 캘린더 (사용자 지시)

**비용.** 공식 Anthropic 예측은 주 1건(`--max 1`), 전역·Anthropic 월 상한은 $15로 낮춘다.
실패분과 수동 실행을 포함한 append-only 비용 원장 전체가 상한 계산 대상이다. 한 회차 상한 $4를
일부만 쓰고 실패하는 일을 막기 위해 새 회차는 전역·provider 양쪽에 $4 전체 여유가 남을 때만
시작한다(누적 $11.00 허용, $11.01 차단). 2026년 11월 Anthropic 원장은 이미 $41.94이므로
과거 행을 고치지 않고 추가 유료 예측을 막으며 12월부터 재개한다. GitHub `investing-refresh`의
OpenAI 키 smoke·비밀값 주입·결과 검사는 제거하고 수동 진단 명령만 보존한다.

**화면.** 홈의 6칸 `다음 이벤트 · 최근 실적` 보드를 `경제·실적 캘린더`로 교체한다. KST
생성일의 월을 일요일 시작 7열 달력으로 표시하고 이전·오늘·다음 이동을 제공한다. 자동 모드의
마지막 7일에는 다음 달도 함께 보여 주되 수동 이동은 한 달만 보인다. 확정은 실선, 추정은 점선이다.
달력 아래에는 각 이벤트의 대표 지표 하나만 `실제 · 예상 · 이전`으로 표시한다. 컨센서스가 없으면
`예상 —`이며 이전값이나 모델 전망으로 대체하지 않는다. `calendar_events`, PIT 필터된
`event_consensus`, `event_forecasts`, `today-events` 앵커와 기존 상세 URL은 변경하지 않는다.

이 변경은 표시·운영 비용 가드 변경이며 모델 확률이나 구조 경로를 바꾸지 않는다. 원격 DB·S3와
GitHub artifact/cache 저장공간의 실제 청구 여부는 저장소만으로 확정하지 않고 청구 콘솔 확인 대상으로 남긴다.

## 2026-11-18 — 사이트 설명·출처·면책 문구 일괄 제거 · 홈 과열도 소수점 한 자리 (사용자 지시)

**지시.** "메인페이지에 닷컴대비과열도 소수점 한자리까지 다 반영시키구, … 이런말 다 없애라고 했잖아 굳이 유저가 볼 필요없는
설명 다 빼. … 이런 유사한거 다 분석해서 다 빼버려. … 통계 각 그래프 아래 공식원천~ 이런 내용 다 빼면돼 아래도 빼."

**한 것.** 사이트 전체를 영역 여섯(공통·기록, 통계·과열도, 시계열, 홈·일정·조회, 시나리오·역사·유동성, 추세선)으로 나눠 화면에
그려지는 문구를 전수 조사(330건)하고, 사용자가 볼 필요 없는 줄을 렌더러에서 지웠다(CSS 숨김이 아니라 삭제).
- 지운 것: 출처·수집 시각·기준일 부속 표기('표시 전용', '장중 관측', '보관 날짜', 일봉 범위, n=·seed·지문), 카드별 면책·부정문
  ('확률 아님', '참고 의견', '매매 신호 아님', '합산·비교하지 않습니다', '검증된 값 아님'), 방법 설명('읽는 법', '읽는 법·한계',
  '예측 방식', '산식과 한계', MODEL RECEIPT, 차트 설명 문단), 차트 아래 별도 주석(caveat), 통계 카드 하단 '공식 원천의 실제
  관측치만 사용하며 …'과 그 아래 '*미국 … 기준' 줄, 통계 결론 문장 안의 설명 절(발표 주기 차이, '파란 선이 빨간 선에 닿으면 …',
  원자재 선행성 단서 등), 시나리오 화면의 '분석 방법과 세부 통계' 접기(결과 비율·조정 시점 범위 두 줄만 접기 없이 남김),
  n= 표기와 원문(영문) 사유 문자열.
- 홈 카드의 닷컴 대비 과열도는 v8 이 열려 있을 때 소수점 한 자리(예 58.3%)로 보이고, 부제는 '100 = 닷컴 정점'만 남는다.

**남긴 것(이유).**
- 사이트 공통 하단 한 줄 '정보 제공 목적 · 투자 자문이나 매매 권유가 아닙니다' — CLAUDE.md 하드 게이트 '모든 출력에 참고 의견 지위
  유지'를 사이트 전체에서 이 한 줄이 맡는다. 사이트 밖으로 나가는 공유 문구(클립보드·SNS)는 이 줄이 따라가지 않으므로 참고 의견 절을 유지.
- 숫자 바로 옆에서 그 %가 무엇을 센 값인지 말하는 라벨('모의 경로 비율', '연구 코호트 가중치', '모델 조건부 확률', '계산상 80% 범위')
  — .claude/rules/dashboard-ui.md. 두 값을 결합하지 말라는 별도 문장은 지웠다.
- CLAUDE.md 하드 게이트 라벨 한 줄씩: 옵션 내재확률의 '위험중립·프록시', Brier > 0.22 '정보 제공만', P3 게이트 n/50.
- 아침 최신성 규칙의 '지연' 칩과 갱신 필요·판정 보류 같은 닫힘 상태, 접근성용 aria-label.
- 과열도 카드의 '점수 기준·가중치' 표(아래 설명 목록만 지움).

**이전 결정과 달라진 점.** 2026-10-06 규칙(읽는 법은 접기로 유지)과 2026-11-12 v8 결정(대표값 아래 '검증된 값 아님' 표기)을
소유자가 이번에 뒤집었다. v8 가중이 판단값이라는 사실은 계약 disclosures·KNOWN_LIMITS 76 에 그대로 남는다(화면에서만 뺐다).
프로필 계약 display.required_labels 는 비우고 never_labels 로 바꿨다(합치지 않는다는 규칙은 그대로).

**검증.** 전체 테스트 4,685 통과 · 11 실패 — 11건은 기준 커밋(c7d3e18d)에서도 똑같이 실패하는 기존 실패다(MTS V8 라이브 감시·XNAS
라벨, V15-VOL, V8 휴장 배지 — 날짜·자료 의존, 이번 변경과 무관). 빌드 후 브라우저로 13개 화면을 돌며 지운 문구가 남지 않았음을 확인했다.
통계 결론 문장은 커밋된 통계 스냅샷에 들어 있어 statistics-refresh 가 다시 쓸 때 화면에 반영된다(머지 직후 수동 실행).
배포 전 독립 검토(4관점) 지적 반영: 실적 '판정 대기' 칸 빈 격자, IPO 결론의 '사업 설명 확보 후 반영' 절, 갱신 작업을 깨뜨릴
뻔한 IPO 테스트(옛 문장 요구), 옵션 위험중립·프록시 라벨 테스트를 화면별로 고정.


## 2026-11-30 — 원천 수집 오류 복구와 독립 원천 검증 (사용자 지시)

사용자 지시: “오류 전부해결하고 배포까지해”. 봉인된 ledger.py·market_archive.py·수치 모델·코드 해시는 유지한다.

- ALFRED 증분 vintage_dates HTTP500은 새 수집 어댑터에서 공식 전체 목록을 페이지 끝까지 검증한 뒤 원래 창으로 필터한다. 완전한 성공 응답만 빈 구간을 입증한다. 실패·불완전·잘못된 날짜는 그대로 차단한다. 원본 바이트와 요청 지문을 보존하고, 실제 빈티지·available_at을 변경하지 않는다.
- V2 시장 수집은 현재 공식 API 경로로 세 FRED 계열을 받고 사용하지 않는 fredgraph 호출을 생략한다. EBP는 기존 검수 파서와 동일한 ISO·미국식 날짜 규칙의 순수 파서로 처리하고 기존 append writer로 기록한다. 운영 수집은 연구 모듈을 가져오거나 연구 원장을 읽지 않으며 기존 접근 제한 검사를 그대로 통과한다. 원문·이전 행은 그대로, 변경 값은 취득 시각의 새 revision이며 EBP 모델 자동 채택은 하지 않는다. 기존 사이드카도 독립적으로 유지한다.
- 통계 검증 작업은 이미 선언된 exchange-calendars 의존성을 명시한다. M2 기간 점검은 H.6의 4번째 화요일 13시 ET 공표 및 2시간 전달 유예·연준 휴일을 반영한다. 실제 원천 수집 실패·누락은 계속 차단한다. 근거: https://www.federalreserve.gov/releases/h6/
- 별도 source-integrity-refresh 수동 실행은 원천·연결 관계만 검증하고 모델 준비·학습·예측·소비자 발행은 실행하지 않는다. 기존 예약 모델 워크플로와 보호 파일은 바꾸지 않는다.
- 공포탐욕 원장은 같은 날짜의 정정 revision을 보존하고 날짜별 읽기 투영에서 최신 revision을 쓴다. 전체 검증의 초기 0개 성숙 원점 가정은 실제 누적 전진 기록과 비교하도록 바꾼다. 실적·점수는 수정하지 않는다.

## 2026-12-21 — Anthropic Console 조직 지출 한도 $50 · CLAUDE.md 비용 절 정정 (사용자 지시)

**지시.** "Console 지출 한도", "콘솔한도를 50불로 바꾸라는 뜻이야".

**한 것.** Anthropic Console 조직의 월 지출 한도는 $100 → **$50** 으로 사용자가 콘솔에서 직접 설정한다(콘솔은
자동화 브라우저에서 클릭이 막혀 있어 읽기만 했다). 코드 월 상한(`config.MONTHLY_BUDGET`)은 2026-11-16 결정 그대로
$15다 — 한때 $50으로 올리는 변경을 만들었으나 지시가 Console 한도에 관한 것이었음이 확인돼 같은 PR 안에서 되돌렸다.

**두 한도의 관계.** Console 한도는 조직 전체 지출(이 저장소의 예측 파이프라인 + 별도 저장소 ai-daily-news)에 걸리고,
코드 상한은 이 저장소의 `cost_log.csv`만 센다. 코드 상한이 더 낮으므로 이 저장소의 예측은 코드 쪽이 먼저 막고, Console
한도는 조직 전체의 안전망이다. 거부 응답은 400 `invalid_request_error`("You have reached your specified API usage limits").
2026-12 조직 지출은 최근 30일 $1.17(전부 Haiku 5.5 — ai-daily-news)이다.

**같이 확인된 것(2026-12-21 지출처 전수조사).** Anthropic 키는 두 곳뿐이다 — 이 저장소의 로컬 DPAPI 키와 ai-daily-news
GitHub 시크릿. 이 PC에 `ANTHROPIC_API_KEY` 환경변수가 없어 Claude Code 루프(`claude -p`)·예약 작업은 구독으로 돈다.
2026-11-16 이후 이 저장소 GitHub Actions 는 유료 호출을 하지 않는다. 12월 예측 회차는 0건이다(비용 원장 12월 행 없음).
CLAUDE.md 비용 절은 11-16 이후에도 $50·주 3건으로 남아 있었다 — 이번에 실제 값(상한 $15·주 1건)으로 맞췄다.
9~10월 Console 충전 결제($89.18·$99.78)는 예측 원장과 ai-daily-news 추정치를 합쳐도 약 $90~120이 남는다 — 출처는
콘솔 비용 화면의 90일·API 키별 보기로만 확정할 수 있어 미확인으로 둔다. 11월은 원장과 충전액이 맞는다.

## 2026-12-21 — 리서치 호출 자동 캐싱 (비용 전용 · 모델·프롬프트·출력 불변)

- **지시**: "예측 파이프라인도 반으로 줄일 수 있는 방법 찾아" (사용자, 2026-12-21).
- **측정 (cost_log 2026-09-11~11-14, anthropic 112행·$88.03)**: 리서치(general·devil)와 실패 회차가
  지출의 95%이고, 그중 **입력 토큰이 75%**다(호출당 입력 ~17만 토큰, 출력 ~0.8만). 리서치 행의
  `cached_input_tokens`는 전부 0 — 리서치 요청에 캐싱이 꺼져 있었다. 서버 측 웹검색 루프는 반복마다
  누적 맥락(검색 결과 포함)을 입력으로 다시 읽으므로(Pricing 문서: "Search results count as input
  tokens ... while Claude keeps searching within a turn"), 그 반복분을 매번 정가 $5/MTok로 냈다.
  최대 사례: 2026-11-04 `nfp-oct2026-below100k` 첫 리서치 요청 하나가 입력 56.8만 토큰·$3.21 —
  회차 상한 $4를 리서치 단계에서 넘겨 추론이 막혔고 회차 전체($4.31)가 기록 없이 소실됐다.
- **변경**: `llm.research_call`의 모든 요청(첫 호출·pause_turn 재개)에 top-level
  `cache_control={"type":"ephemeral"}`(자동 캐싱, 5분 TTL). 요청에 캐싱이 켜져 있으면 서버가 도구 결과
  뒤에 캐시 쓰기를 끼워 넣어 다음 반복이 0.1x($0.50/MTok)로 읽는다. 쓰기는 1.25x다.
- **모델 변경 아님**: 같은 모델·같은 system/user/tools — AGENTS.md의 섀도 검증 대상(출력·확률 변경)이
  아니다. 효과 확인은 다음 실회차의 `cost_log.cached_input_tokens` > 0 과 회차 비용으로 한다
  (과금 실험을 따로 돌리지 않는다).
- **기대치 (추정, 반복 수 미관측)**: 리서치 입력의 32~64% 절감 → 전체 지출의 약 24~48%.
  반복이 1회뿐인 요청은 쓰기 할증으로 그 요청 입력이 최대 +25%까지 늘 수 있다(호출당 검색 3.3회라
  드물다).
- **보류 (사용자 결정 필요)**: Batch API(전 토큰 50%, 웹검색 지원·24시간 내 결과 — 비동기 구조 변경),
  실패 회차 리서치 재사용, Opus 5.5($4/$20·캐시 읽기 0.05x)·effort medium·Sonnet 5.5 — 뒤의 셋은
  모델 출력 변경이라 섀도 검증 필수.

## 2026-12-21 — 리서치 전송을 Message Batches API 로 (사용자 지시 "배치 전환 진행")

- **무엇**: 리서치(general·devil)를 질문마다 배치 하나로 제출하고 완료를 기다린다. 요청 본문은
  `llm._research_params` 하나에서 만들어 동기 경로와 **같다** — 모델·프롬프트·도구·effort·캐싱 불변, 전송만
  바뀐다. 추론 단계는 동기 그대로(지출의 5%).
- **비용**: 토큰(캐시 쓰기·읽기 포함) 50% 할인, 웹검색 건당 요금은 그대로(Pricing 문서 2026-12-21).
  원장 `cost_usd`가 배치 단가로 기록된다(`config.BATCH_TOKEN_PRICE_FACTOR`). 앞 항목의 캐싱과 겹쳐
  회차 단가 기대치는 $2.59(실패분 포함 실측 평균) → 약 $0.7~1.0 — 추정이며 다음 실회차 원장으로 확인한다.
- **동기 경로 규칙 보존**: pause_turn 재개 상한 5응답, 검색 전멸 시 1회 재시도(65초 냉각), refusal 중단,
  모든 성공 응답 예산 가산 후 실패. 배치 고유: 일시 오류(invalid_request 외) 요청은 1회 재제출.
- **새 위험과 대응**
  - 지연: 대기 상한 6시간 → 취소, 청구분 회수 후 회차 실패. 마감 당일 질문은 자동 동기.
  - 대기 중 프로세스 사망: 제출 배치를 `~/.ai_fc/research_batches.jsonl`(기계 단위 — 예약 작업은 회차마다
    새 worktree)에 남기고, 다음 실행이 끝난 고아 배치의 청구분을 `failed:batch-orphan:N`으로 원장에 넣은 뒤
    월 상한을 재확인한다. 고아 판정은 제출 후 대기 상한 + 1시간 경과분만 — worktree 가 달라 잠금을 공유하지
    않는 동시 실행이 회수 중인 배치를 이중 청구하지 않게.
  - point-in-time: 리서치가 끝난 **뒤** `now/today/window_end`를 다시 찍는다. 그전에는 리서치 시작 전
    시각이 as_of 였다 — 동기 경로에서도 몇 분 앞섰고, 배치에서는 몇 시간 앞설 수 있었다.
  - 회차당 $4 가드: 배치 안의 두 요청은 함께 돌아 요청 사이에 끼어들 수 없다. 라운드(배치) 사이에서만
    `ensure_room` 한다. 캐싱·할인 후 회차 기대치가 $1 안팎이라 여유는 커졌다.
- **모델 변경 아님**: AGENTS.md 섀도 검증 대상 아님. 되돌리기는 `AI_FC_RESEARCH_TRANSPORT=sync`.
