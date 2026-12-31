package com.moabona.llok.data.local.entity

import androidx.room.Entity
import androidx.room.PrimaryKey

/**
 * snapshots 테이블 — 확정 불변 하루 기록.
 *
 * 데이터 표준: UUID v7 PK·7대 감사 컬럼·Soft Delete·물리 FK 미사용.
 * 날짜별 v1..vN 불변 누적 (Q2-A).
 */
@Entity(tableName = "snapshots")
data class SnapshotEntity(
    @PrimaryKey
    val snapshotId: String, // UUID v7 TEXT(36)
    val ownerUserId: String,
    val snapshotDate: String, // yyyy-MM-dd (하루 단위)
    val versionQty: Int, // v1, v2, v3... (불변 누적 버전)
    val diaryText: String?, // 일기 본문 (로모 초안 → 사람이 편집)
    val summaryText: String?, // 3문장 요약
    val status: String, // DRAFT·CONFIRMED (확정 불변)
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
