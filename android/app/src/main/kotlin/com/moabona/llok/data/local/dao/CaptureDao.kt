package com.moabona.llok.data.local.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Update
import com.moabona.llok.data.local.entity.CaptureEntity

@Dao
interface CaptureDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(capture: CaptureEntity)

    @Update
    suspend fun update(capture: CaptureEntity)

    @Query("SELECT * FROM captures WHERE deletedYn = 0 AND captureDate = :date ORDER BY capturedAt DESC")
    suspend fun findByDate(date: String): List<CaptureEntity>

    @Query("SELECT * FROM captures WHERE deletedYn = 0 ORDER BY capturedAt DESC LIMIT :limit OFFSET :offset")
    suspend fun findPaged(limit: Int, offset: Int): List<CaptureEntity>

    @Query("SELECT COUNT(*) FROM captures WHERE deletedYn = 0")
    suspend fun countActive(): Int
}
