// Package httpapi holds the llok API HTTP handlers and routing.
//
// 1P-00(저장소 부트스트랩)에서 신설한 골격이다. 실제 구현 — GET /health(1P-02), 수집·타임라인 핸들러(1P-04),
// 초안 핸들러(1P-05), 스냅샷 핸들러(1P-06), gzip 요청/응답 — 는 후속 태스크에서 채운다.
//
// 에러 응답 표준·민감정보 마스킹 로그 준수(builder-code 체크리스트 참고).
package httpapi
