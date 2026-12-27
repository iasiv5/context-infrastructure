#!/usr/bin/env python3
"""Unit tests for md2orca_visual.py and fetch_clean.py (pure local, no network)."""

from __future__ import annotations

import io
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import fetch_clean
import md2orca_visual


class Md2OrcaVisualTests(unittest.TestCase):
    def test_render_orca_html_syntax_and_orca_contract(self) -> None:
        md = (
            "# 标题里的 <script>alert(1)</script>\n\n"
            "第一段包含**加粗重点**、*斜体*和`inline_code`。\n\n"
            "- 第一条要点\n"
            "- 第二条带**加粗**\n\n"
            "> 一段引用文字\n\n"
            "……\n\n"
            "1. 碎片正文。\n"
        )
        out = md2orca_visual.render_orca_html(md, meta="档位 1 · 2026-12-27")

        # HTML escaping & Markdown rendering
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", out)
        self.assertNotIn("<script>alert(1)</script>", out)
        self.assertIn("<h1>标题里的 &lt;script&gt;alert(1)&lt;/script&gt;</h1>", out)
        self.assertIn('<div class="article-meta">档位 1 · 2026-12-27</div>', out)
        self.assertIn("<strong>加粗重点</strong>", out)
        self.assertIn("<em>斜体</em>", out)
        self.assertIn("<code>inline_code</code>", out)
        self.assertIn("<ul><li>第一条要点</li><li>第二条带<strong>加粗</strong></li></ul>", out)
        self.assertIn("<blockquote><p>一段引用文字</p></blockquote>", out)
        self.assertIn('<div class="section-sep" aria-hidden="true">……</div>', out)

        # orca-chat-visuals contract: Orca vars + fallbacks, no :root override, no 100vh
        self.assertIn("var(--background, #ffffff)", out)
        self.assertIn("var(--foreground, #171717)", out)
        self.assertNotIn(":root", out)
        self.assertNotIn("100vh", out)

    def test_cli_uses_orca_scratch_env_and_prints_bare_name_and_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            article = tmp_path / "draft_v1.md"
            article.write_text("# 测试标题\n\n一段正文。\n", encoding="utf-8")
            scratch = tmp_path / "scratch"

            buf = io.StringIO()
            with mock.patch.dict(os.environ, {"ORCA_CHAT_SCRATCH_DIR": str(scratch)}):
                with redirect_stdout(buf):
                    rc = md2orca_visual.main([str(article), "--name", "preview-01.html"])

            self.assertEqual(rc, 0)
            output = buf.getvalue()
            self.assertIn("FILE: preview-01.html", output)
            out_file = (scratch / "preview-01.html").resolve()
            self.assertIn(f"PATH: {out_file}", output)
            self.assertTrue(out_file.is_file())
            self.assertIn("<h1>测试标题</h1>", out_file.read_text(encoding="utf-8"))


class FetchCleanTests(unittest.TestCase):
    def test_html_to_clean_text_strips_noise_and_keeps_structure(self) -> None:
        sample_html = """<!doctype html>
        <html>
          <head>
            <title>Test Article &amp; Notes</title>
            <style>body { color: red; }</style>
            <script>console.log("secret_script");</script>
          </head>
          <body>
            <nav><a href="/">Home</a><span>Menu Noise</span></nav>
            <main>
              <h1>Main Heading</h1>
              <p>First paragraph with &ldquo;quotes&rdquo; and   extra   spaces.</p>
              <svg><text>SVG Noise</text></svg>
              <noscript>Enable JS Noise</noscript>
              <ul>
                <li>Item one</li>
                <li>Item two</li>
              </ul>
              <blockquote>Important quote</blockquote>
            </main>
            <footer>Copyright 2026 Footer Noise</footer>
          </body>
        </html>
        """
        cleaned = fetch_clean.html_to_clean_text(sample_html)
        self.assertIn("# Test Article & Notes", cleaned)
        self.assertIn("# Main Heading", cleaned)
        self.assertIn("First paragraph with “quotes” and extra spaces.", cleaned)
        self.assertIn("- Item one", cleaned)
        self.assertIn("- Item two", cleaned)
        self.assertIn("> Important quote", cleaned)

        for noise in (
            "secret_script",
            "color: red",
            "Menu Noise",
            "SVG Noise",
            "Enable JS Noise",
            "Footer Noise",
        ):
            self.assertNotIn(noise, cleaned)

    def test_cli_writes_output_file_without_network(self) -> None:
        fake_html = "<html><head><title>Local</title></head><body><p>Hello world</p></body></html>"
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "sub" / "page.md"
            buf = io.StringIO()
            with mock.patch.object(fetch_clean, "fetch_url", return_value=fake_html):
                with redirect_stdout(buf):
                    rc = fetch_clean.main(["https://example.invalid/post", "--out", str(out_path)])

            self.assertEqual(rc, 0)
            self.assertTrue(out_path.is_file())
            text = out_path.read_text(encoding="utf-8")
            self.assertIn("# Local", text)
            self.assertIn("Hello world", text)


if __name__ == "__main__":
    unittest.main()
