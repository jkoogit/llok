#!/usr/bin/env python3
"""scripts/check_harness.py 단위 테스트 (Python 표준 unittest).

임시 디렉터리(tempfile.TemporaryDirectory)에 최소 문서 트리를 만들고
정상 통과 케이스와 6개 규칙별 실패 케이스, CLI 종료 코드·출력, --extra-links 옵션을 검증한다.
"""

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import check_harness  # noqa: E402

HISTORY_TABLE = (
    "| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
    "| 2026-12-20 | S02 (PKL) | P9 | 아지 (Pickle) | 테스트 작업 | Pickle | Claude | - | [0005-09] |\n"
)

RETRO_BODY = (
    "# 회고\n\n"
    "## Keep\n\n- 유지할 점\n\n"
    "## Problem\n\n- 문제점\n\n"
    "## Try\n\n- 시도할 점"
)


def make_doc(body="# 제목\n\n본문", status="draft", history=HISTORY_TABLE):
    return f"---\nstatus: {status}\ntitle: 테스트 문서\n---\n\n{body}\n\n{history}"


class FixtureTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = self._tmp.name
        self.create_valid_repo()

    def write(self, rel, content):
        path = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # newline="" — Windows 텍스트 모드 줄바꿈 변환(\n→\r\n)을 막아
        # CRLF 테스트 픽스처가 손상되지 않게 한다(BKL-INFRA-012).
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
        return path

    def remove(self, rel):
        os.remove(os.path.join(self.root, rel))

    def create_valid_repo(self):
        self.write("docs/STATUS.md", make_doc())
        self.write("docs/00.프로젝트/README_주제.md", make_doc("# 00.프로젝트"))
        self.write("docs/00.프로젝트/01-prd.md", make_doc())
        self.write("docs/03.개발/README_주제.md", make_doc("# 03.개발"))
        self.write("docs/03.개발/06.회고/README_주제.md", make_doc("# 회고 허브"))
        self.write("docs/03.개발/06.회고/261220_회고.md", make_doc(RETRO_BODY))

    def run_checks(self, extra_links=False):
        return check_harness.run_checks(self.root, extra_links=extra_links)

    def assert_error_contains(self, errors, fragment):
        self.assertTrue(
            any(fragment in error for error in errors),
            f"'{fragment}' not found in errors: {errors}",
        )

    def assert_no_error_contains(self, errors, fragment):
        self.assertFalse(
            any(fragment in error for error in errors),
            f"'{fragment}' unexpectedly found in errors: {errors}",
        )


