---
status: draft
title: 인프라 설계 주제 허브
updated: 2026-12-19
---

# 01.인프라 — 주제 허브

실록셀록(llok)을 돌리는 서버·컨테이너·네트워크·DB 인프라의 **설계 문서**를 두는 폴더입니다.
실행 장비: 우분투 노트북 서버 `jkub`(192.168.219.125, Docker, 환경별 PostgreSQL 16 인스턴스 `35432`/`45432`/`55432`), 로컬 LLM `로모`(`https://api.moabona.com/v1`).

## 확정된 인프라 구성 (요약)

- **앱 컨테이너**: `ghcr.io/jkoogit/llok:{dev,stg,latest}` — `llok_dev` / `llok_stg` / `llok_prd`, 공용 네트워크 `jk-dev-net`, 컨테이너 `:3000`(`PORT=3000`), 호스트 `127.0.0.1:38070`/`48070`/`58070`
- **Cloudflare `jk-tunnel`**: `devllok.moabona.com`→`38070` · `stgllok.moabona.com`→`48070` · `llok.moabona.com`→`58070` (라우트 등록은 `BKL-INFRA-001`)
- **PostgreSQL**: 환경별 컨테이너 `pdfowers-postgres-{dev,stg,prd}`(관리자 `devdbusr`/`stgdbusr`/`prddbusr`), dev `35432` / stg `45432` / prd `55432`, DB `llok_dev`/`llok_stg`/`llok_prd`, 역할 `app_user_<env>`/`ops_migrator_<env>`, 마이그레이션 `goose`(`db_ops.goose_db_version`). `llok_*` RBAC·`db_ops` 스키마 2026-12-19 적용 완료.
- **서버 폴더 표준**: `/opt/infra/llok/{dev,stg,prd,whisper}/docker-compose.yml` (`/opt/infra/moabogo/{dev,stg,prd}`와 같은 구조)
- **Whisper STT**: 컨테이너 `llok_whisper`(Speaches/faster-whisper), `jk-dev-net` 내부 `http://llok_whisper:8000` (호스트 루프백 `127.0.0.1:28070`, 모델 `Systran/faster-whisper-medium`, Cloudflare 미노출, 2026-12-19 기동·`/health` OK)

## 관련 문서 (다른 분류에 있는 인프라 문서)

| 문서 | 위치 | 내용 |
| --- | --- | --- |
| [01.llok_우분투_DB_Whisper_설치가이드.md](/docs/04.운영/02.매뉴얼/01.llok_우분투_DB_Whisper_설치가이드.md) | [04.운영/02.매뉴얼](/docs/04.운영/02.매뉴얼/README_주제.md) | `jkub` RBAC·Docker Compose·Whisper 설치 매뉴얼 |
| [02.환경별_설정_및_시크릿관리정책.md](/docs/01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md) | [01.정책/01.결정](/docs/01.정책/01.결정/README_주제.md) | 환경변수·시크릿·도메인·포트 매핑 |
| [01.역할기반_하네스_및_루프전략.md](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md) | [03.개발/01.AI](/docs/03.개발/01.AI/README_주제.md) | AI 작업 하네스(로모 활용 포함) |

## 예정 (설계 문서)

| 문서(예정) | 내용 | 시점 |
| --- | --- | --- |
| `01-도커운영정책.md` | 환경별 `docker-compose.yml`·`jk-dev-net`·로그·이미지 태그 규칙 | 1차 |
| `02-PostgreSQL운영백업.md` | 역할·세션 기본값·백업·복구·점검 | 3차 |
| `03-Cloudflare터널도메인.md` | `jk-tunnel` 라우트·WAF (`BKL-INFRA-001`) | 3차 이전 |
| `04-Git브랜치릴리스.md` | 브랜치·커밋·릴리스 규칙 | 1차 |

| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-19 | [0001-01] | T-0001 | 아지 (Pickle) | 인프라 주제 허브 신설 및 하위 문서 4종 연결 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | 첫 PR (Issue #1) |
| 2026-12-19 | [0001-03] | T-0001 | 아지 (Pickle) | 우분투 가이드 설명을 Docker Compose·환경별 PG 포트·역할 기준으로 갱신 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 |
| 2026-12-19 | [0001-04] | T-0001 | 아지 (Pickle) | A안 구조 개편: `02.설계/01.인프라` 설계 허브로 재구성, 확정 구성 요약과 관련 문서 링크 갱신 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 |
| 2026-12-19 | [0001-05] | T-0001 | 아지 (Pickle) | `jkub` 실제 적용값 반영: Whisper `127.0.0.1:28070`·`Systran/faster-whisper-medium`(`/health` OK), PostgreSQL 컨테이너 `pdfowers-postgres-*`·`llok_*` RBAC 적용 완료, 서버 폴더 `/opt/infra/llok/*` | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 최종 현행화 |
