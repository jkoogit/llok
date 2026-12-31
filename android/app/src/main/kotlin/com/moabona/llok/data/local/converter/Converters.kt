package com.moabona.llok.data.local.converter

import androidx.room.TypeConverter
import com.moabona.llok.domain.uuid.UuidV7

/**
 * Room TypeConverter — UUID v7 TEXT(36) 저장 (UUID v7 PoC §6.3 권고안).
 */
class Converters {
    @TypeConverter
    fun fromUuidV7(value: UuidV7): String = value.value

    @TypeConverter
    fun toUuidV7(value: String): UuidV7 = UuidV7.fromString(value)

    @TypeConverter
    fun fromInstantList(value: List<String>): String = value.joinToString(",")

    @TypeConverter
    fun toInstantList(value: String): List<String> =
        if (value.isBlank()) emptyList() else value.split(",")
}
