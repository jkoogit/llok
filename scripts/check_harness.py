#!/usr/bin/env python3
"""
실록셀록(llok) 하네스 검사 스크립트 (Python 3 표준 라이브러리 전용, 외부 패키지 0개)

검사 항목 (docs/**/*.md):
  1. 문서 최상단 front matter의 `status:` 값이 draft | confirmed | deprecated 중 하나인지
  2. 저장소 상대경로 링크만 사용하는지
     - 금지: file:// URI, Windows 드라이브 절대경로, /Users·/home·/root·/mnt, ~/, UNC 경로
     - 링크 대상(저장소 루트 기준 `/...` 또는 문서 기준 상대경로)이 실제로 존재하는지
  3. 문서 마지막에 9컬럼 작업 이력표가 정확한 헤더와 1개 이상의 행으로 있는지
  4. docs/ 하위 모든 폴더에 README_주제.md가 있는지
  5. docs/03.개발/06.회고/ 의 회고 문서(README_주제.md, README.md 제외)에 Keep / Problem / Try 절이 있는지
  6. docs/ 아래 문서는 최대 2단계 폴더 깊이(docs/NN.분류/MM.하위/파일.md)까지만 있는지 (docs/STATUS.md 제외)
  7. CJK(한자·일본어·태국어·인도어 등) 혼입 검사 — `한글(한자)` 설명 패턴 외 사용 금지 (영어 제외)

사용법:
  python3 scripts/check_harness.py
  python3 scripts/check_harness.py --extra-links   # AGENTS.md, README.md, .ai/skills/*.md의 링크 규칙(2)도 추가 검사
  (오류가 없으면 exit code 0, 오류가 있으면 exit code 1)

기존 `scripts/check-harness.mjs`와 검사 규칙·오류 문구·출력 형식이 동일하다.
"""

import argparse
import os
import posixpath
import re
import sys
import urllib.parse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_ROOT = os.path.dirname(SCRIPT_DIR)

STATUS_VALUES = {"draft", "confirmed", "deprecated"}

HISTORY_HEADER = [
    "일자",
    "세션",
    "태스크",
    "작업자",
    "작업내용",
    "생성에이전트",
    "모델",
    "참고문서",
    "비고",
]

FORBIDDEN_PATTERNS = [
    (re.compile(r"file://", re.IGNORECASE), "file:// URI"),
    (
        re.compile(r"""(^|[\s(`"'\[\]])[A-Za-z]:[\\/][^\s)`"'\[\]]*"""),
        "Windows 드라이브 절대경로",
    ),
    (
        re.compile(r"""(^|[\s(`"'\[\]])/(?:Users|home|root|mnt)/"""),
        "로컬 사용자 홈 절대경로",
    ),
    (
        re.compile(r"""(^|[\s(`"'\[\]])\~/"""),
        "홈 디렉터리(~/) 경로",
    ),
    (re.compile(r"\\\\[A-Za-z0-9_.-]+\\"), "UNC 네트워크 경로"),
]

INLINE_CODE_RE = re.compile(r"`[^`]*`")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(\s*([^)\n]+?)\s*\)")
EXTERNAL_TARGET_RE = re.compile(r"^(https?://|mailto:|tel:|#)", re.IGNORECASE)
STATUS_LINE_RE = re.compile(r"^\s*status\s*:")
LINK_TITLE_SPLIT_RE = re.compile(r"""\s+["'(]""")
HEADING_RE = re.compile(r"^#{1,6}\s")

# ------------------------------------------------------------------ #
# 규칙 7: CJK(한자·일본어·태국어·인도어 등) 혼입 검사                    #
# ------------------------------------------------------------------ #
# 한자/CJK 문자 범위 (영어 라틴 문자 제외)
_CJK_CLASS = (
    "\u3400-\u4dbf"   # CJK 확장 A
    "\u4e00-\u9fff"   # CJK 통합 한자
    "\uf900-\ufaff"   # CJK 호환 한자
    "\u3040-\u309f"   # 일본어 히라가나
    "\u30a0-\u30ff"   # 일본어 가타카나
    "\u0e00-\u0e7f"   # 태국어
    "\u0900-\u097f"   # 데바나가리(힌디)
)
CJK_CHAR_RE = re.compile(f"[{_CJK_CLASS}]")
# 한글 문자 범위
_HANGUL_CLASS = "\uac00-\ud7af\u1100-\u11ff\u3130-\u318f\ua960-\ua97c\ud7b0-\ud7ff"
# 허용 패턴: 한글 텍스트 + (CJK 포함 괄호 내용) — 설명 용도
# 예: "자체 점검(自检)", "한자 표기(自己確認 등)"
ALLOWED_CJK_PAREN_RE = re.compile(
    f"[{_HANGUL_CLASS}][{_HANGUL_CLASS}\\s·・、\\w]*"
    f"\\([^)]*[{_CJK_CLASS}][^)]*\\)"
)


