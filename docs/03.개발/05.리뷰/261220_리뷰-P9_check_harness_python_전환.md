---
status: draft
title: "리뷰 — [0005-09] check_harness Python 3 전환 및 단위 테스트 추가"
updated: 2026-12-20
---

# 리뷰: [0005-09] check_harness Python 3 전환 및 단위 테스트 추가

- **대상**: PR #9 (`[0005-09]`, `task/S02-01-PKL` → `dev`), 이슈 #5
- **리뷰어**: 아지 (Pickle, 관리 에이전트)

## 5줄 리뷰

1. 의도: 이슈 #5의 보완 항목 중 `check-harness` 단위 테스트·Python 전환으로, 기존 `scripts/check-harness.mjs`의 6개 검사 규칙을 Python 3 표준 라이브러리 전용 [scripts/check_harness.py](/scripts/check_harness.py)로 옮기고 [scripts/test_check_harness.py](/scripts/test_check_harness.py) 단위 테스트 54개를 추가했다.
2. P0: 비밀값·개인정보 없음. 테스트는 `tempfile.TemporaryDirectory`만 사용하며 저장소 밖·실제 문서를 건드리지 않는다.
3. 테스트: `python3 -m unittest discover -s scripts -p "test_*.py" -v` 54개 통과. 임시 문서 트리 31개 케이스에서 기존 `check-harness.mjs`와 종료 코드·오류 문구가 모두 동일했고, `python3 scripts/check_harness.py`·`node scripts/check-harness.mjs` 모두 오류 0건이다.
4. 문서: `AGENTS.md`, `README.md`, `.ai/skills/` 3종, 문서관리정책·하네스 전략·테스트 전략·회고 허브·STATUS·백로그의 실행 명령과 검사 도구 링크를 `python3 scripts/check_harness.py` 기준으로 현행화했다. 종료된 0차 계획과 과거 회고·리뷰 기록은 불변 원칙에 따라 수정하지 않았다.
5. 남은 위험/후속: CI [.github/workflows/harness.yml](/.github/workflows/harness.yml)은 아직 `node scripts/check-harness.mjs`를 실행한다. 보스가 GitHub 웹에서 `python3 scripts/check_harness.py`(+ 단위 테스트) 실행으로 전환해야 Python 검사기가 CI 기준이 된다. 전환 전까지 기존 `.mjs`를 삭제하지 않고 유지해 CI가 깨지지 않는다. `AGENTS.md`·`.ai/skills/` 링크 검사는 front matter·이력표 규칙 대상이 아니므로 기본 검사에서 제외하고 `--extra-links` 선택 옵션으로 제공한다.

- **1회 통과 여부**: 통과

## 후속(백로그)

- `BKL-INFRA-007`: CI 워크플로를 `python3 scripts/check_harness.py` + `unittest` 실행으로 전환(보스 GitHub 웹 수정).
- `dev → stg` 승급과 이슈 #5 종료는 `S02-02` 완료 후 진행한다.

| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-20 | S02 (PKL) | P9 | 아지 (Pickle) | PR #9 5줄 리뷰 작성 (`1회 통과`) | Pickle | Claude | [이슈 #5](https://github.com/jkoogit/llok/issues/5) | 1회 통과 |
