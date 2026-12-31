package com.moabona.llok.data.remote

import kotlinx.serialization.Serializable
import retrofit2.http.GET

/** /health 응답 DTO. */
@Serializable
data class HealthResponse(
    val status: String = "",
)

/**
 * llok Go API 인터페이스 — 1P-02 계약 기반.
 *
 * skeleton에서는 /health 데모만 포함.
 * 1P-04에서 수집·타임라인 엔드포인트 확장.
 */
interface LlokApiService {

    /** liveness — 서버 기동 확인. */
    @GET("/health")
    suspend fun health(): HealthResponse
}
