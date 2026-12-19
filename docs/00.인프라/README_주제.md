---
status: draft
title: 인프라 주제 허브
updated: 2026-12-19
---

# 00.인프라 — 주제 허브

실록샐록(llok)을 돌리는 장비·서버·문서·AI 작업 기반에 대한 정책과 가이드입니다.
실행 장비: 우분투 노트북 서버 `jkub`(192.168.219.125, Docker, PostgreSQL 16), 로컬 LLM `로모`(`https://api.moabona.com/v1`).

## 문서 목록

| 구분 | 문서 | 내용 | 상태 |
| --- | --- | --- | --- |
| 00.문서관리 | [01.문서관리정책.md](/docs/00.인프라/00.문서관리/01.문서관리정책.md) | `docs/` 폴더·명명·front matter·링크·이력표·검사 규칙 | draft |
| 04.Ubuntu | [01.llok_우분투_DB_Whisper_설치가이드.md](/docs/00.인프라/04.Ubuntu/01.llok_우분투_DB_Whisper_설치가이드.md) | `jkub` 환경별 PostgreSQL RBAC(`app_user_<env>`/`ops_migrator_<env>`), Docker Compose(`jk-dev-net`) 포트, Whisper STT(`llok_whisper`) | draft |
| 07.환경설정 | [01.환경별_설정_및_시크릿관리정책.md](/docs/00.인프라/07.환경설정/01.환경별_설정_및_시크릿관리정책.md) | local `.env`, AI Studio, `dev`/`stg`/`prd` 환경변수·시크릿 정책 | draft |
| 08.AI하네스 | [01.역할기반_하네스_및_루프전략.md](/docs/00.인프라/08.AI하네스/01.역할기반_하네스_및_루프전략.md) | 역할 기반 스킬, 3단 하네스, 6단계 절차, 루프, 로모 시나리오 A~D | draft |

## 예정(필요할 때 신설)

- `01.Docker` — 컨테이너 운영 정책 (llok 서비스 컨테이너화 시점)
- `02.PostgreSQL` — DB 운영·백업 정책 (3차 서버 영속화 시점)
- `03.Cloudflare` — llok 전용 터널·도메인 정책 (BKL-INFRA-001)
- `05.Git` — 브랜치·커밋·릴리스 규칙 (지금은 [하네스 문서](/docs/00.인프라/08.AI하네스/01.역할기반_하네스_및_루프전략.md)에 포함)

| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-19 | [0001-01] | T-0001 | 아지 (Pickle) | 인프라 주제 허브 신설 및 하위 문서 4종 연결 | Pickle | Claude | [0차 계획](/docs/05.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | 첫 PR (Issue #1) |
| 2026-12-19 | [0001-03] | T-0001 | 아지 (Pickle) | 우분투 가이드 설명을 Docker Compose·환경별 PG 포트·역할 기준으로 갱신 | Pickle | Claude | [0차 계획](/docs/05.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 |
