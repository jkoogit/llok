---
status: draft
title: 매뉴얼 주제 허브
updated: 2026-12-20
---

# 02.매뉴얼 — 주제 허브

서버·서비스 설치와 운영 매뉴얼을 두는 폴더입니다.

## 문서 목록

| 문서 | 내용 | 상태 |
| --- | --- | --- |
| [01.llok_우분투_DB_Whisper_설치가이드.md](/docs/04.운영/02.매뉴얼/01.llok_우분투_DB_Whisper_설치가이드.md) | `jkub` 우분투 설치 가이드 **개요** — 대상 서버·전체 그림·시작 전 체크리스트 | draft |
| [02.llok_우분투_DB_RBAC_설치가이드.md](/docs/04.운영/02.매뉴얼/02.llok_우분투_DB_RBAC_설치가이드.md) | 환경별 PostgreSQL 16 RBAC(`app_user_<env>`/`ops_migrator_<env>`), `goose` 마이그레이션 | draft |
| [03.llok_우분투_Docker_Compose_구성.md](/docs/04.운영/02.매뉴얼/03.llok_우분투_Docker_Compose_구성.md) | Go 서비스 Docker Compose(`jk-dev-net`) 구성·기동·확인 | draft |
| [04.llok_우분투_Whisper_STT_설치가이드.md](/docs/04.운영/02.매뉴얼/04.llok_우분투_Whisper_STT_설치가이드.md) | Whisper STT(`llok_whisper`) 설치·모델 선택·운영 | draft |
| [05.llok_우분투_서비스점검_체크리스트.md](/docs/04.운영/02.매뉴얼/05.llok_우분투_서비스점검_체크리스트.md) | `jkub` 실행 체크리스트·`moabogo` 회귀 확인·보안 점검 메모 | draft |

## 관련 문서

- 인프라 설계 허브: [02.설계/01.인프라](/docs/02.설계/01.인프라/README_주제.md) · 인프라 기준값 SSOT: [00.인프라_기준값.md](/docs/02.설계/01.인프라/00.인프라_기준값.md)
- 환경·시크릿 정책: [01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md](/docs/01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md)

| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-19 | [0001-04] | T-0001 | 아지 (Pickle) | A안 6대 분류 구조 개편으로 폴더와 `README_주제.md` 신설 | Pickle | Claude | [0차 계획](/docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md) | PR #2 |
| 2026-12-20 | S02 (PKL) | P10 | 아지 (Pickle) | 우분투 설치 가이드를 5개 문서로 분할하고 목록·SSOT 링크 갱신 | Pickle | Claude | [이슈 #5](https://github.com/jkoogit/llok/issues/5) | [0005-10] |
