package com.moabona.llok.data.local.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import com.moabona.llok.data.local.entity.SnapshotEntity

@Dao
interface SnapshotDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(snapshot: SnapshotEntity)

    @Query("SELECT * FROM snapshots WHERE deletedYn = 0 AND snapshotDate = :date ORDER BY versionQty DESC")
    suspend fun findByDate(date: String): List<SnapshotEntity>

    @Query("SELECT * FROM snapshots WHERE deletedYn = 0 AND snapshotId = :snapshotId")
    suspend fun findById(snapshotId: String): SnapshotEntity?
}
