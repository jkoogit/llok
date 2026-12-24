// Package store holds llok database access (PostgreSQL llok_dev).
//
// 1P-00(저장소 부트스트랩)에서 신설한 골격이다. 실제 구현 — pgx 기반 저장소, 수집·타임라인·스냅샷 쿼리 —
// 는 1P-02~1P-06에서 채운다.
//
// 런타임은 app_user_<env>(DML 전용)만 사용 — DDL은 ops_migrator_<env>(goose)만.
// 데이터 표준: UUID v7 PK·7대 감사 컬럼·Soft Delete·물리 FK 미사용(docs/02.설계/07.데이터/00.데이터표준정의서.md).
package store
