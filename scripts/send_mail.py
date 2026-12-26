#!/usr/bin/env python3
"""실록셀록(llok) 메일 발송 유틸 — `BKL-INFRA-014` / 이슈 #61 (S09-03).

Gmail SMTP(SSL)로 메일을 발송한다. SMTP 자격증명은 **저장소 밖** `.env`
에서만 로드한다(금지선: 비밀값을 저장소·문서·이슈·PR에 남기지 않는다).
성공/실패만 보고하며 자격증명을 출력하지 않는다.

환경 변수 (외부 `.env`, 예: `--env-file` 또는 `AGENT_ENV_FILE`):
    SMTP_HOST      SMTP 호스트 (예: smtp.gmail.com)
    SMTP_PORT      SMTP 포트 (예: 465)
    SMTP_SECURE    SSL 사용 (true/false, 기본 true)
    SMTP_USER      발신 계정 (예: hmjo2022@gmail.com)
    SMTP_PASSWORD  앱 비밀번호(비밀값 — 저장소 금지)
    SMTP_FROM      발신 표시 (예: SillokSellok <hmjo2022@gmail.com>)
    SMTP_TO        기본 수신인 (선택)

실행:
    python3 scripts/send_mail.py --env-file <path> --subject "제목" --body "본문"
    python3 scripts/send_mail.py --env-file <path> --subject "제목" --body-file <path> --to <addr>
    python3 scripts/send_mail.py --subject "제목" --body "본문"   # AGENT_ENV_FILE 사용
"""

from __future__ import annotations

import argparse
import os
import smtplib
import ssl
import sys
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr, formatdate
from typing import Dict, Optional

# ------------------------------------------------------------------ #
# .env 로드 (저장소 밖 시크릿)                                         #
# ------------------------------------------------------------------ #

REQUIRED_KEYS = ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASSWORD")

# .env 키 별칭 — 외부 .env가 `SMTP_PASS`를 쓰는 경우 `SMTP_PASSWORD`로 매핑한다.
_KEY_ALIASES = {"SMTP_PASS": "SMTP_PASSWORD"}