class TestValidRepository(FixtureTestCase):
    def test_valid_repo_passes_with_zero_errors(self):
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])
        self.assertEqual(checked, 6)
        self.assertEqual(extra, 0)

    def test_cli_returns_zero_and_prints_success_summary(self):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = check_harness.main(["--root", self.root])
        self.assertEqual(code, 0)
        self.assertIn("🔎 실록셀록(llok) 하네스 검사", stdout.getvalue())
        self.assertIn("대상: docs/**/*.md 6개 문서", stdout.getvalue())
        self.assertIn("✅ 통과: 오류 0건", stdout.getvalue())
        self.assertEqual(stderr.getvalue(), "")

    def test_cli_returns_one_and_prints_errors_to_stderr(self):
        self.write("docs/00.프로젝트/01-prd.md", make_doc("- [없음](./없는파일.md)"))
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = check_harness.main(["--root", self.root])
        self.assertEqual(code, 1)
        self.assertIn("대상: docs/**/*.md 6개 문서", stdout.getvalue())
        self.assertIn("❌ 오류", stderr.getvalue())
        self.assertIn("깨진 상대 링크입니다: ./없는파일.md", stderr.getvalue())
        self.assertIn("python3 scripts/check_harness.py", stderr.getvalue())

    def test_subprocess_exit_codes(self):
        script = os.path.join(SCRIPT_DIR, "check_harness.py")
        # UTF-8 통일(BKL-INFRA-012): Windows cp949 툴체인에서 이모지(🔎✅❌)
        # 디코드·인코딩 실패를 근본 해결한다. 자식 프로세스 출력과 부모 디코드를
        # 모두 UTF-8로 강제한다(PYTHONIOENCODING 상속 + encoding="utf-8").
        env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
        ok = subprocess.run(
            [sys.executable, script, "--root", self.root],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
        )
        self.assertEqual(ok.returncode, 0)
        self.assertIn("✅ 통과: 오류 0건", ok.stdout)

        self.write("docs/00.프로젝트/01-prd.md", "# front matter 없음\n")
        fail = subprocess.run(
            [sys.executable, script, "--root", self.root],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
        )
        self.assertEqual(fail.returncode, 1)
        self.assertIn("❌ 오류", fail.stderr)

    def test_external_links_and_anchors_are_allowed(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc(
                "- [웹](https://example.com/a)\n"
                "- [메일](mailto:test@example.com)\n"
                "- [전화](tel:+82-10-0000-0000)\n"
                "- [앵커](#섹션)\n"
                "- [프로토콜 상대](//example.com/a)"
            ),
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_inline_code_and_code_fences_are_ignored(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc(
                "인라인 `[없음](./none.md)` 과 `file:///tmp/a` 는 무시한다.\n\n"
                "```bash\n[없음](./none.md)\n/home/user/a.md\n```\n\n"
                "~~~\nC:\\Users\\me\\a.md\n~~~"
            ),
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_crlf_line_endings_pass(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc().replace("\n", "\r\n"),
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_real_repository_passes(self):
        checked, extra, errors = check_harness.run_checks(REPO_ROOT)
        self.assertEqual(errors, [])
        self.assertGreater(checked, 0)

    def test_real_repository_passes_with_extra_links(self):
        checked, extra, errors = check_harness.run_checks(REPO_ROOT, extra_links=True)
        self.assertEqual(errors, [])
        self.assertGreater(extra, 0)


class TestRule1StatusFrontMatter(FixtureTestCase):
    def test_missing_front_matter(self):
        self.write("docs/00.프로젝트/01-prd.md", "# 제목\n\n본문\n\n" + HISTORY_TABLE)
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "01-prd.md:1 — 문서 최상단에 front matter(`---`)가 없습니다.")

    def test_unclosed_front_matter(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            "---\nstatus: draft\n# 제목\n\n" + HISTORY_TABLE,
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "front matter가 닫히지 않았습니다(`---`).")

    def test_missing_status_key(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            "---\ntitle: 제목\n---\n\n# 제목\n\n" + HISTORY_TABLE,
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(
            errors,
            "01-prd.md:2 — front matter에 `status: draft | confirmed | deprecated` 값이 없습니다.",
        )

    def test_invalid_status_value_reports_line_number(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            "---\ntitle: 제목\nstatus: published\n---\n\n# 제목\n\n" + HISTORY_TABLE,
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(
            errors,
            '01-prd.md:3 — status 값 "published"이(가) 허용값(draft | confirmed | deprecated)이 아닙니다.',
        )

    def test_allowed_status_values_pass(self):
        for status in ("draft", "confirmed", "deprecated"):
            with self.subTest(status=status):
                self.write("docs/00.프로젝트/01-prd.md", make_doc(status=status))
                checked, extra, errors = self.run_checks()
                self.assertEqual(errors, [])

    def test_quoted_status_and_inline_comment_pass(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            "---\nstatus: \"confirmed\" # 확정\n---\n\n# 제목\n\n" + HISTORY_TABLE,
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_empty_file(self):
        self.write("docs/00.프로젝트/01-prd.md", "")
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "문서 최상단에 front matter(`---`)가 없습니다.")
        self.assert_error_contains(errors, "하단 9컬럼 작업 이력표")


class TestRule2RelativeLinks(FixtureTestCase):
    def test_broken_relative_link(self):
        self.write("docs/00.프로젝트/01-prd.md", make_doc("- [상대](./없는문서.md)"))
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "깨진 상대 링크입니다: ./없는문서.md")

    def test_broken_root_based_link(self):
        self.write("docs/00.프로젝트/01-prd.md", make_doc("- [루트](/docs/없는문서.md)"))
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "깨진 저장소 루트 기준 링크입니다: /docs/없는문서.md")

    def test_existing_relative_and_root_links_pass(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc(
                "- [같은 폴더](./01-prd.md)\n"
                "- [상위](../STATUS.md)\n"
                "- [루트 기준](/docs/STATUS.md)"
            ),
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_link_title_is_removed(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc('[문서](/docs/STATUS.md "상태 문서")'),
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_percent_encoded_link_resolves(self):
        self.write("docs/00.프로젝트/공백 파일.md", make_doc())
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("- [인코딩](./%EA%B3%B5%EB%B0%B1%20%ED%8C%8C%EC%9D%BC.md)"),
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_file_uri_is_forbidden(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("- [파일](file:///tmp/a.md)"),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "로컬 절대경로 패턴(file:// URI)")
        self.assert_error_contains(errors, "로컬 file:// 링크는 금지입니다: file:///tmp/a.md")

    def test_windows_drive_path_is_forbidden(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("- [윈도](C:\\Users\\me\\a.md)"),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "로컬 절대경로 패턴(Windows 드라이브 절대경로)")
        self.assert_error_contains(errors, "로컬 절대경로 링크는 금지입니다: C:\\Users\\me\\a.md")

    def test_local_home_absolute_paths_are_forbidden(self):
        for prefix in ("/Users", "/home", "/root", "/mnt"):
            with self.subTest(prefix=prefix):
                self.write(
                    "docs/00.프로젝트/01-prd.md",
                    make_doc(f"- [홈]({prefix}/me/a.md)"),
                )
                checked, extra, errors = self.run_checks()
                self.assert_error_contains(errors, "로컬 절대경로 패턴(로컬 사용자 홈 절대경로)")
                self.assert_error_contains(errors, "로컬 절대경로 링크는 금지입니다")

    def test_tilde_relative_path_is_forbidden(self):
        self.write("docs/00.프로젝트/01-prd.md", make_doc("- [틸](~/a.md)"))
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "로컬 절대경로 패턴(홈 디렉터리(~/) 경로)")
        self.assert_error_contains(errors, "로컬 절대경로 링크는 금지입니다: ~/a.md")

    def test_unc_network_path_is_forbidden(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("- [UNC](\\\\server\\share\\a.md)"),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "로컬 절대경로 패턴(UNC 네트워크 경로)")

    def test_link_outside_repository_is_forbidden(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc(
                "- [루트 밖](/../secret.md)\n"
                "- [상대 밖](../../../../outside.md)"
            ),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "저장소 밖을 가리키는 링크입니다: /../secret.md")
        self.assert_error_contains(
            errors, "저장소 밖을 가리키는 상대 링크입니다: ../../../../outside.md"
        )

    def test_invalid_percent_encoding_is_reported_as_missing(self):
        self.write("docs/00.프로젝트/01-prd.md", make_doc("- [x](./%ZZ.md)"))
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "깨진 상대 링크입니다: ./%ZZ.md")

    def test_forbidden_path_inside_code_is_ignored(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("`file:///tmp/a.md` 와 `C:\\a` 는 무시\n\n```\n/home/me/a.md\n```"),
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])


class TestRule3HistoryTable(FixtureTestCase):
    def test_missing_history_table(self):
        self.write("docs/00.프로젝트/01-prd.md", make_doc(history=""))
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(
            errors,
            "하단 9컬럼 작업 이력표(| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |)가 없습니다.",
        )

    def test_wrong_header_is_not_recognized(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc(history=HISTORY_TABLE.replace("비고", "메모", 1)),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "하단 9컬럼 작업 이력표")

    def test_missing_separator_row(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc(
                history=(
                    "| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |\n"
                    "| a | b | c | d | e | f | g | h | i |\n"
                )
            ),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "작업 이력표 헤더 바로 아래에 구분선(|---|...)이 없습니다.")

    def test_zero_data_rows(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc(
                history=(
                    "| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |\n"
                    "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                )
            ),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "작업 이력표에 최소 1개 이상의 작업 이력 행이 필요합니다.")

    def test_row_with_wrong_column_count(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc(
                history=(
                    "| 일자 | 세션 | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |\n"
                    "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
                    "| a | b | c | d | e | f | g | h |\n"
                )
            ),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "작업 이력표 행의 열 수가 8개입니다(9개 필요).")

    def test_content_after_table(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc() + "\n표 아래 추가 내용\n",
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(
            errors,
            "작업 이력표가 문서의 마지막에 있지 않습니다(표 아래에 다른 내용이 있습니다).",
        )

    def test_code_fence_after_table_is_ignored(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc() + "\n```\ncode\n```\n",
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_formatted_header_cells_and_separator_variants_pass(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc(
                history=(
                    "| **일자** | __세션__ | 태스크 | 작업자 | 작업내용 | 생성에이전트 | 모델 | 참고문서 | 비고 |\n"
                    "| :--- | ---: | :---: | --- | --- | --- | --- | --- | --- |\n"
                    "| a | b | c | d | e | f | g | h | i |\n"
                )
            ),
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])


class TestRule4TopicReadme(FixtureTestCase):
    def test_missing_readme_in_folder(self):
        self.write("docs/00.프로젝트/01-하위/01-문서.md", make_doc())
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(
            errors, "docs/00.프로젝트/01-하위/ — 폴더에 README_주제.md가 없습니다."
        )

    def test_missing_readme_in_new_parent_and_child_folders(self):
        self.write("docs/01.정책/01.결정/01-문서.md", make_doc())
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "docs/01.정책/ — 폴더에 README_주제.md가 없습니다.")
        self.assert_error_contains(errors, "docs/01.정책/01.결정/ — 폴더에 README_주제.md가 없습니다.")

    def test_missing_docs_directory(self):
        self.remove("docs/STATUS.md")
        for rel in (
            "docs/00.프로젝트/README_주제.md",
            "docs/00.프로젝트/01-prd.md",
            "docs/03.개발/README_주제.md",
            "docs/03.개발/06.회고/README_주제.md",
            "docs/03.개발/06.회고/261220_회고.md",
        ):
            self.remove(rel)
        import shutil

        shutil.rmtree(os.path.join(self.root, "docs"))
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, ["  - docs/ — docs 폴더가 없습니다."])
        self.assertEqual(checked, 0)

    def test_hidden_folder_is_ignored(self):
        self.write("docs/.hidden/bad.md", "front matter 없음")
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])


