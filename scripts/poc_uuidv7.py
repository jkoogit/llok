#!/usr/bin/env python3
"""실록셀록(llok) UUID v7 (RFC 9562) PoC — `BKL-DATA-004` / 이슈 #5.

Python 3 표준 라이브러리만으로 UUID v7의 생성·파싱·단조 증가·시간순 정렬·
PostgreSQL `UUID` 호환성(36자 문자열 / 16바이트)·Android Room(SQLite)의
`TEXT(36)`·`BLOB(16)` 정렬 일치를 검증한다.

RFC 9562 §5.7 UUID v7 비트 레이아웃 (128비트, 최상위 비트부터):
    0..47   unix_ts_ms  48비트 Unix epoch 밀리초 (big-endian)
    48..51  ver         4비트  = 0b0111 (7)
    52..63  rand_a      12비트
    64..65  var         2비트  = 0b10 (RFC 4122/9562 variant)
    66..127 rand_b      62비트

실행:
    python3 scripts/poc_uuidv7.py
    python3 scripts/poc_uuidv7.py --count 10000
"""

from __future__ import annotations

import argparse
import random
import re
import secrets
import sqlite3
import sys
import threading
import time
import uuid as stdlib_uuid
from dataclasses import dataclass

# ------------------------------------------------------------------ #
# 상수와 정규식                                                        #
# ------------------------------------------------------------------ #

MAX_UNIX_MS = (1 << 48) - 1
MAX_RAND_A = (1 << 12) - 1
MAX_RAND_B = (1 << 62) - 1

VERSION = 0x7
VARIANT_RFC = 0b10

# PostgreSQL uuid 출력 형식(소문자 canonical)이자 Room TEXT(36) 저장 형식
CANONICAL_UUID_V7_RE = re.compile(
    r"^[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$"
)

# RFC 9562 Appendix A.1 UUIDv7 예시 벡터
# timestamp = 1645557742000 (2022-02-22 14:22:22 UTC), rand_a = 0xCC3,
# rand_b = 0x18C4DC0C0C07398F
RFC9562_V7_EXAMPLE = "017f22e2-79b0-7cc3-98c4-dc0c0c07398f"
RFC9562_V7_EXAMPLE_MS = 1645557742000


@dataclass(frozen=True)
class ParsedUuidV7:
    """UUID v7 문자열을 RFC 9562 필드 단위로 분해한 결과."""

    text: str
    raw: bytes
    unix_ts_ms: int
    version: int
    rand_a: int
    variant: int
    rand_b: int

    def sort_key(self) -> tuple[int, int, int]:
        """시간순 정렬 키 — (unix_ts_ms, rand_a, rand_b)."""
        return (self.unix_ts_ms, self.rand_a, self.rand_b)


# ------------------------------------------------------------------ #
# 생성·구성                                                            #
# ------------------------------------------------------------------ #


def build_uuid7(unix_ms: int, rand_a: int, rand_b: int) -> str:
    """주어진 필드로 UUID v7 문자열(소문자 canonical 36자)을 만든다."""
    if not 0 <= unix_ms <= MAX_UNIX_MS:
        raise ValueError(f"unix_ms가 48비트 범위를 벗어났습니다: {unix_ms}")
    if not 0 <= rand_a <= MAX_RAND_A:
        raise ValueError(f"rand_a가 12비트 범위를 벗어났습니다: {rand_a}")
    if not 0 <= rand_b <= MAX_RAND_B:
        raise ValueError(f"rand_b가 62비트 범위를 벗어났습니다: {rand_b}")

    value = (
        (unix_ms << 80)
        | (VERSION << 76)
        | (rand_a << 64)
        | (VARIANT_RFC << 62)
        | rand_b
    )
    return str(stdlib_uuid.UUID(int=value))


