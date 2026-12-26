# Acceptance Report · 大睡理论论文解毒

- 成稿：contexts/blog/content/2026-12-26-big-sleep-theory.md（1214 汉字左右，体裁 A，无小标题，加粗 1 处）
- 子任务原始输出：/home/ubuntu/workspace/.dsh-research/liudan-runs/20261226-big-sleep-theory/（runs.tsv、draft_round1/2.md）
- 写手：Claude Opus 5.5 medium；factcheck / coldread / stylecheck：Gemini 4 Neon medium（stylecheck 自动跨家族）

## 结论
- 事实核查：r1 DRIFT 1（可迁移的活漏「除非投入成本很高」）已收回；r2（主编局部修订后）DRIFT 1（大睡定理漏「单独干活」前提）已收回，改为「没人跟它抢」。
- Gate 1：hard=0，EXIT=0；唯一 REVIEW 为 2025 年那句老话的直接引语，保留。
- Gate 2：r1 REREAD 6（5.5/千字，BLOCK：第 6–7 段术语、大水理论、行动表无铺垫）→ 主编定点修订（补 loop engineering / ADE / I.P.D.D 白话解释、删大水理论、补行动表铺垫、费马例子归位）→ r2 REREAD 2（1.65/千字）SHIP → 再修 2 处（第 3 段降价与工时的衔接、第 7 段拆段）→ r3 REREAD 3（2.48/千字）SHIP。gate2_density 两轮 PASS。四项定性：朋友口吻、thesis 复述、进入理由、数字回收均过。
- Gate 3（观察期，只记录）：骗过率 0/5，平均把握 92.4 → WATCH。未据此返修。
- 主编修订记录：词级与局部修订共 13 处，均在 draft_round1 → round2 → final 中可比对；r2 之后最后一处（「没人跟它抢」）未再跑冷读。

## 残余风险
- 第 6–8 段亲历段术语仍偏密（DeepSeek harness、loopforge、Orca Bots 未解释），冷读 r3 仍点名；按主人「术语保留原词」口味保留。
- 「大水理论」按口述无定义，已删除。
- 论文数据为作者自报与公开榜单，价格曲线截至 2026 年初到 7 月；正文未展开。


## v3 主人改稿（2026-12-26 晚）
- 主人 8 条修改意见全部落稿；删除「Agent 自我进化，人类又没时间睡觉」一句；DSH 段改为「给 DSH，也就是 DeepSeek harness，做一个……」。
- 事实核查 r3：DRIFT 2（两类活漏限定）已收回；r4：DRIFT 1（端到端交付被写成论文标准）已拆成「论文标准 / 我自己的场景」两句。
- Gate 1：hard=0，EXIT=0（REVIEW：直接引语 1、字面义「值得」2，保留）。
- Gate 2：r4 3.0/千字 BLOCK；r5 2.26 SHIP；r6 3.02 BLOCK（超线 0.02，卡在 DSH 段术语与「等一个月 vs 7 个月」前提）。达修复上限，主人裁决：按现稿发，术语保留为公众号特色。gate2.txt 为 r5/r6 结果。

