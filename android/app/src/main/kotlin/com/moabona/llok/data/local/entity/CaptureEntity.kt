package com.moabona.llok.data.local.entity

import androidx.room.Entity
import androidx.room.PrimaryKey

/**
 * captures 테이블 — 하루 수집 원천 항목 (사진·문자·통화·링크 등).
 *
 * 데이터 표준: UUID v7 PK(TEXT 36)·7대 감사 컬럼·Soft Delete·물리 FK 미사용.
 */
@Entity(tableName = "captures")
data class CaptureEntity(
    @PrimaryKey
    val captureId: String, // UUID v7 TEXT(36)
    val ownerUserId: String, // UUID v7 TEXT(36) — 로컬 테스트 고정 사용자
    val captureTypeCode: String, // 도메인 접미사 _code (PHOTO·LINK·SMS·CALL 등)
    val capturedAt: Long, // epoch millis (UTC 저장)
    val captureDate: String, // yyyy-MM-dd (하루 단위 타임라인 키)
    val titleText: String?, // 선택 제목
    val memoText: String?, // 메모
    // 7대 감사 컬럼
    val createdSysCode: String = "llok-android",
    val createdAt: Long = System.currentTimeMillis(),
    val createdBy: String = "system",
    val updatedSysCode: String = "llok-android",
    val updatedAt: Long = System.currentTimeMillis(),
    val updatedBy: String = "system",
    val version: Int = 1,
    // Soft Delete
    val deletedYn: Boolean = false,
    val deletedAt: Long? = null,
)
