# Acceptance · xQc 跳过大睡，进入大劳动

- 定稿：contexts/blog/content/2026-12-27-xqc-big-labor.md（1147 汉字）
- 起草：writer 独立上下文（claude-opus-5.5），主编定点修订
- 事实核查：factcheck_r1.md，MINOR_FIX 3 处，已全部按建议改
- 正文不提触发帖及其作者，xQc 事实全部来自 IGN / Decrypt / TechFlow（二手细节标「有报道说」）

## Gate 1
```
# tier1-prose-lint (AI 猫笔刀): contexts/blog/content/2026-12-27-xqc-big-labor.md
cjk_chars=1147 | prose_paragraphs=16 | h2=0 | md_links=0 | quotes=2 | numbers_total=9 (≈7/千汉字)
tier1_findings=1 (hard=0, review=1, exempt=8) | upstream_hard=0

## FINDINGS（需处理）

### [quotes] count=2 [REVIEW] (仅直接引语可用；概念词引号应去掉。)
Locations:
  L11: …↵他对 AI 说过一句：「你的工作是执行代码，我的工作是写烂 prompt。」听着像自嘲，其实分工说得挺准。代码这一层他确实可以睡过去，模型…
  L17: …游戏会很过意不去，弹幕刷「做」，他就花了大约 20 分钟用 AI 仿了一个。↵↵仿出来的水火箭多数在发…
Rule / Question:
  COMMUNICATION.md：不用引号包裹普通概念词（除非绝对有歧义）。external writing 纠正模式：只有直接引用他人原话才用引号；概念提述、伪强调、拿腔拿调一律去掉。
  → 下列每一处是否是直接引语？不是则去掉引号。

## EXEMPT（档位 1 预期豁免，O5）

- [single_sentence_paragraph] count=2 — 档位 1 预期豁免（O5）：50 字以上逗号长溜单句段预期豁免（≤20 字电报体连排仍禁）
- [number_density] count=0 — 档位 1 预期豁免（O5）：原文 90.3% 命中；数字质量改由 §3.8 参照物纪律把关
- [embedded_links] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，来源留 source_contract
- [repeated_url] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查重复挂链
- [domain_anchor] count=0 — 档位 1 预期豁免（O5）：公众号正文不支持外链，无需检查域名锚文本
- [h2_count] count=0 — 档位 1 预期豁免（O5）：上游要求 1–4 个 H2，与档位 1 相反；档位 1 零 H2 由 tier1_h2_forbidden 反向硬拦
- [bei_passive] count=2 — 档位 1 预期豁免（O5）：原文 90.3% 命中；单个口语「被」放行，连续被动排比仍由 passive_parallelism 硬拦
- [char_count] count=1147 — 档位 1 预期豁免（O5）：单题 800–1300 字，夜报 1200–2000 字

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
- [bold_overuse] count=0 (档位 1 新增 P1：全文加粗=1（上限 4），独立加粗金句=0)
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
=== GATE 2 DENSITY CHECK (cjk_chars=1134, threshold=3.00/千字, mode=2-round-stable) ===
Article: /home/ubuntu/workspace/context-infrastructure/contexts/blog/content/2026-12-27-xqc-big-labor.md
  Round 1 [cold_read_r1.md]: REREAD_COUNT=1 | density=0.88/千字 | TERMINAL_VERDICT=SHIP -> PASS
  Round 2 [cold_read_r2.md]: REREAD_COUNT=1 | density=0.88/千字 | TERMINAL_VERDICT=SHIP -> PASS
GATE2_RESULT: PASS
```
冷读两轮后主编改了第 12、14 段指代与来源（词级修订），并去掉一处加粗金句。

## Gate 3（观察期，仅记录）
```
骗过率（成稿段判为原作者）: 0/5 (0.0%)
把握加权骗过率: 0.0%
平均把握: 94.4
STYLECHECK: WATCH（校准观察期，不作硬门槛）
```

### 仿写破绽

