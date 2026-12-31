# 验收记录 · 再见，2027

定稿：`contexts/blog/content/2026-12-31-goodbye-2027.md`（主人逐轮口述修改定稿，主编起草，未独立起草）

## Gate 1
```
# tier1-prose-lint (AI 猫笔刀): contexts/blog/content/2026-12-31-goodbye-2027.md
cjk_chars=635 | prose_paragraphs=13 | h2=0 | md_links=0 | quotes=1 | numbers_total=1 (≈1/千汉字)
tier1_findings=1 (hard=0, review=1, exempt=8) | upstream_hard=0

## FINDINGS（需处理）

### [quotes] count=1 [REVIEW] (仅直接引语可用；概念词引号应去掉。)
Locations:
  L23: …AI 闲置，成了新时代的「多余的人」。↵↵两种人隔得不远，只隔着女儿那道题：明天你想做什么。↵↵再见，202…
Rule / Question:
  COMMUNICATION.md：不用引号包裹普通概念词（除非绝对有歧义）。external writing 纠正模式：只有直接引用他人原话才用引号；概念提述、伪强调、拿腔拿调一律去掉。
  → 下列每一处是否是直接引语？不是则去掉引号。

## EXEMPT（档位 1 预期豁免，O5）

- [single_sentence_paragraph] count=3 — 档位 1 预期豁免（O5）：50 字以上逗号长溜单句段预期豁免（≤20 字电报体连排仍禁）
- [number_density] count=0 — 档位 1 预期豁免（O5）：原文 90.3% 命中；数字质量改由 §3.8 参照物纪律把关
- [embedded_links] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，来源留 source_contract
- [repeated_url] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查重复挂链
- [domain_anchor] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查域名锚文本
- [h2_count] count=0 — 档位 1 预期豁免（O5）：上游要求 1–4 个 H2，与档位 1 相反；档位 1 零 H2 由 tier1_h2_forbidden 反向硬拦
- [bei_passive] count=1 — 档位 1 预期豁免（O5）：原文 90.3% 命中；单个口语「被」放行，连续被动排比仍由 passive_parallelism 硬拦
- [char_count] count=635 — 档位 1 预期豁免（O5）：单题 800–1300 字，夜报 1200–2000 字

## INFO（通过项）

- [em_dash] count=0
- [bracket_gloss] count=0 (档位 1 白名单补全：放行股票/期货/型号代码（如 hk8007、lh2703）)
- [eval_label] count=0
- [polarity] count=0 (档位 1 降为 REVIEW：原文 9.7% 自然直给，交主编判断是否过度剧烈修辞)
- [meta_preamble] count=0
- [not_x_but_y] count=0 (档位 1 降为 REVIEW：原文 9.7% 自然用于口语纠偏，交主编判断是否为假对立模板)
- [when_clause] count=0 (档位 1 精确化：排除「当年/当时…的时候」假阳性；「在…的时候」降入 when_clause_review)
- [banned_word] count=0 (档位 1 精确分级：硬/稳普通词及 6 个日常词放行、评价用法仍 HARD；5 个轻过渡词降入 banned_word_review)
- [bare_url] count=0
- [english_density] count=0 (单段英文词 >20（链接不计）)
- [title_book_marks] count=0
- [passive_parallelism] count=0 (连续 ≥3 个「被」或「被…、被…」排比；单个「被」仍由 bei_passive 提示)
- [bold_overuse] count=0 (档位 1 新增 P1：全文加粗=0（上限 5），独立加粗金句=0)
- [ending_homework] count=0 (档位 1 新增 P2：禁止号召读者「下次先问自己一句 / 明天不妨先翻一遍」式布置作业)
- [transition_cliche] count=0 (档位 1 新增 P3：拦截过渡套话、翻译腔转折与假熟络表演)
- [report_relay] count=0 (档位 1 新增 P4：改写英文长帖时的转述汇报句，交主编压成直接事实陈述)
- [advisor_parallel] count=0 (档位 1 新增 P5：拦截「**先说X** / **再说Y** / 先说结论：」总分总路标)
- [tier1_h2_forbidden] count=0 (档位 1 新增 P6：档位 1（体裁 A/B）零 H2 小标题，话题切换用单独一行 ……)
- [self_elevation_and_slang] count=0 (档位 1 新增 P7：拦截「其实一年前我就主张」式自我抬高与熟络表演词)
- [exclamation_mark] count=0 (档位 1 新增 P8a：排除引号与 > 引用块内的感叹号；正文感叹号由主编按 §6.6 清除)
- [source_spam] count=0 (档位 1 新增 P8b：同一第三方来源「据XX…」全文出现 ≥2 次)

EXIT=0
```

