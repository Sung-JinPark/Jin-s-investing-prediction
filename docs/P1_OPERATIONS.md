# P1 운영 가이드 — ai-fc CLI

## 설치 (1회)

```powershell
pip install -e "."
$env:OPENAI_API_KEY = "<YOUR_API_KEY>"      # 로컬 실행용; 저장소 파일에 쓰지 않는다
```

## 즉시 푸시 규율 (v3.5 WS-T3 — 공증 등급 A의 성립 조건, 2026-07-30~)

**예측·해소 기록을 만들면 즉시 커밋 + `git push`한다. 커밋 지연 = 공증 공백.**
공개 리포의 커밋 시각이 "질문 마감 전에 예측했다"의 외부 증거가 되려면, 기록 생성과
푸시 사이 간격이 없어야 한다 (등급 체계: `tools/verify_track_record.py` 출력 참조).
`.hashes` 갱신 시 OpenTimestamps 재스탬프(`ots stamp forecasts/.hashes` — .ots 함께 커밋).

```powershell
```

실행은 항상 `src/` 디렉터리에서 (또는 PYTHONPATH에 src 추가):

```powershell
cd C:\workspace\ai-investing\src
python -m ai_fc --help
```

## 일상 워크플로

```powershell
python -m ai_fc due                    # 오늘 할 일 (재예측·해소 기한)
python -m ai_fc forecast <qid> --yes   # 질문 1개 예측 (리서치→추론→불변 기록)
python -m ai_fc forecast --due --max 3 # due 예측 일괄 (기본 3개 상한)
python -m ai_fc resolve <qid>          # 해소 판정 (Brier 미리보기 → 확인 → 원장)
python -m ai_fc report --open          # 캘리브레이션 대시보드
python -m ai_fc sync --check           # 파일↔DB 정합·불변성 검사 (이상 시 종료코드 1)
```

- `due`는 `resolve`를 먼저 표시하고, 같은 resolve 큐는 **기한/윈도우 경과일이 긴 순서**로
  정렬한다. JSON 출력에는 `overdue_days`가 추가된다.
- 가격 임계형 판정 초안: `python -m ai_fc resolve <qid> --draft`.
- macro/earnings 수치형 판정 초안:
  `python -m ai_fc resolve <qid> --draft --resolution-data ..\docs\examples\resolution_observations.example.json`.
  관측 JSON은 1·2차 출처의 `actual`과 필요 시 `reference`만 제공한다. 판정 연산자와 임계는
  registry 문언에서 추출하며, 숫자·단위·출처가 불일치하면 `held`로 보류한다.
  초안은 어떤 경우에도 원장을 쓰지 않는다. 확정은 사람이 공식 근거를 검토한 뒤 기존
  `resolve <qid> --outcome yes|no --evidence <URL·설명>` 경로로 수행한다.
- `python -m ai_fc dashboard`: 예측 흐름 조회 대시보드 (읽기 전용, 자기완결 HTML) → `reports/dashboard.html`. 브라우저로 열면 끝, 의존성 0. 6뷰: 개요·흐름차트(주간 시나리오 S1/S2/S3)·질문브라우저·질문상세(회차 이력+추론)·날짜조회(as-of)·캘리브레이션
  - **팀 공유(LAN)**: `python -m ai_fc dashboard --serve --host 0.0.0.0 [--port 8899]` — 표준 라이브러리 http.server, 읽기 전용(POST 차단), 매 요청 라이브 재조회. LAN 노출은 공개 예측 데이터만(시크릿 미포함)이나 신뢰 네트워크에서만 사용
