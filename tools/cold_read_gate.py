#!/usr/bin/env python3
"""Gate 2 automated blind terminal cold-read runner via isolated GitHub Copilot CLI.

Runs a stateless, tool-less, zero-instruction cold read on a canonical Chinese Markdown
article so the evaluator sees ONLY the article prose and the minimal rubric — never
writing briefs, source contracts, group chat history, or workspace AGENTS.md rules.

Exit codes:
  0  TERMINAL_VERDICT: SHIP
  1  TERMINAL_VERDICT: BLOCK (or missing/unparseable verdict)
  2  Input file / CLI invocation error
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_MODEL = "gemini-4-neon"
DEFAULT_EFFORT = "medium"
DEFAULT_TIMEOUT_SEC = 240
INLINE_CHAR_LIMIT = 26000

VERDICT_RE = re.compile(r"^\s*TERMINAL_VERDICT\s*:\s*(SHIP|BLOCK)\b", re.IGNORECASE | re.MULTILINE)

RUBRIC_HEADER = """你是一位聪明、但对本文背景毫无上下文的陌生中文读者。请盲读下面这篇完整文章，只依据正文内容回答两项评测，不要客套，不要给改稿建议清单：

1. **读者姿态体感**：通读下来，作者给你的感觉是「正在分享真实发现的平等同行」，还是「高高在上的讲师 / 顾问 / 规范制定者」？给出明确判断和 2–3 处具体依据。
2. **无术语逐节复述测试**：不用原文里的专业术语和造词，按小节逐一用普通人话复述每节到底发生了什么、为什么旧办法不够、下一步为什么自然出现。如果任一节你只能照抄术语、复述不出真实动作和因果，直接标明该节复述失败。

判定标准：
- 姿态被判为讲师 / 顾问 / 规范制定者，或任一节无术语复述失败 → 必须判 BLOCK。
- 同行姿态成立且全部小节都能不用术语说清 → 判 SHIP。

最后一行必须严格且单独输出（不要加粗或反引号）：
TERMINAL_VERDICT: SHIP
或
TERMINAL_VERDICT: BLOCK — <一句话阻断原因>
"""


def resolve_copilot_cmd() -> list[str]:
    """Resolve Copilot CLI directly to node + npm-loader.js on Windows to avoid cmd.exe 8KB arg cap."""
    if os.name == "nt":
        appdata = os.environ.get("APPDATA", "")
        loader = os.path.join(appdata, "npm", "node_modules", "@github", "copilot", "npm-loader.js")
        node_exe = shutil.which("node")
        if node_exe and os.path.isfile(loader):
            return [node_exe, loader]
    exe = shutil.which("copilot")
    if not exe:
        raise FileNotFoundError("GitHub Copilot CLI (`copilot`) not found in PATH")
    return [exe]


def parse_verdict(text: str) -> str | None:
    matches = VERDICT_RE.findall(text)
    if not matches:
        return None
    return matches[-1].upper()


def run_cold_read(
    article_path: Path,
    *,
    model: str,
    effort: str,
    timeout: int,
) -> tuple[int, str, str]:
    article_text = article_path.read_text(encoding="utf-8")
    if not article_text.strip():
        raise ValueError(f"Article file is empty: {article_path}")

    base_cmd = resolve_copilot_cmd()
    tmp_dir = tempfile.mkdtemp(prefix="coldread_gate_")
    try:
        inline_prompt = f"{RUBRIC_HEADER}\n\n---\n\n{article_text}"
        if len(inline_prompt) <= INLINE_CHAR_LIMIT:
            cmd = [
                *base_cmd,
                "-p",
                inline_prompt,
                "--model",
                model,
                "--reasoning-effort",
                effort,
                "--no-custom-instructions",
                "--no-ask-user",
                "-s",
                "--available-tools",
                "",
            ]
        else:
            staged = Path(tmp_dir) / "article.md"
            staged.write_text(article_text, encoding="utf-8")
            file_prompt = (
                f"{RUBRIC_HEADER}\n\n"
                f"请只读取当前目录下的 `article.md`（全文盲读），不要访问其他路径，按上述要求完成评测。"
            )
            cmd = [
                *base_cmd,
                "-p",
                file_prompt,
                "--model",
                model,
                "--reasoning-effort",
                effort,
                "--no-custom-instructions",
                "--no-ask-user",
                "-s",
                "--available-tools",
                "view",
                "--allow-tool",
                "view",
            ]

        proc = subprocess.run(
            cmd,
            cwd=tmp_dir,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
        return proc.returncode, proc.stdout, proc.stderr
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Gate 2 blind terminal cold-read via isolated Copilot CLI")
    p.add_argument("article", help="Path to the canonical Markdown article")
    p.add_argument("--model", default=DEFAULT_MODEL, help=f"Copilot model ID (default: {DEFAULT_MODEL})")
    p.add_argument("--effort", default=DEFAULT_EFFORT, help=f"Reasoning effort level (default: {DEFAULT_EFFORT})")
    p.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SEC, help="Timeout in seconds")
    p.add_argument("--out", help="Optional path to persist the raw cold-read report")
    return p


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")

    args = build_parser().parse_args()
    article_path = Path(args.article).resolve()
    if not article_path.is_file():
        print(f"ERROR: article file not found: {article_path}", file=sys.stderr)
        return 2

    try:
        rc, stdout, stderr = run_cold_read(
            article_path,
            model=args.model,
            effort=args.effort,
            timeout=args.timeout,
        )
    except subprocess.TimeoutExpired:
        print(f"ERROR: cold-read timed out after {args.timeout}s", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"ERROR: failed to execute cold-read: {exc}", file=sys.stderr)
        return 2

    report = stdout.strip()
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report + "\n", encoding="utf-8")

    print(f"=== COLD READ GATE ({args.model} / effort={args.effort}) ===")
    print(f"Article: {article_path}")
    print("---")
    print(report)
    print("---")

    if rc != 0:
        if stderr.strip():
            print(f"CLI stderr: {stderr.strip()}", file=sys.stderr)
        print(f"GATE_RESULT: ERROR (copilot exit={rc})")
        return 2

    verdict = parse_verdict(report)
    if verdict == "SHIP":
        print("GATE_RESULT: PASS (TERMINAL_VERDICT: SHIP)")
        return 0
    if verdict == "BLOCK":
        print("GATE_RESULT: BLOCKED (TERMINAL_VERDICT: BLOCK)")
        return 1

    print("GATE_RESULT: BLOCKED (missing or malformed TERMINAL_VERDICT line)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