def load_env(path: str) -> Dict[str, str]:
    """`.env` 파일을 파싱해 dict로 반환한다.

    - `#` 주석·빈 줄 무시.
    - `KEY=VALUE` 형식(값의 따옴표 제거).
    - 파일이 없으면 즉시 실패(fail-fast — 시크릿 기본값 금지 정책).
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(
            f".env 파일을 찾을 수 없습니다: {path}\n"
            f"--env-file 로 경로를 지정하거나 AGENT_ENV_FILE 환경변수를 설정하세요."
        )
    env: Dict[str, str] = {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip()
            # 따옴표 제거 (큰따옴표/작은따옴표)
            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]
            # 별칭 매핑 (예: SMTP_PASS → SMTP_PASSWORD) — 원본 키는 그대로 유지.
            canonical = _KEY_ALIASES.get(key, key)
            env[key] = value
            if canonical != key and not env.get(canonical):
                env[canonical] = value
    missing = [k for k in REQUIRED_KEYS if not env.get(k)]
    if missing:
        raise KeyError(f".env 에 필수 SMTP 키가 없습니다: {', '.join(missing)}")
    return env


def resolve_env_file(cli_value: Optional[str]) -> str:
    """env 파일 경로 결정: CLI 인자 > AGENT_ENV_FILE 환경변수."""
    path = cli_value or os.environ.get("AGENT_ENV_FILE")
    if not path:
        raise SystemExit(
            "오류: .env 경로를 지정하세요 (--env-file <path> 또는 AGENT_ENV_FILE)."
        )
    return path


# ------------------------------------------------------------------ #
# SMTP 발송                                                           #
# ------------------------------------------------------------------ #


def send_mail(
    env: Dict[str, str],
    subject: str,
    body: str,
    to_addr: Optional[str] = None,
    html: Optional[str] = None,
) -> bool:
    """SMTP로 메일을 발송한다. 성공 True / 실패 시 예외.

    `html`을 지정하면 `multipart/alternative`(text/plain + text/html)로
    발송한다 — HTML 메일 클라이언트에는 html, 미지원 클라이언트에는 plain
    본문이 표시된다(호환성 극대화). `html`이 없으면 text/plain 단일 발송.

    자격증명은 출력하지 않는다(성공/실패만 보고 — 금지선).
    """
    host = env["SMTP_HOST"]
    port = int(env["SMTP_PORT"])
    secure = env.get("SMTP_SECURE", "true").lower() != "false"
    user = env["SMTP_USER"]
    password = env["SMTP_PASSWORD"]
    from_addr = env.get("SMTP_FROM") or user
    recipient = to_addr or env.get("SMTP_TO")
    if not recipient:
        raise ValueError("수신인(--to 또는 SMTP_TO)이 필요합니다.")

    if html:
        # multipart/alternative: plain(fallback) + html(주 본문)
        msg = MIMEMultipart("alternative")
        msg.attach(MIMEText(body, "plain", "utf-8"))
        msg.attach(MIMEText(html, "html", "utf-8"))
    else:
        msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = from_addr
    msg["To"] = recipient
    msg["Date"] = formatdate(localtime=True)

    context = ssl.create_default_context()
    try:
        if secure:
            server = smtplib.SMTP_SSL(host, port, context=context, timeout=30)
        else:
            server = smtplib.SMTP(host, port, timeout=30)
            server.starttls(context=context)
        with server:
            server.login(user, password)
            server.sendmail(user, [recipient], msg.as_string())
        return True
    except Exception as exc:  # noqa: BLE001 — 성공/실패만 보고(세부 자격증명 미출력)
        # 오류 유형만 보고(비밀값 미포함). Gmail 오류 코드는 안전(예: SMTPAuthenticationError).
        print(f"[send_mail] 발송 실패: {type(exc).__name__}", file=sys.stderr)
        raise


# ------------------------------------------------------------------ #
# CLI                                                                 #
# ------------------------------------------------------------------ #


def main(argv: Optional[list] = None) -> int:
    # UTF-8 통일(BKL-INFRA-012 패턴): Windows(cp949) 파이프·리다이렉트에서
    # 한국어 출력 시 UnicodeEncodeError 크래시를 근본 해결.
    for _stream in (sys.stdout, sys.stderr):
        if hasattr(_stream, "reconfigure"):
            _stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Gmail SMTP 메일 발송 유틸 (시크릿은 외부 .env에서만)."
    )
    parser.add_argument("--env-file", help=".env 경로 (기본: AGENT_ENV_FILE)")
    parser.add_argument("--subject", required=True, help="메일 제목")
    parser.add_argument("--body", help="메일 본문(문자열)")
    parser.add_argument("--body-file", help="메일 본문 파일(경로)")
    parser.add_argument("--html-file", help="HTML 본문 파일(경로) — 지정 시 multipart/alternative(plain+html)")
    parser.add_argument("--to", help="수신인(기본: SMTP_TO)")
    args = parser.parse_args(argv)

    if bool(args.body) == bool(args.body_file):
        parser.error("--body 또는 --body-file 중 하나를 지정하세요.")

    if args.body_file:
        with open(args.body_file, encoding="utf-8") as fh:
            body = fh.read()
    else:
        body = args.body

    html = None
    if args.html_file:
        with open(args.html_file, encoding="utf-8") as fh:
            html = fh.read()

    try:
        env = load_env(resolve_env_file(args.env_file))
        send_mail(env, args.subject, body, args.to, html=html)
    except Exception as exc:  # noqa: BLE001
        print(f"[send_mail] 실패: {exc}", file=sys.stderr)
        return 1
    print("[send_mail] 발송 성공.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())