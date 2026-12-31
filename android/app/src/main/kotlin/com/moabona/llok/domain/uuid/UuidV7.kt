package com.moabona.llok.domain.uuid

import java.security.SecureRandom
import java.util.UUID

/**
 * UUID v7 (RFC 9562) value class.
 *
 * 저장 형식: TEXT(36) 소문자 canonical 문자열 (UUID v7 PoC §6.3 권고안).
 * 레이아웃: unix_ms(48bit) | ver(4bit=7) | rand_a(12bit) | var(2bit=10) | rand_b(62bit)
 *
 * 단조 증가: 같은 ms 내에서도 rand_a가 증가하도록 설계하지 않음(서버 채번과 동일 정책).
 * 정렬: TEXT(36) 사전순 = 시간순 (PoC 검증 완료).
 */
@JvmInline
value class UuidV7 private constructor(val value: String) {

    override fun toString(): String = value

    companion object {
        private val random = SecureRandom()

        /** 현재 시각 기준 UUID v7 생성. */
        fun generate(): UuidV7 {
            val timestamp = System.currentTimeMillis()

            // mostSigBits: [unix_ms 48bit][ver 4bit][rand_a 12bit]
            val randA = (random.nextLong() and 0x0FFF)
            val mostSigBits = (timestamp shl 16) or 0x7000L or randA

            // leastSigBits: [var 2bit=10][rand_b 62bit]
            val randB = (random.nextLong() and 0x3FFF_FFFF_FFFF_FFFFL)
            val leastSigBits = Long.MIN_VALUE or randB

            return UuidV7(UUID(mostSigBits, leastSigBits).toString())
        }

        /** 문자열(36자)에서 UuidV7 파싱 — 잘못된 형식이면 IllegalArgumentException. */
        fun fromString(value: String): UuidV7 {
            UUID.fromString(value) // 형식 검증 (36자 canonical)
            return UuidV7(value.lowercase())
        }
    }
}
