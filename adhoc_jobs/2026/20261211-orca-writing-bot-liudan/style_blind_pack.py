#!/usr/bin/env python3
"""Pairwise style-fidelity blind evaluation packer & scorer.

Subcommands:
  pack  <article.md> <tech_segments.md> --out-dir DIR [--pairs 5] [--seed N] [--control ref]
  score <reviewer_output.md> <blind_key.json>

Standard library only (no third-party dependencies).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import re
import sys
from pathlib import Path
from typing import Any

CJK_RE = re.compile(r"[\u4e00-\u9fff]")
HEADING_RE = re.compile(r"^#{1,6}\s+")
REF_HEADER_RE = re.compile(r"^===\s*(M\d+)\s*\|\s*(.+?)\s*===\s*$")
LIST_PREFIX_RE = re.compile(r"^\s*\d{1,2}\s*[、.．]\s*")
TRAILING_IMG_RE = re.compile(r"(?<=[。！？!?])\s*图片\s*$")
BOLD_RE = re.compile(r"\*\*([^*\n]+)\*\*")

BRAND_RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"(?<![A-Za-z0-9.])ai(?![A-Za-z0-9])", re.IGNORECASE), "AI"),
    (re.compile(r"(?<![A-Za-z0-9.])openai(?![A-Za-z0-9.])", re.IGNORECASE), "OpenAI"),
    (re.compile(r"(?<![A-Za-z0-9.])anthropic(?![A-Za-z0-9.])", re.IGNORECASE), "Anthropic"),
    (re.compile(r"(?<![A-Za-z0-9.])claude(?![A-Za-z0-9.])", re.IGNORECASE), "Claude"),
    (re.compile(r"(?<![A-Za-z0-9.])gemini(?![A-Za-z0-9.])", re.IGNORECASE), "Gemini"),
    (re.compile(r"(?<![A-Za-z0-9.])deepseek(?![A-Za-z0-9.])", re.IGNORECASE), "DeepSeek"),
    (re.compile(r"(?<![A-Za-z0-9.])spcx(?![A-Za-z0-9.])", re.IGNORECASE), "SpaceX"),
    (re.compile(r"(?<![A-Za-z0-9.])spacex(?![A-Za-z0-9.])", re.IGNORECASE), "SpaceX"),
    (re.compile(r"(?<![A-Za-z0-9.])wsj(?![A-Za-z0-9.])", re.IGNORECASE), "WSJ"),
    (re.compile(r"(?<![A-Za-z0-9.])gpt(?![A-Za-z0-9])", re.IGNORECASE), "GPT"),
    (re.compile(r"(?<![A-Za-z0-9.])meta(?![A-Za-z0-9.])", re.IGNORECASE), "Meta"),
    (re.compile(r"(?<![A-Za-z0-9.])grok(?![A-Za-z0-9.])", re.IGNORECASE), "Grok"),
    (re.compile(r"(?<![A-Za-z0-9.])minimax(?![A-Za-z0-9.])", re.IGNORECASE), "MiniMax"),
    (re.compile(r"(?<![A-Za-z0-9.])pe(?![A-Za-z0-9.])", re.IGNORECASE), "PE"),
    (re.compile(r"(?<![A-Za-z0-9.])5g(?![A-Za-z0-9.])", re.IGNORECASE), "5G"),
]

PAIR_LINE_RE = re.compile(
    r"^\s*(?:(?:[-*]|\d+[.、])\s*)?(?:[|｜]\s*)?"
    r"[`*]*(P\d+)[`*]*"
    r"\s*[|｜]\s*"
    r"[`*]*更像原作者[`*]*\s*[:：]\s*[`*]*(A|B)[`*]*"
    r"\s*[|｜]\s*"
    r"[`*]*把握[`*]*\s*[:：]\s*[`*]*(\d+(?:\.\d+)?)\s*%?[`*]*"
    r"(?:\s*[|｜])?\s*$",
    re.IGNORECASE,
)
TOTAL_PAIRS_RE = re.compile(
    r"^\s*(?:[-*]\s*)?[`*]*TOTAL_PAIRS[`*]*\s*[:：]\s*[`*]*(\d+)[`*]*\s*$",
    re.IGNORECASE | re.MULTILINE,
)

MIN_CJK = 120
MAX_CJK = 350
MIN_PAIRS = 3
PASS_FOOL_RATE = 0.40


def count_cjk(text: str) -> int:
    return len(CJK_RE.findall(text))


def pair_sort_key(pid: str) -> tuple[int, str]:
    m = re.match(r"^P(\d+)$", pid, re.IGNORECASE)
    return (int(m.group(1)), pid) if m else (10**9, pid)


def derive_seed(article_path: Path) -> int:
    digest = hashlib.sha256(article_path.read_bytes()).hexdigest()
    return int(digest[:16], 16)


def normalize_surface(text: str) -> str:
    """Normalize surface formatting on both article and reference segments."""
    out_lines: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line == "图片":
            continue
        line = TRAILING_IMG_RE.sub("", line)
        line = LIST_PREFIX_RE.sub("", line)
        line = line.replace("【", "").replace("】", "")
        line = BOLD_RE.sub(r"\1", line)
        for pat, repl in BRAND_RULES:
            line = pat.sub(repl, line)
        line = line.strip()
        if line and line != "图片":
            out_lines.append(line)
    return "\n\n".join(out_lines)


def extract_article_segments(
    text: str,
    *,
    source_name: str = "article.md",
    min_cjk: int = MIN_CJK,
    max_cjk: int = MAX_CJK,
) -> list[dict[str, Any]]:
    """Split article markdown into maximum paragraph-boundary segments within [min_cjk, max_cjk]."""
    paragraphs: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or HEADING_RE.match(line) or line == "……":
            continue
        norm = normalize_surface(line)
        if norm:
            paragraphs.append(norm)

    n = len(paragraphs)
    if n == 0:
        return []

    p_lens = [count_cjk(p) for p in paragraphs]
    prefix = [0] * (n + 1)
    for i, ln in enumerate(p_lens):
        prefix[i + 1] = prefix[i] + ln

    # DP maximizing (num_chunks, total_covered_cjk) over non-overlapping paragraph ranges.
    dp: list[tuple[int, int]] = [(0, 0)] * (n + 1)
    choice: list[tuple[int, bool]] = [(-1, False)] * (n + 1)

    for i in range(1, n + 1):
        # Option 1: skip paragraph i-1
        best = dp[i - 1]
        best_choice = (i - 1, False)
        # Option 2: form a valid segment [j, i)
        for j in range(i - 1, -1, -1):
            seg_len = prefix[i] - prefix[j]
            if seg_len > max_cjk:
                break
            if seg_len >= min_cjk:
                cand = (dp[j][0] + 1, dp[j][1] + seg_len)
                if cand > best:
                    best = cand
                    best_choice = (j, True)
        dp[i] = best
        choice[i] = best_choice

    ranges: list[tuple[int, int]] = []
    cur = n
    while cur > 0:
        prev, taken = choice[cur]
        if taken:
            ranges.append((prev, cur))
        cur = prev
    ranges.reverse()

    results: list[dict[str, Any]] = []
    for start, end in ranges:
        seg_text = "\n\n".join(paragraphs[start:end])
        seg_len = prefix[end] - prefix[start]
        para_tag = f"para {start + 1}" if end - start == 1 else f"paras {start + 1}-{end}"
        results.append(
            {
                "source": "article",
                "origin": f"{source_name} ({para_tag})",
                "text": seg_text,
                "cjk_chars": seg_len,
            }
        )
    return results


def parse_ref_blocks(text: str) -> list[dict[str, Any]]:
    """Parse `=== M<id> | <meta> ===` blocks from tech_segments.md."""
    blocks: list[dict[str, Any]] = []
    cur_id: str | None = None
    cur_meta: str = ""
    cur_lines: list[str] = []

    def flush() -> None:
        if cur_id is None:
            return
        paras: list[str] = []
        for ln in cur_lines:
            norm = normalize_surface(ln)
            if norm:
                paras.append(norm)
        if paras:
            blocks.append(
                {
                    "block_id": cur_id,
                    "meta": cur_meta,
                    "paragraphs": paras,
                }
            )

    for raw_line in text.splitlines():
        m = REF_HEADER_RE.match(raw_line.strip())
        if m:
            flush()
            cur_id = m.group(1)
            cur_meta = m.group(2).strip()
            cur_lines = []
        elif cur_id is not None:
            cur_lines.append(raw_line)

    flush()
    return blocks


def extract_ref_segments(
    text: str,
    *,
    rng: random.Random,
    min_cjk: int = MIN_CJK,
    max_cjk: int = MAX_CJK,
) -> list[dict[str, Any]]:
    """Extract one [min_cjk, max_cjk] segment per eligible reference block."""
    results: list[dict[str, Any]] = []
    for blk in parse_ref_blocks(text):
        paras: list[str] = blk["paragraphs"]
        p_lens = [count_cjk(p) for p in paras]
        total = sum(p_lens)
        origin_base = f"{blk['block_id']} | {blk['meta']}"

        if min_cjk <= total <= max_cjk:
            results.append(
                {
                    "source": "ref",
                    "origin": origin_base,
                    "text": "\n\n".join(paras),
                    "cjk_chars": total,
                }
            )
            continue

        if total > max_cjk:
            windows: list[tuple[int, int, int]] = []
            for i in range(len(paras)):
                acc = 0
                for j in range(i, len(paras)):
                    acc += p_lens[j]
                    if acc > max_cjk:
                        break
                    if acc >= min_cjk:
                        windows.append((i, j + 1, acc))
            if not windows:
                continue
            i, j, w_len = rng.choice(windows)
            para_tag = f"para {i + 1}" if j - i == 1 else f"paras {i + 1}-{j}"
            results.append(
                {
                    "source": "ref",
                    "origin": f"{origin_base} ({para_tag})",
                    "text": "\n\n".join(paras[i:j]),
                    "cjk_chars": w_len,
                }
            )

    return results


def pack_blind(
    article_path: Path,
    ref_path: Path,
    out_dir: Path,
    *,
    pairs: int = 5,
    seed: int | None = None,
    control: str | None = None,
) -> tuple[Path, Path, dict[str, Any]]:
    if pairs < MIN_PAIRS:
        raise ValueError(f"pairs 至少需要 {MIN_PAIRS} 对（当前：{pairs}）")
    if control not in (None, "ref"):
        raise ValueError(f"不支持的 --control 模式：{control}（仅支持 ref）")

    effective_seed = derive_seed(article_path) if seed is None else seed
    rng = random.Random(effective_seed)

    ref_text = ref_path.read_text(encoding="utf-8")
    ref_pool = extract_ref_segments(ref_text, rng=rng)

    pair_items: list[tuple[dict[str, Any], dict[str, Any]]] = []
    warnings: list[str] = []

    if control == "ref":
        max_avail = len(ref_pool) // 2
        actual_pairs = min(pairs, max_avail)
        if actual_pairs < MIN_PAIRS:
            raise ValueError(
                f"正对照参考池可用块不足：至少需要 {MIN_PAIRS * 2} 块（{MIN_PAIRS} 对），实际仅 {len(ref_pool)} 块"
            )
        if actual_pairs < pairs:
            warnings.append(
                f"WARNING: 正对照可用配对不足（请求 {pairs} 对，实际出题 {actual_pairs} 对；ref={len(ref_pool)} 块）"
            )
        sampled = rng.sample(ref_pool, actual_pairs * 2)
        for i in range(actual_pairs):
            pair_items.append((sampled[2 * i], sampled[2 * i + 1]))
    else:
        article_text = article_path.read_text(encoding="utf-8")
        article_pool = extract_article_segments(article_text, source_name=article_path.name)
        actual_pairs = min(pairs, len(article_pool), len(ref_pool))
        if actual_pairs < MIN_PAIRS:
            raise ValueError(
                f"可用配对不足：至少需要 {MIN_PAIRS} 对，实际仅 {actual_pairs} 对"
                f"（article={len(article_pool)}, ref={len(ref_pool)}）"
            )
        if actual_pairs < pairs:
            warnings.append(
                f"WARNING: 可用配对不足（请求 {pairs} 对，实际出题 {actual_pairs} 对；"
                f"article={len(article_pool)}, ref={len(ref_pool)}）"
            )
        art_picked = rng.sample(article_pool, actual_pairs)
        ref_picked = rng.sample(ref_pool, actual_pairs)
        for art_seg, ref_seg in zip(art_picked, ref_picked):
            if rng.choice([True, False]):
                pair_items.append((art_seg, ref_seg))
            else:
                pair_items.append((ref_seg, art_seg))

    for w in warnings:
        print(w, file=sys.stderr)

    packet_parts: list[str] = []
    pairs_key: dict[str, dict[str, Any]] = {}
    for idx, (seg_a, seg_b) in enumerate(pair_items, start=1):
        pid = f"P{idx}"
        packet_parts.append(f"## {pid}\n\n### A\n\n{seg_a['text']}\n\n### B\n\n{seg_b['text']}")
        entry: dict[str, Any] = {
            "A": {
                "source": seg_a["source"],
                "origin": seg_a["origin"],
                "cjk_chars": seg_a["cjk_chars"],
            },
            "B": {
                "source": seg_b["source"],
                "origin": seg_b["origin"],
                "cjk_chars": seg_b["cjk_chars"],
            },
        }
        if control != "ref":
            entry["article_side"] = "A" if seg_a["source"] == "article" else "B"
            entry["ref_side"] = "B" if entry["article_side"] == "A" else "A"
        pairs_key[pid] = entry

    out_dir.mkdir(parents=True, exist_ok=True)
    packet_path = out_dir / "blind_packet.md"
    key_path = out_dir / "blind_key.json"

    packet_path.write_text("\n\n".join(packet_parts) + "\n", encoding="utf-8")
    key_payload: dict[str, Any] = {
        "mode": "pairwise",
        "control": control,
        "seed": effective_seed,
        "article_file": article_path.name,
        "ref_file": ref_path.name,
        "total_pairs": len(pairs_key),
        "pairs": pairs_key,
    }
    key_path.write_text(
        json.dumps(key_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return packet_path, key_path, key_payload


def parse_reviewer_output(text: str) -> tuple[dict[str, dict[str, Any]], int | None]:
    """Parse pairwise reviewer output lines and TOTAL_PAIRS."""
    parsed: dict[str, dict[str, Any]] = {}
    for line in text.splitlines():
        m = PAIR_LINE_RE.match(line)
        if not m:
            continue
        pid = m.group(1).upper()
        choice = m.group(2).upper()
        confidence = float(m.group(3))
        parsed[pid] = {
            "choice": choice,
            "confidence": confidence,
        }

    total_matches = TOTAL_PAIRS_RE.findall(text)
    total_pairs = int(total_matches[-1]) if total_matches else None
    return parsed, total_pairs


def score_review(
    reviewer_text: str,
    key_data: dict[str, Any],
) -> dict[str, Any]:
    pairs_raw = key_data.get("pairs")
    if not isinstance(pairs_raw, dict) or not pairs_raw:
        raise ValueError("blind_key.json 中没有有效配对记录（pairs）")

    pairs_key = {k.upper(): v for k, v in pairs_raw.items()}
    key_pids = sorted(pairs_key.keys(), key=pair_sort_key)
    expected_total = len(key_pids)
    control = key_data.get("control")

    parsed, reported_total = parse_reviewer_output(reviewer_text)
    if not parsed:
        raise ValueError("未能从评审输出中解析出任何有效配对行")

    missing = [pid for pid in key_pids if pid not in parsed]
    if missing:
        raise ValueError(f"评审漏评配对：{', '.join(missing)}")

    if reported_total is None:
        raise ValueError(f"缺少 TOTAL_PAIRS 行（期望 {expected_total}）")
    if reported_total != expected_total:
        raise ValueError(f"TOTAL_PAIRS 不一致：评审输出 {reported_total}，key 为 {expected_total}")

    confidences = [parsed[pid]["confidence"] for pid in key_pids]
    mean_confidence = sum(confidences) / expected_total

    if control == "ref":
        pick_a = sum(1 for pid in key_pids if parsed[pid]["choice"] == "A")
        pick_a_rate = pick_a / expected_total
        return {
            "control": "ref",
            "total_pairs": expected_total,
            "pick_a": pick_a,
            "pick_a_rate": pick_a_rate,
            "mean_confidence": mean_confidence,
            "verdict": "CONTROL_BASELINE",
        }

    fooled = 0
    weighted_fooled_num = 0.0
    weighted_den = 0.0
    for pid in key_pids:
        entry = pairs_key[pid]
        art_side = entry.get("article_side")
        if art_side not in ("A", "B"):
            art_side = "A" if entry["A"]["source"] == "article" else "B"
        rec = parsed[pid]
        conf = rec["confidence"]
        weighted_den += conf
        if rec["choice"] == art_side:
            fooled += 1
            weighted_fooled_num += conf

    fool_rate = fooled / expected_total
    weighted_fool_rate = (weighted_fooled_num / weighted_den) if weighted_den > 0 else 0.0
    passed = fool_rate >= PASS_FOOL_RATE

    return {
        "control": None,
        "total_pairs": expected_total,
        "fooled": fooled,
        "fool_rate": fool_rate,
        "weighted_fool_rate": weighted_fool_rate,
        "mean_confidence": mean_confidence,
        "verdict": "PASS" if passed else "WATCH",
    }


def format_score_report(result: dict[str, Any]) -> str:
    if result.get("control") == "ref":
        lines = [
            "模式: 正对照（ref vs ref 基线）",
            f"选 A 比例: {result['pick_a']}/{result['total_pairs']} ({result['pick_a_rate'] * 100:.1f}%)",
            f"平均把握: {result['mean_confidence']:.1f}",
            "STYLECHECK: CONTROL_BASELINE（校准观察期，不作硬门槛）",
        ]
        return "\n".join(lines)

    lines = [
        f"骗过率（成稿段判为原作者）: {result['fooled']}/{result['total_pairs']} ({result['fool_rate'] * 100:.1f}%)",
        f"把握加权骗过率: {result['weighted_fool_rate'] * 100:.1f}%",
        f"平均把握: {result['mean_confidence']:.1f}",
        f"STYLECHECK: {result['verdict']}（校准观察期，不作硬门槛）",
    ]
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Pairwise style-fidelity blind evaluation pack & score tool")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pack = sub.add_parser("pack", help="Pack pairwise blind packet from article and tech_segments")
    p_pack.add_argument("article", type=Path, help="Path to article markdown")
    p_pack.add_argument("tech_segments", type=Path, help="Path to tech_segments markdown")
    p_pack.add_argument("--out-dir", type=Path, required=True, help="Output directory")
    p_pack.add_argument("--pairs", type=int, default=5, help="Number of pairs (default: 5)")
    p_pack.add_argument("--seed", type=int, default=None, help="Random seed (default: sha256 of article)")
    p_pack.add_argument("--control", choices=["ref"], default=None, help="Positive control mode: ref vs ref")

    p_score = sub.add_parser("score", help="Score pairwise reviewer output against blind_key.json")
    p_score.add_argument("reviewer_output", type=Path, help="Path to reviewer output markdown")
    p_score.add_argument("blind_key", type=Path, help="Path to blind_key.json")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.cmd == "pack":
        try:
            packet_path, key_path, payload = pack_blind(
                args.article,
                args.tech_segments,
                args.out_dir,
                pairs=args.pairs,
                seed=args.seed,
                control=args.control,
            )
        except (OSError, ValueError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        print(f"Packed {payload['total_pairs']} pairs -> {packet_path} & {key_path}")
        return 0

    if args.cmd == "score":
        try:
            reviewer_text = args.reviewer_output.read_text(encoding="utf-8")
            key_data = json.loads(args.blind_key.read_text(encoding="utf-8"))
            result = score_review(reviewer_text, key_data)
        except (OSError, json.JSONDecodeError, ValueError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        print(format_score_report(result))
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