class UuidV7Generator:
    """RFC 9562 UUID v7 단조 증가 생성기.

    같은 밀리초 안에서는 rand_a(12비트)를 1씩 증가시켜 엄격한 단조 증가를
    보장한다. rand_a가 넘치면(0xFFF 다음) 타임스탬프를 1ms 올리고
    rand_a를 0으로 되돌린다. 시계가 뒤로 가면 마지막 밀리초를 유지해
    순서 역전을 막는다. rand_b(62비트)는 매번 CSPRNG로 채운다.
    """

    def __init__(self, rng=None, clock_ms=None):
        self._rng = rng or (lambda bits: secrets.randbits(bits))
        self._clock_ms = clock_ms or (lambda: time.time_ns() // 1_000_000)
        self._lock = threading.Lock()
        self._last_ms = -1
        self._last_rand_a = 0

    def next(self, unix_ms: int | None = None) -> str:
        with self._lock:
            ms = self._clock_ms() if unix_ms is None else int(unix_ms)
            if ms < 0:
                raise ValueError(f"unix_ms가 음수입니다: {ms}")
            if ms < self._last_ms:
                ms = self._last_ms  # 시계 역행 보정
            if ms == self._last_ms:
                rand_a = self._last_rand_a + 1
                if rand_a > MAX_RAND_A:
                    ms += 1
                    rand_a = 0
            else:
                rand_a = self._rng(12)
            if ms > MAX_UNIX_MS:
                raise OverflowError("48비트 Unix ms 범위를 넘었습니다")

            rand_b = self._rng(62)
            self._last_ms = ms
            self._last_rand_a = rand_a
            return build_uuid7(ms, rand_a, rand_b)


_DEFAULT_GENERATOR = UuidV7Generator()


def new_uuid7(unix_ms: int | None = None) -> str:
    """기본 전역 생성기로 UUID v7 문자열을 만든다."""
    return _DEFAULT_GENERATOR.next(unix_ms=unix_ms)


# ------------------------------------------------------------------ #
# 파싱·변환                                                            #
# ------------------------------------------------------------------ #


def parse_uuidv7(text: str) -> ParsedUuidV7:
    """UUID v7 문자열(대소문자 무관 36자 canonical)을 검증·분해한다."""
    if not isinstance(text, str):
        raise ValueError("UUID는 문자열이어야 합니다")
    normalized = text.strip().lower()
    if len(normalized) != 36:
        raise ValueError(f"UUID 길이가 36자가 아닙니다: {len(normalized)}")
    if (
        normalized[8] != "-"
        or normalized[13] != "-"
        or normalized[18] != "-"
        or normalized[23] != "-"
    ):
        raise ValueError(f"UUID 하이픈 위치가 잘못됐습니다: {text}")
    if not CANONICAL_UUID_V7_RE.match(normalized):
        if not re.match(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", normalized):
            raise ValueError(f"UUID 형식이 아닙니다: {text}")
        raise ValueError(f"UUID v7(버전 7·variant 10)이 아닙니다: {text}")

    raw = stdlib_uuid.UUID(normalized).bytes
    value = int.from_bytes(raw, "big")
    version = (value >> 76) & 0xF
    variant = (value >> 62) & 0x3
    if version != VERSION:
        raise ValueError(f"버전이 7이 아닙니다: {version}")
    if variant != VARIANT_RFC:
        raise ValueError(f"variant가 10이 아닙니다: {variant:02b}")

    return ParsedUuidV7(
        text=normalized,
        raw=raw,
        unix_ts_ms=value >> 80,
        version=version,
        rand_a=(value >> 64) & 0xFFF,
        variant=variant,
        rand_b=value & MAX_RAND_B,
    )


def uuid7_to_bytes(text: str) -> bytes:
    """UUID v7 문자열을 16바이트로 변환한다(PostgreSQL uuid 내부 저장 크기)."""
    return parse_uuidv7(text).raw


def bytes_to_uuid7_text(raw: bytes) -> str:
    """16바이트를 UUID v7 canonical 문자열(36자)로 변환한다."""
    if not isinstance(raw, (bytes, bytearray)) or len(raw) != 16:
        raise ValueError("UUID 바이트는 정확히 16바이트여야 합니다")
    text = str(stdlib_uuid.UUID(bytes=bytes(raw)))
    parse_uuidv7(text)  # 버전·variant 검증
    return text


def is_postgresql_uuid_compatible(text: str) -> bool:
    """PostgreSQL `uuid` 타입의 canonical 입출력(36자/16바이트)과 호환되는지 확인한다."""
    try:
        parsed = parse_uuidv7(text)
    except ValueError:
        return False
    if len(parsed.text) != 36 or len(parsed.raw) != 16:
        return False
    if parsed.text != parsed.text.lower():
        return False
    if [i for i, ch in enumerate(parsed.text) if ch == "-"] != [8, 13, 18, 23]:
        return False
    # 표준 라이브러리 uuid와 왕복 일치
    if stdlib_uuid.UUID(parsed.text).bytes != parsed.raw:
        return False
    if str(stdlib_uuid.UUID(bytes=parsed.raw)) != parsed.text:
        return False
    return stdlib_uuid.UUID(parsed.text).version == 7


# ------------------------------------------------------------------ #
# 정렬 검증 (문자열 TEXT(36) == 바이트 BLOB(16) == 시간순)               #
# ------------------------------------------------------------------ #


def verify_sort_equivalence(ids: list[str]) -> bool:
    """문자열 정렬·16바이트 정렬·시간 필드 정렬이 모두 같은지 확인한다."""
    by_text = sorted(ids)
    by_time = [
        p.text
        for p in sorted((parse_uuidv7(i) for i in ids), key=lambda p: p.sort_key())
    ]
    raw_sorted = sorted(uuid7_to_bytes(i) for i in ids)
    by_bytes = [bytes_to_uuid7_text(raw) for raw in raw_sorted]
    return by_text == by_time == by_bytes and len(set(ids)) == len(ids)


def verify_sqlite_order_equivalence(ids: list[str]) -> bool:
    """SQLite(Room과 같은 엔진)에서 TEXT(36)와 BLOB(16) ORDER BY가 시간순과 같은지 확인한다."""
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(
            "CREATE TABLE uuid_order ("
            "seq INTEGER NOT NULL, "
            "id_text TEXT NOT NULL UNIQUE, "
            "id_blob BLOB NOT NULL UNIQUE)"
        )
        shuffled = list(ids)
        random.Random(20261220).shuffle(shuffled)
        conn.executemany(
            "INSERT INTO uuid_order (seq, id_text, id_blob) VALUES (?, ?, ?)",
            [(n, uid, uuid7_to_bytes(uid)) for n, uid in enumerate(shuffled)],
        )
        text_order = [
            row[0] for row in conn.execute("SELECT id_text FROM uuid_order ORDER BY id_text")
        ]
        blob_order = [
            bytes_to_uuid7_text(bytes(row[0]))
            for row in conn.execute("SELECT id_blob FROM uuid_order ORDER BY id_blob")
        ]
    finally:
        conn.close()

    expected = [
        p.text
        for p in sorted((parse_uuidv7(i) for i in ids), key=lambda p: p.sort_key())
    ]
    return text_order == expected and blob_order == expected


# ------------------------------------------------------------------ #
# PoC 실행                                                             #
# ------------------------------------------------------------------ #


def run_poc(count: int = 5000) -> dict:
    """UUID v7 PoC 검증을 모두 실행하고 결과 요약을 반환한다."""
    count = max(1, int(count))
    checks: list[tuple[str, bool, str]] = []

    # 1. RFC 9562 예시 벡터
    vector = parse_uuidv7(RFC9562_V7_EXAMPLE)
    vector_ok = (
        vector.unix_ts_ms == RFC9562_V7_EXAMPLE_MS
        and vector.version == 7
        and vector.rand_a == 0xCC3
        and vector.variant == VARIANT_RFC
        and vector.rand_b == 0x18C4DC0C0C07398F
        and build_uuid7(vector.unix_ts_ms, vector.rand_a, vector.rand_b) == vector.text
    )
    checks.append(
        (
            "RFC 9562 예시 벡터 파싱·재구성",
            vector_ok,
            f"{vector.text} → ms={vector.unix_ts_ms}, rand_a=0x{vector.rand_a:03x}",
        )
    )

    # 2. 레이아웃·round-trip·PostgreSQL 호환 (시간 증가 + 같은 ms 다수)
    base_ms = 1_797_696_000_000  # 2026-12-20 근방의 고정 기준 시각(UTC ms)
    gen = UuidV7Generator(rng=lambda bits: secrets.randbits(bits))
    ids: list[str] = []
    for n in range(count):
        ids.append(gen.next(unix_ms=base_ms + (n // 25)))
    layout_ok = True
    pg_ok = True
    for uid in ids:
        try:
            parsed = parse_uuidv7(uid)
            raw = uuid7_to_bytes(uid)
        except ValueError:
            layout_ok = False
            pg_ok = False
            break
        if (
            parsed.text != uid
            or len(uid) != 36
            or len(raw) != 16
            or bytes_to_uuid7_text(raw) != uid
            or parsed.version != 7
            or parsed.variant != VARIANT_RFC
        ):
            layout_ok = False
        if not is_postgresql_uuid_compatible(uid):
            pg_ok = False
    checks.append(
        (
            f"레이아웃·36자/16바이트 round-trip ({count:,}건)",
            layout_ok,
            "버전 7 · variant 10 · canonical 소문자",
        )
    )
    checks.append(
        (
            "PostgreSQL `uuid` 호환(36자 문자열·16바이트)",
            pg_ok,
            f"표본 {ids[0]} / {len(ids[0])}자·{len(uuid7_to_bytes(ids[0]))}B",
        )
    )

    # 3. 같은 ms 단조 증가(고정 시계로 연속 생성) + 시계 역행 보정
    fixed_clock = lambda: base_ms  # noqa: E731
    mono_gen = UuidV7Generator(clock_ms=fixed_clock)
    mono_ids = [mono_gen.next() for _ in range(count)]
    mono_raw = [uuid7_to_bytes(i) for i in mono_ids]
    mono_ok = (
        len(set(mono_ids)) == count
        and all(mono_raw[i] < mono_raw[i + 1] for i in range(count - 1))
        and all(parse_uuidv7(i).version == 7 for i in mono_ids)
    )
    checks.append(
        (
            f"같은 ms 단조 증가 ({count:,}건, 엄격 증가·중복 없음)",
            mono_ok,
            f"마지막 ms={parse_uuidv7(mono_ids[-1]).unix_ts_ms}",
        )
    )

    rollback_clock_values = [base_ms, base_ms - 5, base_ms + 1, base_ms - 3, base_ms]
    pending = iter(rollback_clock_values)
    rollback_gen = UuidV7Generator(clock_ms=lambda: next(pending))
    rollback_ids = [rollback_gen.next() for _ in rollback_clock_values]
    rollback_raw = [uuid7_to_bytes(i) for i in rollback_ids]
    rollback_ok = all(
        rollback_raw[i] < rollback_raw[i + 1]
        for i in range(len(rollback_raw) - 1)
    )
    checks.append(
        ("시계 역행 보정(순서 역전 없음)", rollback_ok, f"{len(rollback_ids)}단계")
    )

    # 4. 시간순 정렬 == 문자열 정렬 == 16바이트 정렬
    tail_gen = UuidV7Generator()
    sort_ids = ids + [
        tail_gen.next(unix_ms=base_ms + 10_000 + n) for n in range(min(count, 200))
    ]
    sort_ok = verify_sort_equivalence(sort_ids)
    checks.append(
        (
            f"정렬 일치 — TEXT(36) == BLOB(16) == 시간순 ({len(sort_ids):,}건)",
            sort_ok,
            "sorted(str) == sorted(bytes) == sorted(unix_ms, rand_a, rand_b)",
        )
    )

    # 5. SQLite(Room과 같은 엔진) ORDER BY TEXT vs BLOB 일치
    sqlite_ids = sort_ids[: min(len(sort_ids), 1000)]
    sqlite_ok = verify_sqlite_order_equivalence(sqlite_ids)
    checks.append(
        (
            f"SQLite ORDER BY TEXT(36) vs BLOB(16) 일치 ({len(sqlite_ids):,}건)",
            sqlite_ok,
            "Room 기본 BINARY collation 전제",
        )
    )

    all_ok = all(ok for _, ok, _ in checks)
    return {"ok": all_ok, "checks": checks, "sample": ids[0], "count": count}


def print_summary(result: dict) -> int:
    print("🔎 실록셀록(llok) UUID v7 (RFC 9562) PoC — BKL-DATA-004")
    print(
        "   - 레이아웃: 48비트 unix_ts_ms + ver 7 + 12비트 rand_a + var 10 + 62비트 rand_b"
    )
    for label, ok, detail in result["checks"]:
        mark = "OK" if ok else "FAIL"
        print(f"   - [{mark}] {label} — {detail}")
    print(f"   - 표본 UUID v7: {result['sample']}")
    if result["ok"]:
        print("\n✅ UUID v7 PoC 통과")
        return 0
    print("\n❌ UUID v7 PoC 실패", file=sys.stderr)
    return 1


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="UUID v7 (RFC 9562) PoC 검증")
    parser.add_argument(
        "--count",
        type=int,
        default=5000,
        help="생성·검증 표본 수 (기본값: 5000)",
    )
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    return print_summary(run_poc(count=args.count))


if __name__ == "__main__":
    sys.exit(main())
