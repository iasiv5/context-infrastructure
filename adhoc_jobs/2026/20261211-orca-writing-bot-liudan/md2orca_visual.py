#!/usr/bin/env python3
"""Convert a Markdown article into a self-contained Orca inline visual HTML page.

Pure Python standard library (zero third-party dependencies).

Usage:
    python3 md2orca_visual.py <article.md> [--out-dir <dir>] [--name <file.html>] [--meta <text>]
"""

from __future__ import annotations

import argparse
import html
import os
import re
import sys
from pathlib import Path

INLINE_CODE_RE = re.compile(r"`([^`]+)`")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
ITALIC_RE = re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)")
SAFE_NAME_RE = re.compile(r"[^A-Za-z0-9._-]+")


def _format_inline(text: str) -> str:
    """Escape HTML and render inline code, bold, and italic."""
    code_tokens: list[str] = []

    def _stash_code(match: re.Match[str]) -> str:
        idx = len(code_tokens)
        code_tokens.append(f"<code>{html.escape(match.group(1))}</code>")
        return f"\x00CODE{idx}\x00"

    escaped = html.escape(text)
    escaped = INLINE_CODE_RE.sub(_stash_code, escaped)
    escaped = BOLD_RE.sub(r"<strong>\1</strong>", escaped)
    escaped = ITALIC_RE.sub(r"<em>\1</em>", escaped)
    for idx, token in enumerate(code_tokens):
        escaped = escaped.replace(f"\x00CODE{idx}\x00", token)
    return escaped


def markdown_to_body_html(md_text: str, meta: str = "") -> tuple[str, str]:
    """Convert Markdown text into (title, body_html)."""
    lines = md_text.splitlines()
    title = ""
    parts: list[str] = []
    para_buf: list[str] = []
    list_buf: list[str] = []
    quote_buf: list[str] = []
    meta_emitted = False

    def flush_para() -> None:
        if para_buf:
            joined = " ".join(para_buf).strip()
            if joined:
                parts.append(f"<p>{_format_inline(joined)}</p>")
            para_buf.clear()

    def flush_list() -> None:
        if list_buf:
            items = "".join(f"<li>{_format_inline(item)}</li>" for item in list_buf)
            parts.append(f"<ul>{items}</ul>")
            list_buf.clear()

    def flush_quote() -> None:
        if quote_buf:
            q_html = "<br>".join(_format_inline(q) for q in quote_buf)
            parts.append(f"<blockquote><p>{q_html}</p></blockquote>")
            quote_buf.clear()

    def flush_all() -> None:
        flush_para()
        flush_list()
        flush_quote()

    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped:
            flush_all()
            continue

        if stripped.startswith("# ") and not title:
            flush_all()
            title = stripped[2:].strip()
            parts.append(f"<h1>{_format_inline(title)}</h1>")
            if meta:
                parts.append(f'<div class="article-meta">{_format_inline(meta)}</div>')
                meta_emitted = True
            continue

        if stripped.startswith("### "):
            flush_all()
            parts.append(f"<h3>{_format_inline(stripped[4:].strip())}</h3>")
            continue

        if stripped.startswith("## "):
            flush_all()
            parts.append(f"<h2>{_format_inline(stripped[3:].strip())}</h2>")
            continue

        if stripped in {"……", "...", "---", "***"}:
            flush_all()
            parts.append('<div class="section-sep" aria-hidden="true">……</div>')
            continue

        if stripped.startswith("- "):
            flush_para()
            flush_quote()
            list_buf.append(stripped[2:].strip())
            continue

        if stripped.startswith(">"):
            flush_para()
            flush_list()
            quote_buf.append(stripped[1:].strip())
            continue

        flush_list()
        flush_quote()
        para_buf.append(stripped)

    flush_all()

    if meta and not meta_emitted:
        parts.insert(0, f'<div class="article-meta">{_format_inline(meta)}</div>')

    return title or "Article Preview", "\n".join(parts)


