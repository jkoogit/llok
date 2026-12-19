# AGENTS.md — 실록샐록(llok) AI 작업 헌법 (1페이지)

> 실록샐록은 하루 동안 휴대폰에 쌓인 사진·문자·통화·링크를 개인 통제 아래 모아, AI 초안을 사람이 다듬어 영구 스냅샷으로 남기는 안드로이드 우선 기록 서비스입니다.
> 이 파일에는 **절대 원칙만** 담습니다. 절차는 `.ai/skills/`, 현재 현황은 `docs/STATUS.md`를 봅니다.

## 절대 원칙 (7)

1. **시작은 [docs/STATUS.md](/docs/STATUS.md)부터.** 세션마다 STATUS의 1순위(활성 계획·태스크)를 확인하고 시작한다. 전체 지도는 [docs/03.개발/02.계획/README_주제.md](/docs/03.개발/02.계획/README_주제.md).
2. **역할 스킬 1개만 읽는다.** 내 역할에 맞는 `.ai/skills/` 파일 하나만 읽고 움직인다 ([pm-plan](/.ai/skills/pm-plan.md) · [builder-code](/.ai/skills/builder-code.md) · [reviewer-audit](/.ai/skills/reviewer-audit.md) · [docs-sync](/.ai/skills/docs-sync.md)).
3. **브랜치는 `task/T-XXXX_*` → PR → `dev`.** `dev → stg`는 `#태스크승급`으로 가능하지만, **`stg → main`은 계획 종료 시 보스 승인 후에만** 한다. `main` 직접 커밋·머지 금지.
4. **비밀값은 저장소에 남기지 않는다.** `.env`, `*.jks`, `*.keystore`, `google-services.json`, API 키·비밀번호는 커밋·문서·이슈·PR에 쓰지 않는다. 저장소에는 `.env.example`만 둔다.
5. **문서는 `docs/` 규칙을 따른다.** 상단 `status` front matter, 저장소 상대경로 링크(로컬 절대경로·`file://` 금지), 하단 9컬럼 작업 이력표, 6대 분류(`00.프로젝트`~`05.학습`)·최대 2단계 깊이·모든 폴더 `README_주제.md`. PR 전에 `node scripts/check-harness.mjs` 통과.
6. **데이터는 표준을 따른다.** UUID v7 PK, 7대 감사 컬럼, Soft Delete, 물리 FK 미사용, 사용자 격리(RLS), 민감정보 등급별 처리 — [00.데이터표준정의서.md](/docs/02.설계/07.데이터/00.데이터표준정의서.md).
7. **테스트는 서비스 시나리오로 증명한다.** 코드가 돌아가는지가 아니라 사용자 시나리오가 동작하는지를 검증한다. 통과 전에는 승급하지 않는다.

## 읽는 순서 (지도)

| 상황 | 먼저 볼 문서 |
| --- | --- |
| 지금 어디쯤인지 | [docs/STATUS.md](/docs/STATUS.md) |
| 전체 로드맵 | [docs/03.개발/02.계획/README_주제.md](/docs/03.개발/02.계획/README_주제.md) |
| 작업 절차·역할·루프 | [01.역할기반_하네스_및_루프전략.md](/docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md) |
| 내 역할 스킬 | [pm-plan](/.ai/skills/pm-plan.md) · [builder-code](/.ai/skills/builder-code.md) · [reviewer-audit](/.ai/skills/reviewer-audit.md) · [docs-sync](/.ai/skills/docs-sync.md) |
| 문서 규칙 | [01.문서관리정책.md](/docs/01.정책/01.결정/01.문서관리정책.md) |
| 서비스 요구사항 | [01-prd-초안.md](/docs/00.프로젝트/01-prd-초안.md) |
| 테스트·품질 게이트 | [01-테스트전략_및_품질게이트.md](/docs/03.개발/04.테스트/01-테스트전략_및_품질게이트.md) |
| 데이터 표준 | [00.데이터표준정의서.md](/docs/02.설계/07.데이터/00.데이터표준정의서.md) |
| 환경·시크릿 | [01.환경별_설정_및_시크릿관리정책.md](/docs/01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md) |
| 우분투 서버 설치 | [01.llok_우분투_DB_Whisper_설치가이드.md](/docs/04.운영/02.매뉴얼/01.llok_우분투_DB_Whisper_설치가이드.md) |

## 금지선 (누구든)

- 비밀값·실제 개인정보(통화녹음, 문자 원문, 사진 원본)를 저장소·이슈·PR·문서에 남기지 않는다.
- 보스 승인 없이 `stg → main` 승급, 파괴적 DB 변경(`DROP`, `TRUNCATE`, 권한 회수)을 하지 않는다.
- 검사·테스트를 우회하거나 `scripts/check-harness.mjs` 예외를 몰래 넓히지 않는다.

## 마무리

- 작업을 마치면 `docs/STATUS.md`를 최신화하고, `#세션종료`에는 `docs/03.개발/06.회고/`에 `Keep / Problem / Try`를 남긴다. 리뷰는 `docs/03.개발/05.리뷰/`.
