#!/usr/bin/env python3
"""scripts/poc_uuidv7.py 단위 테스트 (Python 표준 unittest).

UUID v7(RFC 9562) 레이아웃·생성·파싱·단조 증가·정렬 일치·PostgreSQL
`uuid`(36자/16바이트) 호환·SQLite(Room) TEXT(36)/BLOB(16) ORDER BY 일치를 검증한다.
"""

import os
import sys
import threading
import unittest

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import poc_uuidv7 as poc  # noqa: E402


class UuidV7LayoutTestCase(unittest.TestCase):
    def test_rfc9562_example_vector(self):
        parsed = poc.parse_uuidv7(poc.RFC9562_V7_EXAMPLE)
        self.assertEqual(parsed.unix_ts_ms, poc.RFC9562_V7_EXAMPLE_MS)
        self.assertEqual(parsed.unix_ts_ms, 1645557742000)
        self.assertEqual(parsed.version, 7)
        self.assertEqual(parsed.rand_a, 0xCC3)
        self.assertEqual(parsed.variant, 0b10)
        self.assertEqual(parsed.rand_b, 0x18C4DC0C0C07398F)
        self.assertEqual(
            poc.build_uuid7(parsed.unix_ts_ms, parsed.rand_a, parsed.rand_b),
            "017f22e2-79b0-7cc3-98c4-dc0c0c07398f",
        )
        self.assertEqual(
            parsed.raw.hex(), "017f22e279b07cc398c4dc0c0c07398f"
        )
        self.assertEqual(len(parsed.raw), 16)

    def test_build_sets_version_and_variant_bits(self):
        samples = [
            (0, 0, 0),
            (1, 1, 1),
            (poc.MAX_UNIX_MS, poc.MAX_RAND_A, poc.MAX_RAND_B),
            (1645557742000, 0xCC3, 0x18C4DC0C0C07398F),
        ]
        for ms, rand_a, rand_b in samples:
            with self.subTest(ms=ms, rand_a=rand_a, rand_b=rand_b):
                text = poc.build_uuid7(ms, rand_a, rand_b)
                self.assertRegex(text, poc.CANONICAL_UUID_V7_RE)
                self.assertEqual(len(text), 36)
                # 3번째 그룹 첫 글자 = 버전 7
                self.assertEqual(text[14], "7")
                # 4번째 그룹 첫 글자 = variant 10 (8/9/a/b)
                self.assertIn(text[19], "89ab")
                parsed = poc.parse_uuidv7(text)
                self.assertEqual(parsed.unix_ts_ms, ms)
                self.assertEqual(parsed.rand_a, rand_a)
                self.assertEqual(parsed.rand_b, rand_b)

    def test_build_rejects_out_of_range_fields(self):
        with self.assertRaises(ValueError):
            poc.build_uuid7(-1, 0, 0)
        with self.assertRaises(ValueError):
            poc.build_uuid7(poc.MAX_UNIX_MS + 1, 0, 0)
        with self.assertRaises(ValueError):
            poc.build_uuid7(0, poc.MAX_RAND_A + 1, 0)
        with self.assertRaises(ValueError):
            poc.build_uuid7(0, 0, poc.MAX_RAND_B + 1)

    def test_parse_accepts_uppercase_and_normalizes(self):
        parsed = poc.parse_uuidv7(poc.RFC9562_V7_EXAMPLE.upper())
        self.assertEqual(parsed.text, poc.RFC9562_V7_EXAMPLE)

    def test_parse_rejects_invalid_inputs(self):
        invalid = [
            "",
            "not-a-uuid",
            "017f22e2-79b0-7cc3-98c4-dc0c0c07398",  # 길이 부족
            "017f22e279b07cc398c4dc0c0c07398f",  # 하이픈 없음
            "017f22e2_79b0_7cc3_98c4_dc0c0c07398f",  # 구분자 오류
            "017f22e2-79b0-7cc3-c8c4-dc0c0c07398f",  # variant 11 (예약)
            "017f22e2-79b0-4cc3-98c4-dc0c0c07398f",  # 버전 4
            "017f22e2-79b0-7cc3-98c4-dc0c0c07398g",  # hex 아님
            "017f22e2-79b0-7cc3-98c4-dc0c0c07398f-",  # 길이 초과
        ]
        for value in invalid:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    poc.parse_uuidv7(value)
        with self.assertRaises(ValueError):
            poc.parse_uuidv7(None)  # type: ignore[arg-type]

    def test_bytes_round_trip(self):
        text = poc.RFC9562_V7_EXAMPLE
        raw = poc.uuid7_to_bytes(text)
        self.assertEqual(len(raw), 16)
        self.assertEqual(poc.bytes_to_uuid7_text(raw), text)
        with self.assertRaises(ValueError):
            poc.bytes_to_uuid7_text(raw[:15])
        with self.assertRaises(ValueError):
            poc.bytes_to_uuid7_text(b"\x00" * 16)  # 버전 0


