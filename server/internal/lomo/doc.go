// Package lomo holds the lomo AI client (draft generation via Go API).
//
// 1P-00(저장소 부트스트랩)에서 신설한 골격이다. 실제 구현 — 로모(https://api.moabona.com/v1, Qwen4-35B-A3B)
// 스트리밍 클라이언트(stream: true), 100초 제한 대비 타임아웃·재시도, ai_generation_jobs 상태 기록 —
// 는 1P-05(로모 초안 생성·편집)에서 채운다.
//
// AI 전송 전처리: 리사이즈·EXIF 제거본과 마스킹된 텍스트만 사용 — 프롬프트·로그에 PII 원문 금지.
package lomo
