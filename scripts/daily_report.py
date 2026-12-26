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

# send_mail은 같은 디렉토리(scripts/)에 있다 — 스크립트로 실행하면 자동 로드된다.
from send_mail import load_env, resolve_env_file, send_mail

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATUS_PATH = os.path.join(REPO_DIR, "docs", "STATUS.md")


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


def md_to_html(md: str) -> str:
    """최소 markdown→HTML 변환기(표준 라이브러리 전용).

    지원: `#`/`##`/`###` 제목·`>` 인용·`-` 목록·``` 코드 블록·`---` 수평선·
    인라인(링크·볼드·코드). 줄 단위 구조를 원본에서 감지한 뒤 본문을
    HTML 이스케이프하고 인라인 변환을 적용한다(XSS·깨짐 방지).
    """
    out: List[str] = []
    in_list = False
    in_code = False
    for line in md.split("\n"):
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
            continue
        if in_code:
            out.append(html_mod.escape(line, quote=False))
            continue
        # 목록 종료 감지
        if in_list and not stripped.startswith("- "):
            out.append("</ul>")
            in_list = False
        # 수평선
        if stripped == "---":
            out.append("<hr>")
            continue
        # 제목 (#, ##, ###)
        m = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            content = _inline(html_mod.escape(m.group(2), quote=False))
            out.append(f"<h{level}>{content}</h{level}>")
            continue
        # 인용 (>)
        if stripped.startswith("> "):
            content = _inline(html_mod.escape(stripped[2:], quote=False))
            out.append(f"<blockquote>{content}</blockquote>")
            continue
        # 목록 (-)
        if stripped.startswith("- "):
            if not in_list:
                out.append("<ul>")
                in_list = True
            content = _inline(html_mod.escape(stripped[2:], quote=False))
            out.append(f"<li>{content}</li>")
            continue
        # 빈 줄
        if not stripped:
            out.append("")
            continue
        # 단락
        content = _inline(html_mod.escape(stripped, quote=False))
        out.append(f"<p>{content}</p>")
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


def collect_status_head(max_lines: int = 40) -> str:
    """STATUS.md(SSOT) 앞부분을 읽는다 — 완료 태스크·다음 단계 요약."""
    if not os.path.isfile(STATUS_PATH):
        return "(STATUS.md를 찾을 수 없음)"
    with open(STATUS_PATH, encoding="utf-8") as fh:
        lines = fh.readlines()
    return "".join(lines[:max_lines]).rstrip()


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


def build_report(date_str: str, status_head: str) -> str:
    """일일보고 markdown을 조립한다(계획·수행·이슈·백로그·회고 + 링크)."""
    commits = collect_git_log(date_str)
    issues = collect_open_issues()

    lines: List[str] = []
    lines.append(f"# 실록셀록(llok) 일일보고 — {date_str}")
    lines.append("")
    lines.append(f"> 생성: {dt.datetime.now().strftime('%Y-%m-%d %H:%M')} (KST)")
    lines.append("")

    lines.append("## 수행 (전날 커밋)")
    lines.append("")
    if commits:
        lines.extend(commits)
    else:
        lines.append("- (전날 커밋 없음)")
    lines.append("")

    lines.append("## 현황 (STATUS.md 요약)")
    lines.append("")
    lines.append(status_head)
    lines.append("")

    lines.append("## 열린 이슈")
    lines.append("")
    if issues:
        lines.extend(issues)
    else:
        lines.append("- (열린 이슈 없음 — 또는 `gh` 사용 불가)")
    lines.append("")

    lines.append("## 링크")
    lines.append("")
    lines.append("- 저장소: https://github.com/jkoogit/llok")
    lines.append("- 현황(SSOT): docs/STATUS.md")
    lines.append("- 백로그: docs/03.개발/07.백로그/README_주제.md")
    lines.append("")

    return "\n".join(lines)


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
    report = build_report(date_str, status_head)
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
