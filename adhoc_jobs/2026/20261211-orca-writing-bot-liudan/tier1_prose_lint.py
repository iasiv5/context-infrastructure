#!/usr/bin/env python3
"""Tier 1 (AI Maobidao) Gate 1 prose lint wrapper over upstream writing_skill.

Calls upstream `writing_skill.scanner.scan_text` without modifying any file under
`external_skills/writing-skill/`, then re-classifies findings according to the
Tier 1 calibration rules (O5 exemptions, exact 硬/稳 split, when_clause/bracket_gloss
false-positive fixes, and Tier 1 HARD->REVIEW downgrades).

Usage:
  python3 adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py <article.md>
  python3 adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py <article.md> --json
  python3 adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py <article.md> --fail-on any

Exit codes:
  0  Passed according to --fail-on policy
  1  Blocked according to --fail-on policy
  2  Input / environment error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[3]
WRITING_SKILL_SRC = REPO_ROOT / "external_skills" / "writing-skill" / "src"


def _ensure_upstream_importable() -> None:
    if not WRITING_SKILL_SRC.is_dir():
        raise RuntimeError(
            f"writing-skill overlay not found at {WRITING_SKILL_SRC}; "
            "run `python3 tools/install_overlays.py` first."
        )
    if str(WRITING_SKILL_SRC) not in sys.path:
        sys.path.insert(0, str(WRITING_SKILL_SRC))


# ---------------------------------------------------------------------------
# Tier 1 calibration rules (calibrated on 31 Maobidao originals + 31 AI drafts)
# ---------------------------------------------------------------------------

EXEMPT_CHECKS: dict[str, str] = {
    "char_count": "档位 1 预期豁免（O5）：单题 800–1300 字，夜报 1200–2000 字",
    "h2_count": "档位 1 预期豁免（O5）：上游要求 1–4 个 H2，与档位 1 相反；档位 1 零 H2 由 tier1_h2_forbidden 反向硬拦",
    "embedded_links": "档位 1 预期豁免（O5）：公众号正文不支持外链，来源留 source_contract",
    "repeated_url": "档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查重复挂链",
    "domain_anchor": "档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查域名锚文本",
    "single_sentence_paragraph": "档位 1 预期豁免（O5）：50 字以上逗号长溜单句段预期豁免（≤20 字电报体连排仍禁）",
    "number_density": "档位 1 预期豁免（O5）：原文 90.3% 命中；数字质量改由 §3.8 参照物纪律把关",
    "bei_passive": "档位 1 预期豁免（O5）：原文 90.3% 命中；单个口语「被」放行，连续被动排比仍由 passive_parallelism 硬拦",
}

DOWNGRADE_TO_REVIEW_CHECKS: dict[str, str] = {
    "not_x_but_y": "档位 1 降为 REVIEW：原文 9.7% 自然用于口语纠偏，交主编判断是否为假对立模板",
    "polarity": "档位 1 降为 REVIEW：原文 9.7% 自然直给，交主编判断是否过度剧烈修辞",
}

# 单字「硬」：区分 AI 腔评价/商业黑话（HARD） vs 普通词/技术词/日常口语动词（放行） vs 未分类（REVIEW）
YING_HARD_RE = re.compile(
    r"(?:很|更|最|挺|蛮|够|太|真|超|颇|极|特别|非常|相当|确实|偏)硬"
    r"|硬(?:核|门槛|理由|逻辑|约束|指标|条件|标准|需求|本事|功夫|实力|通货|道理|骨头|仗|招|菜|货|活|底气|支撑|壁垒|护城河|价值|能力|杠杠|杠杆)"
    r"|[打做拼]得硬"
)
YING_SAFE_RE = re.compile(
    r"硬(?:件|盘|编|币|分叉|伤|性|着陆|卧|座|纸|木|水|笔|板|壳|块|度|化|朗|汉|着头皮|气"
    r"|扛|撑|刚|兜|卡|塞|凑|逼|拖|拉|扯|拗|闯|冲|上|来|干|拼|抗|顶|说|要|挤|推|压|磨|熬|挺|吞|吃|啃|碰|撞|切|拆|套|搬|照搬|写|加|改|扣|给|留|接|拿|买|卖|跌|涨|砸|托|扶|护|保|守|锁|绑|灌|喂)"
    r"|(?:生|僵|坚|心|嘴|手|命)硬"
)

# 单字「稳」：区分评价性用法（HARD） vs 普通词/固定动宾（放行） vs 未分类（REVIEW）
WEN_HARD_RE = re.compile(
    r"(?:很|更|最|挺|蛮|够|太|真|超|颇|极|比较|相当|非常|十分|足够|相对|略|偏)稳"
    r"|[做求图走跑打控干写]得?稳"
)
WEN_SAFE_RE = re.compile(
    r"稳(?:定|态|住|市|健|步|妥|固|当|中|居|赚|赢|操)"
    r"|(?:平|企|维|安|沉|站|坐|拿|抓|扶|踩|托)稳"
)

# 6 个非 AI 腔日常/金融实词（主人拍板放行）：不再进 banned_word_review
BANNED_SAFE_WORDS: frozenset[str] = frozenset(
    {
        "算账",
        "账本",
        "撑不住",
        "一地鸡毛",
        "击穿",
        "结构性",
    }
)

# 猫笔刀原文偶现的 5 个轻过渡/强调词：档位 1 降为 REVIEW 交主编按语境判断
BANNED_REVIEW_WORDS: frozenset[str] = frozenset(
    {
        "值得",
        "值得一提",
        "毫无疑问",
        "需要注意的是",
        "这意味着",
    }
)

# 股票/期货/型号代码（如 hk8007、lh2703），上游 bracket_gloss 漏放行
TICKER_CODE_RE = re.compile(r"^[A-Za-z]{1,4}\d{2,6}$")

# 时间名词「当年/当时/当前/当地/当下/当初/当晚/当天/当日/当月」，不是英文 when 翻译腔
DANG_TIME_NOUN_RE = re.compile(r"^当[年时前地下初晚天日月]")

# ---------------------------------------------------------------------------
# Tier 1 新增规则 P1–P8（主人 2026-12-25 拍板全收，全部留在档位 1 包装层）
# ---------------------------------------------------------------------------

# P1: 加粗泛滥（全文 >4 处）或整段独立加粗金句 — HARD
BOLD_SPAN_RE = re.compile(r"\*\*[^*\n]{2,80}\*\*")
STANDALONE_BOLD_SENT_RE = re.compile(r"^\*\*[^*\n]{6,40}[。！？]\*\*$", re.M)
BOLD_MAX_ALLOWED = 4

# P2: 结尾给读者布置作业 — HARD
ENDING_HOMEWORK_RE = re.compile(
    r"下次你|明天不妨|不妨先|先问自己一句|先翻一遍|不妨问问自己"
)

# P3: 过渡总结套话 / 翻译腔转折 / 假熟络（刻意不含原文偶现的「说到底」） — HARD
TRANSITION_CLICHE_RE = re.compile(
    r"说到根上|归根结底|越往这个方向琢磨|终究是过渡|"
    r"比[^，。！？\n]{1,15}更让我留意的是|从更宏观的角度看|"
    r"让我们一起来看看|说到这里你可能会问|你猜怎么着|是不是很意外|必须先泼一盆冷水"
)

# P4: 改写英文帖的转述汇报句 — REVIEW
REPORT_RELAY_RE = re.compile(
    r"他开篇就说|不过他也补了一句|按[^，。！？\n]{1,10}的观察|"
    r"他后面还列了|他最后那句提醒|据[^，。！？\n]{1,10}介绍"
)

# P5: 顾问排比 / 总分总加粗路标 — HARD
ADVISOR_PARALLEL_RE = re.compile(
    r"\*\*(?:先说|再说|最后说|第一|第二|第三|其一|其二|其三)[^*\n]{1,20}\*\*|"
    r"(?:^|[。！？\n])先说结论[：:]"
)

# P7: 自我抬高 & 熟络表演词（(?<!的) 排除「梁杰财的家人们」等正常亲属用法） — HARD
SELF_ELEVATION_AND_SLANG_RE = re.compile(
    r"其实[^，。！？\n]{0,6}前我就(?:主张|说过|提过)|我早就说过|正如我[^，。！？\n]{0,6}前|"
    r"(?<!的)家人们|小伙伴们|听我跟你说|咱们圈里|指挥千军万马|把桌子掀了|忙得飞起"
)

# P8a: 非引语感叹号（先屏蔽引号内直接引语和 > 引用块行） — REVIEW
QUOTE_MASK_RE = re.compile(
    r"“[^”\n]{0,300}”|「[^」\n]{0,300}」|『[^』\n]{0,300}』|\"[^\"\n]{0,300}\""
)
EXCLAMATION_RE = re.compile(r"！")

# P8b: 同源「据XX…」刷屏（同一来源全文 >=2 次，限定句首/标点后以排除「数据」「根据」） — REVIEW
SOURCE_ATTRIB_RE = re.compile(
    r"(?:^|[，。！？；：\n])据([\u4e00-\u9fffA-Za-z0-9]{2,8})(?:报道|统计|整理|介绍|披露|消息|称|说)"
)


@dataclass
class Tier1Hit:
    line: int
    text: str


@dataclass
class Tier1CheckResult:
    id: str
    count: int
    level: str  # "HARD" | "REVIEW" | "WARNING" | "EXEMPT"
    has_finding: bool
    hits: list[Tier1Hit] = field(default_factory=list)
    note: str = ""
    rule: str = ""


@dataclass
class Tier1Report:
    path: str
    stats: dict[str, Any]
    checks: list[Tier1CheckResult]

    @property
    def finding_count(self) -> int:
        return sum(1 for c in self.checks if c.has_finding)

    @property
    def hard_finding_count(self) -> int:
        return sum(1 for c in self.checks if c.has_finding and c.level == "HARD")

    @property
    def review_finding_count(self) -> int:
        return sum(1 for c in self.checks if c.has_finding and c.level in ("REVIEW", "WARNING"))


def _mask_quotes_and_blockquotes(text: str) -> str:
    """Replace blockquote lines (> ...) and quoted spans with spaces, preserving length & newlines."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    for ln in lines:
        if ln.lstrip().startswith(">"):
            out.append(re.sub(r"[^\n]", " ", ln))
        else:
            out.append(ln)
    masked = "".join(out)
    return QUOTE_MASK_RE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), masked)