def render_orca_html(md_text: str, *, meta: str = "") -> str:
    """Render self-contained HTML following orca-chat-visuals conventions."""
    title, body_html = markdown_to_body_html(md_text, meta=meta)
    escaped_title = html.escape(title)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escaped_title}</title>
<style>
html, body {{
  margin: 0;
  padding: 0;
  background: var(--background, #ffffff);
  color: var(--foreground, #171717);
  font-family: var(--font-sans, -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif);
  font-size: 15px;
  line-height: 1.78;
  -webkit-font-smoothing: antialiased;
}}
article {{
  margin: 0;
  padding: 0;
}}
h1 {{
  margin: 0 0 10px 0;
  font-size: 21px;
  line-height: 1.38;
  font-weight: 700;
  color: var(--foreground, #171717);
}}
h2 {{
  margin: 22px 0 10px 0;
  font-size: 17px;
  line-height: 1.45;
  font-weight: 600;
  color: var(--foreground, #171717);
}}
h3 {{
  margin: 18px 0 8px 0;
  font-size: 15.5px;
  line-height: 1.45;
  font-weight: 600;
  color: var(--foreground, #171717);
}}
.article-meta {{
  margin: 0 0 16px 0;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border, #e5e7eb);
  font-size: 12.5px;
  color: var(--muted-foreground, #6b7280);
}}
p {{
  margin: 0 0 13px 0;
}}
strong {{
  font-weight: 650;
  color: var(--foreground, #111827);
}}
em {{
  font-style: italic;
}}
code {{
  font-family: var(--font-mono, ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace);
  font-size: 0.9em;
  padding: 1px 5px;
  border-radius: calc(var(--radius, 6px) * 0.6);
  background: var(--muted, #f3f4f6);
  color: var(--foreground, #171717);
}}
ul {{
  margin: 0 0 14px 0;
  padding-left: 20px;
}}
li {{
  margin: 0 0 6px 0;
}}
blockquote {{
  margin: 0 0 14px 0;
  padding: 12px 16px;
  border-left: 3px solid var(--primary, #2563eb);
  border-radius: var(--radius, 6px);
  background: var(--card, #f9fafb);
  color: var(--card-foreground, #374151);
}}
blockquote p:last-child {{
  margin-bottom: 0;
}}
.section-sep {{
  margin: 18px 0;
  text-align: center;
  letter-spacing: 0.3em;
  color: var(--muted-foreground, #6b7280);
}}
</style>
</head>
<body>
<article>
{body_html}
</article>
</body>
</html>
"""


def sanitize_filename(name: str) -> str:
    """Produce a safe bare .html filename matching orca-chat-visuals rules."""
    base = Path(name).name
    if not base.endswith(".html"):
        base = f"{Path(base).stem or 'article'}.html"
    stem = SAFE_NAME_RE.sub("-", base[:-5]).strip("-._") or "article"
    return f"{stem}.html"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert Markdown article to self-contained Orca inline visual HTML."
    )
    parser.add_argument("article", type=Path, help="Input Markdown file path")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory (default: $ORCA_CHAT_SCRATCH_DIR or current directory)",
    )
    parser.add_argument(
        "--name",
        default=None,
        help="Output bare filename ending in .html (default: derived from input stem)",
    )
    parser.add_argument(
        "--meta",
        default="",
        help="Optional metadata line displayed below the title",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    article_path: Path = args.article
    if not article_path.is_file():
        print(f"ERROR: input file not found: {article_path}", file=sys.stderr)
        return 2

    if args.out_dir is not None:
        out_dir = args.out_dir
    else:
        scratch = os.environ.get("ORCA_CHAT_SCRATCH_DIR", "").strip()
        out_dir = Path(scratch) if scratch else Path.cwd()

    bare_name = sanitize_filename(args.name if args.name else f"{article_path.stem}.html")
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = (out_dir / bare_name).resolve()

    md_text = article_path.read_text(encoding="utf-8")
    html_text = render_orca_html(md_text, meta=args.meta)
    out_path.write_text(html_text, encoding="utf-8")

    print(f"FILE: {bare_name}")
    print(f"PATH: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