## Gate 2（coldread ×2，gemini-4-neon）
```
=== GATE 2 DENSITY CHECK (cjk_chars=635, threshold=3.00/千字, mode=2-round-stable) ===
Article: /home/ubuntu/workspace/context-infrastructure/contexts/blog/content/2026-12-31-goodbye-2027.md
  Round 1 [coldread-1.md]: REREAD_COUNT=0 | density=0.00/千字 | TERMINAL_VERDICT=SHIP -> PASS
  Round 2 [coldread-2.md]: REREAD_COUNT=0 | density=0.00/千字 | TERMINAL_VERDICT=SHIP -> PASS
GATE2_RESULT: PASS
```
冷读原文：coldread-1.md、coldread-2.md

## Gate 3（stylecheck，gemini-4-neon，只记录不判定）
```
骗过率（成稿段判为原作者）: 0/3 (0.0%)
把握加权骗过率: 0.0%
平均把握: 96.0
STYLECHECK: WATCH（校准观察期，不作硬门槛）
```
仿写破绽全文：stylecheck-1.md。注：参照语料为猫笔刀技术随笔段落，本篇为科幻短篇，体裁不对口。

---

# 第 2 轮验收（主人手改稿）

## Gate 1
```
# tier1-prose-lint (AI 猫笔刀): contexts/blog/content/2026-12-31-goodbye-2027.md
cjk_chars=672 | prose_paragraphs=12 | h2=0 | md_links=0 | quotes=3 | numbers_total=1 (≈1/千汉字)
tier1_findings=1 (hard=0, review=1, exempt=8) | upstream_hard=0

## FINDINGS（需处理）

### [quotes] count=3 [REVIEW] (仅直接引语可用；概念词引号应去掉。)
Locations:
  L17: …上第一次出现这样一道题：“写出一个 AI 无法替你回答的问题。”↵↵她想了一晚上，写的是：“明天你想做什么？”↵↵......↵↵我们大…
  L19: …↵她想了一晚上，写的是：“明天你想做什么？”↵↵......↵↵我们大概是第一代，被 AI 成规模、成体系地同时剥离…
  L25: …AI 闲置，成了新时代的“多余的人”。↵↵两种人区别不大，因为都很自由；但区别也不小，因为前者心里一直都有我…
Rule / Question:
  COMMUNICATION.md：不用引号包裹普通概念词（除非绝对有歧义）。external writing 纠正模式：只有直接引用他人原话才用引号；概念提述、伪强调、拿腔拿调一律去掉。
  → 下列每一处是否是直接引语？不是则去掉引号。

## EXEMPT（档位 1 预期豁免，O5）

- [single_sentence_paragraph] count=3 — 档位 1 预期豁免（O5）：50 字以上逗号长溜单句段预期豁免（≤20 字电报体连排仍禁）
- [number_density] count=0 — 档位 1 预期豁免（O5）：原文 90.3% 命中；数字质量改由 §3.8 参照物纪律把关
- [embedded_links] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，来源留 source_contract
- [repeated_url] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查重复挂链
- [domain_anchor] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查域名锚文本
- [h2_count] count=0 — 档位 1 预期豁免（O5）：上游要求 1–4 个 H2，与档位 1 相反；档位 1 零 H2 由 tier1_h2_forbidden 反向硬拦
- [bei_passive] count=1 — 档位 1 预期豁免（O5）：原文 90.3% 命中；单个口语「被」放行，连续被动排比仍由 passive_parallelism 硬拦
- [char_count] count=672 — 档位 1 预期豁免（O5）：单题 800–1300 字，夜报 1200–2000 字

## INFO（通过项）

- [em_dash] count=0
- [bracket_gloss] count=0 (档位 1 白名单补全：放行股票/期货/型号代码（如 hk8007、lh2703）)
- [eval_label] count=0
- [polarity] count=0 (档位 1 降为 REVIEW：原文 9.7% 自然直给，交主编判断是否过度剧烈修辞)
- [meta_preamble] count=0
- [not_x_but_y] count=0 (档位 1 降为 REVIEW：原文 9.7% 自然用于口语纠偏，交主编判断是否为假对立模板)
- [when_clause] count=0 (档位 1 精确化：排除「当年/当时…的时候」假阳性；「在…的时候」降入 when_clause_review)
- [banned_word] count=0 (档位 1 精确分级：硬/稳普通词及 6 个日常词放行、评价用法仍 HARD；5 个轻过渡词降入 banned_word_review)
- [bare_url] count=0
- [english_density] count=0 (单段英文词 >20（链接不计）)
- [title_book_marks] count=0
- [passive_parallelism] count=0 (连续 ≥3 个「被」或「被…、被…」排比；单个「被」仍由 bei_passive 提示)
- [bold_overuse] count=0 (档位 1 新增 P1：全文加粗=5（上限 5），独立加粗金句=0)
- [ending_homework] count=0 (档位 1 新增 P2：禁止号召读者「下次先问自己一句 / 明天不妨先翻一遍」式布置作业)
- [transition_cliche] count=0 (档位 1 新增 P3：拦截过渡套话、翻译腔转折与假熟络表演)
- [report_relay] count=0 (档位 1 新增 P4：改写英文长帖时的转述汇报句，交主编压成直接事实陈述)
- [advisor_parallel] count=0 (档位 1 新增 P5：拦截「**先说X** / **再说Y** / 先说结论：」总分总路标)
- [tier1_h2_forbidden] count=0 (档位 1 新增 P6：档位 1（体裁 A/B）零 H2 小标题，话题切换用单独一行 ……)
- [self_elevation_and_slang] count=0 (档位 1 新增 P7：拦截「其实一年前我就主张」式自我抬高与熟络表演词)
- [exclamation_mark] count=0 (档位 1 新增 P8a：排除引号与 > 引用块内的感叹号；正文感叹号由主编按 §6.6 清除)
- [source_spam] count=0 (档位 1 新增 P8b：同一第三方来源「据XX…」全文出现 ≥2 次)

EXIT=0
```

