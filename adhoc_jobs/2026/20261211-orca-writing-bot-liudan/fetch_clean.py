#!/usr/bin/env python3
"""Fetch a web page and extract clean plain text / lightweight Markdown.

Pure Python standard library (urllib.request + html.parser, zero third-party deps).

Usage:
    python3 fetch_clean.py <url> [--out <path>] [--timeout <sec>]
"""

from __future__ import annotations

import argparse
import html as html_lib
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SKIP_TAGS = frozenset({"script", "style", "noscript", "svg", "nav", "footer"})
HEADING_TAGS = {"h1": "#", "h2": "##", "h3": "###", "h4": "####", "h5": "#####", "h6": "######"}
BLOCK_BREAK_TAGS = frozenset({"p", "div", "section", "article", "main", "header", "aside", "tr", "pre", "table"})
DEFAULT_USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


class _CleanHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._in_title = False
        self._in_pre = False
        self._in_blockquote = False
        self.title = ""
        self._chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in SKIP_TAGS:
            self._skip_depth += 1
            return
        if self._skip_depth > 0:
            return

        if t == "title":
            self._in_title = True
        elif t in HEADING_TAGS:
            self._chunks.append(f"\n\n{HEADING_TAGS[t]} ")
        elif t == "li":
            self._chunks.append("\n- ")
        elif t == "blockquote":
            self._in_blockquote = True
            self._chunks.append("\n\n> ")
        elif t == "br":
            self._chunks.append("\n")
        elif t == "pre":
            self._in_pre = True
            self._chunks.append("\n\n```\n")
        elif t in BLOCK_BREAK_TAGS:
            self._chunks.append("\n\n")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in SKIP_TAGS:
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if self._skip_depth > 0:
            return

        if t == "title":
            self._in_title = False
        elif t == "pre":
            self._in_pre = False
            self._chunks.append("\n```\n\n")
        elif t == "blockquote":
            self._in_blockquote = False
            self._chunks.append("\n\n")
        elif t in HEADING_TAGS or t in BLOCK_BREAK_TAGS:
            self._chunks.append("\n\n")

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        if self._in_title:
            self.title += data
            return
        if self._in_pre:
            self._chunks.append(data)
            return
        text = re.sub(r"[ \t\r\n]+", " ", data)
        if text:
            self._chunks.append(text)


def html_to_clean_text(raw_html: str) -> str:
    """Parse HTML and return clean plain text / lightweight Markdown."""
    parser = _CleanHTMLParser()
    parser.feed(raw_html)
    parser.close()

    raw_text = "".join(parser._chunks)
    lines: list[str] = []
    in_code = False
    for line in raw_text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            lines.append(line.strip())
            continue
        if in_code:
            lines.append(line.rstrip())
            continue
        cleaned = re.sub(r"[ \t]+", " ", line).strip()
        # Drop empty markers like bare "#" or ">"
        if cleaned in {"#", "##", "###", "####", "#####", "######", "-", ">"}:
            cleaned = ""
        lines.append(cleaned)

    body = "\n".join(lines)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()

    title = re.sub(r"\s+", " ", html_lib.unescape(parser.title)).strip()
    if title and not body.startswith(f"# {title}"):
        if body:
            return f"# {title}\n\n{body}\n"
        return f"# {title}\n"
    return (body + "\n") if body else ""


def fetch_url(url: str, *, timeout: float = 20.0) -> str:
    """Fetch raw HTML text from URL using urllib.request."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        raw_bytes = resp.read()
        return raw_bytes.decode(charset, errors="replace")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Fetch a web page and output clean text / lightweight Markdown."
    )
    parser.add_argument("url", help="Target HTTP/HTTPS URL")
    parser.add_argument("--out", type=Path, default=None, help="Output file path (default: stdout)")
    parser.add_argument(
        "--timeout",
        type=float,
        default=20.0,
        help="HTTP request timeout in seconds (default: 20)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        raw_html = fetch_url(args.url, timeout=args.timeout)
    except Exception as exc:
        print(f"ERROR: failed to fetch {args.url}: {exc}", file=sys.stderr)
        return 1

    cleaned = html_to_clean_text(raw_html)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(cleaned, encoding="utf-8")
        print(f"WROTE: {args.out.resolve()}")
    else:
        sys.stdout.write(cleaned)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
