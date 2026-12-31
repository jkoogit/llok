package com.moabona.llok.data.local

import androidx.room.Database
import androidx.room.RoomDatabase
import androidx.room.TypeConverters
import com.moabona.llok.data.local.converter.Converters
import com.moabona.llok.data.local.dao.CaptureDao
import com.moabona.llok.data.local.dao.DayMediaAttachmentDao
import com.moabona.llok.data.local.dao.SharedLinkDao
import com.moabona.llok.data.local.dao.SnapshotDao
import com.moabona.llok.data.local.entity.CaptureEntity
import com.moabona.llok.data.local.entity.DayMediaAttachmentEntity
import com.moabona.llok.data.local.entity.SharedLinkEntity
import com.moabona.llok.data.local.entity.SnapshotEntity

/**
 * llok Room 데이터베이스 — 로컬 오프라인 저장.
 *
 * 데이터 표준: UUID v7 PK(TEXT 36)·7대 감사 컬럼·Soft Delete·물리 FK 미사용.
 * 업무 코어 4엔티티 (1P-03 Scope: captures·day_media_attachments·shared_links·snapshots).
 */
@Database(
    entities = [
        CaptureEntity::class,
        DayMediaAttachmentEntity::class,
        SharedLinkEntity::class,
        SnapshotEntity::class,
    ],
    version = 1,
    exportSchema = true,
)
@TypeConverters(Converters::class)
abstract class LlokDatabase : RoomDatabase() {
    abstract fun captureDao(): CaptureDao
    abstract fun dayMediaAttachmentDao(): DayMediaAttachmentDao
    abstract fun sharedLinkDao(): SharedLinkDao
    abstract fun snapshotDao(): SnapshotDao

    companion object {
        const val DATABASE_NAME = "llok.db"
    }
}