## Gate 2
```
=== GATE 2 DENSITY CHECK (cjk_chars=672, threshold=3.00/千字, mode=2-round-stable) ===
Article: /home/ubuntu/workspace/context-infrastructure/contexts/blog/content/2026-12-31-goodbye-2027.md
  Round 1 [coldread-3.md]: REREAD_COUNT=0 | density=0.00/千字 | TERMINAL_VERDICT=SHIP -> PASS
  Round 2 [coldread-4.md]: REREAD_COUNT=0 | density=0.00/千字 | TERMINAL_VERDICT=SHIP -> PASS
GATE2_RESULT: PASS
```
冷读原文：coldread-3.md、coldread-4.md

## Gate 3（只记录不判定）
```
骗过率（成稿段判为原作者）: 0/4 (0.0%)
把握加权骗过率: 0.0%
平均把握: 94.5
STYLECHECK: WATCH（校准观察期，不作硬门槛）
```
仿写破绽全文：stylecheck-2.md。参照语料为技术随笔，本篇为科幻短篇，体裁不对口。

---

# 第 3 轮（主人终改，仅字词）Gate 1
```
# tier1-prose-lint (AI 猫笔刀): contexts/blog/content/2026-12-31-goodbye-2027.md
cjk_chars=672 | prose_paragraphs=12 | h2=0 | md_links=0 | quotes=3 | numbers_total=1 (≈1/千汉字)
tier1_findings=1 (hard=0, review=1, exempt=8) | upstream_hard=0

## FINDINGS（需处理）

### [quotes] count=3 [REVIEW] (仅直接引语可用；概念词引号应去掉。)
Locations:
  L17: …上第一次出现这样一道题：“写出一个 AI 无法替你回答的问题。”↵↵她想了一晚上，写的是：“明天你想做什么？”↵↵……↵↵我们大概是第一…
  L19: …↵她想了一晚上，写的是：“明天你想做什么？”↵↵……↵↵我们大概是第一代，被 AI 成规模、成体系地同时剥离脑力活和…
  L25: …AI 闲置，成了新时代的“多余的人”。↵↵两种人区别不大，因为都很自由；但区别也不小，因为只有前者，才答得出…
Rule / Question:
  COMMUNICATION.md：不用引号包裹普通概念词（除非绝对有歧义）。external writing 纠正模式：只有直接引用他人原话才用引号；概念提述、伪强调、拿腔拿调一律去掉。
  → 下列每一处是否是直接引语？不是则去掉引号。

## EXEMPT（档位 1 预期豁免，O5）

- [single_sentence_paragraph] count=3 — 档位 1 预期豁免（O5）：50 字以上逗号长溜单句段预期豁免（≤20 字电报体连排仍禁）
- [number_density] count=0 — 档位 1 预期豁免（O5）：原文 90.3% 命中；数字质量改由 §3.8 参照物纪律把关
- [embedded_links] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，来源留 source_contract
- [repeated_url] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查重复挂链
- [domain_anchor] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查域名锚文本
- [h2_count] count=0 — 档位 1 预期豁免（O5）：上游要求 1–4 个 H2，与档位 1 相反；档位 1 零 H2 由 tier1_h2_forbidden 反向硬拦
- [bei_passive] count=1 — 档位 1 预期豁免（O5）：原文 90.3% 命中；单个口语「被」放行，连续被动排比仍由 passive_parallelism 硬拦
- [char_count] count=672 — 档位 1 预期豁免（O5）：单题 800–1300 字，夜报 1200–2000 字

## INFO（通过项）

- [em_dash] count=0
- [bracket_gloss] count=0 (档位 1 白名单补全：放行股票/期货/型号代码（如 hk8007、lh2703）)
- [eval_label] count=0
- [polarity] count=0 (档位 1 降为 REVIEW：原文 9.7% 自然直给，交主编判断是否过度剧烈修辞)
- [meta_preamble] count=0
- [not_x_but_y] count=0 (档位 1 降为 REVIEW：原文 9.7% 自然用于口语纠偏，交主编判断是否为假对立模板)
- [when_clause] count=0 (档位 1 精确化：排除「当年/当时…的时候」假阳性；「在…的时候」降入 when_clause_review)
- [banned_word] count=0 (档位 1 精确分级：硬/稳普通词及 6 个日常词放行、评价用法仍 HARD；5 个轻过渡词降入 banned_word_review)
- [bare_url] count=0
- [english_density] count=0 (单段英文词 >20（链接不计）)
- [title_book_marks] count=0
- [passive_parallelism] count=0 (连续 ≥3 个「被」或「被…、被…」排比；单个「被」仍由 bei_passive 提示)
- [bold_overuse] count=0 (档位 1 新增 P1：全文加粗=5（上限 5），独立加粗金句=0)
- [ending_homework] count=0 (档位 1 新增 P2：禁止号召读者「下次先问自己一句 / 明天不妨先翻一遍」式布置作业)
- [transition_cliche] count=0 (档位 1 新增 P3：拦截过渡套话、翻译腔转折与假熟络表演)
- [report_relay] count=0 (档位 1 新增 P4：改写英文长帖时的转述汇报句，交主编压成直接事实陈述)
- [advisor_parallel] count=0 (档位 1 新增 P5：拦截「**先说X** / **再说Y** / 先说结论：」总分总路标)
- [tier1_h2_forbidden] count=0 (档位 1 新增 P6：档位 1（体裁 A/B）零 H2 小标题，话题切换用单独一行 ……)
- [self_elevation_and_slang] count=0 (档位 1 新增 P7：拦截「其实一年前我就主张」式自我抬高与熟络表演词)
- [exclamation_mark] count=0 (档位 1 新增 P8a：排除引号与 > 引用块内的感叹号；正文感叹号由主编按 §6.6 清除)
- [source_spam] count=0 (档位 1 新增 P8b：同一第三方来源「据XX…」全文出现 ≥2 次)

EXIT=0
```
Gate 2/3 沿用第 2 轮结果（终改仅字词级）。

# 第 4 轮（主人终改，仅字词）Gate 1
```
cjk_chars=676 | prose_paragraphs=12 | h2=0 | md_links=0 | quotes=3 | numbers_total=1 (≈1/千汉字)
tier1_findings=1 (hard=0, review=1, exempt=8) | upstream_hard=0
EXIT=0
```