1. **「能被睡过去的是工具，睡不过去的是你自己要的那个东西。」（P1-A）**
   - 露馅在哪：对称工整的「金句体」味太重，刻意把观点压成警句，不像随口聊天。
   - 改写方向：拆掉对仗，顺着大白话直接说「工具层面的活可以等模型升级，但你自己到底想要什么，模型替你想不了」。

2. **「手里那件事如果交给下一个模型就能办，那就去睡；如果只有你知道它该长什么样，睡不着也正常。」（P2-B）**
   - 露馅在哪：分号前后严格对称，属于议论文结尾的漂亮排比，书面腔太强。
   - 改写方向：去掉分号和对称句式，用逗号顺下来，比如「能交给以后模型干的活就歇着，只有自己心里有数的东西，那确实急着想动手」。

3. **「他买的是不用对结果负责的试错。」（P3-B）**
   - 露馅在哪：「买的是……的试错」属于偏抽象的书面概括，带点翻译腔和商业专栏味。
   - 改写方向：换成直白口语，直接说「说白了就是自己花钱图个乐，做砸了也没人追责」。

4. **「12 月 8 日起，一个不写代码的游戏主播，开始天天直播用 AI 做游戏，两周后他说自己很难睡着，因为总是一醒来就有新点子。」（P4-A）**
   - 露馅在哪：标准的媒体特稿悬念导语，先藏住人名、再按时间线铺陈，缺少第一人称「我看到个有意思的事」的直接切入感。
   - 改写方向：直接点名带入个人视角，例如「最近刷到一个叫 xQc 的游戏主播，不会写代码，拿 AI 天天直播做游戏，做到最后亢奋得睡不着」。

5. **「另一件事把这层分得更清楚。」（P5-A）**
   - 露馅在哪：典型的文章结构过渡句，刻意提示读者「接下来进入第二层论证」，论文/长评痕迹太重。
   - 改写方向：删掉抽象的承上启下，直接用口语起新话题，比如「还有件事也挺说明问题的」或直接讲具体事例。

TOTAL_PAIRS: 5
## 第二轮（主人逐段 comments 后，2026-12-27）
- 拿掉抄独立游戏一案（O7），补入 25 个动作、删滑雪原型、两位工程师指点；第 6 段改为主人亲见切片并留配图位
- factcheck_r2：MINOR_FIX 2 处（建议归属、论文日期依据），已改
```
# tier1-prose-lint (AI 猫笔刀): contexts/blog/content/2026-12-27-xqc-big-labor.md
cjk_chars=1085 | prose_paragraphs=15 | h2=0 | md_links=0 | quotes=1 | numbers_total=10 (≈9/千汉字)
tier1_findings=1 (hard=0, review=1, exempt=8) | upstream_hard=0
EXIT=0
=== GATE 2 DENSITY CHECK (cjk_chars=1085, threshold=3.00/千字, mode=2-round-stable) ===
Article: /home/ubuntu/workspace/context-infrastructure/contexts/blog/content/2026-12-27-xqc-big-labor.md
  Round 1 [cold_read_r3.md]: REREAD_COUNT=2 | density=1.84/千字 | TERMINAL_VERDICT=SHIP -> PASS
  Round 2 [cold_read_r4.md]: REREAD_COUNT=2 | density=1.84/千字 | TERMINAL_VERDICT=SHIP -> PASS
GATE2_RESULT: PASS
```

## 终稿（2026-12-27）
- 主人逐段改稿后定稿：拿掉抄独立游戏案例，第 6 段配两张主人提供的截图，结尾按主人选定的长版收在「他一天都没睡过去」。
- Gate 1 终稿复跑：hard=0，EXIT=0。词句级修订后未重跑 Gate 2（末两轮 SHIP，1.84/千字）。

## 主人终稿（2026-12-27 晚）
- 正文按主人改定稿逐字落盘，只做 Markdown 还原（标题、加粗、配图位、句号归位）。
- 主人拍板保留的口径（主编复核时提示过）：「OpenAI 近乎不限量的套餐额度」未标报道来源、「无限试错机会」、「加多少功能、删多少画面」。
