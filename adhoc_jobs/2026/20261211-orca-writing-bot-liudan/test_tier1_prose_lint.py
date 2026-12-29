#!/usr/bin/env python3
"""Unit tests for tier1_prose_lint.py."""

from __future__ import annotations

import unittest

from tier1_prose_lint import scan_text_tier1


class Tier1ProseLintTests(unittest.TestCase):
    def _check_map(self, text: str) -> dict:
        rep = scan_text_tier1(text)
        return {c.id: c for c in rep.checks}

    def test_ying_classification(self) -> None:
        # Ordinary words / tech terms / colloquial verbs -> pass
        safe_text = (
            "# 标题\n\n"
            "硬件和硬盘不说了，比特币可能出现硬分叉，这是硬伤，也是硬性指标。"
            "单一行业别硬扛，官军硬兜一千亿，车媒硬刚车企，我也不会硬说或硬要分析，更不会硬顶。\n"
        )
        rep_safe = scan_text_tier1(safe_text)
        self.assertEqual(rep_safe.hard_finding_count, 0)
        cm = {c.id: c for c in rep_safe.checks}
        self.assertEqual(cm["banned_word"].count, 0)
        self.assertNotIn("banned_word_review", cm)

        # Evaluative AI-slop 硬 -> HARD
        hard_text = "# 标题\n\n这招很硬，属于硬核能力，形成了硬门槛和硬约束。\n"
        rep_hard = scan_text_tier1(hard_text)
        self.assertEqual(rep_hard.hard_finding_count, 1)
        cm_h = {c.id: c for c in rep_hard.checks}
        self.assertEqual(cm_h["banned_word"].count, 4)

        # Ambiguous standalone 硬 -> REVIEW
        ambig_text = "# 标题\n\n开盘装腔作势硬一下，一个小时后就软了。\n"
        rep_ambig = scan_text_tier1(ambig_text)
        self.assertEqual(rep_ambig.hard_finding_count, 0)
        cm_a = {c.id: c for c in rep_ambig.checks}
        self.assertEqual(cm_a["banned_word_review"].count, 1)
        self.assertEqual(cm_a["banned_word_review"].level, "REVIEW")

    def test_wen_classification(self) -> None:
        safe_text = (
            "# 标题\n\n"
            "市场情绪乐观，觉得要托底维稳，行情企稳反弹，发挥稳市作用，以此稳住股市，稳步推进。\n"
        )
        rep_safe = scan_text_tier1(safe_text)
        self.assertEqual(rep_safe.hard_finding_count, 0)

        hard_text = "# 标题\n\n工资是你最稳的资产，比较稳的分法是留生活费，打法够稳，走得稳。\n"
        rep_hard = scan_text_tier1(hard_text)
        self.assertEqual(rep_hard.hard_finding_count, 1)
        cm_h = {c.id: c for c in rep_hard.checks}
        self.assertEqual(cm_h["banned_word"].count, 4)

    def test_o5_exemptions_and_quotes_kept(self) -> None:
        text = (
            "# 短标题\n\n"
            "今天成交 1.9 万亿，比昨天少 4000 亿，涨了 3.2%，跌了 1.5%，换手 6.8%，筹码被砸穿了。\n\n"
            "这里有个“概念词”加了引号。\n"
        )
        rep = scan_text_tier1(text)
        cm = {c.id: c for c in rep.checks}
        for cid in (
            "char_count",
            "h2_count",
            "embedded_links",
            "repeated_url",
            "domain_anchor",
            "single_sentence_paragraph",
            "number_density",
            "bei_passive",
        ):
            self.assertEqual(cm[cid].level, "EXEMPT")
            self.assertFalse(cm[cid].has_finding)
        self.assertEqual(cm["quotes"].level, "REVIEW")
        self.assertTrue(cm["quotes"].has_finding)

    def test_when_clause_and_bracket_gloss(self) -> None:
        text = (
            "# 标题\n\n"
            "当年国内还没有公募的时候，我在港股买了环球战略集团（hk8007）和主力合约（lh2703）。\n\n"
            "在二季度的时候，大家都在追高。\n"
        )
        rep = scan_text_tier1(text)
        self.assertEqual(rep.hard_finding_count, 0)
        cm = {c.id: c for c in rep.checks}
        self.assertEqual(cm["bracket_gloss"].count, 0)
        self.assertEqual(cm["when_clause"].count, 0)
        self.assertEqual(cm["when_clause_review"].count, 1)

        bad_text = "# 标题\n\n当模型能力突破临界点时，存在浏览器本地存储（localStorage）。\n"
        rep_bad = scan_text_tier1(bad_text)
        self.assertEqual(rep_bad.hard_finding_count, 2)

    def test_downgraded_rules_safe_words_and_retained_hard(self) -> None:
        # 6 daily words (算账/账本/撑不住/一地鸡毛/击穿/结构性) are now directly allowed
        safe_daily = (
            "# 标题\n\n"
            "结果一算账，公共账本根本撑不住，股价击穿一元线，科技股一地鸡毛，这是结构性货币政策工具。\n"
        )
        rep_daily = scan_text_tier1(safe_daily)
        self.assertEqual(rep_daily.hard_finding_count, 0)
        cm_d = {c.id: c for c in rep_daily.checks}
        self.assertEqual(cm_d["banned_word"].count, 0)
        self.assertNotIn("banned_word_review", cm_d)

        # Remaining 5 light-transition words + not_x_but_y + polarity -> REVIEW
        text = (
            "# 标题\n\n"
            "毫无疑问，不是甲的问题，而是乙的问题，根本不是你以为的那样。\n"
        )
        rep = scan_text_tier1(text)
        self.assertEqual(rep.hard_finding_count, 0)
        cm = {c.id: c for c in rep.checks}
        self.assertEqual(cm["not_x_but_y"].level, "REVIEW")
        self.assertEqual(cm["polarity"].level, "REVIEW")
        self.assertEqual(cm["banned_word_review"].count, 1)

        hard_ai = "# 标题\n\n这是核心约束——一次就把底子打穿，赋能全行业。\n"
        rep_ai = scan_text_tier1(hard_ai)
        self.assertEqual(rep_ai.hard_finding_count, 2)  # em_dash + banned_word

    def test_p1_to_p7_new_rules(self) -> None:
        # P1 bold_overuse: >5 inline bolds or standalone bold maxim -> HARD
        rep_p1 = scan_text_tier1("# 标题\n\n**能变成检查的，就别留成文字。**\n")
        cm1 = {c.id: c for c in rep_p1.checks}
        self.assertEqual(cm1["bold_overuse"].level, "HARD")
        self.assertTrue(cm1["bold_overuse"].has_finding)

        rep_p1_ok = scan_text_tier1(
            "# 标题\n\n这里**有一处加粗**，那里**有第二处加粗**，再加**第三处加粗**，还有**第四处加粗**，以及**第五处加粗**。\n"
        )
        self.assertFalse({c.id: c for c in rep_p1_ok.checks}["bold_overuse"].has_finding)

        rep_p1_too_many = scan_text_tier1(
            "# 标题\n\n这里**一处加粗**，**二处加粗**，**三处加粗**，**四处加粗**，**五处加粗**，**六处加粗**。\n"
        )
        cm1_many = {c.id: c for c in rep_p1_too_many.checks}
        self.assertEqual(cm1_many["bold_overuse"].level, "HARD")
        self.assertTrue(cm1_many["bold_overuse"].has_finding)
        self.assertEqual(cm1_many["bold_overuse"].count, 6)

        # P2 ending_homework -> HARD
        rep_p2 = scan_text_tier1("# 标题\n\n明天不妨先翻一遍你自己的配置，下次你改代码前先问自己一句。\n")
        cm2 = {c.id: c for c in rep_p2.checks}
        self.assertEqual(cm2["ending_homework"].level, "HARD")
        self.assertEqual(cm2["ending_homework"].count, 4)

        # P3 transition_cliche -> HARD (but 说到底 allowed)
        rep_p3 = scan_text_tier1("# 标题\n\n说到根上，必须先泼一盆冷水，比价格更让我留意的是交付。\n")
        cm3 = {c.id: c for c in rep_p3.checks}
        self.assertEqual(cm3["transition_cliche"].level, "HARD")
        self.assertEqual(cm3["transition_cliche"].count, 3)
        self.assertFalse({c.id: c for c in scan_text_tier1("# 标题\n\n说到底还是资金不够。\n").checks}["transition_cliche"].has_finding)

        # P4 report_relay -> REVIEW
        rep_p4 = scan_text_tier1("# 标题\n\n他开篇就说不再用命令行，不过他也补了一句，按 Boris 的观察很细。\n")
        cm4 = {c.id: c for c in rep_p4.checks}
        self.assertEqual(cm4["report_relay"].level, "REVIEW")
        self.assertEqual(cm4["report_relay"].count, 3)

        # P5 advisor_parallel -> HARD
        rep_p5 = scan_text_tier1("# 标题\n\n先说结论：不行。\n\n**先说ETF。**\n\n**再说创业公司。**\n")
        cm5 = {c.id: c for c in rep_p5.checks}
        self.assertEqual(cm5["advisor_parallel"].level, "HARD")
        self.assertEqual(cm5["advisor_parallel"].count, 3)

        # P6 tier1_h2_forbidden -> HARD
        rep_p6 = scan_text_tier1("# 标题\n\n## 第一节\n\n正文内容。\n")
        cm6 = {c.id: c for c in rep_p6.checks}
        self.assertEqual(cm6["tier1_h2_forbidden"].level, "HARD")
        self.assertEqual(cm6["tier1_h2_forbidden"].count, 1)

        # P7 self_elevation_and_slang -> HARD (梁杰财的家人们 not flagged)
        rep_p7 = scan_text_tier1("# 标题\n\n其实一年前我就主张这样做，家人们，结果他直接把桌子掀了。\n")
        cm7 = {c.id: c for c in rep_p7.checks}
        self.assertEqual(cm7["self_elevation_and_slang"].level, "HARD")
        self.assertEqual(cm7["self_elevation_and_slang"].count, 3)
        rep_p7_safe = scan_text_tier1("# 标题\n\n希望梁杰财的家人们能体面妥当的处置善款。\n")
        self.assertFalse({c.id: c for c in rep_p7_safe.checks}["self_elevation_and_slang"].has_finding)

    def test_p8_exclamation_and_source_spam(self) -> None:
        # Exclamation inside quotes and blockquote lines -> NOT flagged
        quoted_exc = (
            "# 标题\n\n"
            "读者留言说：“这次中奖太惊喜了！真开心！”\n\n"
            "> 引用段落里的感叹号也不算！\n"
        )
        cm_q = {c.id: c for c in scan_text_tier1(quoted_exc).checks}
        self.assertEqual(cm_q["exclamation_mark"].level, "REVIEW")
        self.assertFalse(cm_q["exclamation_mark"].has_finding)

        # Bare prose exclamation -> REVIEW (not HARD)
        bare_exc = "# 标题\n\n这事真的离谱！\n"
        rep_b = scan_text_tier1(bare_exc)
        self.assertEqual(rep_b.hard_finding_count, 0)
        cm_b = {c.id: c for c in rep_b.checks}
        self.assertEqual(cm_b["exclamation_mark"].count, 1)
        self.assertEqual(cm_b["exclamation_mark"].level, "REVIEW")

        # source_spam: 数据/根据 safe; same source >=2 flagged as REVIEW
        safe_src = "# 标题\n\n根据最新数据统计，据掘金报道这件事发生在昨天。\n"
        self.assertFalse({c.id: c for c in scan_text_tier1(safe_src).checks}["source_spam"].has_finding)

        spam_src = "# 标题\n\n据掘金报道，团队换了框架。据掘金整理，成本降了一半。\n"
        cm_s = {c.id: c for c in scan_text_tier1(spam_src).checks}
        self.assertEqual(cm_s["source_spam"].level, "REVIEW")
        self.assertEqual(cm_s["source_spam"].count, 1)


if __name__ == "__main__":
    unittest.main()
