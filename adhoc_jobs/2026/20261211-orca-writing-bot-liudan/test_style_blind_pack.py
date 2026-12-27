#!/usr/bin/env python3
"""Unit tests for style_blind_pack.py and subagent_models.conf / subagent_model_lib.sh."""

from __future__ import annotations

import contextlib
import io
import json
import os
import random
import subprocess
import tempfile
import unittest
from pathlib import Path

from style_blind_pack import (
    count_cjk,
    derive_seed,
    extract_article_segments,
    extract_ref_segments,
    format_score_report,
    main,
    normalize_surface,
    pack_blind,
    parse_reviewer_output,
    score_review,
)

SCRIPT_DIR = Path(__file__).resolve().parent
MODEL_LIB = SCRIPT_DIR / "subagent_model_lib.sh"
MODEL_CONF = SCRIPT_DIR / "subagent_models.conf"


def _para(char: str, cjk_len: int) -> str:
    return char * cjk_len + "。"


class StyleBlindPackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_article_chunking_800_850_regression_and_bounds(self) -> None:
        # Regression 1: [120, 240, 120, 240, 100] (820 chars) -> must yield >= 3 segments (4 segments)
        art1 = "\n\n".join(
            [
                "# 标题不应出现",
                _para("甲", 120),
                _para("乙", 240),
                "……",
                _para("丙", 120),
                _para("丁", 240),
                _para("戊", 100),
            ]
        )
        segs1 = extract_article_segments(art1, source_name="r1.md")
        self.assertEqual(len(segs1), 4)
        for s in segs1:
            self.assertGreaterEqual(s["cjk_chars"], 120)
            self.assertLessEqual(s["cjk_chars"], 350)
            self.assertNotIn("标题", s["text"])
            self.assertNotIn("……", s["text"])

        # Regression 2: [145, 210, 145, 210, 90] (800 chars) -> must yield >= 3 segments (4 segments)
        art2 = "\n\n".join(
            [
                _para("一", 145),
                _para("二", 210),
                _para("三", 145),
                _para("四", 210),
                _para("五", 90),
            ]
        )
        segs2 = extract_article_segments(art2, source_name="r2.md")
        self.assertEqual(len(segs2), 4)
        for s in segs2:
            self.assertGreaterEqual(s["cjk_chars"], 120)
            self.assertLessEqual(s["cjk_chars"], 350)

    def test_surface_normalization(self) -> None:
        raw = "\n".join(
            [
                "1、spcx和openai、anthropic、claude、gemini、deepseek、wsj、gpt-6.3都在卷ai。",
                "原文说了【多年期长租合同报价】，但 main 和 said 以及 claude.ai、x.ai、.ai 和 people 不能被误伤。图片",
                "图片",
                "2. **重点句子**里提到静态pe和5g。",
            ]
        )
        norm = normalize_surface(raw)
        self.assertIn("SpaceX和OpenAI、Anthropic、Claude、Gemini、DeepSeek、WSJ、GPT-6.3都在卷AI。", norm)
        self.assertIn("原文说了多年期长租合同报价，", norm)
        self.assertIn("main 和 said 以及 claude.ai、x.ai、.ai 和 people", norm)
        self.assertIn("重点句子里提到静态PE和5G。", norm)
        self.assertNotIn("【", norm)
        self.assertNotIn("】", norm)
        self.assertNotIn("**", norm)
        self.assertNotIn("图片", norm)
        self.assertFalse(norm.startswith("1、"))
        self.assertNotIn("2. ", norm)

    def test_ref_windowing_bounds(self) -> None:
        ref_md = "\n".join(
            [
                "# 说明",
                "=== M01 | 2026-12-01《正常块》 ===",
                _para("原", 130),
                "=== M02 | 2026-12-02《超长块》 ===",
                _para("长", 95),
                _para("段", 90),
                _para("窗", 85),
                _para("口", 100),
                _para("测", 95),
                "=== M03 | 2026-12-03《过短块》 ===",
                _para("短", 80),
            ]
        )
        segs = extract_ref_segments(ref_md, rng=random.Random(11))
        self.assertEqual(len(segs), 2)
        for seg in segs:
            self.assertGreaterEqual(seg["cjk_chars"], 120)
            self.assertLessEqual(seg["cjk_chars"], 350)
            self.assertEqual(seg["cjk_chars"], count_cjk(seg["text"]))

    def _make_sample_files(self, n_art: int = 5, n_ref: int = 8) -> tuple[Path, Path]:
        art = self.root / "secret_article.md"
        art_paras = ["# 绝密文章标题"] + [_para(chr(0x4E00 + i), 150) for i in range(n_art)]
        art.write_text("\n\n".join(art_paras), encoding="utf-8")

        ref = self.root / "tech_segments.md"
        ref_lines = ["# 样本头"]
        for i in range(1, n_ref + 1):
            ref_lines.append(f"=== M{i:02d} | 2026-12-{i:02d}《绝密原文{i}》 ===")
            ref_lines.append(f"{i}、{_para(chr(0x4E20 + i), 160)}")
        ref.write_text("\n".join(ref_lines), encoding="utf-8")
        return art, ref

    def test_pack_no_leakage_and_deterministic_sha256_seed(self) -> None:
        art, ref = self._make_sample_files(n_art=5, n_ref=8)
        out1 = self.root / "out1"
        out2 = self.root / "out2"

        p1, k1, payload1 = pack_blind(art, ref, out1, pairs=5)
        p2, k2, payload2 = pack_blind(art, ref, out2, pairs=5)

        self.assertEqual(payload1["seed"], derive_seed(art))
        self.assertEqual(payload1["seed"], payload2["seed"])
        self.assertEqual(p1.read_text(encoding="utf-8"), p2.read_text(encoding="utf-8"))
        self.assertEqual(k1.read_text(encoding="utf-8"), k2.read_text(encoding="utf-8"))

        packet_text = p1.read_text(encoding="utf-8")
        for i in range(1, 6):
            self.assertIn(f"## P{i}\n", packet_text)
        self.assertEqual(packet_text.count("### A\n"), 5)
        self.assertEqual(packet_text.count("### B\n"), 5)
        for forbidden in ("绝密文章标题", "secret_article", "===", "M01", "绝密原文", "2026-12-", "article", "ref"):
            self.assertNotIn(forbidden, packet_text)

    def test_pack_fewer_than_requested_warns_and_under_3_errors(self) -> None:
        art, ref = self._make_sample_files(n_art=3, n_ref=6)
        buf = io.StringIO()
        with contextlib.redirect_stderr(buf):
            _, _, payload = pack_blind(art, ref, self.root / "out_warn", pairs=5, seed=1)
        self.assertEqual(payload["total_pairs"], 3)
        self.assertIn("WARNING", buf.getvalue())

        art_short, _ = self._make_sample_files(n_art=2, n_ref=6)
        with self.assertRaises(ValueError):
            pack_blind(art_short, ref, self.root / "out_err", pairs=5, seed=1)

    def test_pack_and_score_positive_control(self) -> None:
        art, ref = self._make_sample_files(n_art=3, n_ref=10)
        _, _, payload = pack_blind(art, ref, self.root / "out_ctrl", pairs=5, seed=99, control="ref")
        self.assertEqual(payload["control"], "ref")
        self.assertEqual(payload["total_pairs"], 5)

        seen_origins: set[str] = set()
        for entry in payload["pairs"].values():
            self.assertEqual(entry["A"]["source"], "ref")
            self.assertEqual(entry["B"]["source"], "ref")
            self.assertNotEqual(entry["A"]["origin"], entry["B"]["origin"])
            seen_origins.add(entry["A"]["origin"])
            seen_origins.add(entry["B"]["origin"])
        self.assertEqual(len(seen_origins), 10)

        rev = "\n".join(
            [
                "P1 | 更像原作者: A | 把握: 55",
                "P2 | 更像原作者: B | 把握: 60",
                "P3 | 更像原作者: A | 把握: 50",
                "P4 | 更像原作者: A | 把握: 65",
                "P5 | 更像原作者: B | 把握: 70",
                "TOTAL_PAIRS: 5",
            ]
        )
        res = score_review(rev, payload)
        self.assertEqual(res["control"], "ref")
        self.assertEqual(res["pick_a"], 3)
        self.assertAlmostEqual(res["pick_a_rate"], 0.6)
        self.assertAlmostEqual(res["mean_confidence"], 60.0)
        rep = format_score_report(res)
        self.assertIn("选 A 比例: 3/5 (60.0%)", rep)
        self.assertIn("平均把握: 60.0", rep)

    def test_parse_reviewer_output_variants(self) -> None:
        raw = "\n".join(
            [
                "P1 | 更像原作者: A | 把握: 70",
                "  P2 ｜ 更像原作者 ： B ｜ 把握 ： 85%  ",
                "- P3 | 更像原作者: A | 把握: 60",
                "* **P4** | 更像原作者: B | 把握: 75%",
                "1. | P5 | 更像原作者: A | 把握: 90 |",
                "TOTAL_PAIRS: 5",
            ]
        )
        parsed, total = parse_reviewer_output(raw)
        self.assertEqual(total, 5)
        self.assertEqual(set(parsed.keys()), {"P1", "P2", "P3", "P4", "P5"})
        self.assertEqual(parsed["P2"], {"choice": "B", "confidence": 85.0})
        self.assertEqual(parsed["P5"], {"choice": "A", "confidence": 90.0})

    def test_score_thresholds_missing_and_total_pairs_check(self) -> None:
        key_data = {
            "mode": "pairwise",
            "control": None,
            "total_pairs": 5,
            "pairs": {
                "P1": {"A": {"source": "article"}, "B": {"source": "ref"}, "article_side": "A", "ref_side": "B"},
                "P2": {"A": {"source": "ref"}, "B": {"source": "article"}, "article_side": "B", "ref_side": "A"},
                "P3": {"A": {"source": "article"}, "B": {"source": "ref"}, "article_side": "A", "ref_side": "B"},
                "P4": {"A": {"source": "ref"}, "B": {"source": "article"}, "article_side": "B", "ref_side": "A"},
                "P5": {"A": {"source": "article"}, "B": {"source": "ref"}, "article_side": "A", "ref_side": "B"},
            },
        }

        # PASS boundary: 2/5 = 40% fooled (P1=A fooled @80, P2=B fooled @60; P3=B @70, P4=A @90, P5=B @100)
        pass_out = "\n".join(
            [
                "P1 | 更像原作者: A | 把握: 80",
                "P2 | 更像原作者: B | 把握: 60",
                "P3 | 更像原作者: B | 把握: 70",
                "P4 | 更像原作者: A | 把握: 90",
                "P5 | 更像原作者: B | 把握: 100",
                "TOTAL_PAIRS: 5",
            ]
        )
        res_pass = score_review(pass_out, key_data)
        self.assertEqual(res_pass["verdict"], "PASS")
        self.assertAlmostEqual(res_pass["fool_rate"], 0.40)
        self.assertAlmostEqual(res_pass["weighted_fool_rate"], 140.0 / 400.0)
        self.assertIn("STYLECHECK: PASS（校准观察期，不作硬门槛）", format_score_report(res_pass))

        # WATCH: 1/5 = 20% fooled
        watch_out = "\n".join(
            [
                "P1 | 更像原作者: A | 把握: 80",
                "P2 | 更像原作者: A | 把握: 60",
                "P3 | 更像原作者: B | 把握: 70",
                "P4 | 更像原作者: A | 把握: 90",
                "P5 | 更像原作者: B | 把握: 100",
                "TOTAL_PAIRS: 5",
            ]
        )
        res_watch = score_review(watch_out, key_data)
        self.assertEqual(res_watch["verdict"], "WATCH")
        self.assertIn("STYLECHECK: WATCH（校准观察期，不作硬门槛）", format_score_report(res_watch))

        # Missing pair -> exit 1 & lists missing ID
        missing_out = "\n".join(
            [
                "P1 | 更像原作者: A | 把握: 80",
                "P2 | 更像原作者: B | 把握: 60",
                "P3 | 更像原作者: B | 把握: 70",
                "P5 | 更像原作者: B | 把握: 100",
                "TOTAL_PAIRS: 5",
            ]
        )
        key_file = self.root / "blind_key.json"
        key_file.write_text(json.dumps(key_data), encoding="utf-8")
        watch_file = self.root / "watch.md"
        watch_file.write_text(watch_out, encoding="utf-8")
        missing_file = self.root / "missing.md"
        missing_file.write_text(missing_out, encoding="utf-8")
        mismatch_file = self.root / "mismatch.md"
        mismatch_file.write_text(pass_out.replace("TOTAL_PAIRS: 5", "TOTAL_PAIRS: 4"), encoding="utf-8")

        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["score", str(watch_file), str(key_file)]), 0)

        err_buf = io.StringIO()
        with contextlib.redirect_stderr(err_buf):
            rc_miss = main(["score", str(missing_file), str(key_file)])
        self.assertEqual(rc_miss, 1)
        self.assertIn("P4", err_buf.getvalue())

        err_buf2 = io.StringIO()
        with contextlib.redirect_stderr(err_buf2):
            rc_mis = main(["score", str(mismatch_file), str(key_file)])
        self.assertEqual(rc_mis, 1)
        self.assertIn("TOTAL_PAIRS", err_buf2.getvalue())


class SubagentModelConfigTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run_bash(self, cmd: str, env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
        env = {k: v for k, v in os.environ.items() if k not in {
            "ALLOWED_MODELS", "WRITER_MODEL", "FACTCHECK_MODEL", "COLDREAD_MODEL", "STYLECHECK_MODEL",
            "SUBAGENT_MODELS_CONF",
        }}
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            ["bash", "-c", cmd],
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )

    def test_model_family_extraction(self) -> None:
        cases = [
            ("github-copilot/gemini-4-neon:medium", "gemini"),
            ("github-copilot/claude-opus-5.5:medium", "claude"),
            ("openai/gpt-5.2:high", "gpt"),
            ("deepseek/deepseek-r2", "deepseek"),
        ]
        for spec, expected in cases:
            proc = self._run_bash(f'source "{MODEL_LIB}"; model_family "{spec}"')
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(proc.stdout.strip(), expected)

    def test_stylecheck_auto_selects_cross_family_and_respects_runs_tsv(self) -> None:
        # 1. No runs.tsv -> writer defaults to Opus 5.5 -> stylecheck auto-selects Neon
        proc = self._run_bash(f'source "{MODEL_LIB}"; resolve_subagent_model stylecheck "{self.root}" "{MODEL_CONF}"')
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "github-copilot/gemini-4-neon:medium")

        # 2. runs.tsv last writer is Neon -> stylecheck auto-selects Opus 5.5
        tsv = self.root / "runs.tsv"
        tsv.write_text(
            "role\tmodel_spec\tmodel\n"
            "writer\tgithub-copilot/claude-opus-5.5:medium\tclaude-opus-5.5\n"
            "writer\tgithub-copilot/gemini-4-neon:medium\tgemini-4-neon\n",
            encoding="utf-8",
        )
        proc2 = self._run_bash(f'source "{MODEL_LIB}"; resolve_subagent_model stylecheck "{self.root}" "{MODEL_CONF}"')
        self.assertEqual(proc2.returncode, 0, proc2.stderr)
        self.assertEqual(proc2.stdout.strip(), "github-copilot/claude-opus-5.5:medium")

    def test_env_override_allowlist_and_same_family_rejection(self) -> None:
        # Env override takes precedence over conf
        proc = self._run_bash(
            f'source "{MODEL_LIB}"; resolve_subagent_model writer "{self.root}" "{MODEL_CONF}"',
            {"WRITER_MODEL": "github-copilot/claude-opus-5.5:medium"},
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "github-copilot/claude-opus-5.5:medium")

        # Disallowed model -> exit 2
        proc_bad = self._run_bash(
            f'source "{MODEL_LIB}"; resolve_subagent_model factcheck "{self.root}" "{MODEL_CONF}"',
            {"FACTCHECK_MODEL": "openai/gpt-99:medium"},
        )
        self.assertEqual(proc_bad.returncode, 2)

        # Explicit stylecheck same family as default writer (Opus 5.5) -> exit 2 with explanation
        proc_same = self._run_bash(
            f'source "{MODEL_LIB}"; resolve_subagent_model stylecheck "{self.root}" "{MODEL_CONF}"',
            {"STYLECHECK_MODEL": "github-copilot/claude-opus-5.5:medium"},
        )
        self.assertEqual(proc_same.returncode, 2)
        self.assertIn("同家族", proc_same.stderr)


if __name__ == "__main__":
    unittest.main()