- `python -m ai_fc quant`: 정량 재적합 (오버레이·Hurst·LPPL·GBM·미드텀) → `base_rates/quant_auto.md`
- `python -m ai_fc ml`: 오픈웨이트 추론 앙상블 (Chronos-Bolt + Chronos-2 공변량 + T5 샘플경로 + GBM 배리어 + FinBERT 감성 5피드, 전부 로컬 CPU) → `base_rates/ml_auto.md` + `data/ml_history/*.jsonl` 이력. **주 1회 실행 권장** (due의 ML 신선도 7일과 정합). 학습 없음 — 결합은 고정 중앙값. 최초 실행 시 HF 다운로드: bolt ~190MB, chronos-2 ~480MB, t5-small ~200MB
- `python -m ai_fc market`: 시장내재확률 수집 (Kalshi→Polymarket 폴백, CBOE QQQ 옵션 BL) → `base_rates/market_auto.md`. 이후 예측 실행 시 frontmatter의 market_implied/edge가 자동 기입 (기록 전용 — edge 시그널은 P3 게이트 봉인)
- `due`에 `divergence` 항목이 뜨면: LLM 최신 확률과 ML 앙상블 참조의 괴리 15%p+ — 재예측 **후보**일 뿐 자동 실행되지 않는다. 모델 간 불일치 20%p+면 참조 신뢰가 낮아 표시 자체가 억제된다
- 예측 파이프라인은 신선한(7일 내) ml 실행이 있으면 분위수 밴드·감성 다이제스트를 추론 프롬프트에 자동 주입한다 (질문별 ML 매핑 확률은 앵커링 방지를 위해 의도적으로 미주입)
- `forecast --dry-run`: 실 LLM로 배선 점검하되 `db/scratch/`에만 기록 (forecasts/ 무접촉)
- `--agents 4`: 중요 질문은 펀더멘털/매크로/수급/데블스 4에이전트로 확장
- **예측 frontmatter 신설 필드 (2026-09-09, 전방 전용)**: `anchor_pct`(= [1] outside view anchor 정수)와
  `shadow_extremized`(= σ(√3·logit(p)), 표시·관측 전용이며 공식 확률 아님)를 신규 예측에 기입한다.
  CLI 경로는 자동, Claude Code 스킬 경로는 손으로 계산해 넣는다.
  **주의 — 이 규약을 `forecasts/TEMPLATE.md` 에 적을 수 없다.** 공증 검증기
  `tools/verify_track_record.py` [2](a)는 `git log --diff-filter=MD -- forecasts` 로 `forecasts/`
  아래 **모든 .md 의 수정 이력**을 불변성 위반으로 잡는다 — 예측 기록뿐 아니라 TEMPLATE 도 포함이다
  (CLAUDE.md "forecasts/ 아래 파일은 생성 후 절대 수정·삭제 금지"의 문언 그대로). 따라서 양식 변경은
  이 문서와 `/forecast` 스킬에만 기록한다. 2026-09-09 세션에서 TEMPLATE 을 고쳤다가 검증기가
  잡아내 되돌렸다.
- `--budget 4.00`: 파이프라인당 비용 상한 (기본 $4, 전역·Anthropic 월 상한 **$15** — 환경변수 `AI_FC_MONTHLY_BUDGET`, `AI_FC_ANTHROPIC_MONTHLY_BUDGET`). 새 회차는 $4 전액의 여유가 남아 있을 때만 시작한다. 상세는 아래 '비용·처리량 규율'
- deadline이 null인 질문은 실행 거부됨 → 발표일 확인 후 registry에 deadline 기록하고 재실행

## LLM provider 운영과 비용

- **게이트 회차 생산자는 로컬 `anthropic` 경로 하나다** (C5-A4 2026-09-11). GitHub 자동 갱신은
  승인 원장에 `openai:gpt-5.6-terra`가 고정돼 있지만 **더 이상 공식 회차를 생산하지 않는다** —
  2026-11-16부터 키 생존 확인용 유료 호출도 제거했다. 승인 행은 지우지 않았다(원장은 append-only).
  수동 `openai-smoke`는 진단 명령으로만 남으며 예약 워크플로에서는 호출하지 않는다.
- OpenAI 모델은 명시적 tier(`gpt-5.6-sol|terra|luna`) 또는 검증된 날짜 snapshot만 허용한다.
  `gpt-5.6` 같은 이동 family alias는 재현성을 위해 거부한다.
- OpenAI shadow는 `AI_FC_OPENAI_SHADOW_MODEL`과 신규 question id allowlist인
  `AI_FC_OPENAI_SHADOW_QUESTIONS`를 함께 지정한 경우에만 실행한다.