def _overlaps(pattern: re.Pattern[str], ctx: str, rel_start: int, rel_end: int) -> bool:
    return any(m.start() <= rel_start and m.end() >= rel_end for m in pattern.finditer(ctx))


def scan_text_tier1(text: str, path: str = "<stdin>") -> Tier1Report:
    _ensure_upstream_importable()
    from writing_skill.rules import (  # type: ignore
        BANNED_WORD_RE,
        BRACKET_GLOSS_RE,
        RULES,
        WHEN_CLAUSE_RE,
    )
    from writing_skill.scanner import (  # type: ignore
        _line_of,
        _mask_fenced_code,
        _snippet,
        _strip_front_matter,
        scan_text,
    )

    upstream = scan_text(text, path=path)
    raw = text.replace("\r\n", "\n").replace("\r", "\n")
    body = _strip_front_matter(raw)
    fm_offset = raw[: len(raw) - len(body)].count("\n") if body != raw else 0
    scan = _mask_fenced_code(body)

    def adj(line_in_body: int) -> int:
        return line_in_body + fm_offset

    out_checks: list[Tier1CheckResult] = []
    extra_review_checks: list[Tier1CheckResult] = []

    for c in upstream.checks:
        if c.id in EXEMPT_CHECKS:
            out_checks.append(
                Tier1CheckResult(
                    id=c.id,
                    count=c.count,
                    level="EXEMPT",
                    has_finding=False,
                    hits=[Tier1Hit(h.line, h.text) for h in c.hits],
                    note=EXEMPT_CHECKS[c.id],
                    rule=c.rule,
                )
            )
            continue

        if c.id == "banned_word":
            hard_hits: list[Tier1Hit] = []
            review_hits: list[Tier1Hit] = []
            for m in BANNED_WORD_RE.finditer(scan):
                w = m.group(0)
                lo = max(0, m.start() - 4)
                hi = min(len(scan), m.end() + 5)
                ctx = scan[lo:hi]
                rel_s = m.start() - lo
                rel_e = m.end() - lo
                hit = Tier1Hit(
                    adj(_line_of(scan, m.start())),
                    f"[{w}] {_snippet(scan, m.start(), m.end())}",
                )
                if w == "硬":
                    if _overlaps(YING_HARD_RE, ctx, rel_s, rel_e):
                        hard_hits.append(hit)
                    elif _overlaps(YING_SAFE_RE, ctx, rel_s, rel_e):
                        continue
                    else:
                        review_hits.append(hit)
                elif w == "稳":
                    if _overlaps(WEN_HARD_RE, ctx, rel_s, rel_e):
                        hard_hits.append(hit)
                    elif _overlaps(WEN_SAFE_RE, ctx, rel_s, rel_e):
                        continue
                    else:
                        review_hits.append(hit)
                elif w in BANNED_SAFE_WORDS:
                    continue
                elif w in BANNED_REVIEW_WORDS:
                    review_hits.append(hit)
                else:
                    hard_hits.append(hit)

            out_checks.append(
                Tier1CheckResult(
                    id="banned_word",
                    count=len(hard_hits),
                    level="HARD",
                    has_finding=len(hard_hits) > 0,
                    hits=hard_hits[:40],
                    note="档位 1 精确分级：硬/稳普通词及 6 个日常词放行、评价用法仍 HARD；5 个轻过渡词降入 banned_word_review",
                    rule=c.rule,
                )
            )
            if review_hits:
                extra_review_checks.append(
                    Tier1CheckResult(
                        id="banned_word_review",
                        count=len(review_hits),
                        level="REVIEW",
                        has_finding=True,
                        hits=review_hits[:40],
                        note="档位 1 降级项：未分类单字硬/稳或 5 个轻过渡词（值得/值得一提/毫无疑问/需要注意的是/这意味着），交主编判断",
                        rule="→ 下列命中在猫笔刀原文中偶有出现，请结合语境判断：自然人话可留，空洞套话则删改。",
                    )
                )
            continue

        if c.id == "when_clause":
            hard_hits = []
            review_hits = []
            for m in WHEN_CLAUSE_RE.finditer(scan):
                frag = m.group(0)
                if DANG_TIME_NOUN_RE.match(frag):
                    continue  # 排除 当年/当时/...的时候 假阳性
                hit = Tier1Hit(adj(_line_of(scan, m.start())), _snippet(scan, m.start(), m.end()))
                if frag.startswith("在"):
                    review_hits.append(hit)
                else:
                    hard_hits.append(hit)
            out_checks.append(
                Tier1CheckResult(
                    id="when_clause",
                    count=len(hard_hits),
                    level="HARD",
                    has_finding=len(hard_hits) > 0,
                    hits=hard_hits[:40],
                    note="档位 1 精确化：排除「当年/当时…的时候」假阳性；「在…的时候」降入 when_clause_review",
                    rule=c.rule,
                )
            )
            if review_hits:
                extra_review_checks.append(
                    Tier1CheckResult(
                        id="when_clause_review",
                        count=len(review_hits),
                        level="REVIEW",
                        has_finding=True,
                        hits=review_hits[:40],
                        note="档位 1 降级项：「在……的时候」口语常见，交主编判断是否有翻译腔",
                        rule="→ 下列「在……的时候」是否自然口语？若读着拖沓或像英文 when 直译则改短。",
                    )
                )
            continue

        if c.id == "bracket_gloss":
            hard_hits = []
            for m in BRACKET_GLOSS_RE.finditer(scan):
                frag = m.group(0)
                inner_m = re.search(r"[（(]([^）)]+)[）)]", frag)
                if not inner_m:
                    continue
                inner_t = inner_m.group(1).strip()
                if re.fullmatch(r"\d{2,4}", inner_t):
                    continue
                if re.fullmatch(r"v?\d+(\.\d+)*", inner_t, re.I):
                    continue
                if re.fullmatch(r"[A-Za-z]{2,6}", inner_t):
                    continue
                if re.fullmatch(r"(?:EO|Pub\.?\s*L\.?)\s*[\d\-]+", inner_t, re.I):
                    continue
                if TICKER_CODE_RE.fullmatch(inner_t):
                    continue
                outer = frag[: inner_m.start()].strip()
                if re.fullmatch(r"[A-Za-z][A-Za-z0-9\-.]{1,12}", outer) and re.search(
                    r"[\u4e00-\u9fff]", inner_t
                ):
                    continue
                hard_hits.append(
                    Tier1Hit(adj(_line_of(scan, m.start())), _snippet(scan, m.start(), m.end()))
                )
            out_checks.append(
                Tier1CheckResult(
                    id="bracket_gloss",
                    count=len(hard_hits),
                    level="HARD",
                    has_finding=len(hard_hits) > 0,
                    hits=hard_hits[:40],
                    note="档位 1 白名单补全：放行股票/期货/型号代码（如 hk8007、lh2703）",
                    rule=RULES["bracket_gloss"],
                )
            )
            continue

        if c.id in DOWNGRADE_TO_REVIEW_CHECKS:
            out_checks.append(
                Tier1CheckResult(
                    id=c.id,
                    count=c.count,
                    level="REVIEW",
                    has_finding=c.count > 0,
                    hits=[Tier1Hit(h.line, h.text) for h in c.hits],
                    note=DOWNGRADE_TO_REVIEW_CHECKS[c.id],
                    rule=c.rule,
                )
            )
            continue

        level = "HARD" if c.hard else ("WARNING" if c.id == "number_density" else "REVIEW")
        out_checks.append(
            Tier1CheckResult(
                id=c.id,
                count=c.count,
                level=level,
                has_finding=c.has_finding,
                hits=[Tier1Hit(h.line, h.text) for h in c.hits],
                note=c.note,
                rule=c.rule,
            )
        )

    out_checks.extend(extra_review_checks)

    # -----------------------------------------------------------------------
    # Tier 1 新增规则 P1–P8
    # -----------------------------------------------------------------------

    # P1: bold_overuse (HARD) — 全文加粗 >4 处或出现独立加粗金句
    bold_matches = list(BOLD_SPAN_RE.finditer(scan))
    standalone_bolds = list(STANDALONE_BOLD_SENT_RE.finditer(scan))
    p1_hits: list[Tier1Hit] = []
    if len(bold_matches) > BOLD_MAX_ALLOWED or standalone_bolds:
        seen_pos: set[int] = set()
        for m in standalone_bolds:
            seen_pos.add(m.start())
            p1_hits.append(Tier1Hit(adj(_line_of(scan, m.start())), f"[独立加粗句] {_snippet(scan, m.start(), m.end())}"))
        if len(bold_matches) > BOLD_MAX_ALLOWED:
            for m in bold_matches:
                if m.start() not in seen_pos:
                    p1_hits.append(Tier1Hit(adj(_line_of(scan, m.start())), _snippet(scan, m.start(), m.end())))
    out_checks.append(
        Tier1CheckResult(
            id="bold_overuse",
            count=len(p1_hits),
            level="HARD",
            has_finding=len(p1_hits) > 0,
            hits=p1_hits[:40],
            note=f"档位 1 新增 P1：全文加粗={len(bold_matches)}（上限 {BOLD_MAX_ALLOWED}），独立加粗金句={len(standalone_bolds)}",
            rule="WRITING_VOICE §3之二 / §5：全文段内加粗最多 4 处（允许 2–4 处关键概念词或核心判断句），且不写整段独立加粗金句口号。",
        )
    )

    # P2: ending_homework (HARD) — 结尾给读者布置作业
    p2_matches = list(ENDING_HOMEWORK_RE.finditer(scan))
    out_checks.append(
        Tier1CheckResult(
            id="ending_homework",
            count=len(p2_matches),
            level="HARD",
            has_finding=len(p2_matches) > 0,
            hits=[Tier1Hit(adj(_line_of(scan, m.start())), _snippet(scan, m.start(), m.end())) for m in p2_matches[:40]],
            note="档位 1 新增 P2：禁止号召读者「下次先问自己一句 / 明天不妨先翻一遍」式布置作业",
            rule="WRITING_VOICE §3.11：收尾讲完就停，不用祈使句召唤读者做作业。",
        )
    )

    # P3: transition_cliche (HARD) — 过渡总结套话 / 翻译腔转折 / 假熟络
    p3_matches = list(TRANSITION_CLICHE_RE.finditer(scan))
    out_checks.append(
        Tier1CheckResult(
            id="transition_cliche",
            count=len(p3_matches),
            level="HARD",
            has_finding=len(p3_matches) > 0,
            hits=[Tier1Hit(adj(_line_of(scan, m.start())), _snippet(scan, m.start(), m.end())) for m in p3_matches[:40]],
            note="档位 1 新增 P3：拦截过渡套话、翻译腔转折与假熟络表演",
            rule="WRITING_VOICE §2 / §3.4 / §3之二：不写空转场和假熟络，靠事实和朴素连词推进。",
        )
    )

    # P4: report_relay (REVIEW) — 改写英文帖的转述汇报句
    p4_matches = list(REPORT_RELAY_RE.finditer(scan))
    out_checks.append(
        Tier1CheckResult(
            id="report_relay",
            count=len(p4_matches),
            level="REVIEW",
            has_finding=len(p4_matches) > 0,
            hits=[Tier1Hit(adj(_line_of(scan, m.start())), _snippet(scan, m.start(), m.end())) for m in p4_matches[:40]],
            note="档位 1 新增 P4：改写英文长帖时的转述汇报句，交主编压成直接事实陈述",
            rule="WRITING_VOICE §4.4：禁「他开篇就说 / 按 XX 的观察 / 不过他也补了一句」式汇报，事实直接说。",
        )
    )

    # P5: advisor_parallel (HARD) — 顾问排比 / 总分总加粗路标
    p5_matches = list(ADVISOR_PARALLEL_RE.finditer(scan))
    out_checks.append(
        Tier1CheckResult(
            id="advisor_parallel",
            count=len(p5_matches),
            level="HARD",
            has_finding=len(p5_matches) > 0,
            hits=[Tier1Hit(adj(_line_of(scan, m.start())), _snippet(scan, m.start(), m.end())) for m in p5_matches[:40]],
            note="档位 1 新增 P5：拦截「**先说X** / **再说Y** / 先说结论：」总分总路标",
            rule="WRITING_VOICE §5：不用顾问报告提纲腔和总分总加粗路标。",
        )
    )

    # P6: tier1_h2_forbidden (HARD) — 档位 1 禁止 ## 小标题
    h2_upstream = next((c for c in upstream.checks if c.id == "h2_count"), None)
    h2_hits = [Tier1Hit(h.line, h.text) for h in h2_upstream.hits] if h2_upstream else []
    h2_cnt = h2_upstream.count if h2_upstream else 0
    out_checks.append(
        Tier1CheckResult(
            id="tier1_h2_forbidden",
            count=h2_cnt,
            level="HARD",
            has_finding=h2_cnt > 0,
            hits=h2_hits[:40],
            note="档位 1 新增 P6：档位 1（体裁 A/B）零 H2 小标题，话题切换用单独一行 ……",
            rule="WRITING_VOICE §5：31 篇原文零小标题；删掉 ##，改用自然段或 …… 换气。",
        )
    )

    # P7: self_elevation_and_slang (HARD) — 自我抬高 & 熟络表演词
    p7_matches = list(SELF_ELEVATION_AND_SLANG_RE.finditer(scan))
    out_checks.append(
        Tier1CheckResult(
            id="self_elevation_and_slang",
            count=len(p7_matches),
            level="HARD",
            has_finding=len(p7_matches) > 0,
            hits=[Tier1Hit(adj(_line_of(scan, m.start())), _snippet(scan, m.start(), m.end())) for m in p7_matches[:40]],
            note="档位 1 新增 P7：拦截「其实一年前我就主张」式自我抬高与熟络表演词",
            rule="WRITING_VOICE §2 / §3之二：不抢功劳、不表演熟络，拉近距离靠真实查证与判断。",
        )
    )

    # P8a: exclamation_mark (REVIEW) — 非引语感叹号（排除引号与 > 引用块）
    scan_no_quotes = _mask_quotes_and_blockquotes(scan)
    p8a_matches = list(EXCLAMATION_RE.finditer(scan_no_quotes))
    out_checks.append(
        Tier1CheckResult(
            id="exclamation_mark",
            count=len(p8a_matches),
            level="REVIEW",
            has_finding=len(p8a_matches) > 0,
            hits=[Tier1Hit(adj(_line_of(scan, m.start())), _snippet(scan, m.start(), m.end())) for m in p8a_matches[:40]],
            note="档位 1 新增 P8a：排除引号与 > 引用块内的感叹号；正文感叹号由主编按 §6.6 清除",
            rule="WRITING_VOICE §6.6：克制靠事实反差不靠标点，非直接引语的感叹号一律改句号。",
        )
    )

    # P8b: source_spam (REVIEW) — 同一来源「据XX…」全文重复 >=2 次
    src_occ: dict[str, list[re.Match[str]]] = {}
    for m in SOURCE_ATTRIB_RE.finditer(scan):
        src_occ.setdefault(m.group(1), []).append(m)
    p8b_hits: list[Tier1Hit] = []
    for src, ms in src_occ.items():
        if len(ms) >= 2:
            for m in ms[1:]:
                p8b_hits.append(
                    Tier1Hit(
                        adj(_line_of(scan, m.start())),
                        f"[据{src}×{len(ms)}] {_snippet(scan, m.start(), m.end())}",
                    )
                )
    out_checks.append(
        Tier1CheckResult(
            id="source_spam",
            count=len(p8b_hits),
            level="REVIEW",
            has_finding=len(p8b_hits) > 0,
            hits=p8b_hits[:40],
            note="档位 1 新增 P8b：同一第三方来源「据XX…」全文出现 ≥2 次",
            rule="WRITING_VOICE §3之二 / O1 第 11 项：第三方来源首次交代一次即可，后文不再重复刷屏。",
        )
    )

    stats = dict(upstream.stats)
    stats["upstream_findings"] = upstream.finding_count
    stats["upstream_hard_findings"] = upstream.hard_finding_count
    report = Tier1Report(path=path, stats=stats, checks=out_checks)
    report.stats["findings"] = report.finding_count
    report.stats["hard_findings"] = report.hard_finding_count
    report.stats["review_findings"] = report.review_finding_count
    report.stats["exempt_checks"] = sum(1 for c in out_checks if c.level == "EXEMPT")
    return report