class TestRule5RetroSections(FixtureTestCase):
    def test_missing_each_retro_section(self):
        cases = {
            "Keep": "# 회고\n\n## Problem\n- b\n\n## Try\n- c",
            "Problem": "# 회고\n\n## Keep\n- a\n\n## Try\n- c",
            "Try": "# 회고\n\n## Keep\n- a\n\n## Problem\n- b",
        }
        for keyword, body in cases.items():
            with self.subTest(keyword=keyword):
                self.write("docs/03.개발/06.회고/261220_회고.md", make_doc(body))
                checked, extra, errors = self.run_checks()
                self.assert_error_contains(
                    errors, f'회고 문서에 "{keyword}" 절(제목)이 없습니다.'
                )

    def test_retro_readme_is_exempt(self):
        self.write("docs/03.개발/06.회고/README_주제.md", make_doc("# 회고 허브"))
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_non_retro_doc_does_not_need_retro_sections(self):
        self.write("docs/00.프로젝트/01-prd.md", make_doc("# PRD\n\n본문"))
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_section_keywords_are_case_insensitive(self):
        self.write(
            "docs/03.개발/06.회고/261220_회고.md",
            make_doc("# 회고\n\n## keep\n- a\n\n## PROBLEM\n- b\n\n## Try (다음)\n- c"),
        )
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])