- provider별 월 상한은 `AI_FC_ANTHROPIC_MONTHLY_BUDGET`, `AI_FC_OPENAI_MONTHLY_BUDGET`으로 분리한다.
  현재 값은 anthropic = 전역($15) · openai = $2(명시적 수동 진단용)다. 월 상한에는 수동 실행과
  실패 비용도 포함하며, 기존 비용 행을 수정하거나 초기화하지 않는다.
- `python -m ai_fc provider-guard`는 승인 없는 공식 전환을 검사한다. `calibration/approvals.csv`를 임의로 채우는 것은 사용자 승인을 대체하지 않는다.
- OpenAI 결과는 `calibration/provider_shadow_ledger.csv`에만 append하고 공식 forecast와 결합하지 않는다.
- 비용 감사는 `calibration/cost_log.csv`의 provider/model snapshot/request id/cached input/web search 열을 사용한다.
- 장애 시 공식 provider를 `anthropic`으로 되돌린다. shadow ledger는 삭제하지 않는다.

### GitHub 자동 갱신

`.github/workflows/investing-refresh.yml`은 매주 토요일 11:15 KST에 다음 순서로 실행된다.

1. 커밋된 원천 원장에서 SQLite 인덱스를 재구축한다.
2. Yahoo·FRED 정량 데이터와 Kalshi·Polymarket·CBOE 시장 참조값을 갱신한다.
3. 최신 확정 일봉으로 Nasdaq 시나리오를 갱신한다.
4. `provider-guard`로 비과금 구성만 검사한다. 유료 키 주입과 `openai-smoke`는 실행하지 않는다.
5. 비용 원장·데이터·인벤토리를 커밋하고 Pages 재빌드를 유도한다.

봇 커밋은 GitHub의 재귀 실행 차단 때문에 일반 `push` 이벤트를 발생시키지 않는다. 따라서
Pages와 verify는 `workflow_run`으로 수집 워크플로 완료를 직접 구독한다. Pages 산출물은
UI shell(`index.html`)과 캐시 가능한 로컬 `data.json`을 분리해 예측 이력이 늘어나도 단일
HTML 용량 한도로 배포가 멈추지 않는다.
예측 해시의 OpenTimestamps 스탬프도 같은 완료 이벤트를 구독해 봇이 만든 신규 예측을
빠뜨리지 않는다.

예약 갱신에는 OpenAI 비밀값을 주입하지 않는다. 수동 진단 명령은 유지하되 예약 실행과 분리한다.
**왜 생산을 뺐는가**: T05(2026-09-11)가 `openai:gpt-5.6-terra` + 축소 핀(검색 3~4회·리서치
6000토큰) 조합을 "게이트급 회차를 하나도 내지 못했다"(0/4 ok, Fisher p=0.029)로 은퇴시켰는데,
은퇴가 레지스트리의 `tier: lite` **라벨**에만 걸려 그 라벨을 만들던 이 예약 실행은 그대로
남아 있었다. lite가 standard로 승격된 뒤에는 같은 조합이 `pipeline_tier: standard`로 게이트
표본에 들어간다 — 은퇴한 생산자를 라벨만 바꿔 계속 돌리는 쪽이 더 나쁘다. 비용은 SQLite가 아니라 append-only `calibration/cost_log.csv`가 정본이므로
새 Actions runner에서도 월간 사용액이 이어진다. 대시보드 수집·빌드는 API 키가 필요 없다.
파이프라인 후반이 실패해도 이미 성공한 API 호출은 `failed:pipeline:*` 단계로 기록한다.
provider가 usage를 반환하기 전에 실패한 과거 호출은 과소 집계를 피하기 위해
`failed:unmetered-reserve`로 회당 상한을 보수적으로 예약하며 실제 청구액과 구분한다.

수동 연결 검증(아주 작은 유료 호출):

```powershell
gh workflow run investing-refresh.yml --ref main -f mode=smoke
gh run list --workflow investing-refresh.yml --limit 3
```

전체 수동 갱신:

```powershell
gh workflow run investing-refresh.yml --ref main -f mode=full
```

> `cost_log.csv`는 SDK usage 기반 **추정 비용 원장**이다. 결제 청구서와 프로젝트 하드 지출
> 한도는 OpenAI Platform의 Usage/Billing 화면에서 별도로 대조한다.

### IPO EDGAR 424B4 감시 (`ipo-edgar-watch.yml`, 격주)