def rel_path(root, file):
    rel = os.path.relpath(file, root)
    return rel.replace(os.sep, "/")


def add_error(errors, root, file, line_no, message):
    where = f"{rel_path(root, file)}:{line_no}" if line_no else rel_path(root, file)
    errors.append(f"  - {where} — {message}")


# ------------------------------------------------------------------ #
# 파일 수집                                                           #
# ------------------------------------------------------------------ #


def collect_markdown(directory, root):
    if not os.path.exists(directory):
        return []
    out = []
    try:
        entries = sorted(os.scandir(directory), key=lambda e: e.name)
    except OSError:
        return []
    for entry in entries:
        if entry.name.startswith("."):
            continue
        full = os.path.join(directory, entry.name)
        if entry.is_dir(follow_symlinks=False):
            out.extend(collect_markdown(full, root))
        elif entry.is_file(follow_symlinks=False) and entry.name.lower().endswith(".md"):
            out.append(full)
    return sorted(out)


def strip_code(text):
    """
    코드 펜스(``` / ~~~)와 인라인 코드(`...`)를 제외한 줄 단위 뷰를 만든다.
    인라인 코드는 같은 길이의 공백으로 치환해 줄 번호와 위치를 유지한다.
    """
    lines = text.replace("\r\n", "\n").split("\n")
    out = []
    in_fence = False
    fence_char = ""
    for i, line in enumerate(lines):
        fence = FENCE_RE.match(line)
        if fence:
            ch = fence.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_char = ch
                out.append({"line": "", "raw": line, "code": True, "line_no": i + 1})
                continue
            if ch == fence_char:
                in_fence = False
                fence_char = ""
                out.append({"line": "", "raw": line, "code": True, "line_no": i + 1})
                continue
        if in_fence:
            out.append({"line": "", "raw": line, "code": True, "line_no": i + 1})
            continue
        stripped = INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line)
        out.append({"line": stripped, "raw": line, "code": False, "line_no": i + 1})
    return out


# ------------------------------------------------------------------ #
# 규칙 1: front matter status                                         #
# ------------------------------------------------------------------ #


def check_status(file, raw_lines, root, errors):
    if len(raw_lines) == 0 or raw_lines[0].strip() != "---":
        add_error(errors, root, file, 1, "문서 최상단에 front matter(`---`)가 없습니다.")
        return
    end = -1
    for i in range(1, len(raw_lines)):
        if raw_lines[i].strip() == "---":
            end = i
            break
    if end == -1:
        add_error(errors, root, file, 1, "front matter가 닫히지 않았습니다(`---`).")
        return
    front_matter = raw_lines[1:end]
    status_line_index = -1
    for i, line in enumerate(front_matter):
        if STATUS_LINE_RE.match(line):
            status_line_index = i
            break
    if status_line_index == -1:
        add_error(
            errors,
            root,
            file,
            2,
            "front matter에 `status: draft | confirmed | deprecated` 값이 없습니다.",
        )
        return
    value = STATUS_LINE_RE.sub("", front_matter[status_line_index], count=1)
    value = re.sub(r"#.*$", "", value, count=1)
    value = value.strip()
    value = re.sub(r"""^["']|["']$""", "", value)
    if value not in STATUS_VALUES:
        add_error(
            errors,
            root,
            file,
            status_line_index + 2,
            f'status 값 "{value}"이(가) 허용값(draft | confirmed | deprecated)이 아닙니다.',
        )


# ------------------------------------------------------------------ #
# 규칙 2: 저장소 상대경로 링크                                         #
# ------------------------------------------------------------------ #


def is_external_target(target):
    return bool(EXTERNAL_TARGET_RE.match(target)) or target.startswith("//")


