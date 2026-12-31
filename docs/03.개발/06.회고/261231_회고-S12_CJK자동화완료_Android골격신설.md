---
status: draft
title: S12 세션 회고 — CJK 자동화 완료·Android 골격 신설
updated: 2026-12-31
---

# S12 세션 회고 — CJK 자동화 완료·Android 골격 신설

> 세션: S12 (2026-12-31)
> 태스크: S12-01 (BKL-INFRA-011 CJK 혼입 검사 자동화) 완료 · S12-02 (1P-03 Android 골격·Compose 스캐폴드) 완료

## 업무 요약

### S12-01: BKL-INFRA-011 CJK 혼입 검사 자동화 (완료)

**구현 내용**:
- `check_harness.py` 규칙 7 `check_cjk` 추가: 한자·일본어(히라가나·가타카나)·태국어·데바나가리 스캔
- 허용 패턴: `한글(한자)` 설명 용도 → 통과 / 그 외 CJK → 오류 (하드 오류)
- 단위테스트 11건 추가 (총 81건)
- 기존 혼입 8건 한글 재작성: STATUS 3·백로그 1·리뷰 1·회고 2·학습 1

**보스 결정 (A1안)**:
- 기존 혼입 코드포인트 재작성 + 하드 오류
- 검증 로직: 설명 있으면 수용, 없으면 오타

**검증**: check_harness 0건(88문서) + 단위테스트 81/81 + `go test` PASS + CI 통과

