#!/usr/bin/env python3
"""실록셀록(llok) 일일보고 — `BKL-INFRA-014` / 이슈 #61 (S09-03).

전날 작업 요약 일일보고를 생성하고 SMTP로 발송한다. 메일 트리거 플로우
(조회>삭제>생성>처리>대기)의 "처리" 단계에서 OpenCode 세션(에이전트)가
이 스크립트를 실행한다.

보고 소스(저장소에서 자동 수집):
  ① 전날 `git log`(커밋 요약 — `--all --no-merges`)
  ② `docs/STATUS.md`(SSOT — 완료 태스크·다음 단계)
  ③ 열린 이슈 목록(`gh` CLI — 사용 불가 시 우아하게 생략)

시크릿은 **저장소 밖** `.env`에서만 로드한다(`SMTP_*` 키 — `send_mail.py` 참고).
스크립트에 비밀값을 포함하지 않으며, 발송은 성공/실패만 보고한다.

실행:
    python3 scripts/daily_report.py --env-file <path>            # 생성+발송
    python3 scripts/daily_report.py --dry-run                    # 생성만(발송 안 함)
    python3 scripts/daily_report.py --date 2026-12-25 --dry-run  # 보고서 날짜 지정
    python3 scripts/daily_report.py --output <path>              # 보고서를 파일로 저장
"""

from __future__ import annotations

import argparse
import datetime as dt
import html as html_mod
import os
import re
import subprocess
import sys
from typing import List, Optional
from urllib.parse import quote

# send_mail은 같은 디렉토리(scripts/)에 있다 — 스크립트로 실행하면 자동 로드된다.
from send_mail import load_env, resolve_env_file, send_mail

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUS_PATH = os.path.join(REPO_DIR, "docs", "STATUS.md")
ERROR_REPORT_DIR = os.path.join(REPO_DIR, "docs", "04.운영", "99.오류보고")

# GitHub 문서 링크 — 저장소 슬러그·기본 브랜치(dev). `--branch`로 작업브랜치 지정 가능.
REPO_SLUG = "jkoogit/llok"
DEFAULT_BRANCH = "dev"


def gh_url(path: str, branch: str = DEFAULT_BRANCH) -> str:
    """저장소 내 문서의 GitHub blob 링크를 생성한다.

    예: `gh_url("docs/STATUS.md")` →
    `https://github.com/jkoogit/llok/blob/dev/docs/STATUS.md`

    한글 파일명·작업브랜치(`task/S09-03-OPC`)의 `/` 호환을 위해
    branch·path를 URL 인코딩한다(`/` 구분자는 보존).
    """
    path = path.lstrip("/").replace("\\", "/")
    encoded_branch = quote(branch, safe="/")
    encoded_path = quote(path, safe="/")
    return f"https://github.com/{REPO_SLUG}/blob/{encoded_branch}/{encoded_path}"


def repo_relpath(abs_path: str) -> str:
    """절대 경로를 저장소 상대 경로(슬래시)로 변환한다."""
    rel = os.path.relpath(abs_path, REPO_DIR).replace("\\", "/")
    return rel


def collect_error_reports(limit: int = 8) -> List[tuple]:
    """오류보고 문서(`docs/04.운영/99.오류보고/*.md`)를 최신순으로 수집한다.

    반환: [(상대경로, 파일명)] — README_주제.md는 제외.
    """
    if not os.path.isdir(ERROR_REPORT_DIR):
        return []
    reports = []
    for name in os.listdir(ERROR_REPORT_DIR):
        if not name.endswith(".md") or name == "README_주제.md":
            continue
        abs_path = os.path.join(ERROR_REPORT_DIR, name)
        reports.append((repo_relpath(abs_path), name))
    # 파일명 앞 날짜(YYMMDD) 내림차순 = 최신순
    reports.sort(key=lambda t: t[1], reverse=True)
    return reports[:limit]