def decode_uri_component(value):
    # 잘못된 percent-encoding은 JS decodeURIComponent처럼 원래 문자열을 그대로 둔다.
    if re.search(r"%(?![0-9A-Fa-f]{2})", value):
        return value
    try:
        return urllib.parse.unquote(value, errors="strict")
    except UnicodeDecodeError:
        return value


def is_outside_root(root, path):
    return path != root and not path.startswith(root + os.sep)


def check_link_target(file, target, line_no, root, errors):
    t = target.strip()
    if t.startswith("<") and t.endswith(">"):
        t = t[1:-1]
    # 제목("...") 제거
    t = LINK_TITLE_SPLIT_RE.split(t)[0].strip()
    if not t or is_external_target(t):
        return

    if re.match(r"^file:", t, re.IGNORECASE):
        add_error(errors, root, file, line_no, f"로컬 file:// 링크는 금지입니다: {target}")
        return
    if re.match(r"^[A-Za-z]:[\\/]", t) or re.match(
        r"^(/(?:Users|home|root|mnt)/|~/)", t
    ):
        add_error(errors, root, file, line_no, f"로컬 절대경로 링크는 금지입니다: {target}")
        return

    path_part = t.split("#")[0].split("?")[0].strip()
    if not path_part:
        return
    path_part = decode_uri_component(path_part)

    if path_part.startswith("/"):
        abs_path = os.path.normpath(os.path.join(root, path_part[1:]))
        if is_outside_root(root, abs_path):
            add_error(errors, root, file, line_no, f"저장소 밖을 가리키는 링크입니다: {target}")
        elif not os.path.exists(abs_path):
            add_error(
                errors, root, file, line_no, f"깨진 저장소 루트 기준 링크입니다: {target}"
            )
    else:
        abs_path = os.path.normpath(os.path.join(os.path.dirname(file), path_part))
        if is_outside_root(root, abs_path):
            add_error(
                errors, root, file, line_no, f"저장소 밖을 가리키는 상대 링크입니다: {target}"
            )
        elif not os.path.exists(abs_path):
            add_error(errors, root, file, line_no, f"깨진 상대 링크입니다: {target}")


def check_links(file, stripped_lines, root, errors):
    for item in stripped_lines:
        line = item["line"]
        line_no = item["line_no"]
        if item["code"] or not line.strip():
            continue

        for pattern, label in FORBIDDEN_PATTERNS:
            if pattern.search(line):
                add_error(
                    errors,
                    root,
                    file,
                    line_no,
                    f"로컬 절대경로 패턴({label})이 있습니다. 저장소 상대경로를 사용하세요.",
                )

        for match in LINK_RE.finditer(line):
            check_link_target(file, match.group(1), line_no, root, errors)


# ------------------------------------------------------------------ #
# 규칙 3: 하단 9컬럼 작업 이력표                                       #
# ------------------------------------------------------------------ #


def split_table_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [cell.strip() for cell in s.split("|")]


def normalize_cell(cell):
    return re.sub(r"\*\*|__|`", "", cell).strip()


def is_separator_row(cells):
    return len(cells) > 0 and all(
        re.fullmatch(r":?-{2,}:?", re.sub(r"\s", "", cell)) for cell in cells
    )


def is_history_header_row(line):
    if "|" not in line:
        return False
    cells = [normalize_cell(cell) for cell in split_table_row(line)]
    return len(cells) == len(HISTORY_HEADER) and all(
        cell == HISTORY_HEADER[i] for i, cell in enumerate(cells)
    )


