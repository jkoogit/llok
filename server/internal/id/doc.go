// Package id provides UUID v7 generation for llok primary keys.
//
// 1P-00(저장소 부트스트랩)에서 신설한 골격이다. 실제 구현 — Go google/uuid NewV7 생성·정렬,
// PostgreSQL UUID(36자/16바이트) 호환 — 는 1P-01(스키마·goose·UUID v7 선행)에서 채운다.
//
// 권고안: Room TEXT(36) + 소문자 canonical — docs/05.학습/03.실험/01.UUID_v7_PoC.md 참고.
// PostgreSQL 16에는 uuidv7() 미내장 → 앱 계층(Go·Kotlin)에서 채번(데이터 표준 1장 4).
package id
