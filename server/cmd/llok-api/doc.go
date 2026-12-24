// Command llok-api is the llok API server executable.
//
// 1P-00(저장소 부트스트랩)에서 신설한 골격이다. 실제 구현 — 설정 fail-fast(PORT·DATABASE_URL 등),
// GET /health, pgx 커넥션 풀, TRUST_PROXY·ALLOWED_HOSTS·CORS_ALLOWED_ORIGINS, 구조화 로그(비밀값·PII 없음) —
// 는 1P-02(Go API 골격·CI·Docker/Watchtower 배포)에서 채운다.
//
// 환경변수: DATABASE_URL(app_user_<env>), PORT(3000) 등 — .env.example 참고.
// 정책: docs/01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md
package main

// main은 1P-00 골격 단계의 빌드 플레이스홀더다(빈 본문 — 동작 없음).
// 실제 서버 부트스트랩(설정 로드, HTTP 서버 기동, /health)은 1P-02에서 채운다.
func main() {}
