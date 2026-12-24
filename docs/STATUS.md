---
status: draft
title: 실록셀록 프로젝트 현황 (SSOT)
updated: 2026-12-23
---

# 실록셀록(llok) 프로젝트 현황 — SSOT

> 이 문서는 **지금 어디쯤인지**를 한눈에 보여 주는 단일 진실 원천(SSOT)입니다.
> 세션을 시작할 때 여기부터 읽고, 작업이 끝날 때마다 최신화합니다.
> 전체 로드맵: [docs/03.개발/02.계획/README_주제.md](/docs/03.개발/02.계획/README_주제.md)

## 1. 현재 단계

- **0차 계획 완료 (2026-12-19)** — 하네스·인프라·표준 기반 구축 종료: `docs/` 6대 분류·검사 게이트·CI, `jkub` DB RBAC(`llok_dev/stg/prd`, 보스 실행 확인 완료)·Whisper(`llok_whisper`), Cloudflare `jk-tunnel` llok 라우트 3개 등록·CNAME Proxied 검증 완료. 회고: [261219_0차회고_하네스_인프라_표준기반_구축.md](/docs/03.개발/06.회고/261219_0차회고_하네스_인프라_표준기반_구축.md)
- **하네스 운영 규칙 현행화 완료 (2026-12-20, S01-01 / P7)** — 이슈 #6: 세션·이슈·브랜치·PR·승급 명명 규칙과 하네스 응답 접두어·전이표를 [03.브랜치_및_배포관리정책.md](/docs/01.정책/01.결정/03.브랜치_및_배포관리정책.md) 등에 반영, 한글명 `실록셀록` 통일. 리뷰: [261220_리뷰-P7](/docs/03.개발/05.리뷰/261220_리뷰-P7_하네스_운영규칙_문서현행화.md) · 회고: [261220_회고](/docs/03.개발/06.회고/261220_회고-하네스_운영규칙_문서현행화.md)
- **하네스 검사 Python 전환·단위 테스트 완료 (2026-12-20, S02-01 / P9)** — 이슈 #5: `scripts/check-harness.mjs`의 6개 규칙을 Python 3 표준 라이브러리 전용 [scripts/check_harness.py](/scripts/check_harness.py)로 구현하고 [scripts/test_check_harness.py](/scripts/test_check_harness.py) 단위 테스트 54개를 추가했다. 실행 명령을 `python3 scripts/check_harness.py`로 현행화(기존 `.mjs`는 2026-12-20 보스 커밋 `9098233`에서 CI 전환 후 삭제, `BKL-INFRA-007` 완료). 리뷰: [261220_리뷰-P9](/docs/03.개발/05.리뷰/261220_리뷰-P9_check_harness_python_전환.md)
- **S02-02 완료 (2026-12-20, P10)** — 이슈 #5 항목 2·3·4: 핵심 표준 문서 5종 `status: confirmed` 승격, 인프라 기준값 단일 SSOT [00.인프라_기준값.md](/docs/02.설계/01.인프라/00.인프라_기준값.md) 신설, 우분투 설치 가이드를 5개 문서로 분할, `.env.example`·문서 사설망 IP 마스킹. 리뷰: [261220_리뷰-P10](/docs/03.개발/05.리뷰/261220_리뷰-P10_보안마스킹_표준승격_인프라SSOT.md) · 회고: [261220_회고-S02](/docs/03.개발/06.회고/261220_회고-S02_하네스Python전환_인프라SSOT정리.md)
- **S03-01 완료 (2026-12-20, P13)** — 이슈 #12: `[태스크검토::SNN-NN]` 신설·전이표 확장, `#태스크시작` 인터뷰 요건 구체화, `#태스크정리` 3단계 강화·`dev` 머지 전 보스 검토, 보류/취소·`#세션정리` 클린 정리, `STATUS.md` 활성 태스크 관계 컬럼·클린 표 구조, `BKL-INFRA-007` 완료(커밋 `9098233`) 반영. 리뷰: [261220_리뷰-P13](/docs/03.개발/05.리뷰/261220_리뷰-P13_하네스_검토_인터뷰_규칙개선.md) · PR: [PR #13](https://github.com/jkoogit/llok/pull/13) `dev` 머지 (`03127d8`)
- **S03-02 완료 (2026-12-20, P14)** — 이슈 #12: S03 회고([261220_회고-S03](/docs/03.개발/06.회고/261220_회고-S03_하네스_검토_인터뷰_규칙개선.md)) 작성과 `STATUS.md` 클린 정리(§2 활성 태스크 비움·§3 완료 태스크 P13·P14 반영), `dev → stg` 승급. PR: [PR #14](https://github.com/jkoogit/llok/pull/14) `dev` 머지
- **1차 계획(핵심 수직 슬라이스) 수립 완료 (2026-12-20, S04-01 / P17)** — 이슈 #16: 1차 계획 [261220_1차계획_핵심수직슬라이스_구축.md](/docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md)(`030201`) 신설, 보스 인터뷰 확정(Q1-B Android+Go API `devllok.moabona.com`+PostgreSQL `llok_dev` End-to-End 관통, Q2-A 스냅샷 날짜별 `v1..vN` 불변 누적, Q3-B 사진 수집 상한 없음+페이징·압축 송수신, Q4-A Material 3 기본 스캐폴드) 반영, PRD 6·8·9·10장 현행화, 태스크 1P-01~07 Scope Lock·DoD·의존 관계 정의. 리뷰: [261220_리뷰-P17](/docs/03.개발/05.리뷰/261220_리뷰-P17_1차계획_수립.md) · PR: [PR #17](https://github.com/jkoogit/llok/pull/17) `dev` 머지(`4b17939`) → [PR #18](https://github.com/jkoogit/llok/pull/18) `dev→stg` 승급(`5f4196e`)
- **S04-02 완료 (2026-12-20, P19)** — 이슈 #5 항목 6 `BKL-DATA-004`: UUID v7 PoC [01.UUID_v7_PoC.md](/docs/05.학습/03.실험/01.UUID_v7_PoC.md)(`050301`) 신설 — RFC 9562 생성·파싱·단조 증가·시간순 정렬·PostgreSQL `UUID`(36자/16바이트) 호환·Android Room `TEXT(36)` vs `BLOB(16)` 비교와 `1P-01` 권고안(`TEXT(36)` + 소문자 canonical), [scripts/poc_uuidv7.py](/scripts/poc_uuidv7.py)·단위 테스트 16개(전체 70개). `BKL-PLAN-001` 완료 반영. 리뷰: [261220_리뷰-P19](/docs/03.개발/05.리뷰/261220_리뷰-P19_UUIDv7_PoC_백로그정리.md) · PR: [PR #19](https://github.com/jkoogit/llok/pull/19) `dev` 머지(`064a889`)
- **S04-03 완료 (2026-12-21, P20)** — 이슈 #16: S04 회고([261221_S04회고](/docs/03.개발/06.회고/261221_S04회고_1차계획_및_UUIDv7_PoC.md)) 작성과 `STATUS.md` 클린 정리(§2 활성 태스크 비움·§3 완료 태스크 P17·P19·P20 반영), `dev → stg` 승급. PR: [PR #20](https://github.com/jkoogit/llok/pull/20) `dev` 머지
- **S05-01 완료 (2026-12-22, P23)** — 이슈 #22: 에이전트 루프 개발 프로세서 정립 — 보스 전략 3개(해석 모드·오류 3회 정지 총 4회·모순 즉시 피드백) + 30분 턴 한도(A 셀프 체크포인트 보편 + B 워치독 OpenCode 전용) 명문화. 문서 ① [02-agent-개발정책](/docs/00.프로젝트/02-agent-개발정책.md) 재작업·문서 ② [03-agent-인프라설계](/docs/00.프로젝트/03-agent-인프라설계.md) 신설(대화 이력 스키마 `recode_ai_chat`·모니터링·메일·도구 저장소·워치독 §5), [AGENTS.md](/AGENTS.md) 작업 규칙 + [루프전략 §9.3](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md) 4회 통일, 백로그 5건(`BKL-AI-002~005`·`BKL-INFRA-010`). SMTP 테스트는 DoD 제외→`BKL-INFRA-010`(보스 재시도). 리뷰: [261222_리뷰-P23 상세](/docs/03.개발/05.리뷰/261222_리뷰-P23_에이전트-개발정책-정립.md) · PR: [PR #23](https://github.com/jkoogit/llok/pull/23) `dev` 머지 → `stg` 승급
- **S06-01 완료 (2026-12-23, P30)** — 이슈 #29: **아이디어 통합 절차(IIP) 정립** — [루프전략 §7.10](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md) IIP 7단계 신설(접수→구체화→연관검토→위치판단→현행화→기준제시→보스확인, 핵심 원칙 "보스 인터뷰로 포장지를 걷어내고 실물 드러내기") + 하네스 규칙 2건(태스크시작→태스크처리 기본 전이·태스크정리+승급 일괄 처리) 명문화 + pm-plan 반영. 전 생애주기 **7대 카테고리** 도출(계획 허브 매핑 표) + **5차(출시) 회차 신설**(보스 결정 D1) + STATUS §4 "확정된 다음 작업 대상" 구조 + 디바이스 코드 `OPC`(브랜치정책). 보스 결정 D1~D7 수용. UTF-8 통일은 `BKL-INFRA-012`(S06-02) 분리. 리뷰: [261223_리뷰-P30 상세](/docs/03.개발/05.리뷰/261223_리뷰-P30_아이디어통합절차-IIP정립.md) · PR: [PR #31](https://github.com/jkoogit/llok/pull/31) `dev` 머지 → [PR #32](https://github.com/jkoogit/llok/pull/32) `stg` 승급(PR #30 base 오류 `main` 오머지 → main 리셋 원상복원 → 재머지, [오류보고](/docs/04.운영/99.오류보고/261223_OPC_Qwen4-35B-A3B_로모_S06_S06-01_main오머지실수.md))
- **S07-01 완료 (2026-12-23, P35)** — 이슈 #34: **UTF-8 인코딩 통일(툴체인)**(`BKL-INFRA-012`) — Windows cp949 단위 테스트 2건 실패 근본 해결: ① `test_check_harness.py` `subprocess.run` `encoding="utf-8"` + 자식 `PYTHONIOENCODING=utf-8` 강제 ② `write` 헬퍼 `newline=""`(CRLF 픽스처 손상 방지) ③ `.gitattributes` 신설(`* text=auto eol=lf` LF 정규화) ④ 근본 원인 `check_harness.py` `main()` stdout/stderr UTF-8 reconfigure(이모지 cp949 크래시 해결). Windows 단위 테스트 **70/70** + `check_harness` **오류 0건**. ④ `PYTHONUTF8=1` 가이드는 근본 해결로 생략(보스 확인). 리뷰: [261223_리뷰-P35](/docs/03.개발/05.리뷰/261223_리뷰-P35_UTF-8_통일_툴체인.md) · PR: [PR #35](https://github.com/jkoogit/llok/pull/35) `dev` 머지 → [PR #36](https://github.com/jkoogit/llok/pull/36) `stg` 승급
- **S07-02 완료 (2026-12-23, P38)** — 이슈 #37: **에이전트 작업 가이드 문서 신설 + 하네스 규칙 보강** — ① 가이드 문서 신설(`docs/03.개발/01.AI/02-agent-작업가이드.md`, 정책과 분리·유연대응 주제 관리): 선조치건·되돌리기 어려운 작업·일괄 승급 제안 + (세션정리 중 추가) 승급 후 다음 프롬프트 제안·세션정리 후 작업현황 보고 ② 하네스 접두어 끝 **턴번호 `#NN`**(전 단계 공통) + **태스크정리 시점 일괄 승급 제안** 명문화(AGENTS·루프전략 §7.0/§7.5·pm-plan). `check_harness` 오류 0건(65문서) + 단위테스트 70/70. 리뷰: [261223_리뷰-P38 상세](/docs/03.개발/05.리뷰/261223_리뷰-P38_에이전트-작업가이드_하네스보강.md) · PR: [PR #38](https://github.com/jkoogit/llok/pull/38) `dev` 머지 → [PR #39](https://github.com/jkoogit/llok/pull/39) `stg` 승급
- **S07 세션정리 완료 (2026-12-23)** — S07 회고([261223_회고-S07](/docs/03.개발/06.회고/261223_회고-S07_UTF8통일_에이전트작업가이드_하네스보강.md)) 작성(업무 요약+Keep/Problem/Try·지표) + 회고 허브 연결 + STATUS 클린 정리(§2 활성 비움·§3 P38 반영) + 운영 약속 2건 추가(가이드 §4 승급 후 다음 프롬프트 제안·§5 세션정리 후 작업현황 보고, 루프전략 §7.6 명문화) + 세션종료후 약식반영([PR #40](https://github.com/jkoogit/llok/pull/40) `stg` 승급). **다음 세션 인계**: 1P-00 저장소 부트스트랩 → 1P-01 스키마·`goose`·UUID v7
- **S08-01 완료 (2026-12-23, P43)** — 이슈 #42: **1P-00 저장소 부트스트랩** — `server/` Go 모듈 골격 신설(`go.mod` + 7개 패키지 `doc.go` + `migrations/`), 보스 인터뷰로 Scope 확정(Q1=A 서버 골격만·Q2=A 구현은 1P-01). `.gitignore` `llok-api`→`/llok-api` **소스 디렉토리 무시 버그 수정**. 학습 문서 [050201](/docs/05.학습/02.개념/01.저장소_부트스트랩과_Go_모듈.md)(개념·사례·Q1/Q2 장단점) 동봉. 검증: `go build`·`go vet`·`go list`(7개 패키지)·`go mod verify`·`gofmt -l` exit 0 + check_harness 오류 0건 + CI `check_harness.py` pass. 리뷰: [261223_리뷰-P43](/docs/03.개발/05.리뷰/261223_리뷰-P43_저장소_부트스트랩_server골격.md). PR: [PR #43](https://github.com/jkoogit/llok/pull/43)이 base=`main` 오류로 `main`에 오머지되어 **수습 완료**(2026-12-24) — `main`을 `d61efd2`로 리셋 → [PR #44](https://github.com/jkoogit/llok/pull/44) `dev` 재머지 → [PR #45](https://github.com/jkoogit/llok/pull/45) `stg` 승급. 오류보고: [261224_로모_S08_main오머지재발](/docs/04.운영/99.오류보고/261224_OPC_Qwen4-35B-A3B_로모_S08_S08-01_main오머지재발.md)(S06 재발·base=`dev` 강제 조항 재기동 제안). **보스 후속 지시(2026-12-23)**: ① `go.mod` 버전 사례조사·분석 학습문서(별도 태스크) ② `internal/` 패키지 5종 유지 수용 ③ 브레이크 개념 명명 = **S08-02 별도 태스크**(A안·"브레이크" 용어 유지)
- **다음 단계**: **S08-02 브레이크 명명**(별도 태스크) + **`go.mod` 버전 사례조사 학습문서**(별도 태스크) → 1P-01 스키마·`goose`·UUID v7. 1차 구현 프론티어는 1P-01(이슈 #16)
- 기준 이슈: [#1 [0001-PLAN] 0차 계획: AI 하네스·스킬·문서 허브 및 환경/서버 기반 구축](https://github.com/jkoogit/llok/issues/1) (CLOSED, 2026-12-19) · [#12 [0012-DOCS] 하네스 태스크검토·인터뷰·STATUS 관리 규칙 개선](https://github.com/jkoogit/llok/issues/12) (CLOSED, 2026-12-20) · [#16 [0016-PLAN] 1차 계획 수립 — 핵심 수직 슬라이스 및 열린 질문 확정](https://github.com/jkoogit/llok/issues/16) (CLOSED, 2026-12-21) · [#22 [0022-PLAN] 에이전트 루프 개발 프로세서 정립](https://github.com/jkoogit/llok/issues/22) (CLOSED, 2026-12-22) · [#29 [0029-PLAN] 계획수립 전략 검토 및 절차수립 — 아이디어 통합 절차(IIP) 정립](https://github.com/jkoogit/llok/issues/29) (CLOSED, 2026-12-23) · [#34 [0034-INFRA] UTF-8 인코딩 통일(툴체인) — Windows 단위테스트 실패 해결](https://github.com/jkoogit/llok/issues/34) (CLOSED, 2026-12-23 — S07-01 `dev` 머지·`stg` 승급) · [#37 [0037-DOCS] 에이전트 작업 가이드 문서 신설 + 하네스 규칙 보강(턴번호 prefix·일괄 승급 제안)](https://github.com/jkoogit/llok/issues/37) (CLOSED, 2026-12-23 — S07-02 `dev` 머지·`stg` 승급) · [#5 [0005-FIX] 0차 기반 구축 분석 결과 보완 사항 (하네스·문서·인프라)](https://github.com/jkoogit/llok/issues/5) (OPEN — 잔여 `BKL-INFRA-008`·`009`)
- 계획 문서: [261219_0차계획_하네스_인프라_표준기반_구축.md](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) (0차, 종료) · [261220_1차계획_핵심수직슬라이스_구축.md](/docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md) (1차, 진행중)
- 최근 작업: `#세션정리` (S07 회고 + STATUS 클린 정리 + 약속 2건, 세션종료후 약식반영 → [PR #40](https://github.com/jkoogit/llok/pull/40) `stg` 승급) · 직전: `task/S07-02-OPC` ([PR #38](https://github.com/jkoogit/llok/pull/38), `[0037-02]`, `dev` 머지 → [PR #39](https://github.com/jkoogit/llok/pull/39) `stg` 승급)
- 확정 결정(2026-12-19): Go 마이그레이션 도구 **`goose`**(`pressly/goose`), Docker Compose 배포(**`ghcr.io/jkoogit/llok:{dev,stg,latest}`**, `jk-dev-net`, 컨테이너 `:3000`·`PORT=3000`), Cloudflare 포트 매핑 **`devllok.moabona.com`→`38070` · `stgllok.moabona.com`→`48070` · `llok.moabona.com`→`58070`** (`moabogo` `3xxxx`/`4xxxx`/`5xxxx` +10; `jk-tunnel` 라우트 3개·CNAME Proxied 등록·검증 완료), 환경별 PostgreSQL 컨테이너 **`pdfowers-postgres-{dev,stg,prd}`** (`35432`/`45432`/`55432`, 관리자 `devdbusr`/`stgdbusr`/`prddbusr`; `app_user_<env>`/`ops_migrator_<env>`, `llok_<env>` RBAC·`db_ops` 적용 완료·보스 실행 확인), 서버 폴더 표준 **`/opt/infra/llok/{dev,stg,prd,whisper}/docker-compose.yml`**, Whisper **`llok_whisper:8000`** (`jk-dev-net` 내부 전용, 호스트 루프백 **`127.0.0.1:28070`**, 모델 **`Systran/faster-whisper-medium`**, `/health` OK, Cloudflare 미노출)
- 확정 결정(2026-12-20, 1차 인터뷰): **Q1-B** 1차 끝점 = Android(Kotlin/Room)+Go API(`devllok.moabona.com`, `Dockerfile`+`docker-publish.yml` Watchtower 연동)+PostgreSQL `llok_dev`(`goose`, 로컬 테스트 사용자 모드) End-to-End 관통(회원가입/로그인·RLS 사용자 격리·Drive/NAS ZIP 백업은 3차 유지) · **Q2-A**(`Q-04`) 스냅샷 날짜별 `v1, v2, v3...` 불변 누적·타임라인 최신본+이전 버전 열람 · **Q3-B**(`Q-03`) 사진 기간·개수 제한 없이 선택+페이징·압축 송수신(리사이즈·EXIF 제거·HTTP gzip/WebP) · **Q4-A** 1차 Compose Material 3 기본 스캐폴드(디자인 개편은 `BKL-DES-001`)
- 문서 구조(2026-12-19 확정, A안): `docs/` **6대 분류**(`00.프로젝트`, `01.정책`, `02.설계`, `03.개발`, `04.운영`, `05.학습`) + 하위 폴더, **최대 2단계 깊이**, 모든 폴더에 `README_주제.md`. 규칙은 [문서관리정책](/docs/01.정책/01.결정/01.문서관리정책.md)

## 2. 활성 태스크

> 활성 태스크 표는 **진행 중·보류 중인 태스크만** 유지한다. 완료된 태스크는 `3. 완료된 태스크`로 옮긴다. 보류 태스크는 상태 `보류`와 함께 보류 사유·선행/후속 태스크 관계를, 취소(폐기)된 태스크는 취소 기록을 남긴다.

| 태스크 | 이슈 | 브랜치 | 상태 | 관계 (선행/보류/전환 사유) | 완료조건(DoD) 요약 | 담당 |
| --- | --- | --- | --- | --- | --- | --- |
| S08-02 브레이크 개념 명명 | [#47](https://github.com/jkoogit/llok/issues/47) | `task/S08-02-OPC` | 진행중 — 태스크처리(루프전략 §7.11·개념 문서 `050202` 작성 완료, 허브·§9.3·STATUS 갱신 중) | 선행: S08-01(P43) · 후속: 1P-01 | ① 루프전략 §7.11 브레이크 정의+6종 표 ② 개념 문서 `050202`+허브 연결 ③ check_harness 오류 0건 | 로모 |

## 3. 완료된 태스크

| 태스크 | 내용 | 결과 | 참고 |
| --- | --- | --- | --- |
| 0P-01 첫 이슈 등록 | Issue #1 등록, `dev`/`stg`/`main` 브랜치 확인 | 완료 | [#1](https://github.com/jkoogit/llok/issues/1) |
| 0P-02~07 하네스·문서·가이드 | `AGENTS.md`, `.ai/skills/`, `docs/` 허브, 검사 스크립트, 환경 정책, 우분투 가이드 | [PR #2](https://github.com/jkoogit/llok/pull/2) `dev` 머지 | T-0001 |
| 0P-04 CI 워크플로 등록 | `.github/workflows/harness.yml` 보스 등록(커밋 `c2901d6`), PR #2 CI `harness` 통과 | 완료 (`BKL-INFRA-006`) | [run 50478135859](https://github.com/jkoogit/llok/actions/runs/50478135859) |
| 0P-09 확정 사항 반영 | `goose` 확정(데이터 표준 5.9·우분투 가이드 2.8), `moabona.com` 포트 매핑(38090/48090/58090) 반영 | [PR #2](https://github.com/jkoogit/llok/pull/2) `dev` 머지 | T-0001 |
| 0P-10 포트·DB·Docker 현행화 | 최종 `jkub` 구성 반영: 앱 `38070`/`48070`/`58070`(`PORT=3000`), DB `35432`/`45432`/`55432`와 `app_user_<env>`/`ops_migrator_<env>`, Docker Compose(`ghcr.io/jkoogit/llok:{dev,stg,latest}`, `jk-dev-net`), Whisper `llok_whisper:8000` | [PR #2](https://github.com/jkoogit/llok/pull/2) `dev` 머지 | T-0001 |
| 0P-11 A안 문서 구조 개편 | `docs/`를 6대 분류(`00.프로젝트`~`05.학습`) + 하위 폴더(최대 2단계)로 재편, 모든 폴더 `README_주제.md`, 링크·AGENTS·스킬·`check-harness.mjs`(회고 경로·전체 폴더 README·깊이 검사) 현행화 | [PR #2](https://github.com/jkoogit/llok/pull/2) `dev` 머지 | T-0001 |
| 0P-12 `jkub` 실서버 적용 | `llok_{dev,stg,prd}` RBAC(`app_user_<env>`/`ops_migrator_<env>`, `db_ops` 스키마) 적용, Whisper `llok_whisper` 기동(`127.0.0.1:28070→8000`, `Systran/faster-whisper-medium`, `/health` OK), 서버 경로 `/opt/infra/llok/{dev,stg,prd,whisper}` 확정, 루트 `README.md` 정리·문서 현행화 | 완료 (2026-12-19) | T-0002 · PR #2 (Issue #1) |
| 0P-13 0차 회고·Cloudflare 완료 반영 | 0차 회고(`Keep / Problem / Try`) 작성, `BKL-INFRA-001` Cloudflare `jk-tunnel` 라우트 3개·CNAME Proxied 검증 완료 처리, `llok_dev/stg/prd` RBAC 보스 실행 확인 반영, 0차 계획 종료 | 완료 (2026-12-19), `dev` 머지 → `stg` 승급 | T-0002 |
| P7 하네스 운영 규칙·문서 현행화 | S01-01 · 이슈 #6: 세션·이슈·브랜치·PR·승급 명명 규칙, 하네스 접두어·전이표, `실록셀록` 명칭 통일 | [PR #7](https://github.com/jkoogit/llok/pull/7) `dev` 머지 → `stg` 승급 (2026-12-20) | [0006-07] |
| P9 하네스 검사 Python 3 전환·단위 테스트 | S02-01 · 이슈 #5: `scripts/check_harness.py`(표준 라이브러리 전용, `--extra-links` 선택)·`scripts/test_check_harness.py` 단위 테스트 54개, 실행 명령 현행화 | [PR #9](https://github.com/jkoogit/llok/pull/9) `dev` 머지 (2026-12-20) | [0005-09] |
| P10 보안 마스킹·표준 승격·인프라 SSOT | S02-02 · 이슈 #5 항목 2·3·4: 사설망 IP 마스킹, 표준 문서 5종 `confirmed` 승격, [00.인프라_기준값.md](/docs/02.설계/01.인프라/00.인프라_기준값.md) SSOT 신설, 우분투 가이드 4→5분할, 백로그·리뷰·회고 | [PR #10](https://github.com/jkoogit/llok/pull/10) `dev` 머지 → `stg` 승급 (2026-12-20) | [0005-10] |
| P13 하네스 태스크검토·인터뷰·STATUS 규칙 개선 | S03-01 · 이슈 #12: `[태스크검토::SNN-NN]` 신설·전이표 확장, `#태스크시작` 인터뷰 요건 구체화, `#태스크정리` 3단계 강화·`dev` 머지 전 보스 검토, 보류/취소·`#세션정리` 클린 정리, `STATUS.md` 활성 태스크 관계 컬럼·`BKL-INFRA-007` 완료 반영 | [PR #13](https://github.com/jkoogit/llok/pull/13) `dev` 머지 (2026-12-20) | [0012-13] |
| P14 S03 회고 작성·STATUS 클린 정리 | S03-02 · 이슈 #12: S03 회고(`Keep / Problem / Try`·지표), `STATUS.md` 클린 정리(활성 태스크 비움·완료 태스크 P13·P14 반영), `dev → stg` 승급 | [PR #14](https://github.com/jkoogit/llok/pull/14) `dev` 머지 → `stg` 승급 (2026-12-20) | [0012-14] |
| P17 1차 계획 수립·PRD 현행화 | S04-01 · 이슈 #16: 1차 계획(`030201`) 신설·PRD 6·8·9·10장 현행화(Q1-B·Q2-A·Q3-B·Q4-A), 1P-01~07 Scope Lock·DoD·의존 관계, 리뷰(P17)·STATUS·백로그 갱신 | [PR #17](https://github.com/jkoogit/llok/pull/17) `dev` 머지 → `stg` 승급 ([PR #18](https://github.com/jkoogit/llok/pull/18)) (2026-12-20) | [0016-17] |
| P19 UUID v7 PoC 검증·1차 계획 백로그 정리 | S04-02 · 이슈 #5 항목 6: UUID v7 PoC(`050301`)·`poc_uuidv7.py`·단위 테스트 16개, `BKL-PLAN-001`·`BKL-DATA-004` 완료 반영, 리뷰(P19) | [PR #19](https://github.com/jkoogit/llok/pull/19) `dev` 머지 (2026-12-21) | [0005-19] |
| P20 S04 회고 작성·STATUS 클린 정리 | S04-03 · 이슈 #16: S04 회고(`Keep / Problem / Try`·지표), `STATUS.md` 클린 정리(활성 태스크 비움·완료 태스크 P17·P19·P20 반영), `dev → stg` 승급 | [PR #20](https://github.com/jkoogit/llok/pull/20) `dev` 머지 → `stg` 승급 (2026-12-21) | [0016-20] |
| P23 에이전트 루프 개발 프로세서 정립 | S05-01 · 이슈 #22: 보스 전략 3개+30분 턴 한도 명문화, 문서 ① `02-agent-개발정책` 재작업·문서 ② `03-agent-인프라설계` 신설(대화 이력 스키마 `recode_ai_chat`), AGENTS.md 작업 규칙+루프전략 §9.3 4회 통일, 워치독 개선(태스크시작 조건·환경별 가용성), 백로그 5건. SMTP DoD 제외→`BKL-INFRA-010`. 상세 리뷰(P23) | [PR #23](https://github.com/jkoogit/llok/pull/23) `dev` 머지 → `stg` 승급 (2026-12-22) | [0022-01] |
| P30 아이디어 통합 절차(IIP) 정립 | S06-01 · 이슈 #29: 루프전략 §7.10 IIP 7단계 신설(접수→구체화→연관검토→위치판단→현행화→기준제시→보스확인) + 하네스 규칙 2건(태스크처리 기본 전이·정리+승급 일괄) 명문화 + pm-plan 반영, 전 생애주기 7대 카테고리 도출·5차(출시) 회차 신설(D1), STATUS §4 "확정된 다음 작업 대상" 구조, 디바이스 코드 `OPC`. 보스 결정 D1~D7 수용. UTF-8 통일은 `BKL-INFRA-012`(S06-02) 분리. 상세 리뷰(P30) | [PR #31](https://github.com/jkoogit/llok/pull/31) `dev` 머지 → [PR #32](https://github.com/jkoogit/llok/pull/32) `stg` 승급 (2026-12-23) | [0029-01] |
| P35 UTF-8 인코딩 통일(툴체인) | S07-01 · 이슈 #34: `BKL-INFRA-012` 근본 해결 — 단위테스트 `subprocess` `encoding="utf-8"`+자식 `PYTHONIOENCODING`·`write` `newline=""`·`.gitattributes` LF 정규화·`check_harness.py` UTF-8 reconfigure(이모지 cp949 크래시). Windows 단위테스트 70/70 + check_harness 오류 0건. ④ 가이드는 근본 해결로 생략 | [PR #35](https://github.com/jkoogit/llok/pull/35) `dev` 머지 → [PR #36](https://github.com/jkoogit/llok/pull/36) `stg` 승급 (2026-12-23) | [0034-01] |
| P38 에이전트 작업 가이드 신설 + 하네스 규칙 보강 | S07-02 · 이슈 #37: 가이드 문서 신설(`02-agent-작업가이드.md` — 선조치건·되돌리기 어려운 작업·일괄 승급 제안 + 승급 후 다음 프롬프트 제안·세션정리 후 보고) + 하네스 접두어 끝 턴번호 `#NN`(전 단계 공통)·태스크정리 일괄 승급 제안 명문화(AGENTS·루프전략 §7.0/§7.5·pm-plan). check_harness 오류 0건 + 단위테스트 70/70. 상세 리뷰(P38) | [PR #38](https://github.com/jkoogit/llok/pull/38) `dev` 머지 → [PR #39](https://github.com/jkoogit/llok/pull/39) `stg` 승급 (2026-12-23) | [0037-02] |
| P43 1P-00 저장소 부트스트랩 | S08-01 · 이슈 #42: `server/` Go 모듈 골격 신설(`go.mod` + `cmd/llok-api`·`cmd/llok-migrate`·`internal/{config,httpapi,store,lomo,id}`·`migrations` 7개 패키지 `doc.go`), 보스 인터뷰 Q1=A·Q2=A 확정. `.gitignore` `llok-api`→`/llok-api` 소스 디렉토리 무시 버그 수정. 학습 문서 `050201` 동봉. `go build`·`go vet`·`go list`·`go mod verify`·`gofmt` exit 0 + check_harness 0건 + CI pass. 5줄 리뷰(P43) | [PR #44](https://github.com/jkoogit/llok/pull/44) `dev` 머지 → [PR #45](https://github.com/jkoogit/llok/pull/45) `stg` 승급 (2026-12-24, PR #43 main 오머지 수습) | [0042-01] |

## 4. 다음 할 일 (우선순위 순)

### 확정된 다음 작업 대상 (IIP ⑤현행화 — [루프전략 §7.10](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md))

| 항목 | 내용 |
| --- | --- |
| **현재 태스크** | (활성 태스크 없음 — S08-01 완료: PR #43 main 오머지 수습 후 PR #44 `dev` 머지 → PR #45 `stg` 승급, 2026-12-24) |
| **다음 태스크** | **S08-02 브레이크 개념 명명**(별도 태스크, A안 수용) + **`go.mod` 버전 사례조사 학습문서**(별도 태스크) → 1P-01 스키마·`goose`·UUID v7 |
| **선정 근거** | 보스 지시(2026-12-23): 브레이크 명명=S08-02 별도 태스크(A안·"브레이크" 유지) / `go.mod` 버전 사례조사·분석 학습문서 등록 / 패키지 5종 유지 수용 / 1P-00 완료 → 1P-01 프론티어 |
| **확정 시점** | 2026-12-23 (S08-01 태스크정리) |
| **확정자** | 보스 (S08-01 태스크정리·승급 지시, 2026-12-23) |

### 다음 할 일 목록

1. **S06-01 (완료)**: IIP 문서화 + 허브 갱신 + STATUS 갱신 + 상세 리뷰 완료 — 보스 승인 후 `dev` 머지 → `stg` 승급(일괄 처리)
2. **S07-01 (완료, P35)**: UTF-8 인코딩 통일(툴체인) — Windows 단위테스트 70/70 + check_harness 오류 0건, `dev` 머지(PR #35) → `stg` 승급(PR #36) 완료
3. **S07-02 (완료, P38)**: 에이전트 작업 가이드 문서 + 하네스 규칙 보강 — 가이드 신설·턴번호·일괄 승급 제안, `dev` 머지(PR #38) → `stg` 승급(PR #39) 완료
4. **S08-01 (완료, P43)**: 1P-00 저장소 부트스트랩 — `server/` Go 모듈 골격 신설. PR #43이 base=`main` 오류로 오머지되어 **수습 완료**(main `d61efd2` 리셋 → PR #44 `dev` 재머지 → PR #45 `stg` 승급, 2026-12-24). 오류보고 작성·base=`dev` 강제 조항 재기동 제안
5. **S08-02 브레이크 개념 명명 (별도 태스크)**: 루프전략 §7에 "브레이크" 용어 정의 + 7종 표 + 개념 문서(`05.학습/02.개념/`) — 보스 지시(2026-12-23, A안 수용·"브레이크" 용어 유지)
6. **`go.mod` 버전 사례조사 학습문서 (별도 태스크)**: `go.mod` 버전 지정에 따른 향후 업데이트 허들 사례조사·분석 + 제안 버전 확인 → 학습 문서 등록 — 보스 지시(2026-12-23)
7. **1차 구현 프론티어**: **1P-01 스키마·`goose`·UUID v7** → 1P-02 Go API 골격·Docker/Watchtower → 1P-03 Android 골격·Room·압축 송수신 → 1P-04 수집·타임라인 관통 → 1P-05 로모 초안 → 1P-06 스냅샷 v1..vN → 1P-07 통합·실기기 검증(성능 기준 포함, D6)
8. **2차 계획 수립**: 1차 중반(D4 결정) — 수집 확장 & STT, `BKL-DES-001`(UX/UI) 2차 선행(D2)
9. **이슈 #5 남은 항목(보스 실행, 2차 전)**: `jkub` 기존 `moabogo` 서비스 회귀 확인(`BKL-INFRA-008`, [서비스점검 체크리스트 5.1](/docs/04.운영/02.매뉴얼/05.llok_우분투_서비스점검_체크리스트.md)), Whisper 1분 한국어 샘플 전사 속도 측정(`BKL-INFRA-009`), [DB RBAC 가이드 2.5](/docs/04.운영/02.매뉴얼/02.llok_우분투_DB_RBAC_설치가이드.md) 검증 쿼리.
10. **결정 대기**: 로그인 방식(3차), Cloudflare 2FA TOTP 금고 등록 여부(선택, 다음 Cloudflare 로그인 전). 디자인 토큰 상세는 1차 기능 후 `BKL-DES-001`에서 진행.
11. **BKL-INFRA-012 (완료)**: UTF-8 인코딩 통일(툴체인) — S07-01(P35) 완료, ④ `PYTHONUTF8=1` 가이드는 근본 해결로 생략.

## 5. 백로그 요약

자세한 목록은 [docs/03.개발/07.백로그/README_주제.md](/docs/03.개발/07.백로그/README_주제.md).

| ID | 항목 | 우선순위 | 상태 |
| --- | --- | --- | --- |
| BKL-INFRA-001 | Cloudflare llok 라우트 등록 (`jk-tunnel`: `devllok`/`stgllok`/`llok.moabona.com` → 38070/48070/58070) | P2 | 완료 (2026-12-19, 라우트 3개·CNAME Proxied 검증) |
| BKL-INFRA-002 | DB 역할 6개(`app_user_<env>`/`ops_migrator_<env>`) 권한 부여·검증 (`jkub`, 포트 35432/45432/55432) | P0 | 완료 (2026-12-19, `llok_*` RBAC·`db_ops` 적용) |
| BKL-INFRA-003 | Whisper STT 설치·모델 선택·속도 측정 | P1 | 설치·기동 완료 (`llok_whisper`, `127.0.0.1:28070`, `Systran/faster-whisper-medium`, `/health` OK) · 전사 속도 측정은 `BKL-INFRA-009` |
| BKL-INFRA-006 | CI 워크플로 `.github/workflows/harness.yml` 등록·CI 통과 | P0 | 완료 (2026-12-19) |
| BKL-INFRA-007 | CI `harness.yml`을 Python 3(`scripts/check_harness.py`) 실행으로 전환(보스 커밋 `9098233`, `check-harness.mjs` 삭제) | P0 | 완료 (2026-12-20, 커밋 9098233) |
| BKL-INFRA-008 | `jkub` 기존 `moabogo` 서비스 포트·네트워크 회귀 확인 (이슈 #5 항목 5) | P1 | 대기 (보스) |
| BKL-INFRA-009 | Whisper `medium` 1분 한국어 샘플 전사 속도 측정 (이슈 #5 항목 6) | P1 | 대기 (보스) |
| BKL-PLAN-001 | 1차 계획(핵심 수직 슬라이스) 상세화 | P0 | **완료** (2026-12-20, PR #17) |
| BKL-PLAN-002 | PRD 열린 질문 Q-01~Q-07 결정 정리 | P1 | 대기 |
| BKL-DATA-002 | RLS 정책 초안 및 `app.current_user_id` 설정 방식 확정 | P1 | 대기 |
| BKL-DATA-004 | UUID v7 PoC — Go(`google/uuid`)·Kotlin 생성·정렬, Android Room 호환 (이슈 #5 항목 6) | P1 | **완료** (2026-12-20, PR #19) |
| BKL-AND-001 | Android 프로젝트 골격·Gradle 버전 카탈로그·Compose 설정 — **1차 포함**(1P-03) | P1 | 대기 (1차 포함, 1P-03) |
| BKL-GO-001 | Go API 골격·CI(빌드/테스트 job) 추가 — **1차 포함**(1P-02) | P1 | 대기 (1차 포함, 1P-02) |
| BKL-DES-001 | 디자인 토큰(Color/Type/Spacing)·화면 목록(`SCR-XXX`) 문서 | P2 | 대기 (1차 기능 후 — 1차는 Material 3 기본 스캐폴드) |

> 전체 목록은 [docs/03.개발/07.백로그/README_주제.md](/docs/03.개발/07.백로그/README_주제.md)에 있다.

## 6. P0 (지금 지켜야 할 것)

- **비밀값 금지**: `.env`, `*.jks`, `*.keystore`, `google-services.json`, API 키·DB 비밀번호를 저장소·문서·이슈·PR에 남기지 않는다. ([환경·시크릿 정책](/docs/01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md))
- **브랜치 게이트**: `task/S{세션}-{NN}-{DEVICE}` PR은 리뷰·검사 통과 후 **보스 검토·승인**을 받아 `dev`에 머지(`--merge --delete-branch`, 보스가 `"바로 진행"`을 지시한 단순 수정 제외). `dev → stg`는 `#태스크승급`(열린 `[NNNN-승급]` PR 1개 재사용·merge commit·CI 초록 후). **`stg → main`은 보스 승인 후**. 보류는 Draft PR·브랜치 유지 + `STATUS.md` 기록, 취소는 PR Close + 브랜치 삭제 + `STATUS.md` 기록, `#세션정리`에는 미해결 보류 태스크를 백로그 이관/폐기 확정하고 열린 Draft PR을 닫는다.
- **하네스 접두어**: `#세션시작` 이후 실록셀록 응답은 `[태스크처리::S01-01]-01`·`[태스크검토::S01-01]` 같은 단계 접두어로 시작하고, 세션시작 → 태스크시작(인터뷰·설계 확정) ⇄ 태스크검토 ⇄ 태스크처리 → 태스크정리 ⇄ 태스크검토 → 보스 검토·승인 후 `dev` 머지 → 태스크승급 → 세션정리 → 세션프롬프트 순서를 지킨다. 태스크검토는 에이전트가 요건을 구체화하기 위해 하던 작업을 멈추고 보완하는 단계이며, 다른 상황·우선순위 변경 시 태스크를 종료(보류·취소)하고 다음 태스크를 시작할 수 있다. 질문·의사결정 요구는 선택지 + 장단점 + 현상태에서의 한계 + 개선방안을 함께 제시한다.
- **문서 검사**: 문서 변경 PR은 `python3 scripts/check_harness.py` 오류 0건이어야 한다(검사기 단위 테스트 `python3 -m unittest discover -s scripts -p "test_*.py" -v`). CI 워크플로 [.github/workflows/harness.yml](/.github/workflows/harness.yml)가 PR마다 `unittest`와 `python3 scripts/check_harness.py`를 자동 실행한다(2026-12-20 보스 커밋 `9098233`·후속 수정 `743834d`에서 Python 3.12로 전환, `BKL-INFRA-007` 완료; 2026-12-19 PR #2 CI `harness` 통과, `BKL-INFRA-006` 완료).
- **민감정보**: 통화녹음·문자·사진 EXIF는 저장·로그·AI 전송 전에 마스킹/제거. AI에는 리사이즈·EXIF 제거본만.
- **DB 권한**: 서비스 런타임은 `app_user_<env>`(DML 전용)만. `ops_migrator_<env>` 자격증명(`DB_OPS_URL`)은 마이그레이션·운영 작업에만 쓴다. 로컬에서 `prd` DB에 직접 접속하지 않는다.
- **마이그레이션**: 서버 스키마 변경은 `goose`(`pressly/goose`)로만 하고 `ops_migrator_<env>`(`DB_OPS_URL`)로 실행한다. 이력은 `db_ops.goose_db_version`에 남긴다. ([데이터 표준 5.9](/docs/02.설계/07.데이터/00.데이터표준정의서.md))
- **포트·도메인**: `devllok.moabona.com`→`38070`(dev) · `stgllok.moabona.com`→`48070`(stg) · `llok.moabona.com`→`58070`(prd), 컨테이너 `:3000`(`PORT=3000`)·`jk-dev-net`. DB는 환경별 컨테이너 `pdfowers-postgres-{dev,stg,prd}`(`35432`/`45432`/`55432`). 서버 폴더는 `/opt/infra/llok/{dev,stg,prd,whisper}/docker-compose.yml`. Whisper(`llok_whisper:8000`, 호스트 루프백 `127.0.0.1:28070`, `Systran/faster-whisper-medium`)는 내부 전용으로 Cloudflare에 노출하지 않는다. Cloudflare `jk-tunnel`에 `devllok`/`stgllok`/`llok.moabona.com` 라우트 3개와 Proxied CNAME을 2026-12-19 등록·검증했다. 기준값 원본은 [00.인프라_기준값.md](/docs/02.설계/01.인프라/00.인프라_기준값.md), 환경별 매핑은 [환경 정책 2.1](/docs/01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md).

## 7. 최근 회고·리뷰

- [261219_0차회고_하네스_인프라_표준기반_구축.md](/docs/03.개발/06.회고/261219_0차회고_하네스_인프라_표준기반_구축.md) — 0차 계획 종료 회고 (2026-12-19, 성공): `Keep / Problem / Try`·지표. 목록은 [docs/03.개발/06.회고/README_주제.md](/docs/03.개발/06.회고/README_주제.md)
- [261220_회고-하네스_운영규칙_문서현행화.md](/docs/03.개발/06.회고/261220_회고-하네스_운영규칙_문서현행화.md) — S01 하네스 운영 규칙·문서 현행화 회고 (2026-12-20, 성공) · 리뷰: [261220_리뷰-P7](/docs/03.개발/05.리뷰/261220_리뷰-P7_하네스_운영규칙_문서현행화.md)
- [261220_리뷰-P9_check_harness_python_전환.md](/docs/03.개발/05.리뷰/261220_리뷰-P9_check_harness_python_전환.md) — S02-01 하네스 검사 Python 3 전환·단위 테스트 리뷰 (2026-12-20, 통과)
- [261220_리뷰-P10_보안마스킹_표준승격_인프라SSOT.md](/docs/03.개발/05.리뷰/261220_리뷰-P10_보안마스킹_표준승격_인프라SSOT.md) — S02-02 보안 마스킹·표준 문서 confirmed·인프라 SSOT 분리 리뷰 (2026-12-20, 통과)
- [261220_회고-S02_하네스Python전환_인프라SSOT정리.md](/docs/03.개발/06.회고/261220_회고-S02_하네스Python전환_인프라SSOT정리.md) — S02 회고 (`Keep / Problem / Try`, 2026-12-20, 성공)
- [261220_리뷰-P13_하네스_검토_인터뷰_규칙개선.md](/docs/03.개발/05.리뷰/261220_리뷰-P13_하네스_검토_인터뷰_규칙개선.md) — S03-01 하네스 검토·인터뷰·STATUS 규칙 개선 리뷰 (2026-12-20, 1회 통과)
- [261220_회고-S03_하네스_검토_인터뷰_규칙개선.md](/docs/03.개발/06.회고/261220_회고-S03_하네스_검토_인터뷰_규칙개선.md) — S03 회고 (`Keep / Problem / Try`, 2026-12-20, 성공) · PR: [PR #13](https://github.com/jkoogit/llok/pull/13) · [PR #14](https://github.com/jkoogit/llok/pull/14)
- [261220_리뷰-P17_1차계획_수립.md](/docs/03.개발/05.리뷰/261220_리뷰-P17_1차계획_수립.md) — S04-01 1차 계획 수립·PRD 현행화 리뷰 (2026-12-20, 1회 통과) · PR: [PR #17](https://github.com/jkoogit/llok/pull/17)
- [261220_리뷰-P19_UUIDv7_PoC_백로그정리.md](/docs/03.개발/05.리뷰/261220_리뷰-P19_UUIDv7_PoC_백로그정리.md) — S04-02 UUID v7 PoC·1차 계획 백로그 정리 리뷰 (2026-12-20, 1회 통과) · PR: [PR #19](https://github.com/jkoogit/llok/pull/19)
- [261221_S04회고_1차계획_및_UUIDv7_PoC.md](/docs/03.개발/06.회고/261221_S04회고_1차계획_및_UUIDv7_PoC.md) — S04 회고 (`Keep / Problem / Try`, 2026-12-21, 성공) · PR: [PR #17](https://github.com/jkoogit/llok/pull/17) · [PR #18](https://github.com/jkoogit/llok/pull/18) · [PR #19](https://github.com/jkoogit/llok/pull/19) · [PR #20](https://github.com/jkoogit/llok/pull/20)
- [261222_리뷰-P23_에이전트-개발정책-정립.md](/docs/03.개발/05.리뷰/261222_리뷰-P23_에이전트-개발정책-정립.md) — S05-01 에이전트 루프 개발 프로세서 정립 **상세 리뷰** (2026-12-22) · PR: [PR #23](https://github.com/jkoogit/llok/pull/23) `dev` 머지 → [PR #24](https://github.com/jkoogit/llok/pull/24) `stg` 승급
- [261222_회고-S05_에이전트-루프-개발프로세서-정립.md](/docs/03.개발/06.회고/261222_회고-S05_에이전트-루프-개발프로세서-정립.md) — S05 **평가위주 회고** (2026-12-22, 성공): 업무 요약(링크) + 평가 6항목(턴별 시간·추론·프롬프트·하네스 실적·리팩토링) + `Keep/Problem/Try`·지표
- [261223_리뷰-P35_UTF-8_통일_툴체인.md](/docs/03.개발/05.리뷰/261223_리뷰-P35_UTF-8_통일_툴체인.md) — S07-01 UTF-8 인코딩 통일(툴체인) 5줄 리뷰 (2026-12-23, 자체 점검·1회 통과)
- [261223_리뷰-P38_에이전트-작업가이드_하네스보강.md](/docs/03.개발/05.리뷰/261223_리뷰-P38_에이전트-작업가이드_하네스보강.md) — S07-02 에이전트 작업 가이드 신설 + 하네스 규칙 보강 **상세 리뷰** (2026-12-23, 일괄 처리 정리+승급 통합 기록)
- [261223_회고-S07_UTF8통일_에이전트작업가이드_하네스보강.md](/docs/03.개발/06.회고/261223_회고-S07_UTF8통일_에이전트작업가이드_하네스보강.md) — S07 회고 (2026-12-23, 성공): UTF-8 통일 + 가이드 신설 + 하네스 보강 — 업무 요약(링크) + `Keep/Problem/Try`·지표

## 8. 문서 지도

| 분류 | 허브 · 주요 문서 |
| --- | --- |
| 공통 | [AGENTS.md](/AGENTS.md) (AI 작업 헌법 1페이지) |
| 00.프로젝트 | [허브](/docs/00.프로젝트/README_주제.md) · [PRD 초안](/docs/00.프로젝트/01-prd-초안.md) · [에이전트 개발정책](/docs/00.프로젝트/02-agent-개발정책.md) · [에이전트 인프라 설계](/docs/00.프로젝트/03-agent-인프라설계.md) |
| 01.정책 | [허브](/docs/01.정책/README_주제.md) · [문서관리정책](/docs/01.정책/01.결정/01.문서관리정책.md) · [환경별 설정·시크릿 정책](/docs/01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md) · [브랜치·배포 관리정책](/docs/01.정책/01.결정/03.브랜치_및_배포관리정책.md) · [템플릿](/docs/01.정책/02.템플릿/README_주제.md) |
| 02.설계 | [허브](/docs/02.설계/README_주제.md) · [인프라](/docs/02.설계/01.인프라/README_주제.md) · [인프라 기준값 SSOT](/docs/02.설계/01.인프라/00.인프라_기준값.md) · [아키텍처](/docs/02.설계/02.아키텍처/README_주제.md) · [기획](/docs/02.설계/03.기획/README_주제.md) · [디자인](/docs/02.설계/04.디자인/README_주제.md) · [화면](/docs/02.설계/05.화면/README_주제.md) · [프로그램](/docs/02.설계/06.프로그램/README_주제.md) · [데이터 표준정의서](/docs/02.설계/07.데이터/00.데이터표준정의서.md) |
| 03.개발 | [허브](/docs/03.개발/README_주제.md) · [역할기반 하네스·루프 전략](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md) · [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) · [1차 계획](/docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md) · [구현](/docs/03.개발/03.구현/README_주제.md) · [테스트 전략·품질 게이트](/docs/03.개발/04.테스트/01-테스트전략_및_품질게이트.md) · [리뷰](/docs/03.개발/05.리뷰/README_주제.md) · [회고](/docs/03.개발/06.회고/README_주제.md) · [S04 회고](/docs/03.개발/06.회고/261221_S04회고_1차계획_및_UUIDv7_PoC.md) · [백로그](/docs/03.개발/07.백로그/README_주제.md) |
| 04.운영 | [허브](/docs/04.운영/README_주제.md) · [점검](/docs/04.운영/01.점검/README_주제.md) · [우분투 설치 가이드](/docs/04.운영/02.매뉴얼/01.llok_우분투_DB_Whisper_설치가이드.md) ([02 DB RBAC](/docs/04.운영/02.매뉴얼/02.llok_우분투_DB_RBAC_설치가이드.md) · [03 Compose](/docs/04.운영/02.매뉴얼/03.llok_우분투_Docker_Compose_구성.md) · [04 Whisper](/docs/04.운영/02.매뉴얼/04.llok_우분투_Whisper_STT_설치가이드.md) · [05 점검](/docs/04.운영/02.매뉴얼/05.llok_우분투_서비스점검_체크리스트.md)) |
| 05.학습 | [허브](/docs/05.학습/README_주제.md) · [참고](/docs/05.학습/01.참고/README_주제.md) · [개념](/docs/05.학습/02.개념/README_주제.md) · [실험](/docs/05.학습/03.실험/README_주제.md) · [UUID v7 PoC](/docs/05.학습/03.실험/01.UUID_v7_PoC.md) · [저장소 부트스트랩과 Go 모듈](/docs/05.학습/02.개념/01.저장소_부트스트랩과_Go_모듈.md) |

| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-19 | [0001-01] | T-0001 | 아지 (Pickle) | 0차 하네스·문서 허브 초기 구성 및 STATUS SSOT 신설 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | 첫 PR (Issue #1, PR #2) |
| 2026-12-19 | [0001-02] | T-0001 | 아지 (Pickle) | CI 워크플로 등록·통과 반영(`BKL-INFRA-006` 완료), `goose` 확정, `moabona.com` 포트 매핑(38090/48090/58090) 반영 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 갱신 |
| 2026-12-19 | [0001-03] | T-0001 | 아지 (Pickle) | 최종 `jkub` 구성 현행화: 앱 38070/48070/58070(`PORT=3000`), DB 35432/45432/55432·`app_user_<env>`/`ops_migrator_<env>`, Docker Compose(`ghcr.io/jkoogit/llok:{dev,stg,latest}`, `jk-dev-net`), Whisper `llok_whisper:8000` | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 갱신 |
| 2026-12-19 | [0001-04] | T-0001 | 아지 (Pickle) | A안 문서 구조 개편 반영: 6대 분류(`00.프로젝트`~`05.학습`)·최대 2단계 깊이·전체 폴더 `README_주제.md`, 문서 지도·경로 갱신 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 갱신 |
| 2026-12-19 | [0001-05] | T-0001 | 아지 (Pickle) | `jkub` 실제 적용값 반영: Whisper `127.0.0.1:28070`·`Systran/faster-whisper-medium`(`llok_whisper`, `/health` OK), 서버 폴더 `/opt/infra/llok/{dev,stg,prd,whisper}`, PostgreSQL `pdfowers-postgres-{dev,stg,prd}`(`devdbusr`/`stgdbusr`/`prddbusr`)·`llok_*` RBAC·`db_ops` 적용 완료, `README.md` 정리, PR #2 최종 현행화 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 (`dev` 머지) |
| 2026-12-19 | [0002-01] | T-0002 | 아지 (Pickle) | 0차 완료 반영: 회고·Cloudflare 라우트 3개(`BKL-INFRA-001` 완료)·`dev/stg` RBAC 보스 확인, 0차 종료 및 1차 다음 단계 정리, `dev` 머지 후 `dev → stg` 승급 | Pickle | Claude | [0차 회고](/docs/03.개발/06.회고/261219_0차회고_하네스_인프라_표준기반_구축.md) | 0차 회고 (`dev → stg`) |
| 2026-12-20 | S01 (PKL) | P7 | 아지 (Pickle) | S01-01: 하네스 운영 규칙·브랜치/배포 정책 현행화, 접두어·전이표, `실록셀록` 명칭 통일 | Pickle | Claude | [브랜치·배포 관리정책](/docs/01.정책/01.결정/03.브랜치_및_배포관리정책.md) | [0006-07] |
| 2026-12-20 | S02 (PKL) | P9 | 아지 (Pickle) | S02-01: 하네스 검사 Python 3 전환·단위 테스트 54개 반영, 실행 명령·백로그(`BKL-INFRA-007`)·리뷰 연결 | Pickle | Claude | [하네스 Python 전환 리뷰](/docs/03.개발/05.리뷰/261220_리뷰-P9_check_harness_python_전환.md) | [0005-09] |
| 2026-12-20 | S02 (PKL) | P10 | 아지 (Pickle) | S02-02: 이슈 #5 항목 2·3·4 처리(표준 5종 confirmed·인프라 SSOT 신설·우분투 가이드 5분할·사설 IP 마스킹), 백로그(`BKL-INFRA-008/009`·`BKL-DATA-004`)·리뷰·회고 반영, `dev → stg` 승급 | Pickle | Claude | [P10 리뷰](/docs/03.개발/05.리뷰/261220_리뷰-P10_보안마스킹_표준승격_인프라SSOT.md) | [0005-10] |
| 2026-12-20 | S03 (PKL) | P13 | 아지 (Pickle) | S03-01: `[태스크검토]`·인터뷰·`#태스크정리` 3단계·보류/취소·클린 정리 규칙 반영, `BKL-INFRA-007` 완료(커밋 `9098233`), 활성 태스크 표 관계 컬럼·클린 구조 확립 | Pickle | Claude | [P13 리뷰](/docs/03.개발/05.리뷰/261220_리뷰-P13_하네스_검토_인터뷰_규칙개선.md) | [0012-13] |
| 2026-12-20 | S03 (PKL) | P14 | 아지 (Pickle) | S03-02: S03 회고 작성(`Keep / Problem / Try`·지표), `STATUS.md` 클린 정리(활성 태스크 비움·§3 P13·P14 반영·§7 최근 회고·§8 문서 지도 최신화), `dev → stg` 승급 | Pickle | Claude | [S03 회고](/docs/03.개발/06.회고/261220_회고-S03_하네스_검토_인터뷰_규칙개선.md) | [0012-14] |
| 2026-12-20 | S04 (PKL) | P17 | 아지 (Pickle) | S04-01: 1차 계획(`030201`) 신설·PRD 6·8·9·10장 현행화(Q1-B·Q2-A·Q3-B·Q4-A), 활성 태스크 `S04-01` 기록(관계: 1차 계획 수립, 머지 전 검토 대기), §4 다음 할 일·§5 백로그(`BKL-PLAN-001` 진행중, `BKL-GO-001`·`BKL-AND-001` 1차 포함)·§7 리뷰·§8 문서 지도 갱신 | Pickle | Claude | [1차 계획](/docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md) | [0016-17] |
| 2026-12-20 | S04 (PKL) | P19 | 아지 (Pickle) | S04-02: UUID v7 PoC(`050301`)·`poc_uuidv7.py`·단위 테스트 16개, `BKL-PLAN-001`(PR #17)·`BKL-DATA-004`(PR #19) 완료, 활성 태스크 `S04-02 (P19)`·완료 태스크 P17·S04-01 머지/승급(PR #18)·§4/§7/§8 현행화 | Pickle | Claude | [UUID v7 PoC](/docs/05.학습/03.실험/01.UUID_v7_PoC.md) | [0005-19] |
| 2026-12-21 | S04 (PKL) | P20 | 아지 (Pickle) | S04-03: S04 회고 작성(`Keep / Problem / Try`·지표), `STATUS.md` 클린 정리(활성 태스크 비움·§3 P19·P20 반영·§1/§4/§7/§8 현행화), `dev → stg` 승급 | Pickle | Claude | [S04 회고](/docs/03.개발/06.회고/261221_S04회고_1차계획_및_UUIDv7_PoC.md) | [0016-20] |
| 2026-12-22 | S05 (LOMO) | P23 | 로모 | S05-01: 에이전트 개발정책·인프라설계 정립(전략 3개·정지 규칙·30분 대응·대화 이력 스키마) + 전략 명문화(AGENTS·루프전략) + 백로그 5건 등록, SMTP 앱 비밀번호 무효·워치독 설계 결함으로 **보류**(Draft PR #23 유지) | 로모 | Qwen4-35B-A3B | [에이전트 개발정책](/docs/00.프로젝트/02-agent-개발정책.md) · [에이전트 인프라 설계](/docs/00.프로젝트/03-agent-인프라설계.md) | [0022-01] |
| 2026-12-22 | S05 (LOMO) | P23 | 로모 | S05-01: 보류 해제(SMTP→백로그 `BKL-INFRA-010`), 워치독 개선(태스크시작 조건·환경별 가용성), 리뷰 문서 작성·STATUS/리뷰 허브 갱신, **정리완료·보스 검토 대기** | 로모 | Qwen4-35B-A3B | [P23 리뷰](/docs/03.개발/05.리뷰/261222_리뷰-P23_에이전트-개발정책-정립.md) | [0022-01] |
| 2026-12-22 | S05 (LOMO) | P23 | 로모 | S05-01: 보스 지시로 **상세 리뷰** 재작성(§0 요약+§1~§9), `#태스크정리`+`#태스크승급` 일괄 — STATUS 클린 정리(§2 활성 비움·§3 P23 반영·§1 완료항목), PR #23 `dev` 머지 → `stg` 승급 | 로모 | Qwen4-35B-A3B | [P23 상세 리뷰](/docs/03.개발/05.리뷰/261222_리뷰-P23_에이전트-개발정책-정립.md) | [0022-01] |
| 2026-12-22 | S05 (LOMO) | - | 로모 | `#세션정리`: S05 **평가위주 회고** 작성(업무 요약+평가 6항목: 턴별 시간·추론·프롬프트·하네스 실적·리팩토링), 회고 허브 형식 안내 추가, STATUS §7·이력표 갱신, `dev` 커밋 → `stg` 승급 | 로모 | Qwen4-35B-A3B | [S05 평가회고](/docs/03.개발/06.회고/261222_회고-S05_에이전트-루프-개발프로세서-정립.md) | [0022-01] |
| 2026-12-22 | S05 (LOMO) | - | 로모 | `#세션정리` 클린 체크 + 하네스 누락 보완: 이슈 #22 종료(CLOSED)·#5 OPEN 유지, 기준이력 행 현행화, 규칙성 주문 7건 누락 보완(코드블록·세션정리 체크·상세리뷰·평가회고·워치독재검증·CJK검사·문서3p), `dev` 커밋 → `stg` 승급 | 로모 | Qwen4-35B-A3B | [S05 회고](/docs/03.개발/06.회고/261222_회고-S05_에이전트-루프-개발프로세서-정립.md) | [0022-01] |
| 2026-12-22 | S05 (LOMO) | - | 로모 | **세션종료후 약식반영(예외)** 하네스화 — 문서작업만·기능수정 금지, 약식 PR 머지·승급 (브랜치정책 §5·루프전략 §7.8·AGENTS.md), `dev` 커밋 → `stg` 승급 | 로모 | Qwen4-35B-A3B | [S05 회고](/docs/03.개발/06.회고/261222_회고-S05_에이전트-루프-개발프로세서-정립.md) | [0022-01] |
| 2026-12-22 | S05 (LOMO) | - | 로모 | `#세션프롬프트`: 다음 세션 대상 = **계획수립 전략 검토·절차수립 분석** (STATUS §4·§1 인계), 회고 한자 혼입 2건 정정(自检→자체 점검·수정리→사후 수정), `dev` 커밋 → `stg` 승급 | 로모 | Qwen4-35B-A3B | [S05 회고](/docs/03.개발/06.회고/261222_회고-S05_에이전트-루프-개발프로세서-정립.md) | [0022-01] |
| 2026-12-23 | S06 (OPC) | P30 | 로모 | S06-01: **아이디어 통합 절차(IIP) 정립** — 루프전략 §7.10 신설 + pm-plan 반영, 하네스 규칙 2건(태스크시작→태스크처리 기본·정리+승급 일괄), 전 생애주기 7대 카테고리 매핑(계획 허브), 5차(출시) 회차 신설(D1), STATUS §4 '확정된 다음 작업 대상' 구조, 디바이스 코드 `OPC`(브랜치정책) | 로모 | Qwen4-35B-A3B | [이슈 #29](https://github.com/jkoogit/llok/issues/29) · [루프전략 §7.10](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md) | [0029-01] |
| 2026-12-23 | S06 (OPC) | P30 | 로모 | S06-01 `#태스크정리`+승급 일괄: 상세 리뷰(작업결과 소개+검토내용 링크 재구성)·`BKL-INFRA-012` 등록, STATUS 클린 정리(§1 완료·§2 활성 비움·§3 P30 반영·§4 다음 대상), PR #31 `dev` 머지 → PR #32 `stg` 승급 | 로모 | Qwen4-35B-A3B | [P30 상세 리뷰](/docs/03.개발/05.리뷰/261223_리뷰-P30_아이디어통합절차-IIP정립.md) | [0029-01] |
| 2026-12-23 | S06 (OPC) | - | 로모 | `#세션정리`: **main 오머지 실수 수습**(PR #30 base=`main` → main 리셋 `d61efd2` → PR #31 dev 재머지 → PR #32 stg 승급) + **오류보고**(`04.운영/99.오류보고` 폴더 신설+보고서) + S06 회고 + STATUS PR 참조 정정(#30→#31/#32) + 이슈 #29 종료 | 로모 | Qwen4-35B-A3B | [오류보고](/docs/04.운영/99.오류보고/261223_OPC_Qwen4-35B-A3B_로모_S06_S06-01_main오머지실수.md) · [S06 회고](/docs/03.개발/06.회고/261223_회고-S06_IIP정립_및_main오머지실수수습.md) | [0029-01] |
| 2026-12-23 | S07 (OPC) | P35 | 로모 | S07-01 `#태스크정리`: UTF-8 인코딩 통일(툴체인) — 단위테스트 `subprocess` encoding+자식 PYTHONIOENCODING·`write` newline·`.gitattributes` LF 정규화·`check_harness.py` UTF-8 reconfigure(보스 적용), Windows 단위테스트 70/70 + check_harness 오류 0건, 백로그 `BKL-INFRA-012` 완료·리뷰(P35)·STATUS 갱신 | 로모 | Qwen4-35B-A3B | [이슈 #34](https://github.com/jkoogit/llok/issues/34) · [P35 리뷰](/docs/03.개발/05.리뷰/261223_리뷰-P35_UTF-8_통일_툴체인.md) | [0034-01] |
| 2026-12-23 | S07 (OPC) | P38 | 로모 | S07-02 `#태스크시작`→`#태스크처리`: 에이전트 작업 가이드 문서 신설(`02-agent-작업가이드.md` — 선조치건·되돌리기 어려운 작업·일괄 승급 제안) + 하네스 접두어 턴번호(`#NN`)·태스크정리 일괄 승급 제안 명문화(AGENTS·루프전략 §7.0/§7.5·pm-plan) | 로모 | Qwen4-35B-A3B | [이슈 #37](https://github.com/jkoogit/llok/issues/37) · [에이전트 작업 가이드](/docs/03.개발/01.AI/02-agent-작업가이드.md) | [0037-02] |
| 2026-12-23 | S07 (OPC) | P38 | 로모 | S07-02 `#태스크정리`+승급 일괄: P38 상세 리뷰(일괄 처리 통합 기록), PR #38 `dev` 머지 → PR #39 `stg` 승급. 세션정리 중 약속 2건 추가(승급 후 다음 프롬프트 제안·세션정리 후 보고) + 이슈 #37 종료 | 로모 | Qwen4-35B-A3B | [P38 리뷰](/docs/03.개발/05.리뷰/261223_리뷰-P38_에이전트-작업가이드_하네스보강.md) | [0037-02] |
| 2026-12-23 | S07 (OPC) | - | 로모 | `#세션정리`: S07 회고 작성(UTF-8 통일 + 가이드 신설 + 하네스 보강), 회고 허브 연결, STATUS 클린 정리(§1 세션정리·§2 활성 비움·§7 회고), 약속 2건 재수정 반영(가이드 §4·루프전략 §7.6), 세션종료후 약식반영(PR #40 `stg` 승급) | 로모 | Qwen4-35B-A3B | [S07 회고](/docs/03.개발/06.회고/261223_회고-S07_UTF8통일_에이전트작업가이드_하네스보강.md) | [0037-02] |
| 2026-12-23 | S08 (OPC) | P43 | 로모 | S08-01 `#태스크시작`: 이슈 #42 등록·Draft PR #43 생성, 보스 요청 학습모드 문서 `01.저장소_부트스트랩과_Go_모듈.md`(`050201`) 신설(개념·사례·Q1/Q2 장단점), STATUS 활성 태스크·문서 지도 갱신 | 로모 | Qwen4-35B-A3B | [이슈 #42](https://github.com/jkoogit/llok/issues/42) · [개념 문서](/docs/05.학습/02.개념/01.저장소_부트스트랩과_Go_모듈.md) | [0042-01] |
| 2026-12-23 | S08 (OPC) | P43 | 로모 | S08-01 `#태스크처리`: `server/` Go 모듈 골격 신설(`go.mod` + 7개 패키지 `doc.go` + `migrations/`), `.gitignore` `llok-api`→`/llok-api` 소스 디렉토리 무시 버그 수정, README·1차 계획 §7·STATUS 갱신, `go build`·`go vet`·`go list`·`go mod verify`·`gofmt` exit 0 | 로모 | Qwen4-35B-A3B | [1차 계획](/docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md) | [0042-01] |
| 2026-12-23 | S08 (OPC) | P43 | 로모 | S08-01 `#태스크정리`+승급 일괄: 5줄 리뷰(P43) 작성·리뷰 허브 연결, STATUS 클린 정리(§1 완료·§2 활성 비움·§3 P43 반영·§4 다음 대상), PR #43 Ready — 보스 검토 대기. 보스 후속 지시 기록(go.mod 버전 사례조사·패키지 5종 유지·브레이크 S08-02) | 로모 | Qwen4-35B-A3B | [P43 리뷰](/docs/03.개발/05.리뷰/261223_리뷰-P43_저장소_부트스트랩_server골격.md) | [0042-01] |
| 2026-12-24 | S08 (OPC) | P43 | 로모 | S08-01 **main 오머지 수습**(`#태스크승급`→`#태스크검토`→`#태스크처리`): PR #43 base=`main` 오류 오머지 발견 → 즉시 정지·보스 보고 → 복구 계획(1~6단계) 보스 승인 → ① main `d61efd2` 리셋(`--force-with-lease`) ② task 브랜치 재생성·PR #44(base=`dev`) 재머지 ③ PR #45 `stg` 승급. 오류보고 신설(S06 동일 오류 재발·base=`dev` 강제 조항 재기동 제안) + STATUS·오류보고 허브 갱신 | 로모 | Qwen4-35B-A3B | [오류보고](/docs/04.운영/99.오류보고/261224_OPC_Qwen4-35B-A3B_로모_S08_S08-01_main오머지재발.md) · [PR #44](https://github.com/jkoogit/llok/pull/44) · [PR #45](https://github.com/jkoogit/llok/pull/45) | [0042-01] |
| 2026-12-24 | S08 (OPC) | P48 | 로모 | S08-02 `#태스크시작`→`#태스크처리`: **브레이크 개념 명명** — 이슈 #47·Draft PR #48(base=`dev`) 생성, 보스 인터뷰 Q1=A(7.11 신설)·Q2=**6종 확정**(`stg→main`은 보스 수동배포 영역·브레이크 제외)·Q3=`050202`·Q4=A안 확정. 루프전략 §7.11 브레이크 정의+6종 표·§9.3 참조 한 줄, 개념 문서 `02.브레이크_정지보고지점.md`(`050202`) 신설+허브 연결, check_harness 오류 0건(71문서) | 로모 | Qwen4-35B-A3B | [이슈 #47](https://github.com/jkoogit/llok/issues/47) · [루프전략 §7.11](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md) · [개념 문서](/docs/05.학습/02.개념/02.브레이크_정지보고지점.md) | [0047-02] |
