#!/usr/bin/env python3
"""Unit tests for gate2_density.py."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from gate2_density import evaluate_reports, parse_report


class Gate2DensityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.article = self.root / "article.md"
        self.article.write_text("# 标题\n\n" + ("测试正文内容句子。" * 250) + "\n", encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _write_report(self, name: str, body: str) -> Path:
        p = self.root / name
        p.write_text(body, encoding="utf-8")
        return p

    def test_parse_report_variants(self) -> None:
        self.assertEqual(parse_report("分析略\nREREAD_COUNT: 4\nTERMINAL_VERDICT: SHIP\n"), (4, "SHIP"))
        self.assertEqual(
            parse_report("分析略\n**REREAD_COUNT**：7\n`TERMINAL_VERDICT`: BLOCK（口吻像汇报）\n"),
            (7, "BLOCK"),
        )

    def test_single_pass_and_block(self) -> None:
        r_ok = self._write_report("r1.md", "ok\nREREAD_COUNT: 5\nTERMINAL_VERDICT: SHIP\n")
        rc, payload = evaluate_reports(self.article, [r_ok], max_per_1000=3.0, single=True)
        self.assertEqual(rc, 0)
        self.assertTrue(payload["passed"])

        rc2, payload2 = evaluate_reports(self.article, [r_ok], max_per_1000=3.0, single=False)
        self.assertEqual(rc2, 1)
        self.assertFalse(payload2["passed"])

        r_high = self._write_report("r_high.md", "ok\nREREAD_COUNT: 8\nTERMINAL_VERDICT: SHIP\n")
        rc3, payload3 = evaluate_reports(self.article, [r_high], max_per_1000=3.0, single=True)
        self.assertEqual(rc3, 1)
        self.assertFalse(payload3["passed"])

    def test_two_round_stability(self) -> None:
        r1 = self._write_report("r1.md", "REREAD_COUNT: 5\nTERMINAL_VERDICT: SHIP\n")
        r2 = self._write_report("r2.md", "REREAD_COUNT: 4\nTERMINAL_VERDICT: SHIP\n")
        rc, payload = evaluate_reports(self.article, [r1, r2], max_per_1000=3.0, single=False)
        self.assertEqual(rc, 0)
        self.assertTrue(payload["passed"])

        r_block = self._write_report("r_block.md", "REREAD_COUNT: 2\nTERMINAL_VERDICT: BLOCK（逻辑断点）\n")
        rc_b, _ = evaluate_reports(self.article, [r1, r_block], max_per_1000=3.0, single=False)
        self.assertEqual(rc_b, 1)


if __name__ == "__main__":
    unittest.main()
