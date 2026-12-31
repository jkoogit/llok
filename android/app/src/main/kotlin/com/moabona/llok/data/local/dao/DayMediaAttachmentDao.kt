package com.moabona.llok.data.local.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import com.moabona.llok.data.local.entity.DayMediaAttachmentEntity

@Dao
interface DayMediaAttachmentDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(attachment: DayMediaAttachmentEntity)

    @Query("SELECT * FROM day_media_attachments WHERE deletedYn = 0 AND captureId = :captureId ORDER BY createdAt ASC")
    suspend fun findByCaptureId(captureId: String): List<DayMediaAttachmentEntity>
}