def scan_path_tier1(path: Path) -> Tier1Report:
    return scan_text_tier1(path.read_text(encoding="utf-8"), path=str(path))


def format_text(report: Tier1Report, *, max_hits: int = 15) -> str:
    lines: list[str] = []
    s = report.stats
    lines.append(f"# tier1-prose-lint (AI 猫笔刀): {report.path}")
    lines.append(
        f"cjk_chars={s['cjk_chars']} | prose_paragraphs={s['prose_paragraphs']} | "
        f"h2={s['h2']} | md_links={s['md_links']} | quotes={s['quotes']} | "
        f"numbers_total={s.get('numbers_total', 0)} (≈{s.get('numbers_per_1000_cjk', 0)}/千汉字)"
    )
    lines.append(
        f"tier1_findings={s['findings']} (hard={s['hard_findings']}, review={s['review_findings']}, "
        f"exempt={s['exempt_checks']}) | upstream_hard={s['upstream_hard_findings']}"
    )
    lines.append("")

    findings = [c for c in report.checks if c.has_finding]
    exempt = [c for c in report.checks if c.level == "EXEMPT"]
    info = [c for c in report.checks if not c.has_finding and c.level != "EXEMPT"]

    if findings:
        lines.append("## FINDINGS（需处理）")
        lines.append("")
        for c in findings:
            extra = f" ({c.note})" if c.note else ""
            lines.append(f"### [{c.id}] count={c.count} [{c.level}]{extra}")
            if c.hits:
                lines.append("Locations:")
                for h in c.hits[:max_hits]:
                    lines.append(f"  L{h.line}: {h.text}")
                if c.count > max_hits and len(c.hits) >= max_hits:
                    lines.append(f"  … ({c.count} total)")
            lines.append("Rule / Question:")
            for rl in c.rule.split("\n"):
                lines.append(f"  {rl}")
            lines.append("")
    else:
        lines.append("## FINDINGS")
        lines.append("（无需要处理的 finding）")
        lines.append("")

    lines.append("## EXEMPT（档位 1 预期豁免，O5）")
    lines.append("")
    for c in exempt:
        lines.append(f"- [{c.id}] count={c.count} — {c.note}")
    lines.append("")

    lines.append("## INFO（通过项）")
    lines.append("")
    for c in info:
        extra = f" ({c.note})" if c.note else ""
        lines.append(f"- [{c.id}] count={c.count}{extra}")
    lines.append("")
    return "\n".join(lines) + "\n"


