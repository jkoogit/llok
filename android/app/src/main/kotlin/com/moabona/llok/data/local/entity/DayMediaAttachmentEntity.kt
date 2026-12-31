package com.moabona.llok.data.local.entity

import androidx.room.Entity
import androidx.room.PrimaryKey

/**
 * day_media_attachments 테이블 — 사진·동영상 파일 첨부.
 *
 * 데이터 표준: UUID v7 PK·7대 감사 컬럼·Soft Delete·물리 FK 미사용.
 * capture_id는 논리 참조 (물리 FK 없음).
 */
@Entity(tableName = "day_media_attachments")
data class DayMediaAttachmentEntity(
    @PrimaryKey
    val attachmentId: String, // UUID v7 TEXT(36)
    val captureId: String, // 논리 참조 → captures.capture_id
    val ownerUserId: String,
    val mediaKindCode: String, // IMAGE·VIDEO
    val fileUrl: String?, // 업로드 후 서버 URL
    val localUri: String?, // 로컬 MediaStore URI (수집 시점)
    val mimeTypeCode: String?, // image/jpeg 등
    val fileSizeQty: Long?, // bytes
    val widthQty: Int?,
    val heightQty: Int?,
    val capturedAt: Long?, // 사진 촬영 시각 (epoch millis)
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