## Gate 1 完整输出
```text
# tier1-prose-lint (AI 猫笔刀): contexts/blog/content/2026-12-26-big-sleep-theory.md
cjk_chars=1216 | prose_paragraphs=15 | h2=0 | md_links=0 | quotes=1 | numbers_total=14 (≈11/千汉字)
tier1_findings=1 (hard=0, review=1, exempt=8) | upstream_hard=0

## FINDINGS（需处理）

### [quotes] count=1 [REVIEW] (仅直接引语可用；概念词引号应去掉。)
Locations:
  L25: …25 年流行过的一句话：「AI 的东西如果学得慢，那就不用学了，反正学会也过时了」。到了 2026 年，这句话换了个说法，就成了大睡理论。↵…
Rule / Question:
  COMMUNICATION.md：不用引号包裹普通概念词（除非绝对有歧义）。external writing 纠正模式：只有直接引用他人原话才用引号；概念提述、伪强调、拿腔拿调一律去掉。
  → 下列每一处是否是直接引语？不是则去掉引号。

## EXEMPT（档位 1 预期豁免，O5）

- [single_sentence_paragraph] count=0 — 档位 1 预期豁免（O5）：50 字以上逗号长溜单句段预期豁免（≤20 字电报体连排仍禁）
- [number_density] count=0 — 档位 1 预期豁免（O5）：原文 90.3% 命中；数字质量改由 §3.8 参照物纪律把关
- [embedded_links] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，来源留 source_contract
- [repeated_url] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查重复挂链
- [domain_anchor] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查域名锚文本
- [h2_count] count=0 — 档位 1 预期豁免（O5）：上游要求 1–4 个 H2，与档位 1 相反；档位 1 零 H2 由 tier1_h2_forbidden 反向硬拦
- [bei_passive] count=0 — 档位 1 预期豁免（O5）：原文 90.3% 命中；单个口语「被」放行，连续被动排比仍由 passive_parallelism 硬拦
- [char_count] count=1216 — 档位 1 预期豁免（O5）：单题 800–1300 字，夜报 1200–2000 字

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
- [bold_overuse] count=0 (档位 1 新增 P1：全文加粗=1（上限 2），独立加粗金句=0)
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

## Gate 2 完整输出
```text
=== GATE 2 DENSITY CHECK (cjk_chars=1216, threshold=3.00/千字, mode=2-round-stable) ===
Article: /home/ubuntu/workspace/context-infrastructure/contexts/blog/content/2026-12-26-big-sleep-theory.md
  Round 1 [coldread-2.md]: REREAD_COUNT=2 | density=1.64/千字 | TERMINAL_VERDICT=SHIP -> PASS
  Round 2 [coldread-3.md]: REREAD_COUNT=3 | density=2.47/千字 | TERMINAL_VERDICT=SHIP -> PASS
GATE2_RESULT: PASS
```

## Gate 3 仿写破绽（stylecheck-1 原文摘录）
### 仿写破绽

1. **「会睡的人省的是工时和 token 钱，小白睡掉的却是本该自己攒下、模型换代也带得走的判断力和 know-how」（P1-A）**
   - 露馅点：主宾对仗过于工整，而且在「判断力」前面塞了很长的书面定语，读起来像精心改过的公号金句，不像顺嘴说出来的。
   - 改写方向：拆开来说，先说懂行的人省了时间和钱，再补一句「小白跟着躺，最后连基本的判断力都没攒下来，换再好的模型也救不了」。

2. **「醒来的标准是活还剩多大，不是日历翻到哪天。」（P2-B）**
   - 露馅点：刻意用「是……，不是……」造比喻性金句，节奏太端着，有明显的总结腔。
   - 改写方向：直白落地就行，比如「反正不是掐着日子等，是等这活被压到够小了再动手」。

3. **「干活本身会教人，团队在做的过程中学到的东西会缩短该睡的时间，学到足够多就根本不该睡。」（P3-B）**
   - 露馅点：「干活本身会教人」「缩短该睡的时间」有很重的英文直译味（无灵主语+抽象动宾），不像中文自然口语。
   - 改写方向：换成人的视角往下顺，比如「人干着干着自己也会长本事，越做越顺手，那就没必要干等了」。

4. **「写到这里，大睡理论看上去说得通，我自己也睡对过一次。」（P4-B）**
   - 露馅点：「写到这里……」是典型的结构化文章过渡语，刻意提醒读者文章的起承转合，原作者通常直接切入自己的经历。
   - 改写方向：删掉元写作的过渡，直接说「这事我前段时间其实亲身碰上过一次」。

5. **「12 月 23 日，arXiv 上挂出一篇论文，两位作者 Zhiyang Liu 和 Rui Zheng，题目是……」（P5-B）**
   - 露馅点：新闻简报式的平铺直叙，信息要素按模板排开，缺少第一人称「我看到个有意思的东西」那种随口开聊的视角。
   - 改写方向：从自己刷到这件事的角度切入，比如「前两天刷到篇挺有意思的论文，真有人把大睡这事当正经模型算了一遍」。

TOTAL_PAIRS: 5