class TestRule6MaxDepth(FixtureTestCase):
    def test_depth_three_fails(self):
        self.write("docs/00.프로젝트/01-하위/README_주제.md", make_doc("# 하위"))
        self.write("docs/00.프로젝트/01-하위/02-더/README_주제.md", make_doc("# 더"))
        self.write("docs/00.프로젝트/01-하위/02-더/a.md", make_doc())
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(
            errors,
            "docs/00.프로젝트/01-하위/02-더/a.md — 문서 폴더 깊이가 3단계입니다(최대 2단계: docs/NN.분류/MM.하위/파일.md 까지).",
        )

    def test_depth_two_passes(self):
        self.write("docs/01.정책/README_주제.md", make_doc("# 정책"))
        self.write("docs/01.정책/01-결정/README_주제.md", make_doc("# 결정"))
        self.write("docs/01.정책/01-결정/01-문서.md", make_doc())
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])

    def test_status_md_at_docs_root_is_exempt(self):
        checked, extra, errors = self.run_checks()
        self.assertEqual(errors, [])
        self.assert_no_error_contains(errors, "문서 폴더 깊이")


class TestRule7CjkContamination(FixtureTestCase):
    """규칙 7: CJK(한자·일본어·태국어·데바나가리 등) 혼입 검사 — 통일 룰셋."""

    def test_standalone_cjk_is_error(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("본문에 한자 过程中가 혼입되었다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "CJK 혼입")
        self.assert_error_contains(errors, "过程")

    def test_hangul_cjk_paren_without_backtick_is_blocked(self):
        # S13 통일 룰셋: 백틱 없는 `한글(한자)` 괄호 주석 — 차단(괄호 예외 폐지).
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("자체 점검(自检)은 핵심 개념이다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "CJK 혼입")
        self.assert_error_contains(errors, "自")

    def test_cjk_without_korean_explanation_is_error(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("自检(自己確認)는 중국어 표현이다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "CJK 혼입")

    def test_japanese_hiragana_is_error(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("본문에ひらがなが混입되었다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "CJK 혼입")

    def test_japanese_katakana_is_error(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("본문에カタカナが混입되었다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "CJK 혼입")

    def test_thai_is_error(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("본문에สวัสดี가混入되었다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "CJK 혼입")

    def test_english_latin_is_not_flagged(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("This is English text with numbers 123 and symbols !@#."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_no_error_contains(errors, "CJK 혼입")

    def test_cjk_in_code_block_is_ignored(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("```\n过程中\n```\n"),
        )
        checked, extra, errors = self.run_checks()
        self.assert_no_error_contains(errors, "CJK 혼입")

    def test_cjk_in_inline_code_is_ignored(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("인라인 `过程中` 코드는 무시한다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_no_error_contains(errors, "CJK 혼입")

    def test_multiple_cjk_in_one_line_reports_once(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("过程과 中復이 같은 줄에 있다."),
        )
        checked, extra, errors = self.run_checks()
        cjk_errors = [e for e in errors if "CJK 혼입" in e]
        self.assertEqual(len(cjk_errors), 1)

    def test_hangul_cjk_paren_with_mixed_content_is_blocked(self):
        # S12 회고 Try #5 회귀 케이스: 한글·영문과 섞인 괄호 끝 CJK 혼입 — 차단.
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("확인(설치済み) 같은 혼입은 차단한다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "CJK 혼입")
        self.assert_error_contains(errors, "済")

    def test_paren_end_mixed_cjk_agp_example_is_blocked(self):
        # S12 허점 발견 당시 예시 케이스 — 통일 룰셋에서도 차단 유지.
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("확인(AGP 최소·로컬 설치済み) 같은 혼입은 차단한다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "CJK 혼입")
        self.assert_error_contains(errors, "済")

    def test_devanagari_is_error(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("본문에नमस्ते가混入되었다."),
        )
        checked, extra, errors = self.run_checks()
        self.assert_error_contains(errors, "CJK 혼입")

    def test_error_message_format(self):
        # 오류 문구 형식:
        # "CJK 혼입: '<문자>' (주변: '<컨텍스트>') — 코드블록·인라인 백틱(`...`) 외 사용 금지"
        self.write(
            "docs/00.프로젝트/01-prd.md",
            make_doc("본문에 过程이 있다."),
        )
        checked, extra, errors = self.run_checks()
        cjk_errors = [e for e in errors if "CJK 혼입" in e]
        self.assertEqual(len(cjk_errors), 1)
        self.assert_error_contains(cjk_errors, "01-prd.md:")
        self.assert_error_contains(cjk_errors, "CJK 혼입: '过'")
        self.assert_error_contains(
            cjk_errors, "코드블록·인라인 백틱(`...`) 외 사용 금지"
        )


class TestExtraLinksOption(FixtureTestCase):
    def test_default_does_not_check_agents_or_skills(self):
        self.write("AGENTS.md", "# 헌법\n\n[없음](./none.md)\n")
        self.write(".ai/skills/test-skill.md", "# 스킬\n\n[없음](./none2.md)\n")
        checked, extra, errors = self.run_checks(extra_links=False)
        self.assertEqual(errors, [])
        self.assertEqual(extra, 0)

    def test_extra_links_checks_agents_readme_and_skills(self):
        self.write("AGENTS.md", "# 헌법\n\n[없음](./none.md)\n")
        self.write("README.md", "# 루트\n\n[없음](./none-root.md)\n")
        self.write(".ai/skills/test-skill.md", "# 스킬\n\n[없음](./none2.md)\n")
        checked, extra, errors = self.run_checks(extra_links=True)
        self.assertEqual(extra, 3)
        self.assert_error_contains(errors, "AGENTS.md:3 — 깨진 상대 링크입니다: ./none.md")
        self.assert_error_contains(errors, "README.md:3 — 깨진 상대 링크입니다: ./none-root.md")
        self.assert_error_contains(
            errors, ".ai/skills/test-skill.md:3 — 깨진 상대 링크입니다: ./none2.md"
        )

    def test_extra_links_passes_when_links_valid(self):
        self.write("AGENTS.md", "# 헌법\n\n[상태](/docs/STATUS.md)\n")
        self.write("README.md", "# 루트\n\n[상태](docs/STATUS.md)\n")
        self.write(".ai/skills/test-skill.md", "# 스킬\n\n[문서](/docs/00.프로젝트/01-prd.md)\n")
        checked, extra, errors = self.run_checks(extra_links=True)
        self.assertEqual(errors, [])

    def test_cli_extra_links_flag_prints_and_reports(self):
        self.write("AGENTS.md", "# 헌법\n\n[없음](./none.md)\n")
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = check_harness.main(["--root", self.root, "--extra-links"])
        self.assertEqual(code, 1)
        self.assertIn("추가 링크 검사: AGENTS.md · README.md · .ai/skills/*.md 1개 문서", stdout.getvalue())
        self.assertIn("AGENTS.md:3 — 깨진 상대 링크입니다: ./none.md", stderr.getvalue())


class TestErrorFormatting(FixtureTestCase):
    def test_error_format_matches_contract(self):
        self.write("docs/00.프로젝트/01-prd.md", make_doc("- [없음](./missing.md)"))
        checked, extra, errors = self.run_checks()
        self.assertEqual(len(errors), 1)
        self.assertEqual(
            errors[0],
            "  - docs/00.프로젝트/01-prd.md:6 — 깨진 상대 링크입니다: ./missing.md",
        )

    def test_multiple_errors_are_all_collected(self):
        self.write(
            "docs/00.프로젝트/01-prd.md",
            "# front matter 없음\n\n[없음](./missing.md)\n",
        )
        checked, extra, errors = self.run_checks()
        self.assertGreaterEqual(len(errors), 3)
        self.assert_error_contains(errors, "문서 최상단에 front matter(`---`)가 없습니다.")
        self.assert_error_contains(errors, "깨진 상대 링크입니다: ./missing.md")
        self.assert_error_contains(errors, "하단 9컬럼 작업 이력표")


if __name__ == "__main__":
    unittest.main()