def format_json(report: Tier1Report) -> str:
    payload = {
        "path": report.path,
        "profile": "tier1_ai_maobidao",
        "stats": report.stats,
        "checks": [
            {
                "id": c.id,
                "count": c.count,
                "level": c.level,
                "hard": c.level == "HARD",
                "has_finding": c.has_finding,
                "note": c.note,
                "rule": c.rule,
                "hits": [asdict(h) for h in c.hits],
            }
            for c in report.checks
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2) + "\n"


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="tier1-prose-lint",
        description="Tier 1 (AI Maobidao) prose lint wrapper over upstream writing_skill scanner.",
    )
    p.add_argument("path", type=Path, help="Markdown file to scan")
    p.add_argument("--json", action="store_true", help="JSON output")
    p.add_argument("--max-hits", type=int, default=15, help="Max locations printed per check")
    p.add_argument(
        "--fail-on",
        choices=("hard", "any", "never"),
        default="hard",
        help="Exit 1 when: hard findings (default), any findings, or never",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    path: Path = args.path
    if not path.is_file():
        print(f"error: not a file: {path}", file=sys.stderr)
        return 2
    try:
        report = scan_path_tier1(path)
    except (OSError, RuntimeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if args.json:
        sys.stdout.write(format_json(report))
    else:
        sys.stdout.write(format_text(report, max_hits=args.max_hits))

    if args.fail_on == "never":
        return 0
    if args.fail_on == "any" and report.finding_count > 0:
        return 1
    if args.fail_on == "hard" and report.hard_finding_count > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
