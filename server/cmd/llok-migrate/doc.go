// Command llok-migrate runs database migrations with goose(pressly/goose).
//
// 1P-00(저장소 부트스트랩)에서 신설한 골격이다. 실제 구현 — goose 배선, migrations/*.sql 적용(-- +goose Up/Down),
// db_ops.goose_db_version 이력 기록 — 는 1P-01(스키마·goose 마이그레이션·UUID v7 선행)에서 채운다.
//
// 자격증명: DB_OPS_URL(ops_migrator_<env>)만 사용 — 런타임 app_user_<env> 자격증명을 넣지 않는다.
// 표준: docs/02.설계/07.데이터/00.데이터표준정의서.md 5.9(마이그레이션)
package main

// main은 1P-00 골격 단계의 빌드 플레이스홀더다(빈 본문 — 동작 없음).
// 실제 goose 배선(migrations 적용, db_ops.goose_db_version 이력)은 1P-01에서 채운다.
func main() {}