def collect_agent_status(status_text: str) -> List[str]:
    """STATUS.md에서 에이전트 현황 라인을 추출한다(활성 태스크·진행중).

    '활성 태스크' 섹션의 표 행과 '진행중' 키워드 라인을 수집한다.
    """
    items: List[str] = []
    in_active = False
    for line in status_text.split("\n"):
        stripped = line.strip()
        # '활성 태스크' 섹션 감지
        if stripped.startswith("## ") and "활성 태스크" in stripped:
            in_active = True
            continue
        if in_active and stripped.startswith("## "):
            in_active = False
        if in_active and stripped.startswith("|") and "진행중" in stripped:
            cells = [c.strip() for c in stripped.split("|") if c.strip()]
            if len(cells) >= 2:
                # 태스크명 + 상태
                items.append(f"{cells[0]} — {cells[3] if len(cells) > 3 else cells[-1]}")
    # '진행중' 키워드 라인(활성 섹션 외) 보충
    if not items:
        for line in status_text.split("\n"):
            if "진행중" in line and line.strip().startswith("-"):
                cleaned = _clean_md(line.strip().lstrip("-").strip())
                if cleaned and 10 < len(cleaned) < 200:
                    items.append(cleaned)
    return items[:6]


def collect_work_docs(limit: int = 8) -> List[tuple]:
    """작업 문서(리뷰·회고)를 최신순으로 수집한다.

    `docs/03.개발/05.리뷰/`·`docs/03.개발/06.회고/`의 `.md`(README 제외).
    반환: [(상대경로, 파일명)] — 파일명 날짜(YYMMDD) 내림차순.
    """
    docs: List[tuple] = []
    for sub in ("05.리뷰", "06.회고"):
        d = os.path.join(REPO_DIR, "docs", "03.개발", sub)
        if not os.path.isdir(d):
            continue
        for name in os.listdir(d):
            if not name.endswith(".md") or name == "README_주제.md":
                continue
            docs.append((repo_relpath(os.path.join(d, name)), name))
    docs.sort(key=lambda t: t[1], reverse=True)
    return docs[:limit]


