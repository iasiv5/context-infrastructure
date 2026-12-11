#!/usr/bin/env python3
"""Gate 2 mechanical cold-read density & stability checker for Linux degraded pipeline.

Parses one or more raw cold-read report files (from fresh-context sub-agent runs),
computes reread density per 1,000 CJK characters using writing_skill.scanner.scan_path,
and enforces TERMINAL_VERDICT: SHIP + density <= threshold + 2-round stability.

Exit codes:
  0  GATE2_RESULT: PASS
  1  GATE2_RESULT: BLOCKED
  2  Input / environment error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
WRITING_SKILL_SRC = REPO_ROOT / "external_skills" / "writing-skill" / "src"

REREAD_RE = re.compile(
    r"^\s*[*`]*REREAD_COUNT[*`]*\s*[:：]\s*[*`]*(\d+)[*`]*\b",
    re.IGNORECASE | re.MULTILINE,
)
VERDICT_RE = re.compile(
    r"^\s*[*`]*TERMINAL_VERDICT[*`]*\s*[:：]\s*[*`]*(SHIP|BLOCK)\b",
    re.IGNORECASE | re.MULTILINE,
)


def count_cjk_chars(article_path: Path) -> int:
    if not WRITING_SKILL_SRC.is_dir():
        raise RuntimeError(
            f"writing-skill overlay not found at {WRITING_SKILL_SRC}; "
            "run `python3 tools/install_overlays.py` first."
        )
    if str(WRITING_SKILL_SRC) not in sys.path:
        sys.path.insert(0, str(WRITING_SKILL_SRC))
    from writing_skill.scanner import scan_path  # type: ignore

    report = scan_path(article_path)
    stats = getattr(report, "stats", None)
    if isinstance(stats, dict) and "cjk_chars" in stats:
        return int(stats["cjk_chars"])
    raise RuntimeError(f"Unable to read cjk_chars from scan_path({article_path})")


def parse_report(report_text: str) -> tuple[int | None, str | None]:
    reread_matches = REREAD_RE.findall(report_text)
    verdict_matches = VERDICT_RE.findall(report_text)
    reread_count = int(reread_matches[-1]) if reread_matches else None
    verdict = verdict_matches[-1].upper() if verdict_matches else None
    return reread_count, verdict


def evaluate_reports(
    article_path: Path,
    report_paths: list[Path],
    *,
    max_per_1000: float,
    single: bool,
) -> tuple[int, dict[str, Any]]:
    cjk_chars = count_cjk_chars(article_path)
    if cjk_chars <= 0:
        raise ValueError(f"Article has 0 CJK characters: {article_path}")

    rounds: list[dict[str, Any]] = []
    reasons: list[str] = []

    if not single and len(report_paths) < 2:
        reasons.append(
            f"requires >= 2 consecutive cold-read reports for stability (got {len(report_paths)}; pass --single to check one round)"
        )

    for rp in report_paths:
        text = rp.read_text(encoding="utf-8")
        reread_count, verdict = parse_report(text)
        density = (
            round(reread_count * 1000.0 / cjk_chars, 2)
            if reread_count is not None
            else None
        )
        round_ok = True
        round_reasons: list[str] = []

        if reread_count is None:
            round_ok = False
            round_reasons.append("missing REREAD_COUNT")
        if verdict is None:
            round_ok = False
            round_reasons.append("missing TERMINAL_VERDICT")
        elif verdict != "SHIP":
            round_ok = False
            round_reasons.append(f"verdict={verdict}")
        if density is not None and density > max_per_1000:
            round_ok = False
            round_reasons.append(
                f"density {density:.2f}/千字 > threshold {max_per_1000:.2f}/千字"
            )

        if not round_ok:
            reasons.append(f"{rp.name}: " + "; ".join(round_reasons))

        rounds.append(
            {
                "report": str(rp),
                "reread_count": reread_count,
                "verdict": verdict,
                "density_per_1000": density,
                "passed": round_ok,
                "reasons": round_reasons,
            }
        )

    passed = len(reasons) == 0
    payload: dict[str, Any] = {
        "article": str(article_path),
        "cjk_chars": cjk_chars,
        "max_per_1000": max_per_1000,
        "single_mode": single,
        "rounds": rounds,
        "passed": passed,
        "reasons": reasons,
    }
    return (0 if passed else 1), payload


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Gate 2 mechanical cold-read density & 2-round stability verifier"
    )
    p.add_argument("article", type=Path, help="Path to the canonical Markdown article")
    p.add_argument(
        "reports",
        type=Path,
        nargs="+",
        help="One or more raw cold-read report files (pass 2+ for stability gate)",
    )
    p.add_argument(
        "--max-per-1000",
        type=float,
        default=3.0,
        help="Maximum allowed reread points per 1,000 CJK chars (default: 3.0 for Linux degraded contract; use 1.0 for strict)",
    )
    p.add_argument(
        "--single",
        action="store_true",
        help="Allow checking a single cold-read report (iteration check; does not enforce 2-round stability)",
    )
    p.add_argument("--json", action="store_true", help="Emit JSON output")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    article_path = args.article.resolve()
    if not article_path.is_file():
        print(f"ERROR: article file not found: {article_path}", file=sys.stderr)
        return 2

    report_paths: list[Path] = []
    for rp in args.reports:
        resolved = rp.resolve()
        if not resolved.is_file():
            print(f"ERROR: cold-read report not found: {resolved}", file=sys.stderr)
            return 2
        report_paths.append(resolved)

    try:
        rc, payload = evaluate_reports(
            article_path,
            report_paths,
            max_per_1000=args.max_per_1000,
            single=args.single,
        )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return rc

    print(
        f"=== GATE 2 DENSITY CHECK (cjk_chars={payload['cjk_chars']}, "
        f"threshold={payload['max_per_1000']:.2f}/千字, "
        f"mode={'single' if payload['single_mode'] else '2-round-stable'}) ==="
    )
    print(f"Article: {payload['article']}")
    for idx, r in enumerate(payload["rounds"], 1):
        dens = (
            f"{r['density_per_1000']:.2f}/千字"
            if r["density_per_1000"] is not None
            else "N/A"
        )
        status = "PASS" if r["passed"] else f"FAIL ({'; '.join(r['reasons'])})"
        print(
            f"  Round {idx} [{Path(r['report']).name}]: "
            f"REREAD_COUNT={r['reread_count']} | density={dens} | "
            f"TERMINAL_VERDICT={r['verdict']} -> {status}"
        )

    if payload["passed"]:
        print("GATE2_RESULT: PASS")
    else:
        print("GATE2_RESULT: BLOCKED (" + " | ".join(payload["reasons"]) + ")")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