`ipo_comparison_v1.json`의 계약이 선언만 해두었던 `edgar_source_watch`를 구현한 경로다.
주간 학술 원천 해시 감시(`ipo-reference-batch`)와는 **별개 모듈·별개 워크플로**이며,
그쪽 상태 파일과 주간 워크플로는 건드리지 않는다. LLM은 쓰지 않는다.

- 토요일 01:40 UTC(10:40 KST) cron + **짝수 ISO 주차 게이트** = 격주. 수동
  `workflow_dispatch`는 게이트를 건너뛴다.
- EDGAR full-text search(`efts.sec.gov/LATEST/search-index`)에 AI 키워드 6종 ×
  `forms=424B4`로 질의하고, `classification.reviewed_through` 다음 날부터 오늘까지의
  완료 공모를 모은다. 같은 공고가 여러 키워드에 걸리면 `matched_keywords`로 합친다.
- 출력은 `data/statistics/ipo/edgar_candidates.json` 하나. 이미 `ai_broad_cohort`에
  들어간 발행인은 삭제하지 않고 `already_in_cohort: true`로 표시한다.
- **키워드는 후보를 좁히는 힌트일 뿐 소속 판정이 아니다.** 계약이
  `historical_rows_locked: true` / `current_era_rows_only_after_review`이므로
  `ipo_comparison_v1.json`은 읽기 전용이고, 카운트 병합은 최종 투자설명서를 사람이
  검토한 뒤 수동으로 한다. 검토를 마치면 `reviewed_through`를 밀어 대기열을 줄인다.
- SEC 공정접근 정책에 따라 UA에 연락 이메일을 싣는다
  (`JinsInvestingIPOEdgarWatch/1.0 (91ssjj@gmail.com)`).

```bash
cd src && python -m ai_fc ipo-edgar-watch
```

```bash
gh workflow run ipo-edgar-watch.yml --ref main
```

### 경계 접근-경보 이메일 (`statistics-alert-email.yml`)

통계 비교의 접근-경보(닷컴 정점·고점 저항 추세선 근접도) 단계가 **바뀔 때만**
91ssjj@gmail.com 으로 이메일이 온다. 주의 단계에 머무는 동안 반복 발송하지 않는다.

