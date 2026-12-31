package com.moabona.llok.data.local.entity

import androidx.room.Entity
import androidx.room.PrimaryKey

/**
 * shared_links 테이블 — 수집 링크 상세 (URL·제목·설명).
 *
 * 데이터 표준: UUID v7 PK·7대 감사 컬럼·Soft Delete·물리 FK 미사용.
 */
@Entity(tableName = "shared_links")
data class SharedLinkEntity(
    @PrimaryKey
    val linkId: String, // UUID v7 TEXT(36)
    val captureId: String, // 논리 참조 → captures.capture_id
    val ownerUserId: String,
    val urlText: String, // 원본 URL
    val titleText: String?, // 링크 제목
    val descriptionText: String?, // 링크 설명
    val siteNameCode: String?, // 사이트 이름 (유튜브·인스타 등)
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