**PR**: [#80](https://github.com/jkoogit/llok/pull/80)(base=`dev`) `dev` 머지(`af9ab41`) → `stg` 승급

### S12-02: 1P-03 Android 골격·Compose 스캐폴드 (완료)

**구현 내용**:
- `android/` 디렉토리 신설 (37파일·1708줄)
- Gradle 버전 카탈로그: AGP 8.5.2·Kotlin 1.9.24·Compose BOM 2024.06.00·Gradle 8.7
- Material 3 기본 스캐폴드: MainActivity + LlokTheme + HomeScreen (Q4-A)
- Room 4엔티티: captures·day_media_attachments·shared_links·snapshots (UUID v7 TEXT(36)·감사컬럼·Soft Delete)
- 네트워크 계층: OkHttp /health 데모 + Retrofit 인터페이스 (LlokApiService)
- UUID v7 생성기: RFC 9562 레이아웃 + 단위테스트 8건

**보스 인터뷰 확정**:
- Q1-A: 골격만 (수집·전처리는 1P-04)
- Q2-A: minSdk 26 / targetSdk 34
- Q3-B: 업무 코어 4엔티티
- Q4-A: OkHttp + Retrofit 인터페이스
- Q5: SDK 컴포넌트 설치 (build-tools 34.0.0 + platforms android-34)
- JDK 17 확인: AGP 최소·로컬 설치 완료 (서치 결과 보고)

**검증**: `assembleDebug` APK 9.67MB + `testDebugUnitTest` 8/8 + check_harness 0건 + CI 통과

**PR**: [#82](https://github.com/jkoogit/llok/pull/82)(base=`dev`) `dev` 머지(`a155edf`) → `stg` 승급

## Keep (유지할 것)

1. **보스 인터뷰 기반 Scope Lock**: S12-02에서 Q1~Q5를 인터뷰로 확정 후 구현 → 재작업 없음, Scope 명확
2. **check_cjk 자동화**: S05 회고 Try → S12에서 실현. 이후 모든 PR에서 CJK 혼입 자동 차단
3. **단계별 검증**: 로컬 빌드 → 단위테스트 → CI → 머지 → 승급. 각 단계에서 문제 조기 발견
4. **UUID v7 PoC → 실제 구현**: S04 PoC 권고안(TEXT(36) + TypeConverter)을 Android Room에 그대로 적용
5. **SDK 환경 사전 확인**: build-tools·platforms 미설치를 태스크 시작 전에 발견·해결

## Problem (문제점)

1. **Retrofit 컨버터 의존성 실패**: `com.jakewharton.retrofit:retrofit2-kotlinx-serialization-converter:1.0.0`이 Maven Central에 존재하지 않아 빌드 실패 → OkHttp 직접 호출로 우회. 교훈: 의존성 버전은 사전 검증 필수
2. **UUID v7 Long 리터럴 범위 초과**: `0x8000_0000_0000_0000L`이 Long.MAX_VALUE 초과 → 컴파일 오류. `Long.MIN_VALUE`로 해결. 교훈: Kotlin hex 리터럴은 signed 범위 확인
3. **CI가 dev 기준 merge로 실행**: task 브랜치가 dev보다 오래되면 CI에서 dev의 새 파일(CJK 혼입) 발견 → rebase 필요. 교훈: 태스크 시작 시 dev 최신화 확인
4. **테스트 파일 CJK 혼입**: 단위테스트 작성 중 의도적으로 CJK 포함(테스트 픽스처) → 코드 파일은 check_harness 스캔 범위 밖이므로 문제없었으나, 커밋 메시지에서 CJK 사용 자제 필요
5. **check_cjk 허용 패턴 허점(세션정리 중 발견)**: `ALLOWED_CJK_PAREN_RE`가 `한글(...CJK...)` 괄호 전체를 허용 패턴으로 처리 → STATUS.md의 `확인(AGP 최소·로컬 설치済み)`처럼 괄호 안 **끝에만** CJK가 있어도 매칭돼 혼입이 가려짐. 자동 검사가 놓치고 grep으로 발견. 교훈: 허용 패턴은 "괄호 내용이 주로 CJK인 설명 용도"로 좁혀야 함

## Try (다음에 바꿀 점)

1. **1P-04에서 Retrofit 컨버터 재시도**: 공식 `converter-kotlinx-serialization` 또는 Moshi/Gson 컨버터 검증 후 연결
2. **Android CI 워크플로 신설**: PR마다 `assembleDebug` + `testDebugUnitTest` 자동 실행 (현재 로컬만)
3. **Room 스키마 검증 테스트**: `exportSchema=true`로 export된 JSON을 CI에서 검증
4. **의존성 버전 사전 검증 스크립트**: Gradle 의존성의 Maven Central 존재 여부를 빌드 전에 확인
5. **check_cjk 허용 패턴 강화(후속 태스크)**: `ALLOWED_CJK_PAREN_RE`를 "괄호 내용이 주로 CJK인 설명"으로 좁혀 괄호 끝 CJK 혼입 허점을 막고, 단위테스트에 `확인(설치済み)` 같은 회귀 케이스 추가

## 지표

| 항목 | 값 |
| --- | --- |
| PR | #80 (CJK), #82 (Android) |
| 파일 변경 | 8 + 37 = 45파일 |
| 코드 추가 | ~1900줄 |
| 단위테스트 | Python 81 + Android 8 = 89건 |
| CJK 혼입 정정 | 8건 |
| 이슈 종료 | #79, #81 |

| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-31 | S12 (OPC) | P80 | 로모 | S12-01: BKL-INFRA-011 CJK 혼입 검사 자동화 완료 — check_cjk 규칙 7 + 단위테스트 11건 + 혼입 8건 정정. PR #80 dev 머지 → stg 승급 | 로모 | Qwen4-35B-A3B | [이슈 #79](https://github.com/jkoogit/llok/issues/79) · [PR #80](https://github.com/jkoogit/llok/pull/80) | [0079-01] |
| 2026-12-31 | S12 (OPC) | P82 | 로모 | S12-02: 1P-03 Android 골격·Compose 스캐폴드 완료 — android/ 37파일, APK 빌드, 단위테스트 8/8. PR #82 dev 머지 → stg 승급 | 로모 | Qwen4-35B-A3B | [이슈 #81](https://github.com/jkoogit/llok/issues/81) · [PR #82](https://github.com/jkoogit/llok/pull/82) | [0081-01] |
| 2026-12-31 | S12 (OPC) | - | 로모 | S12 세션정리: 회고 작성 + STATUS 클린 정리 + 이슈 종료 확인 | 로모 | Qwen4-35B-A3B | [S12 회고](/docs/03.개발/06.회고/261231_회고-S12_CJK자동화완료_Android골격신설.md) | - |
