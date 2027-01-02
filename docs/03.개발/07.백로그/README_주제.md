---
status: draft
title: 백로그 주제 허브
updated: 2027-01-02
---

# 07.백로그 — 주제 허브

아직 하지 않았지만 기억해 둬야 하는 일을 모아 두는 곳입니다.
계획으로 승격되면 해당 계획 문서를 링크하고 상태를 바꿉니다. **완료된 항목은 지우지 않고 상태를 `완료`로 바꿉니다.**

## 규칙

- ID: `BKL-영역-NN` (영역: `INFRA`, `DATA`, `AND`, `GO`, `AI`, `DES`, `SEC`, `OPS` 등)
- 우선순위: **P0**(지금 길을 막음) · **P1**(다음 단계 전 필요) · **P2**(후속)
- 출처: 이슈·PR·회고(`Try`)·계획 문서 링크
- 우선순위가 바뀌면 [docs/STATUS.md](/docs/STATUS.md) 5장 백로그 요약도 함께 갱신

## 백로그 목록

| ID | 항목 | 우선순위 | 출처 | 상태 | 담당 |
| --- | --- | :---: | --- | :---: | --- |
| BKL-INFRA-001 | Cloudflare llok 라우트 등록 — `jk-tunnel`에 `devllok.moabona.com`→`38070` · `stgllok.moabona.com`→`48070` · `llok.moabona.com`→`58070` 라우트 3개 등록, CNAME 3개 Proxied(`853230a5-4fc1-430e-bffc-ba91c9f7ed36.cfargotunnel.com`) 검증 완료(2026-12-19). (`jk-dev-net`, 컨테이너 `:3000`; Whisper `llok_whisper:8000` 내부 전용·호스트 루프백 `28070` 미노출) | P2 | [00.인프라_기준값](/docs/02.설계/01.인프라/00.인프라_기준값.md) | **완료** (2026-12-19) | 아지 (Pickle) |
| BKL-INFRA-002 | `jkub` DB 역할 6개(`app_user_<env>`/`ops_migrator_<env>`) 권한 부여·검증 실행 (dev `35432` / stg `45432` / prd `55432`) | P0 | [DB RBAC 설치 가이드](/docs/04.운영/02.매뉴얼/02.llok_우분투_DB_RBAC_설치가이드.md) | 완료 (2026-12-19, `llok_*` RBAC·`db_ops` 적용) | 보스 |
| BKL-INFRA-003 | Whisper STT 컨테이너 `llok_whisper` 설치·모델 선택·속도 측정 (`jk-dev-net`, `http://llok_whisper:8000`) | P1 | [Whisper STT 설치 가이드 4장](/docs/04.운영/02.매뉴얼/04.llok_우분투_Whisper_STT_설치가이드.md) | 설치·기동 완료 (`127.0.0.1:28070`, `Systran/faster-whisper-medium`, `/health` OK) · 전사 속도 측정은 `BKL-INFRA-009` | 보스 |
| BKL-INFRA-004 | DB 포트(35432/45432/55432) 노출 범위 점검(공유기 포워딩/LAN 차단 검토) | P1 | [서비스점검 체크리스트 6장](/docs/04.운영/02.매뉴얼/05.llok_우분투_서비스점검_체크리스트.md) | 대기 | 보스/PM |
| BKL-INFRA-005 | Whisper 이미지 태그 고정·업데이트/롤백 절차 문서화 | P2 | [Whisper STT 설치 가이드 4.5](/docs/04.운영/02.매뉴얼/04.llok_우분투_Whisper_STT_설치가이드.md) | 대기 | 인프라 |
| BKL-INFRA-006 | CI 워크플로 [.github/workflows/harness.yml](/.github/workflows/harness.yml) 등록 — 보스가 PR #2 브랜치에 등록(커밋 `c2901d6`), PR #2 CI `harness` 통과(SUCCESS) | P0 | 첫 PR | 완료 | 보스 |
| BKL-INFRA-007 | CI 워크플로 [.github/workflows/harness.yml](/.github/workflows/harness.yml)를 Python 3(`scripts/check_harness.py`) 실행으로 전환(보스 커밋 `9098233`, 기존 `scripts/check-harness.mjs` 삭제) | P0 | 이슈 #5 · [P9 리뷰](/docs/03.개발/05.리뷰/261220_리뷰-P9_check_harness_python_전환.md) | 완료 (2026-12-20, 커밋 9098233) | 보스 |
| BKL-INFRA-008 | `jkub` 기존 `moabogo` 서비스 포트·네트워크 회귀 확인 — [서비스점검 체크리스트 5.1](/docs/04.운영/02.매뉴얼/05.llok_우분투_서비스점검_체크리스트.md) 실행 (이슈 #5 항목 5) | P1 | 이슈 #5 · [서비스점검 체크리스트](/docs/04.운영/02.매뉴얼/05.llok_우분투_서비스점검_체크리스트.md) | 대기 (보스) | 보스 |
| BKL-INFRA-009 | Whisper `medium` 1분 한국어 샘플 전사 속도 측정 (실시간 0.5배 이내 확인, 이슈 #5 항목 6) | P1 | [Whisper STT 설치 가이드 4.1](/docs/04.운영/02.매뉴얼/04.llok_우분투_Whisper_STT_설치가이드.md) | 대기 (보스) | 보스 |
| BKL-PLAN-001 | 1차 계획(핵심 수직 슬라이스) 상세화 | P0 | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) · [1차 계획](/docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md) | **완료** (2026-12-20, PR #17) | PM |
| BKL-PLAN-002 | PRD 열린 질문 Q-01~Q-07 결정 정리 | P1 | [PRD 9장](/docs/00.프로젝트/01-prd-초안.md) | 대기 (Q-01·Q-03·Q-04 확정, Q-02·Q-05~Q-07 남음) | 보스/PM |
| BKL-DATA-001 | llok 도메인 ERD·테이블 정의(수집 항목·타임라인·스냅샷·STT·동기화) | P1 | [데이터 표준](/docs/02.설계/07.데이터/00.데이터표준정의서.md) | **완료** (2026-12-28, S10-02 PR #74 — `01-데이터설계.md` 신설) | 빌더 |
| BKL-DATA-002 | RLS 정책 초안 및 `app.current_user_id` 설정 방식 확정 | P1 | [데이터 표준 5.4](/docs/02.설계/07.데이터/00.데이터표준정의서.md) | 대기 (3차) | 빌더/PM |
| BKL-DATA-003 | 오프라인 동기화용 메타 컬럼(`sync_state_code` 등) 상세 정의 | P2 | [데이터 표준 5.6](/docs/02.설계/07.데이터/00.데이터표준정의서.md) | 대기 (1차) | 빌더 |
| BKL-DATA-004 | UUID v7 기술 검증 PoC — Go(`google/uuid`) 생성·정렬, Kotlin 생성, Android Room 호환 (이슈 #5 항목 6) | P1 | 이슈 #5 · [데이터 표준](/docs/02.설계/07.데이터/00.데이터표준정의서.md) · [UUID v7 PoC](/docs/05.학습/03.실험/01.UUID_v7_PoC.md) | **완료** (2026-12-20, PR #19) | 빌더 |
| BKL-AND-001 | Android 프로젝트 골격·Gradle 버전 카탈로그·Compose 설정 — **1차 포함**(1P-03) | P1 | 0차 논의 · [1차 계획](/docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md) | **완료** (2026-12-31, S12-02 PR #82 — `android/` 골격+APK 빌드 검증) | 빌더 |
| BKL-AND-002 | Android 런타임 권한·민감정보 마스킹 상세 설계 | P1 | [PRD 5.2](/docs/00.프로젝트/01-prd-초안.md) | 대기 (2차) | 빌더 |
| BKL-AND-003 | WorkManager 업로드 제약(Wi-Fi·배터리 20%·승인 후) 구현 설계 | P1 | [PRD 5.3](/docs/00.프로젝트/01-prd-초안.md) | 대기 (2차) | 빌더 |
| BKL-GO-001 | Go API 골격·CI 빌드/테스트 job 추가 — **1차 포함**(1P-02) | P1 | [품질 게이트 3장](/docs/03.개발/04.테스트/01-테스트전략_및_품질게이트.md) · [1차 계획](/docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md) | **완료** (2026-12-30, S11-01 PR #78 — 골격+`deploy/` CI 초안. 워크플로 등록은 보스 액션) | 빌더 |
| BKL-GO-002 | 로모 스트리밍 클라이언트(100초 타임아웃·재시도) 설계 | P1 | [하네스 9장](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md) | 대기 (1차 1P-05 포함) | 빌더 |
| BKL-AI-001 | 로모 구독 포인트·쿠폰 정책(과금) 정리 | P2 | [PRD 5.4](/docs/00.프로젝트/01-prd-초안.md) | 대기 (3차 이전) | 보스 |
| BKL-DES-001 | 디자인 토큰·화면 목록(`SCR-XXX`)·공통 컴포넌트 문서 | P2 | [디자인 허브](/docs/02.설계/04.디자인/README_주제.md) | 대기 (1차 기능 후 — 1차는 Material 3 기본 스캐폴드) | 빌더 |
| BKL-SEC-001 | 개인정보 처리방침 초안·AI 데이터 전송 고지 | P2 | [PRD 7장](/docs/00.프로젝트/01-prd-초안.md) | 대기 (3~4차) | 보스/PM |
| BKL-OPS-001 | Play 스토어 Core/Collector 플러그인 분리 설계 | P2 | [PRD 5.8](/docs/00.프로젝트/01-prd-초안.md) | 대기 (4차) | 보스/PM |
| BKL-AI-002 | `monitor_tool`/`monitor_server`/`recode_ai_chat` 도구 저장소 역할 분담·호출 방식·프로젝트 대상 DB 접속정보 관리 설계 | P1 | [에이전트 인프라 설계 §4](/docs/00.프로젝트/03-agent-인프라설계.md) (미해결 Q2) | 대기 | 로모/빌더 |
| BKL-AI-003 | 에이전트 루프 개발 프로세서 자동화 범위 확정(수동 하네스 vs 자동 파이프라인) | P2 | [에이전트 인프라 설계 §6](/docs/00.프로젝트/03-agent-인프라설계.md) (미해결 Q5) | 대기 | 보스/PM |
| BKL-AI-004 | `agent` 스키마 모니터링 테이블 설계(서버모니터: 시간대별 리소스·작업 / 작업모니터: 시작·종료·소요시간·소비토큰·작업결과) | P1 | [에이전트 인프라 설계 §1.5·§2](/docs/00.프로젝트/03-agent-인프라설계.md) (미해결 Q6) | 대기 | 빌더 |
| BKL-AI-005 | 대화 이력 턴 인디게이터·스크롤 점프 기능(md-viewer 턴 내비게이션) | P2 | [에이전트 인프라 설계 §1.4](/docs/00.프로젝트/03-agent-인프라설계.md) | 대기 (보스 취소→후속 재검토) | 로모/빌더 |
| BKL-INFRA-010 | Gmail SMTP 앱 비밀번호 유효성 확인·재발급(2SV 활성화 확인) — S05-01 발송 테스트 `LOGIN_DISCONNECTED` 원인 | P1 | [이슈 #22](https://github.com/jkoogit/llok/issues/22) | **완료** (2026-12-25, 발송 테스트 성공 — 발신 `hmjo2022@gmail.com`, 보스 확인) | 보스 |
| BKL-AI-006 | 30분 워치독(방식 B) 재검증·도입 여부 결정 — S05-01 오발동(고정 시작시간) 후 태스크시작 동적 기록으로 개선했으나 미재검증. 방식 A(셀프 체크포인트)로 충분한지 판단 | P2 | [S05 회고 §2.5](/docs/03.개발/06.회고/261222_회고-S05_에이전트-루프-개발프로세서-정립.md) · [에이전트 인프라 설계 §5](/docs/00.프로젝트/03-agent-인프라설계.md) | 대기 (보스 판단) | 보스/로모 |
| BKL-INFRA-011 | `check_harness` 또는 별도 lint에 **CJK(중국어) 혼입 검사** 추가 — 한글 문서에 한자 표기 침입 방지(S05-01에서 리뷰 중 발견·수정) | P2 | [S05 회고 §2.6](/docs/03.개발/06.회고/261222_회고-S05_에이전트-루프-개발프로세서-정립.md) | **완료** (2026-12-31, S12-01 PR #80 — `check_cjk` 규칙 7 추가) | 로모/빌더 |
| BKL-INFRA-012 | **UTF-8 인코딩 통일(툴체인)** — 파일은 이미 UTF-8(70/70 검증), Windows cp949 툴체인 문제. ①`test_check_harness.py` `subprocess.run`에 `encoding="utf-8"` + 자식 `PYTHONIOENCODING=utf-8` 강제 ②테스트 헬퍼 `write`에 `newline=""`(CRLF 변환 방지) ③`.gitattributes` 신설(`* text=auto eol=lf`) ④**근본 원인**: `check_harness.py` `main()` stdout/stderr UTF-8 reconfigure(이모지 cp949 크래시 해결) ⑤(선택) `PYTHONUTF8=1` 가이드는 근본 해결로 생략. Windows 로컬 단위테스트 70/70 통과 + check_harness 오류 0건. 보스 결정 B안(2026-12-23): 별도 태스크로 분리 → S07-01 수행 | P2 | [P30 리뷰 §4](/docs/03.개발/05.리뷰/261223_리뷰-P30_아이디어통합절차-IIP정립.md) · [이슈 #34](https://github.com/jkoogit/llok/issues/34) | **완료** (2026-12-23, [PR #35](https://github.com/jkoogit/llok/pull/35)) | 로모/빌더 |
| BKL-INFRA-013 | **base=`dev` 자동 검증 CI 게이트** — `task/*` PR의 base가 `dev`인지 CI에서 강제 검사(선택 강화). 현행은 에이전트 의무 검증([루프전략 §7.12](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md) 조항 2)으로 충분, CI 게이트는 이중 방어 | P2 | [P51 리뷰 후속](/docs/03.개발/05.리뷰/261224_리뷰-P51_base_dev_강제_조항_명문화.md) · [이슈 #50](https://github.com/jkoogit/llok/issues/50) | 대기 | 로모/빌더 |
| BKL-INFRA-014 | **메일 트리거 메커니즘** — 이메일 수신/발송으로 에이전트 작업 트리거·알림. `BKL-INFRA-010`(Gmail SMTP 앱 비밀번호·2SV, 보스 실행) 선행 필요. 다음 세션 태스크 후보(보스 지시 2026-12-25) | P1 | [이슈 #22](https://github.com/jkoogit/llok/issues/22)(`BKL-INFRA-010` 출처) · [에이전트 인프라 설계](/docs/00.프로젝트/03-agent-인프라설계.md) | **완료** (2026-12-26, S09-03 — 설계 §3.3+일일보고 PoC+피클 트리거 루틴 가동+SMTP 발송 테스트 성공, 보스 확인) | 보스/로모 |
| BKL-GO-003 | **`server/go.mod` 제안 버전 적용** — `go 1.27`→`1.27.0`(전체 semver) 교정 + `toolchain go1.27.5` 옵션. 1P-01 의존성 추가 시 보스 승인 후 적용(학습 문서 `050203` 제안 기반) | P2 | [050203 개념 문서](/docs/05.학습/02.개념/03.Go_모듈_버전_사례조사.md) · [이슈 #55](https://github.com/jkoogit/llok/issues/55) | **완료** (2026-12-28, S10-02 PR #74 별도 커밋) | 빌더 |
| BKL-INFRA-015 | **Watchtower 자동 갱신 연동** — GHCR 푸시 시 서버 컨테이너 자동 갱신(라벨 부여+감시 검증). 1P-02에서는 **보류**(보스 결정 2026-12-30 — 서버에 Watchtower 설치되어 있으나 일단 로컬베이스 수동 반영). 후속 태스크에서 연동+검증. 관련: GHCR 패키지 가시성(public 권장)·`deploy/*.yml` 워크플로 등록은 보스 액션 | P2 | [이슈 #77](https://github.com/jkoogit/llok/issues/77) · [030301 빌드및실행](/docs/03.개발/03.구현/01-빌드및실행.md) | 대기 (후속 태스크) | 보스/빌더 |
| BKL-AI-007 | **공통 OCR 비동기 연동·장애복구** — 사진 속 글자를 `jkPdfOcr` 공통 OCR 엔진(`control/` API)에 비동기로 접수해 받는다. 5단계 상태(`queued`·`waiting_storage`·`processing`·`done`·`failed`) · NAS 단절 지연 처리 4원칙(마운트 선검사·DB 큐 지수 백오프 `1m → 5m → 15m → 30m`·`.part`→`rename` 원자 저장·크기별 지연 처리) · `uploading` 선예약·`idempotency_key`·`webhook_outbox`·`GET /jobs/{job_id}` 재접속 복구 · `svc_ocr`(`source`/`output`/`archive`) · `svc_files/llok`와 계정 `worker_ocr`/`worker_file` 구조. **완료(`done`) 후 이동: 하루 기록 본문 채우기**(기록 초안에 OCR 본문을 채워 넣기) | P2 | [공통 OCR 비동기 연동·장애복구 설계](https://github.com/jkoogit/jkPdfOcr/blob/stg/docs/02.%EC%84%A4%EA%B3%84/02.%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98/270102_%EA%B3%B5%ED%86%B5_OCR_%EB%B9%84%EB%8F%99%EA%B8%B0_%EC%97%B0%EB%8F%99_%EB%B0%8F_%EC%9E%A5%EC%95%A0%EB%B3%B5%EA%B5%AC_%EC%84%A4%EA%B3%84.md) · [jkPdfOcr #42](https://github.com/jkoogit/jkPdfOcr/issues/42) | 대기 (2차 이후 — 사진 OCR 연동 시) | 보스/빌더 |

| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-19 | [0001-01] | T-0001 | 아지 (Pickle) | 백로그 주제 허브 신설, 0차에서 도출된 후속 작업 19건 등록 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | 첫 PR (Issue #1) |
| 2026-12-19 | [0001-02] | T-0001 | 아지 (Pickle) | `BKL-INFRA-006` 완료(CI 워크플로 등록·통과), `BKL-INFRA-001`을 도메인·포트 확정·라우트 등록 대기로 갱신 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 |
| 2026-12-19 | [0001-03] | T-0001 | 아지 (Pickle) | 최종 `jkub` 구성 반영: `BKL-INFRA-001` 포트 38070/48070/58070, `BKL-INFRA-002`·`003`·`004`를 환경별 DB 포트(35432/45432/55432)·역할·`llok_whisper:8000`로 갱신 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 |
| 2026-12-19 | [0001-04] | T-0001 | 아지 (Pickle) | A안 6대 분류 구조 개편: 문서 이동·경로·링크 현행화 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 |
| 2026-12-19 | [0001-05] | T-0001 | 아지 (Pickle) | `BKL-INFRA-002`(DB RBAC)·`BKL-INFRA-003`(Whisper 설치·`/health` OK) 완료 처리, Whisper 호스트 포트 `28070` 반영 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 최종 현행화 |
| 2026-12-19 | [0002-01] | T-0002 | 아지 (Pickle) | `BKL-INFRA-001` Cloudflare `jk-tunnel` llok 라우트 3개 등록·CNAME Proxied 검증 완료 처리 | Pickle | Claude | [0차 회고](/docs/03.개발/06.회고/261219_0차회고_하네스_인프라_표준기반_구축.md) | 0차 회고 (`dev` 머지 → `stg` 승급) |
| 2026-12-20 | S02 (PKL) | P9 | 아지 (Pickle) | `BKL-INFRA-007` 등록: CI `harness.yml`을 Python 검사기·단위 테스트 실행으로 전환(보스) | Pickle | Claude | [하네스 Python 전환 리뷰](/docs/03.개발/05.리뷰/261220_리뷰-P9_check_harness_python_전환.md) | [0005-09] |
| 2026-12-20 | S02 (PKL) | P10 | 아지 (Pickle) | 이슈 #5 항목 ①~④ 처리 완료 반영, 남은 ⑤`moabogo` 회귀(`BKL-INFRA-008`)·⑥ UUID v7(`BKL-DATA-004`)·Whisper 샘플(`BKL-INFRA-009`) 등록, 분할 가이드·SSOT 링크 갱신 | Pickle | Claude | [00.인프라_기준값](/docs/02.설계/01.인프라/00.인프라_기준값.md) | [0005-10] |
| 2026-12-20 | S03 (PKL) | P13 | 아지 (Pickle) | `BKL-INFRA-007`을 완료(2026-12-20, 커밋 `9098233`)로 갱신 — CI 워크플로 Python 3 전환·`check-harness.mjs` 삭제 반영 | Pickle | Claude | [S03-01 리뷰](/docs/03.개발/05.리뷰/261220_리뷰-P13_하네스_검토_인터뷰_규칙개선.md) | [0012-13] |
| 2026-12-20 | S04 (PKL) | P17 | 아지 (Pickle) | `BKL-PLAN-001` 진행중([PR #17](https://github.com/jkoogit/llok/pull/17))·`BKL-PLAN-002` 결정 현황(Q-01·Q-03·Q-04 확정), `BKL-GO-001`·`BKL-AND-001`·`BKL-GO-002`·`BKL-DATA-001`·`BKL-DATA-004` 1차 태스크 포함(1P-01~1P-05), `BKL-DES-001` 1차 기능 후 반영 | Pickle | Claude | [1차 계획](/docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md) | [0016-17] |
| 2026-12-20 | S04 (PKL) | P19 | 아지 (Pickle) | `BKL-PLAN-001` 완료(2026-12-20, PR #17)·`BKL-DATA-004` 완료(2026-12-20, PR #19) 처리, UUID v7 PoC 문서(`050301`) 출처 링크 연결 | Pickle | Claude | [UUID v7 PoC](/docs/05.학습/03.실험/01.UUID_v7_PoC.md) | [0005-19] |
| 2026-12-22 | S05 (LOMO) | P23 | 로모 | `BKL-AI-002~005`(도구저장소·자동화범위·모니터링테이블·턴인디게이터)·`BKL-INFRA-010`(SMTP 앱비밀번호) 등록 — 에이전트 인프라 설계 미해결 Q2·Q5·Q6 + S05-01 SMTP 테스트 원인 | 로모 | Qwen4-35B-A3B | [에이전트 인프라 설계](/docs/00.프로젝트/03-agent-인프라설계.md) | [0022-01] |
| 2026-12-22 | S05 (LOMO) | - | 로모 | `#세션정리` 하네스 누락 보완: `BKL-AI-006`(워치독 재검증)·`BKL-INFRA-011`(CJK 혼입 검사) 등록 | 로모 | Qwen4-35B-A3B | [S05 회고](/docs/03.개발/06.회고/261222_회고-S05_에이전트-루프-개발프로세서-정립.md) | [0022-01] |
| 2026-12-23 | S06 (OPC) | P30 | 로모 | `BKL-INFRA-012`(UTF-8 인코딩 통일·툴체인) 등록 — S06-01 조사(파일 이미 UTF-8, Windows cp949 툴체인 문제), 보스 결정 B안(별도 태스크 S06-02) | 로모 | Qwen4-35B-A3B | [P30 리뷰](/docs/03.개발/05.리뷰/261223_리뷰-P30_아이디어통합절차-IIP정립.md) | [0029-01] |
| 2026-12-23 | S07 (OPC) | P35 | 로모 | `BKL-INFRA-012` 완료 반영 — 단위테스트 UTF-8·CRLF 수정 + `.gitattributes` LF 정규화 + `check_harness.py` UTF-8 reconfigure(근본), Windows 단위테스트 70/70 + check_harness 오류 0건 | 로모 | Qwen4-35B-A3B | [이슈 #34](https://github.com/jkoogit/llok/issues/34) · [PR #35](https://github.com/jkoogit/llok/pull/35) | [0034-01] |
| 2026-12-25 | S08 (OPC) | P51 | 로모 | `BKL-INFRA-013`(base=`dev` 자동 검증 CI 게이트)·`BKL-INFRA-014`(메일 트리거 메커니즘, `BKL-INFRA-010` 선행) 등록 — S08-03 후속 + 다음 세션 태스크 후보 | 로모 | Qwen4-35B-A3B | [P51 리뷰](/docs/03.개발/05.리뷰/261224_리뷰-P51_base_dev_강제_조항_명문화.md) · [이슈 #50](https://github.com/jkoogit/llok/issues/50) | [0050-03] |
| 2026-12-25 | S09 (OPC) | P55 | 로모 | `BKL-GO-003`(`server/go.mod` 제안 버전 적용 — `1.27.0` 교정+toolchain 옵션, 1P-01 적용) 등록 — S09-01 학습 문서 `050203` 제안 기반 | 로모 | Qwen4-35B-A3B | [050203 개념 문서](/docs/05.학습/02.개념/03.Go_모듈_버전_사례조사.md) · [이슈 #55](https://github.com/jkoogit/llok/issues/55) | [0055-01] |
| 2026-12-26 | S09 (OPC) | P61 | 로모 | `BKL-INFRA-010` 완료(2026-12-25 발송 테스트 성공 — 발신 `hmjo2022@gmail.com`, 보스 확인)·`BKL-INFRA-014` 진행중(S09-03, 선행 충족) 갱신 | 로모 | Qwen4-35B-A3B | [이슈 #61](https://github.com/jkoogit/llok/issues/61) · [에이전트 인프라 설계](/docs/00.프로젝트/03-agent-인프라설계.md) | [0061-03] |
| 2026-12-26 | S09 (OPC) | P62 | 로모 | `BKL-INFRA-014` 완료(2026-12-26) — 메일 트리거 메커니즘 설계 §3.3+일일보고 PoC(`send_mail.py`·`daily_report.py`)+피클 트리거 루틴 가동(조회>삭제>생성>처리)+SMTP 발송 테스트 성공(보스 확인) | 로모 | Qwen4-35B-A3B | [이슈 #61](https://github.com/jkoogit/llok/issues/61) · [인프라 설계 §3.3](/docs/00.프로젝트/03-agent-인프라설계.md) | [0061-03] |
| 2026-12-30 | S11 (OPC) | P78 | 로모 | `BKL-GO-001` 완료(2026-12-30, S11-01 PR #78 — Go API 골격+CI 초안)·`BKL-INFRA-015`(Watchtower 자동 갱신 연동) 등록 — 보스 결정 2026-12-30 보류 이관 | 로모 | Qwen4-35B-A3B | [이슈 #77](https://github.com/jkoogit/llok/issues/77) · [030301 빌드및실행](/docs/03.개발/03.구현/01-빌드및실행.md) | [0077-01] |
| 2027-01-02 | P02-03 | - | Pickle | `BKL-AI-007` 공통 OCR 비동기 연동·장애복구 등록 — `jkPdfOcr` 공통 OCR 엔진(`control/` API) 5단계 상태·NAS 단절 지연 처리 4원칙·`uploading` 선예약·`idempotency_key`·`webhook_outbox`·`GET /jobs/{job_id}` 재접속 복구, 완료(`done`) 후 "하루 기록 본문 채우기" 매핑 | Pickle | - | [공통 OCR 비동기 연동·장애복구 설계](https://github.com/jkoogit/jkPdfOcr/blob/stg/docs/02.%EC%84%A4%EA%B3%84/02.%EC%95%84%ED%82%A4%ED%85%8D%EC%B2%98/270102_%EA%B3%B5%ED%86%B5_OCR_%EB%B9%84%EB%8F%99%EA%B8%B0_%EC%97%B0%EB%8F%99_%EB%B0%8F_%EC%9E%A5%EC%95%A0%EB%B3%B5%EA%B5%AC_%EC%84%A4%EA%B3%84.md) | [jkPdfOcr #42](https://github.com/jkoogit/jkPdfOcr/issues/42) |