class UuidV7GeneratorTestCase(unittest.TestCase):
    def test_generates_valid_monotonic_same_ms(self):
        fixed_ms = 1_797_696_000_000
        gen = poc.UuidV7Generator(clock_ms=lambda: fixed_ms)
        ids = [gen.next() for _ in range(5000)]
        self.assertEqual(len(set(ids)), 5000)
        raws = [poc.uuid7_to_bytes(i) for i in ids]
        for i in range(len(raws) - 1):
            self.assertLess(raws[i], raws[i + 1])
        self.assertTrue(all(poc.parse_uuidv7(i).version == 7 for i in ids))
        # 같은 ms에서는 rand_a가 1씩 증가하거나(오버플로 시 ms 증가) 순서가 유지된다
        parsed = [poc.parse_uuidv7(i) for i in ids]
        for prev, cur in zip(parsed, parsed[1:]):
            self.assertGreaterEqual(cur.unix_ts_ms, prev.unix_ts_ms)
            if cur.unix_ts_ms == prev.unix_ts_ms:
                self.assertEqual(cur.rand_a, prev.rand_a + 1)

    def test_rand_a_overflow_advances_millisecond(self):
        gen = poc.UuidV7Generator(
            rng=lambda bits: (1 << bits) - 1 if bits == 12 else 0,
            clock_ms=lambda: 1000,
        )
        first = poc.parse_uuidv7(gen.next())
        second = poc.parse_uuidv7(gen.next())
        self.assertEqual(first.unix_ts_ms, 1000)
        self.assertEqual(first.rand_a, poc.MAX_RAND_A)
        self.assertEqual(second.unix_ts_ms, 1001)
        self.assertEqual(second.rand_a, 0)

    def test_clock_rollback_is_clamped(self):
        values = iter([2000, 1990, 2001, 1995, 2000, 1999])
        gen = poc.UuidV7Generator(clock_ms=lambda: next(values))
        ids = [gen.next() for _ in range(6)]
        raws = [poc.uuid7_to_bytes(i) for i in ids]
        for i in range(len(raws) - 1):
            self.assertLess(raws[i], raws[i + 1])

    def test_explicit_unix_ms_is_honored(self):
        gen = poc.UuidV7Generator()
        a = poc.parse_uuidv7(gen.next(unix_ms=10))
        b = poc.parse_uuidv7(gen.next(unix_ms=20))
        self.assertEqual(a.unix_ts_ms, 10)
        self.assertEqual(b.unix_ts_ms, 20)
        self.assertLess(a.raw, b.raw)

    def test_thread_safety_produces_unique_ids(self):
        gen = poc.UuidV7Generator()
        results = []
        lock = threading.Lock()

        def worker():
            local = [gen.next() for _ in range(300)]
            with lock:
                results.extend(local)

        threads = [threading.Thread(target=worker) for _ in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(len(results), 1200)
        self.assertEqual(len(set(results)), 1200)
        sorted_raw = sorted(poc.uuid7_to_bytes(i) for i in results)
        self.assertEqual(len(set(sorted_raw)), 1200)


class UuidV7OrderingAndCompatTestCase(unittest.TestCase):
    def _sample_ids(self, count=400):
        base_ms = 1_797_696_000_000
        gen = poc.UuidV7Generator()
        return [gen.next(unix_ms=base_ms + (n // 7)) for n in range(count)]

    def test_text_bytes_time_order_match(self):
        ids = self._sample_ids()
        self.assertTrue(poc.verify_sort_equivalence(ids))

    def test_sort_equivalence_detects_duplicates(self):
        ids = self._sample_ids(10)
        self.assertFalse(poc.verify_sort_equivalence(ids + [ids[0]]))

    def test_sqlite_text_and_blob_order_match(self):
        ids = self._sample_ids(300)
        self.assertTrue(poc.verify_sqlite_order_equivalence(ids))

    def test_postgresql_uuid_compatibility(self):
        for uid in self._sample_ids(100):
            with self.subTest(uid=uid):
                self.assertTrue(poc.is_postgresql_uuid_compatible(uid))
                self.assertEqual(len(uid), 36)
                self.assertEqual(len(poc.uuid7_to_bytes(uid)), 16)
                self.assertEqual(uid, uid.lower())
                self.assertEqual(
                    [i for i, ch in enumerate(uid) if ch == "-"], [8, 13, 18, 23]
                )
        self.assertFalse(poc.is_postgresql_uuid_compatible("not-a-uuid"))
        self.assertFalse(
            poc.is_postgresql_uuid_compatible("017f22e2-79b0-4cc3-98c4-dc0c0c07398f")
        )

    def test_run_poc_all_checks_pass(self):
        result = poc.run_poc(count=300)
        self.assertTrue(result["ok"])
        self.assertTrue(all(ok for _, ok, _ in result["checks"]))
        self.assertEqual(len(result["checks"]), 7)
        self.assertRegex(result["sample"], poc.CANONICAL_UUID_V7_RE)


if __name__ == "__main__":
    unittest.main()
