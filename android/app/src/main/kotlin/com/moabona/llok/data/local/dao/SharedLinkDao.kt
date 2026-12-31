package com.moabona.llok.data.local.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import com.moabona.llok.data.local.entity.SharedLinkEntity

@Dao
interface SharedLinkDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(link: SharedLinkEntity)

    @Query("SELECT * FROM shared_links WHERE deletedYn = 0 AND captureId = :captureId ORDER BY createdAt ASC")
    suspend fun findByCaptureId(captureId: String): List<SharedLinkEntity>
}
