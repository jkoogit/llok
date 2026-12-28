# 실록셀록 (llok)

> 하루 동안 휴대폰에 쌓인 사진·문자·통화·링크를 개인 통제 아래 모아, AI 초안을 사람이 다듬어 영구 스냅샷으로 남기는 안드로이드 우선 기록 서비스입니다.

## 바로가기

- **현재 현황(SSOT)**: [docs/STATUS.md](docs/STATUS.md)
- **AI 작업 헌법**: [AGENTS.md](AGENTS.md)
- **문서 규칙**: [docs/01.정책/01.결정/01.문서관리정책.md](docs/01.정책/01.결정/01.문서관리정책.md)
- **0차 계획**: [docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md](docs/03.개발/02.계획/261219_0차계획_하네스_인프라_표준기반_구축.md)

## 문서 구조

`docs/`는 6대 분류(`00.프로젝트`, `01.정책`, `02.설계`, `03.개발`, `04.운영`, `05.학습`)로 나뉘며, 모든 폴더에 `README_주제.md`가 있습니다. 전체 지도는 [docs/STATUS.md](docs/STATUS.md) 8장을 봅니다.

## 저장소 구조

| 경로 | 내용 | 상태 |
| --- | --- | --- |
| `server/` | Go 모듈(`go.mod`). `cmd/llok-api`(API 서버)·`cmd/llok-migrate`(goose 마이그레이션)·`internal/`(config·httpapi·store·lomo·id)·`migrations/` | 골격 신설(1P-00) — 구현은 1P-01·02에서 채움 |
| `android/` | Android Kotlin 프로젝트(Gradle·Compose Material 3·Room) | 미신설(1P-03) |
| `deploy/` | `docker-publish.yml` 초안(보스 GitHub 웹 등록용) | 미신설(1P-02) |
| `docs/` | 설계·계획·구현·테스트·리뷰·회고 문서 | 완료 |
| `scripts/` | 문서 검사기(`check_harness.py`)·단위 테스트 | 완료 |

> `server/` 골격은 1P-00(저장소 부트스트랩)에서 만들었으며, 각 패키지의 `doc.go` 주석에 채우는 태스크를 명시했습니다. 전체 구조·채우는 순서는 [1차 계획 §1.3](docs/03.개발/02.계획/261220_1차계획_핵심수직슬라이스_구축.md)과 [개념 문서](docs/05.학습/02.개념/01.저장소_부트스트랩과_Go_모듈.md)를 봅니다.

## 시작하기

1. 세션을 시작할 때는 [docs/STATUS.md](docs/STATUS.md)를 먼저 읽습니다.
2. 문서를 고친 뒤에는 하네스 검사를 실행합니다.

```bash
python3 scripts/check_harness.py
```

## 브랜치·PR

- 이슈 제목: `[NNNN-TYPE] 요약` (`PLAN`·`FEAT`·`FIX`·`INFRA`·`DOCS`)
- 작업 브랜치: `task/S{세션}-{태스크순번}-{DEVICE}` (예: `task/S01-01-JKWS`) → 태스크 PR `[NNNN-NN] 요약` → `dev`
- 승급: `#태스크승급` = **fast-forward push**(`git push origin dev:stg`, `stg HEAD == dev HEAD`), `stg → main`은 계획 종료 시 보스 승인 후에만
- 규칙 전문: [03.브랜치_및_배포관리정책.md](docs/01.정책/01.결정/03.브랜치_및_배포관리정책.md) · 하네스 접두어·순서: [하네스 전략 7장](docs/03.개발/01.AI/01.역할기반_하네스_및_루프전략.md)
