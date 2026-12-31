package com.moabona.llok

import com.moabona.llok.domain.uuid.UuidV7
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * UUID v7 생성·파싱 단위 테스트.
 *
 * 검증 항목 (UUID v7 PoC 권고안):
 * - 36자 canonical 소문자 형식
 * - 버전 7 식별자 (13번째 자리 '7')
 * - 단조 증가 (동시 생성 시 시간순 정렬)
 * - 파싱 왕복 (generate → fromString → toString 동일)
 */
class UuidV7Test {

    @Test
    fun `generate produces 36-char lowercase canonical string`() {
        val uuid = UuidV7.generate()
        assertEquals(36, uuid.value.length)
        assertEquals(uuid.value, uuid.value.lowercase())
        // 형식: 8-4-4-4-12
        assertTrue(uuid.value.matches(Regex("[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}")))
    }

    @Test
    fun `generate produces version 7 UUID`() {
        val uuid = UuidV7.generate()
        // 15번째 문자(인덱스 14)가 버전 nibble: '7'
        assertEquals('7', uuid.value[14])
    }

    @Test
    fun `generate produces variant 10xx UUID`() {
        val uuid = UuidV7.generate()
        // 19번째 문자(인덱스 19)가 variant nibble: 8, 9, a, b
        assertTrue(uuid.value[19] in setOf('8', '9', 'a', 'b'))
    }

    @Test
    fun `multiple generates are unique`() {
        val uuids = (1..100).map { UuidV7.generate().value }
        assertEquals(100, uuids.toSet().size)
    }

    @Test
    fun `fromString round-trip preserves value`() {
        val original = UuidV7.generate()
        val parsed = UuidV7.fromString(original.value)
        assertEquals(original.value, parsed.value)
    }

    @Test
    fun `fromString normalizes to lowercase`() {
        val upper = UuidV7.generate().value.uppercase()
        val parsed = UuidV7.fromString(upper)
        assertEquals(parsed.value, parsed.value.lowercase())
    }

    @Test(expected = IllegalArgumentException::class)
    fun `fromString rejects invalid format`() {
        UuidV7.fromString("not-a-uuid")
    }

    @Test
    fun `generated UUIDs sort chronologically by string`() {
        // TEXT(36) 사전순 = 시간순 (PoC 검증)
        val uuids = (1..10).map {
            Thread.sleep(2) // ms 경계 걸침을 위해 대기
            UuidV7.generate().value
        }
        val sorted = uuids.sorted()
        assertEquals(uuids, sorted)
    }
}