def check_history_table(file, stripped_lines, root, errors):
    header_idx = -1
    for i in range(len(stripped_lines) - 1, -1, -1):
        item = stripped_lines[i]
        if item["code"]:
            continue
        if is_history_header_row(item["line"]):
            header_idx = i
            break
    if header_idx == -1:
        add_error(
            errors,
            root,
            file,
            None,
            f"하단 9컬럼 작업 이력표(| {' | '.join(HISTORY_HEADER)} |)가 없습니다.",
        )
        return

    header_line_no = stripped_lines[header_idx]["line_no"]
    sep = stripped_lines[header_idx + 1] if header_idx + 1 < len(stripped_lines) else None
    if sep is None or sep["code"] or not is_separator_row(split_table_row(sep["line"])):
        add_error(
            errors,
            root,
            file,
            header_line_no,
            "작업 이력표 헤더 바로 아래에 구분선(|---|...)이 없습니다.",
        )
        return

    i = header_idx + 2
    data_rows = 0
    while i < len(stripped_lines):
        item = stripped_lines[i]
        if item["code"]:
            break
        if not item["line"].strip().startswith("|"):
            break
        cells = split_table_row(item["line"])
        if len(cells) != len(HISTORY_HEADER):
            add_error(
                errors,
                root,
                file,
                item["line_no"],
                f"작업 이력표 행의 열 수가 {len(cells)}개입니다(9개 필요).",
            )
        data_rows += 1
        i += 1

    if data_rows == 0:
        add_error(
            errors,
            root,
            file,
            header_line_no,
            "작업 이력표에 최소 1개 이상의 작업 이력 행이 필요합니다.",
        )

    while i < len(stripped_lines):
        item = stripped_lines[i]
        if not item["code"] and item["line"].strip() != "":
            add_error(
                errors,
                root,
                file,
                item["line_no"],
                "작업 이력표가 문서의 마지막에 있지 않습니다(표 아래에 다른 내용이 있습니다).",
            )
            break
        i += 1


# ------------------------------------------------------------------ #
# 규칙 4: 주제 폴더 README_주제.md                                     #
# ------------------------------------------------------------------ #


def check_topic_readmes(root, errors):
    docs_dir = os.path.join(root, "docs")
    if not os.path.isdir(docs_dir):
        errors.append("  - docs/ — docs 폴더가 없습니다.")
        return

    def walk(directory):
        try:
            entries = sorted(os.scandir(directory), key=lambda e: e.name)
        except OSError:
            return
        for entry in entries:
            if entry.name.startswith(".") or not entry.is_dir(follow_symlinks=False):
                continue
            full = os.path.join(directory, entry.name)
            readme = os.path.join(full, "README_주제.md")
            if not os.path.exists(readme):
                errors.append(
                    f"  - {rel_path(root, full)}/ — 폴더에 README_주제.md가 없습니다."
                )
            walk(full)

    walk(docs_dir)


# ------------------------------------------------------------------ #
# 규칙 6: 폴더 깊이 최대 2단계                                           #
# ------------------------------------------------------------------ #


def check_max_depth(files, root, errors):
    for file in files:
        rel = rel_path(root, file)  # docs/...
        if rel == "docs/STATUS.md":
            continue
        parts = rel.split("/")
        # parts[0] = docs, 마지막 = 파일명. 폴더 깊이 = len(parts) - 2
        folder_depth = len(parts) - 2
        if folder_depth > 2:
            add_error(
                errors,
                root,
                file,
                None,
                f"문서 폴더 깊이가 {folder_depth}단계입니다(최대 2단계: docs/NN.분류/MM.하위/파일.md 까지).",
            )


# ------------------------------------------------------------------ #
# 규칙 5: 회고 문서 Keep / Problem / Try                               #
# ------------------------------------------------------------------ #


def check_retro_sections(file, raw_lines, root, errors):
    rel = rel_path(root, file)
    if not rel.startswith("docs/03.개발/06.회고/"):
        return
    base = posixpath.basename(rel)
    if base == "README_주제.md" or base == "README.md":
        return

    headings = [line for line in raw_lines if HEADING_RE.match(line.strip())]
    for keyword in ("Keep", "Problem", "Try"):
        found = any(re.search(keyword, heading, re.IGNORECASE) for heading in headings)
        if not found:
            add_error(
                errors, root, file, None, f'회고 문서에 "{keyword}" 절(제목)이 없습니다.'
            )


# ------------------------------------------------------------------ #
# 규칙 7: CJK 혼입 검사                                               #
# ------------------------------------------------------------------ #


def check_cjk(file, stripped_lines, root, errors):
    """
    한글 문서에 CJK(한자·일본어·태국어·인도어 등) 문자 혼입을 검사한다.
    허용 패턴: `한글(한자)` — 한글 텍스트 뒤에 CJK가 괄호로 설명된 경우.
    그 외 CJK 문자는 오타(硬性 오류)로 보고한다. 영어(라틴 문자)는 범위 제외.
    """
    for item in stripped_lines:
        if item["code"] or not item["line"].strip():
            continue
        line = item["line"]
        # 허용 패턴(한글(CJK)) 제거 후 잔여 CJK 확인
        cleaned = ALLOWED_CJK_PAREN_RE.sub("", line)
        match = CJK_CHAR_RE.search(cleaned)
        if match:
            # 혼입 위치의 컨텍스트 (주변 10자)
            pos = match.start()
            context = line[max(0, pos - 5) : pos + 6]
            add_error(
                errors,
                root,
                file,
                item["line_no"],
                f"CJK 혼입: '{match.group(0)}' (주변: '{context}') — "
                "한글(한자) 설명 패턴 외 사용 금지",
            )


