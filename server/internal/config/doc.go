// Package config holds llok-api server configuration loading and validation.
//
// 1P-00(저장소 부트스트랩)에서 신설한 골격이다. 실제 구현 — 필수 환경변수(PORT·DATABASE_URL 등) fail-fast,
// TRUST_PROXY·ALLOWED_HOSTS·CORS_ALLOWED_ORIGINS 파싱 — 는 1P-02에서 채운다.
//
// 비밀값은 환경변수/금고에서만 읽고 하드코딩 금지(.env.example 참고).
package config