def collect_branches() -> List[str]:
    """주요 브랜치 목록을 수집한다(dev·stg·main + 현재 작업브랜치)."""
    branches: List[str] = []
    try:
        result = subprocess.run(
            ["git", "-C", REPO_DIR, "branch", "-a", "--format=%(refname:short)"],
            capture_output=True,
            text=True,
            timeout=15,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode == 0:
            for line in result.stdout.splitlines():
                b = line.strip().lstrip("* ")
                # 주요 브랜치 + task/* 작업브랜치만
                if b in ("dev", "stg", "main") or b.startswith("task/") or b.startswith("origin/task/"):
                    if b not in branches:
                        branches.append(b)
    except Exception:  # noqa: BLE001 — 수집 실패는 생략
        pass
    return branches[:8]


# ------------------------------------------------------------------ #
# markdown → HTML 변환 (표준 라이브러리 전용 — markdown 패키지 미사용)   #
# ------------------------------------------------------------------ #


def _inline(text: str) -> str:
    """인라인 markdown 변환: [text](url) 링크·**bold**·`code`.

    입력은 이미 HTML 이스케이프된 문자열이어야 한다(호출부에서 escape).
    """
    # 링크 [text](url) — escape 후에도 [ ] ( ) 는 그대로라 매칭된다.
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    # 볼드 **text**
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    # 인라인 코드 `text`
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    return text


def _is_table_sep(cells: List[str]) -> bool:
    """테이블 구분 행(`| --- | --- |`) 판별 — 모든 셀이 `:-` 패턴."""
    non_empty = [c for c in cells if c]
    return bool(non_empty) and all(re.match(r"^:?-+:?$", c) for c in non_empty)


def _split_row(row: str) -> List[str]:
    """테이블 행에서 셀 분리(좌우 `|` 제거·`|` 기준 split)."""
    return [c.strip() for c in row.strip().strip("|").split("|")]


def render_table(rows: List[str]) -> str:
    """마크다운 테이블 행들을 HTML `<table>`로 변환(인라인 스타일).

    첫 행이 헤더(두 번째 행이 구분 행 `---`인 경우)로 렌더링된다.
    """
    parsed = [_split_row(r) for r in rows]
    if not parsed:
        return ""
    th = 'style="border:1px solid #ddd;padding:6px 10px;background:#f0f0f0;text-align:left;"'
    td = 'style="border:1px solid #ddd;padding:6px 10px;"'
    out: List[str] = ['<table style="border-collapse:collapse;width:100%;margin:8px 0;font-size:14px;">']
    start = 0
    if len(parsed) >= 2 and _is_table_sep(parsed[1]):
        out.append("<thead><tr>")
        for c in parsed[0]:
            out.append(f"<th {th}>{_inline(html_mod.escape(c, quote=False))}</th>")
        out.append("</tr></thead><tbody>")
        start = 2
    else:
        out.append("<tbody>")
    for row in parsed[start:]:
        out.append("<tr>")
        for c in row:
            out.append(f"<td {td}>{_inline(html_mod.escape(c, quote=False))}</td>")
        out.append("</tr>")
    out.append("</tbody></table>")
    return "\n".join(out)


def md_to_html(md: str) -> str:
    """최소 markdown→HTML 변환기(표준 라이브러리 전용).

    지원: `#`~`######` 제목(H1~H6)·`>` 인용·`-` 목록·``` 코드 블록·
    `---` 수평선·**테이블**(`| a | b |`)+인라인(링크·볼드·코드).
    줄 단위 구조를 원본에서 감지한 뒤 본문을 HTML 이스케이프하고
    인라인 변환을 적용한다(XSS·깨짐 방지).
    """
    lines = md.split("\n")
    out: List[str] = []
    in_list = False
    in_code = False
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()
        # 코드 블록 토글(```)
        if stripped.startswith("```"):
            if in_list:
                out.append("</ul>")
                in_list = False
            if in_code:
                out.append("</code></pre>")
                in_code = False
            else:
                out.append("<pre><code>")
                in_code = True
            i += 1
            continue
        if in_code:
            out.append(html_mod.escape(line, quote=False))
            i += 1
            continue
        # 테이블 감지(`|`로 시작하는 연속 행 블록)
        if stripped.startswith("|"):
            if in_list:
                out.append("</ul>")
                in_list = False
            table_rows: List[str] = []
            while i < n and lines[i].strip().startswith("|"):
                table_rows.append(lines[i].strip())
                i += 1
            out.append(render_table(table_rows))
            continue
        # 목록 종료 감지
        if in_list and not stripped.startswith("- "):
            out.append("</ul>")
            in_list = False
        # 수평선
        if stripped == "---":
            out.append("<hr>")
            i += 1
            continue
        # 제목 (#, ##, ###, ####, #####, ######)
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            content = _inline(html_mod.escape(m.group(2), quote=False))
            out.append(f"<h{level}>{content}</h{level}>")
            i += 1
            continue
        # 인용 (>)
        if stripped.startswith("> "):
            content = _inline(html_mod.escape(stripped[2:], quote=False))
            out.append(f"<blockquote>{content}</blockquote>")
            i += 1
            continue
        # 목록 (-)
        if stripped.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            content = _inline(html_mod.escape(stripped[2:], quote=False))
            out.append(f"<li>{content}</li>")
            i += 1
            continue
        # 빈 줄
        if not stripped:
            out.append("")
            i += 1
            continue
        # 단락
        content = _inline(html_mod.escape(stripped, quote=False))
        out.append(f"<p>{content}</p>")
        i += 1
    if in_list:
        out.append("</ul>")
    if in_code:
        out.append("</code></pre>")
    return "\n".join(out)


def wrap_html(body_html: str, title: str) -> str:
    """본문 HTML을 메일용 전체 HTML 문서로 감싼다(인라인 스타일 — 가독성)."""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>{html_mod.escape(title, quote=False)}</title>
</head>
<body style="font-family:'Malgun Gothic','Apple SD Gothic Neo',sans-serif;max-width:760px;margin:24px auto;padding:0 16px;color:#1a1a1a;line-height:1.6;">
{body_html}
<hr style="border:none;border-top:1px solid #e0e0e0;margin:24px 0;">
<p style="color:#888;font-size:12px;">실록셀록(llok) 일일보고 자동 발송 — 발신 hmjo2022@gmail.com</p>
</body>
</html>
"""


# ------------------------------------------------------------------ #
# 소스 수집                                                           #
# ------------------------------------------------------------------ #


def run_git(args: List[str]) -> str:
    """git 명령을 실행하고 stdout을 반환한다(실패 시 빈 문자열)."""
    try:
        result = subprocess.run(
            ["git", "-C", REPO_DIR] + args,
            capture_output=True,
            text=True,
            timeout=30,
            encoding="utf-8",
            errors="replace",
        )
        return result.stdout.strip() if result.returncode == 0 else ""
    except Exception:  # noqa: BLE001 — 수집 실패는 보고서에서 생략(발송을 막지 않는다)
        return ""


def collect_git_log(date_str: str) -> List[str]:
    """전날 커밋 요약을 수집한다(`git log --all --no-merges`)."""
    out = run_git(
        [
            "log",
            "--all",
            "--no-merges",
            f"--since={date_str} 00:00:00",
            f"--until={date_str} 23:59:59",
            "--pretty=format:%h|%an|%ad|%s",
            "--date=short",
        ]
    )
    if not out:
        return []
    lines = []
    for line in out.splitlines():
        parts = line.split("|", 3)
        if len(parts) == 4:
            h, author, ad, subject = parts
            lines.append(f"- `{h}` {subject} ({author}, {ad})")
    return lines


def collect_status_head(max_lines: int = 0) -> str:
    """STATUS.md(SSOT)를 읽는다 — 기본 전문(max_lines=0).

    요약('다음 단계' 라인)·의사결정 추출(§4)은 본문 어디에나 있으므로
    기본값은 전문 읽기다. `max_lines>0`이면 앞부분만 반환(하위 호환).
    """
    if not os.path.isfile(STATUS_PATH):
        return "(STATUS.md를 찾을 수 없음)"
    with open(STATUS_PATH, encoding="utf-8") as fh:
        lines = fh.readlines()
    if max_lines > 0:
        lines = lines[:max_lines]
    return "".join(lines).rstrip()


def collect_open_issues(limit: int = 10) -> List[str]:
    """`gh` CLI로 열린 이슈 목록을 수집한다(사용 불가 시 빈 목록 — 우아한 생략)."""
    try:
        result = subprocess.run(
            [
                "gh",
                "issue",
                "list",
                "--state",
                "open",
                "--limit",
                str(limit),
                "--json",
                "number,title",
                "--jq",
                '.[] | "#\\(.number) \\(.title)"',
            ],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=REPO_DIR,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode != 0:
            return []
        return [f"- {line}" for line in result.stdout.strip().splitlines() if line.strip()]
    except Exception:  # noqa: BLE001 — gh 없으면 생략
        return []


# ------------------------------------------------------------------ #
# 보고서 생성                                                         #
# ------------------------------------------------------------------ #


def _clean_md(text: str) -> str:
    """마크다운 장식을 제거해 평문으로 만든다(요약·결정 추출용)."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)  # 링크 → 텍스트
    text = re.sub(r"`([^`]+)`", r"\1", text)  # 인라인 코드
    text = text.replace("**", "").replace("*", "")  # 볼드
    return text.strip()


def extract_next_step(status_text: str) -> str:
    """STATUS.md에서 '다음 단계' 라인의 내용을 추출한다(라벨 제외)."""
    for line in status_text.split("\n"):
        if "다음 단계" in line and line.strip().startswith("-"):
            cleaned = _clean_md(line.strip().lstrip("-").strip())
            cleaned = re.sub(r"^다음 단계:\s*", "", cleaned)
            return cleaned
    return ""


def extract_decisions(status_text: str, limit: int = 5) -> List[str]:
    """STATUS.md에서 의사결정 대기 항목을 추출한다.

    키워드: '보스 선택 대기'·'결정 대기'·'보스 확인 필요'·'의사결정 필요'.
    불릿(-)·번호 목록(1.)·테이블 행(|) 모두 스캔한다.
    """
    keywords = ("보스 선택 대기", "결정 대기", "보스 확인 필요", "의사결정 필요")
    decisions: List[str] = []
    for line in status_text.split("\n"):
        if not any(kw in line for kw in keywords):
            continue
        cleaned = _clean_md(line.strip())
        # 목록 마커 제거
        cleaned = re.sub(r"^[-*]\s*", "", cleaned)
        cleaned = re.sub(r"^\d+\.\s*", "", cleaned)
        # 테이블 행이면 마지막 의미 셀(상태)만 추출
        if "|" in cleaned:
            cells = [c.strip() for c in cleaned.split("|") if c.strip()]
            cleaned = cells[-1] if cells else cleaned
        cleaned = cleaned.strip()
        if cleaned and 8 < len(cleaned) < 300 and cleaned not in decisions:
            decisions.append(cleaned)
        if len(decisions) >= limit:
            break
    return decisions


def gh_issue_url(number) -> str:
    """GitHub 이슈 링크를 생성한다."""
    return f"https://github.com/{REPO_SLUG}/issues/{number}"


def gh_tree_url(branch: str) -> str:
    """GitHub 브랜치 트리 링크를 생성한다(URL 인코딩)."""
    return f"https://github.com/{REPO_SLUG}/tree/{quote(branch, safe='/')}"


def group_commits(commits: List[str]) -> List[str]:
    """커밋을 태스크 태그([NNNN-NN])별로 그룹화 — H4 항목 + `*` 설명 구조.

    반환: 마크다운 라인 목록(`#### [태그] (N건)` + 빈 줄 + `- [해시](링크) 제목`).
    """
    groups: dict = {}
    order: List[str] = []
    for line in commits:
        # 형식: "- `hash` subject (author, date)"
        m_hash = re.match(r"^- `([0-9a-f]+)` (.*)$", line)
        if not m_hash:
            continue
        h, rest = m_hash.group(1), m_hash.group(2)
        m_tag = re.search(r"\[(\d{4}-\d{2})\]", rest)
        tag = m_tag.group(1) if m_tag else "기타"
        if tag not in groups:
            groups[tag] = []
            order.append(tag)
        # 저자·날짜 장식 제거, subject만 유지
        subject = re.sub(r" \([^)]*\)$", "", rest)
        commit_url = f"https://github.com/{REPO_SLUG}/commit/{h}"
        groups[tag].append((h, subject, commit_url))
    out: List[str] = []
    for tag in order:
        out.append(f"#### [{tag}] ({len(groups[tag])}건)")
        out.append("")
        for h, subj, url in groups[tag]:
            out.append(f"- [`{h}`]({url}) {subj}")
        out.append("")
    return out


def commits_table(commits: List[str]) -> List[str]:
    """커밋을 마크다운 테이블(태그·해시·제목)로 변환 — 가독성 높은 작업내용.

    제목 내 `|`는 테이블 깨짐 방지를 위해 `·`로 치환한다.
    """
    rows: List[str] = ["| 태그 | 해시 | 제목 |", "| --- | --- | --- |"]
    for line in commits:
        m_hash = re.match(r"^- `([0-9a-f]+)` (.*)$", line)
        if not m_hash:
            continue
        h, rest = m_hash.group(1), m_hash.group(2)
        m_tag = re.search(r"\[(\d{4}-\d{2})\]", rest)
        tag = m_tag.group(1) if m_tag else "기타"
        subject = re.sub(r" \([^)]*\)$", "", rest).replace("|", "·")
        url = f"https://github.com/{REPO_SLUG}/commit/{h}"
        rows.append(f"| {tag} | [`{h}`]({url}) | {subject} |")
    return rows


def collect_report_data(date_str: str, status_head: str) -> dict:
    """보고서 데이터 수집 — 프로젝트별 수집기(현재 구현: llok).

    git log·STATUS·이슈·문서·브랜치 등을 수집해 구조화 dict로 반환한다.
    **양식 렌더러(`render_report`)와 분리** — 다른 프로젝트는 이 수집기만
    프로젝트 맞게 교체하고 `render_report`는 그대로 재사용한다.

    양식 표준: [docs/03.개발/01.AI/03-일일보고_메일_양식_표준.md](/docs/03.개발/01.AI/03-일일보고_메일_양식_표준.md)
    """
    return {
        "date_str": date_str,
        "commits": collect_git_log(date_str),
        "issues": collect_open_issues(),
        "next_step": extract_next_step(status_head),
        "decisions": extract_decisions(status_head),
        "error_reports": collect_error_reports(),
        "agent_status": collect_agent_status(status_head),
        "work_docs": collect_work_docs(),
        "branches": collect_branches(),
    }


def render_report(
    data: dict,
    branch: str = DEFAULT_BRANCH,
    project_title: str = "실록셀록(llok)",
) -> str:
    """보고서 렌더러 — **범용 양식**(H2/H3/H4 + 테이블 + 링크). 데이터 수집과 분리.

    양식 표준: [docs/03.개발/01.AI/03-일일보고_메일_양식_표준.md](/docs/03.개발/01.AI/03-일일보고_메일_양식_표준.md)

    구조화 데이터(dict)를 받아 표준 양식대로 markdown을 조립한다. 프로젝트
    무관 재사용 가능 — `collect_report_data()`가 준 dict만 맞으면 된다.

    - H2: 메일 타이틀(`project_title` + 날짜).
    - H3: 6개 섹션(요약·이슈 및 브랜치·작업내용·하네스작업오류보고·작업문서·보스의사결정및작업요청).
    - H4: 항목. `*`: 항목설명. 작업내용은 테이블(태그·해시·제목).
    """
    commits = data["commits"]
    issues = data["issues"]
    next_step = data["next_step"]
    decisions = data["decisions"]
    error_reports = data["error_reports"]
    agent_status = data["agent_status"]
    work_docs = data["work_docs"]
    branches = data["branches"]
    date_str = data["date_str"]

    status_link = gh_url("docs/STATUS.md", branch)
    lines: List[str] = []

    # H2 — 메일 타이틀
    lines.append(f"## {project_title} 일일보고 — {date_str}")
    lines.append("")
    lines.append(
        f"> 생성: {dt.datetime.now().strftime('%Y-%m-%d %H:%M')} (KST) · "
        f"[현황(SSOT)]({status_link})"
    )
    lines.append("")

    # ① 요약 (H3)
    lines.append("### 요약")
    lines.append("")
    lines.append("#### 개요")
    lines.append("")
    lines.append(
        f"- 전날 커밋: {len(commits)}건 · 에이전트 이슈: {len(issues)}건 · "
        f"오류보고: {len(error_reports)}건"
    )
    if next_step:
        lines.append(f"- 다음 단계: {next_step}")
    lines.append(f"- 현황 상세: [STATUS.md]({status_link})")
    lines.append("")
    if agent_status:
        lines.append("#### 에이전트 현황")
        lines.append("")
        for s in agent_status:
            lines.append(f"- {s}")
        lines.append("")

    # ② 이슈 및 브랜치(링크) (H3)
    lines.append("### 이슈 및 브랜치(링크)")
    lines.append("")
    lines.append("#### 이슈")
    lines.append("")
    if issues:
        for line in issues:
            m = re.match(r"- #(\d+) (.*)", line)
            if m:
                num, title = m.group(1), m.group(2)
                lines.append(f"- [#{num}]({gh_issue_url(num)}) {title}")
            else:
                lines.append(line)
    else:
        lines.append("- (열린 이슈 없음 — 또는 `gh` 사용 불가)")
    lines.append("")
    lines.append("#### 브랜치")
    lines.append("")
    if branches:
        for b in branches:
            lines.append(f"- [{b}]({gh_tree_url(b)})")
    else:
        lines.append("- (브랜치 정보 없음)")
    lines.append("")

    # ③ 작업내용 (H3) — 테이블(태그·해시·제목)
    lines.append("### 작업내용")
    lines.append("")
    if commits:
        lines.extend(commits_table(commits))
        lines.append("")
    else:
        lines.append("- (전날 커밋 없음)")
        lines.append("")

    # ④ 하네스작업오류보고 (H3)
    lines.append("### 하네스작업오류보고")
    lines.append("")
    lines.append("#### 오류보고 문서")
    lines.append("")
    if error_reports:
        for rel, name in error_reports:
            lines.append(f"- [{name}]({gh_url(rel, branch)})")
    else:
        lines.append("- (오류보고 문서 없음)")
    lines.append("")
    lines.append("#### 허브")
    lines.append("")
    lines.append(
        f"- [오류보고 허브]({gh_url('docs/04.운영/99.오류보고/README_주제.md', branch)})"
    )
    lines.append("")

    # ⑤ 작업문서(문서) (H3)
    lines.append("### 작업문서(문서)")
    lines.append("")
    if work_docs:
        lines.append("#### 리뷰·회고 문서")
        lines.append("")
        for rel, name in work_docs:
            lines.append(f"- [{name}]({gh_url(rel, branch)})")
        lines.append("")
    else:
        lines.append("- (작업 문서 없음)")
        lines.append("")

    # ⑥ 보스의사결정및작업요청 (H3)
    lines.append("### 보스의사결정및작업요청")
    lines.append("")
    lines.append("#### 결정 대기·보스 요청")
    lines.append("")
    if decisions:
        for d in decisions:
            lines.append(f"- {d}")
    else:
        lines.append("- (결정 대기 항목 없음)")
    lines.append("")

    return "\n".join(lines)


def build_report(date_str: str, status_head: str, branch: str = DEFAULT_BRANCH) -> str:
    """일일보고 markdown 조립 — 수집(`collect_report_data`) + 렌더(`render_report`).

    하위 호환 래퍼. 양식 표준:
    [docs/03.개발/01.AI/03-일일보고_메일_양식_표준.md](/docs/03.개발/01.AI/03-일일보고_메일_양식_표준.md)
    """
    data = collect_report_data(date_str, status_head)
    return render_report(data, branch)


# ------------------------------------------------------------------ #
# CLI                                                                #
# ------------------------------------------------------------------ #


def main(argv: Optional[list] = None) -> int:
    # UTF-8 통일(BKL-INFRA-012 패턴): Windows(cp949) 파이프·리다이렉트에서
    # 한국어·대시(—) 출력 시 UnicodeEncodeError 크래시를 근본 해결.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            _stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="일일보고 생성+SMTP 발송 (시크릿은 외부 .env에서만)."
    )
    parser.add_argument("--env-file", help=".env 경로 (기본: AGENT_ENV_FILE)")
    parser.add_argument(
        "--date",
        help="보고서 날짜(YYYY-MM-DD, 기본: 어제)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="보고서 생성만(발송 안 함) — 시크릿 불필요",
    )
    parser.add_argument("--output", help="보고서를 이 파일로 저장(선택)")
    parser.add_argument("--html-output", help="HTML 보고서를 이 파일로 저장(선택)")
    parser.add_argument(
        "--branch",
        default=DEFAULT_BRANCH,
        help=f"문서 링크 브랜치(기본: {DEFAULT_BRANCH} — 작업브랜치 지정 가능)",
    )
    parser.add_argument("--to", help="수신인(기본: SMTP_TO)")
    args = parser.parse_args(argv)

    # 보고서 날짜: 기본 어제
    if args.date:
        date_str = args.date
    else:
        yesterday = dt.date.today() - dt.timedelta(days=1)
        date_str = yesterday.isoformat()

    # 보고서 생성 (markdown) + HTML 변환
    status_head = collect_status_head()
    report = build_report(date_str, status_head, branch=args.branch)
    title = f"실록셀록(llok) 일일보고 — {date_str}"
    html_body = wrap_html(md_to_html(report), title)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(report)
        print(f"[daily_report] 보고서 저장: {args.output}")

    if args.html_output:
        with open(args.html_output, "w", encoding="utf-8") as fh:
            fh.write(html_body)
        print(f"[daily_report] HTML 보고서 저장: {args.html_output}")

    if args.dry_run:
        print("[daily_report] dry-run — 발송 생략. 보고서 미리보기(markdown):")
        print("-" * 60)
        print(report)
        print("-" * 60)
        return 0

    # 발송 (시크릿은 외부 .env에서만) — multipart/alternative(plain+html)
    try:
        env = load_env(resolve_env_file(args.env_file))
        send_mail(
            env,
            subject=f"[실록셀록] 일일보고 {date_str}",
            body=report,
            to_addr=args.to,
            html=html_body,
        )
    except Exception as exc:  # noqa: BLE001 — 성공/실패만 보고(비밀값 미출력)
        print(f"[daily_report] 발송 실패: {type(exc).__name__}", file=sys.stderr)
        return 1

    print(f"[daily_report] 일일보고 발송 성공 ({date_str}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