# ------------------------------------------------------------------ #
# 선택: AGENTS.md · README.md · .ai/skills/*.md 링크 검사               #
# ------------------------------------------------------------------ #


def collect_extra_link_files(root):
    files = []
    for name in ("AGENTS.md", "README.md"):
        path = os.path.join(root, name)
        if os.path.isfile(path):
            files.append(path)
    skills_dir = os.path.join(root, ".ai", "skills")
    if os.path.isdir(skills_dir):
        try:
            entries = sorted(os.scandir(skills_dir), key=lambda e: e.name)
        except OSError:
            entries = []
        for entry in entries:
            if entry.is_file(follow_symlinks=False) and entry.name.lower().endswith(".md"):
                files.append(os.path.join(skills_dir, entry.name))
    return files


# ------------------------------------------------------------------ #
# 실행                                                                #
# ------------------------------------------------------------------ #


def run_checks(root, extra_links=False):
    root = os.path.abspath(root)
    docs_dir = os.path.join(root, "docs")
    files = collect_markdown(docs_dir, root)
    errors = []

    for file in files:
        with open(file, "r", encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        raw_lines = text.replace("\r\n", "\n").split("\n")
        stripped_lines = strip_code(text)

        check_status(file, raw_lines, root, errors)
        check_links(file, stripped_lines, root, errors)
        check_history_table(file, stripped_lines, root, errors)
        check_retro_sections(file, raw_lines, root, errors)
        check_cjk(file, stripped_lines, root, errors)

    check_topic_readmes(root, errors)
    check_max_depth(files, root, errors)

    extra_files = []
    if extra_links:
        extra_files = collect_extra_link_files(root)
        for file in extra_files:
            with open(file, "r", encoding="utf-8", errors="replace") as handle:
                text = handle.read()
            check_links(file, strip_code(text), root, errors)

    return len(files), len(extra_files), errors


def print_summary(checked_files, extra_files, errors, extra_links=False):
    print("🔎 실록셀록(llok) 하네스 검사")
    print(f"   - 대상: docs/**/*.md {checked_files}개 문서")
    if extra_links:
        print(
            f"   - 추가 링크 검사: AGENTS.md · README.md · .ai/skills/*.md {extra_files}개 문서"
        )
    print(
        "   - 규칙: status front matter · 상대경로 링크 · 하단 9컬럼 이력표 · "
        "README_주제.md(전체 폴더) · 회고 Keep/Problem/Try · 최대 2단계 깊이 · CJK 혼입"
    )

    if errors:
        print(f"\n❌ 오류 {len(errors)}건:", file=sys.stderr)
        print("\n".join(errors), file=sys.stderr)
        print(
            "\n수정 후 `python3 scripts/check_harness.py`를 다시 실행해 주세요.",
            file=sys.stderr,
        )
        return 1

    print("\n✅ 통과: 오류 0건")
    return 0


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="실록셀록(llok) 하네스 검사 스크립트 (Python 3 표준 라이브러리 전용)"
    )
    parser.add_argument(
        "--root",
        default=None,
        help="검사 대상 저장소 루트 (기본값: 이 스크립트의 상위 폴더)",
    )
    parser.add_argument(
        "--extra-links",
        action="store_true",
        help="AGENTS.md, README.md, .ai/skills/*.md의 링크 규칙(규칙 2)도 추가 검사",
    )
    return parser.parse_args(argv)


def main(argv=None):
    # UTF-8 통일(BKL-INFRA-012): Windows(cp949) 파이프·리다이렉트에서 이모지
    # (🔎✅❌) 출력 시 UnicodeEncodeError 크래시를 근본 해결…
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            _stream.reconfigure(encoding="utf-8")
    args = parse_args(argv)
    root = args.root if args.root else DEFAULT_ROOT
    checked_files, extra_files, errors = run_checks(
        root, extra_links=args.extra_links
    )
    return print_summary(
        checked_files, extra_files, errors, extra_links=args.extra_links
    )


if __name__ == "__main__":
    sys.exit(main())