- 트리거: 주간 `statistics-refresh` 완료(workflow_run) + 수동 갱신 push + 수동 dispatch.
- 상태는 `data/statistics/alert_notify_state.json`에 기록해 전이를 추적한다.
- **1회 설정 필요**: Gmail 앱 비밀번호(2단계 인증 필요, https://myaccount.google.com/apppasswords)를
  발급해 리포 시크릿으로 등록한다 — 값은 명령이 프롬프트로 받으므로 채팅·파일에 남기지 않는다.

```bash
gh secret set MAIL_APP_PASSWORD --repo Sung-JinPark/Jin-s-investing-prediction
```

개통 확인 (전이가 없어도 확인 메일 1통):

```bash
gh workflow run statistics-alert-email.yml --ref main -f test_email=true
```

시크릿이 없으면 메일 단계는 경고 로그만 남기고 건너뛴다 (워크플로는 green 유지).
로컬 점검: `cd src && python -m ai_fc alert-notify --test` (발송 없이 본문만 생성).

## 매일 아침 due 다이제스트 (Windows Task Scheduler, 선택)

관리자 PowerShell에서 1회:

```powershell
$action = New-ScheduledTaskAction -Execute "python" `
  -Argument "-m ai_fc due --notify" -WorkingDirectory "C:\workspace\ai-investing\src"
$trigger = New-ScheduledTaskTrigger -Daily -At 09:00
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable   # 놓친 실행 재시작 후 보충
Register-ScheduledTask -TaskName "ai-fc-due-digest" -Action $action -Trigger $trigger -Settings $settings
```

텔레그램 연동: `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` 환경변수 설정 후 `python -m ai_fc notify --test`.
due 계산은 순수 함수라 PC가 꺼져 있던 날이 있어도 다음 실행에서 자동 복구된다.

### V13 라이브 판정 체크포인트 (V13-D15)
- `python -m ai_fc due`(또는 아침 `due --notify` 다이제스트)에 `[V13 판정 도래]` 가 뜨면 같은 날 **대화형 세션에서** 실행: `python -m ai_fc timeseries-v13-vol-apply-verdict --approval-receipt v13-approval:V13-D15:2026-11-11:r1` (예약 작업·cron 에이전트·워크플로로 돌리지 않는다)
- 먼저 `--dry-run` 으로 출력 확인 → 실제 실행 → `--verify-only` 초록 확인 → `git add data/timeseries_v13/ledgers/live_verdict_applications.jsonl` 만 경로 지정 → PR(verify.yml 초록 뒤 머지).
- 결과는 표본이 해상 원장 첫 기록 순 앞 k 개라 실행 날짜와 무관하다. 강등은 되돌리지 않는다. T7 행이 생기면 출력의 followups 2건을 이어서 한다.
- V13 라이브 워크플로 로그에 `verdict_applications:` 경고가 보이면 `--verify-only` 로 원인 확인(그 워크플로는 이 경고로 멈추지 않는다).
- 예상 첫 도래: rv_h5 성숙 60 ≈ 2026-12-10, vix25_h21·rv_h21 ≈ 2027-01-05 [미검증 — 원점 유실·원천 지연 시 밀림]. 참고 의견, 매매 신호 아님.

## 데스크톱 앱 예약 작업 (무인 실행, 2026-10-26 정비)

토요일 KST 순서: `weekly-model-refresh` 09:00 → `weekly-ml-reference` 10:00 → `weekly-forecast-3` 11:30.
`weekly-model-refresh` 는 `dualdb context` 까지 돌린다. 안 돌리면 헤더의 시장 폭·경기 국면, 예측 프롬프트의 아날로그·레짐, 구조 경로의
혁신 사이클 선택이 옛 값에 머문다(실측: 2026-07-30 이후 2026-11-05 까지 정지). 경로 모양은 계약상 최신 context 를 따르므로 갱신마다 달라질 수 있고,
확률·분포는 바뀌지 않는다.
작업 정의(SKILL.md)는 `~/.claude/scheduled-tasks/<id>/` 에 있고 저장소 밖이다.

- **권한**: 무인 세션은 권한 프롬프트에 답할 사람이 없다. 2026-08 ~ 10-26 동안 `weekly-model-refresh`
  10회가 전부 첫 명령의 프롬프트에서 수십 초 만에 끝나 "succeeded"로 표시됐고, dualdb 는
  2026-08-13 이후 갱신되지 않았다. 그래서 `.claude/settings.json` 에 `defaultMode: acceptEdits` 와
  Bash·PowerShell·Web 허용을 두고, 원장·예측 파일 쓰기만 deny + 불변 경로 훅으로 막는다.
  예약 세션이 시작되는 메인 체크아웃은 오래된 브랜치일 수 있으므로 같은 권한을
  그 체크아웃의 `.claude/settings.local.json` 에도 둔다.
- **작업 위치**: 세 작업 모두 `origin/main` 에서 새 worktree(`worktrees/active/<작업>-YYYYMMDD`)를
  만들어 그 안에서 실행하고 PR → CI 초록 → 머지 커밋으로 끝낸다. 메인 체크아웃의 브랜치·파일은
  건드리지 않는다.
- **주 1회 중복 가드**: ML 추론(`ai_fc ml`)은 `weekly-ml-reference` 만 돌린다(ML-A6 주 1 run).
  각 작업은 시작 시 이번 주에 같은 산출이 이미 main 에 있으면(예: `ml_history` 의 `kind=ml` run,
  `forecasts/` 의 이번 주 배치) 실행하지 않고 보고만 한다 — 다른 계정의 같은 예약이 겹쳐도
  두 번 생산되지 않는다.
- **dualdb DB**: `dualdb/db/dualdb.sqlite`·`dualdb/data/raw` 는 gitignore 라 worktree 에 없다.
  메인 체크아웃에서 복사해 쓰고, 끝나면 갱신된 DB 를 메인 체크아웃으로 되돌려 둔다.

## 비용·처리량 규율 (2026-11-16 개정 — 월 상한 $15)

### 실측 (2026-09-11 `calibration/cost_log.csv`)

| 항목 | 값 | 근거 |
|---|---|---|
| 표준 회차 단가 (anthropic cli/api) | **$2.303** (n=5, $1.92~$2.75) | asml r2 2.42 · cpi-sep 2.31 · nfp-sep 2.11 · nvda-miss 1.92 · nvda-surprise 2.75 |
| 자동 경로 회차 단가 (openai 축소 핀) | $0.204 (n=3) | 품질 0/4 ok — 은퇴 |
| 2026-09 누적 | $15.75 (리서치 10.92 · **실패 4.24** · 추론 0.59) | 전액 anthropic |
| 2026-08 | $2.60, 전액 openai | 자동 경로 마지막 생산 2026-08-29 |

실패분이 그달 지출의 **27%**였다. 원인은 `llm.py` 계약 사고 한 건(같은 날 수정)이지만,
"실패는 예산에 안 센다"는 규칙을 만들면 상한이 거짓말이 되므로 **실패분도 상한에 센다**.

### 상한 (기계 강제)

| 규칙 | 값 | 구현 |
|---|---|---|
| 전역 월 상한 | **$15** | `config.MONTHLY_BUDGET`, `orchestrator` 프리플라이트 |
| 새 회차 시작 가드 | 누적 **$11 초과**면 $4 회차 시작 금지 | `budget_headroom_block_reason` |
| 예비 구간 | 마지막 **20%**($12~$15)는 마감 **D-30** 이내 질문 전용 | `MONTHLY_BUDGET_RESERVE_RATIO`·`RESERVE_DEADLINE_DAYS`, `reserve_zone_block_reason` |
| 회차당 상한 | **$4** | `DEFAULT_PIPELINE_BUDGET` (실측 상단 $2.75 대비 45% 여유) |
| provider sub-cap | anthropic = 전역 $15 · openai $2 | `*_MONTHLY_BUDGET` |
| Console 조직 월 지출 한도 | **$50** (2026-12-21, 사용자가 콘솔에서 설정) | 코드 밖. Anthropic 조직 전체(ai-daily-news 포함)에 걸린다 |

Console 한도는 코드 상한보다 높다. 이 저장소의 예측 지출은 코드 상한 $15가 먼저 막고, Console 한도는
조직 전체 지출의 안전망이다. 한도에 닿으면 Anthropic 이 400 `invalid_request_error`("You have reached
your specified API usage limits")로 거부한다.

실패분도 append-only 비용 원장 합계에 포함한다. 일부 호출만 소비한 뒤 월 상한에서 실패하지
않도록 전역·provider 양쪽 모두에 $4 전체 회차 여유를 요구한다. 따라서 누적 $11.00은 시작할
수 있지만 $11.01은 시작하지 않는다. 예비 구간 가드는 방어선으로 유지한다.

2026년 11월 Anthropic 전체 원장은 이미 **$41.94**로 $15를 넘었다. 과거 행은 그대로 두고
11월 추가 유료 예측을 차단하며, 새 월 원장으로 계산되는 12월부터 재개한다.

### 케이던스와 우선순위

- **주 1건** = 4.33회차/월 × $2.303 ≈ **$9.97**. 예약 스킬은 `forecast --due --max 1`만 실행한다.
- 우선순위 ① 미예측 질문의 r1 ② 마감 D-30 재예측 ③ 정기 재예측.
  게이트 문항 수는 DISTINCT라 **재예측은 문항 수에 0을 더한다** — 빠듯하면 언제나 r1이 먼저다.
- 자동화의 `--max 1`과 비용 가드는 별개다. 수동 실행을 포함해 월 비용이 먼저 $11를 넘으면
  그 주의 예약 회차도 시작하지 않는다.

### 리서치 전송 — 배치 + 캐시 (2026-12-21)

리서치(general·devil)는 질문마다 **Message Batches API 배치 하나**로 간다. 토큰이 50% 할인되고,
요청에는 자동 캐싱이 켜져 있어 서버 검색 루프의 누적 맥락을 0.1x로 다시 읽는다. 요청 본문(모델·
프롬프트·도구)은 동기 경로와 같고, 추론 단계는 그대로 동기다.

| 항목 | 값 | 설정 |
|---|---|---|
| 전송 방식 | `batch` (기본) / `sync` | `AI_FC_RESEARCH_TRANSPORT` |
| 마감 당일 질문 | 자동으로 `sync` | `agents.base.use_batch_transport` |
| 완료 확인 주기 | 30초 | `AI_FC_RESEARCH_BATCH_POLL_SECONDS` |
| 대기 상한 | 6시간 → 배치 취소·청구분 회수·회차 실패 | `AI_FC_RESEARCH_BATCH_MAX_WAIT_SECONDS` |
| 배치 저널 | `~/.ai_fc/research_batches.jsonl` (기계 단위, 저장소 밖) | `AI_FC_RESEARCH_BATCH_JOURNAL` |

- **회차가 몇 분~몇 시간 걸린다.** 배치는 대개 1시간 안에 끝나지만 최대 24시간이다. 예약 세션은
  `forecast --due --max 1`을 **백그라운드로** 돌리고 끝을 기다린다(셸 도구의 10분 제한에 잘리지 않게).
- **대기 중 프로세스가 죽어도 돈은 원장에 들어간다.** 제출한 배치는 저널에 남고, 다음 `forecast`
  실행이 끝난 고아 배치의 청구분을 `failed:batch-orphan:N` 행으로 원장에 넣은 뒤 월 상한을 다시
  확인한다. 예약 작업은 회차마다 새 worktree 에서 돌기 때문에 저널은 worktree 밖(`~/.ai_fc/`)에 둔다.
  제출 후 **대기 상한 + 1시간**이 지난 미정산 배치만 고아로 본다 — 잠금을 공유하지 않는 다른 worktree 의
  실행이 회수 중인 배치를 이중 청구하지 않게. 아직 도는 배치는 다음 실행으로 미룬다.
- **기록 시각(as_of)은 리서치가 끝난 뒤 찍는다.** 기다리는 사이 날짜가 바뀌어도 기록 시각이 리서치에
  쓰인 정보보다 앞서지 않는다. 기한 재확인(`_assert_official_forecast_open`)은 쓰기 직전에 그대로 한다.
- 배치 경로를 끄려면 `AI_FC_RESEARCH_TRANSPORT=sync`. 원장 `cost_usd`는 배치 단가(토큰 50%, 검색
  건당 요금은 그대로)로 기록된다.

## 불변성 규칙 (P0과 동일)

**정확한 능력 서술 (AUDIT-260715 T-5)**: 코드는 배타적 생성으로 **덮어쓰기를 차단**하고,
해시 대조로 **우발적·수동 변경을 탐지**한다 — OS 수준 쓰기 방지(예방 통제)는 없다.
독립 기준선: `forecasts/.hashes` (git 추적 — DB 재구축과 무관).

- `forecasts/` 파일은 배타적-생성만 가능 — 코드로는 덮어쓰기 불가(ImmutabilityError)
- `ledger.csv`는 append-only — 행 변조·축소는 `sync --check`가 E3로 검출
- 예측 있는 질문의 판정기준 변경은 W1 경고
- DB(`db/index.db`)는 파생 인덱스 — 삭제해도 `sync --rebuild`로 완전 복구.
  단 `--rebuild`는 재기준화 전에 기존 해시와 대조하며, 불일치(E1/E2) 발견 시
  `--force` 없이는 중단한다 (침묵 재기준화 차단)

## 스케줄(cadence) 관리

registry.yaml의 `schedule:` 필드가 기계 판독 스케줄이다:

```yaml
schedule:
  - per_week: 1              # 기본: 주 1회
  - from: D-14               # 기한 14일 전부터는
    per_day: 1               #   일 1회
  # {once: true} = 1회성, {from_date: "2026-09-29"} = 특정일부터
```

`python -m ai_fc due --explain`으로 질문별 활성 간격 확인. 해석 불가 질문은 manual-review로 표시된다.

## 문제 해결

- **락파일 오류**: 이전 실행이 강제 종료된 경우 `db/.ai_fc.lock` 삭제
- **한글 깨짐**: `$env:PYTHONUTF8='1'` 설정
- **드리프트 경보**: `sync --check` 출력의 E1/E2/E3는 불변성 위반 — git으로 원인 추적 (`git log -p <파일>`)
