package com.moabona.llok.data.remote

import com.moabona.llok.BuildConfig
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.logging.HttpLoggingInterceptor
import java.util.concurrent.TimeUnit

/**
 * 네트워크 계층 — devllok.moabona.com 연동 (1차 계획).
 *
 * skeleton: OkHttp 직접 호출로 /health 데모.
 * 1P-04: Retrofit 인터페이스 + 동기화 계층으로 확장.
 *
 * - BuildConfig.LLOK_ANDROID_API_BASE_URL 사용
 * - 로깅: DEBUG 빌드에서만 (민감정보 마스킹 원칙)
 * - 타임아웃: connect 10s, read 30s
 */
object LlokNetworkClient {

    private val json = Json {
        ignoreUnknownKeys = true
        coerceInputValues = true
    }

    val okHttpClient: OkHttpClient by lazy {
        val logging = HttpLoggingInterceptor().apply {
            level = if (BuildConfig.DEBUG) {
                HttpLoggingInterceptor.Level.BODY
            } else {
                HttpLoggingInterceptor.Level.NONE
            }
        }
        OkHttpClient.Builder()
            .addInterceptor(logging)
            .connectTimeout(10, TimeUnit.SECONDS)
            .readTimeout(30, TimeUnit.SECONDS)
            .build()
    }

    /** /health liveness 확인 — 서버 기동 여부. */
    suspend fun healthCheck(): HealthResult {
        val request = Request.Builder()
            .url("${BuildConfig.LLOK_ANDROID_API_BASE_URL}/health")
            .get()
            .build()
        return try {
            val response: Response = okHttpClient.newCall(request).execute()
            val body = response.body?.string() ?: ""
            if (response.isSuccessful) {
                HealthResult.Success(body)
            } else {
                HealthResult.Error("HTTP ${response.code}")
            }
        } catch (e: Exception) {
            HealthResult.Error(e.message ?: "알 수 없는 오류")
        }
    }
}

sealed class HealthResult {
    data class Success(val body: String) : HealthResult()
    data class Error(val message: String) : HealthResult()
}
