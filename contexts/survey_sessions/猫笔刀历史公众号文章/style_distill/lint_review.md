# 档位 1（AI 猫笔刀）Gate 1 Lint 校准与全量规则审查报告

> 校准时间：2026-12-25 | 人类语料：31 篇猫笔刀原文（`../2026-12-24（30）历史文章.md` 拆分稿 `art_01.md`–`art_31.md`） | AI 语料：31 篇历史 AI 稿（`liudan-runs/*/writer-*.md`、`nuwa-maobidao` 作答稿、`contexts/blog/content/` 8 篇 git 最早版本） | 约束：上游 `external_skills/writing-skill/` 零改动。

---

## 一、上游 Lint 机制与档位 1 薄包装方案

1. **上游不支持配置分级**：阅读 `external_skills/writing-skill/src/writing_skill/` 下的 `rules.py`、`scanner.py`、`models.py`、`formatter.py`、`external_prose_lint_cli.py` 后确认：
   - `HARD_ZERO_CHECKS`、`BANNED_WORDS`、`STANDALONE_WEN_PATTERN`、`STANDALONE_YING_PATTERN`、`BANNED_WORD_RE` 全部硬编码在 `rules.py`；
   - CLI 仅提供 `--json`、`--max-hits`、`--fail-on (hard|any|never)`，没有任何配置文件或规则豁免/降级参数；
   - 原 `writing_skill_local_overlay.md` 中 O5 的 4 项 REVIEW 豁免仅为文档约定（靠人工在 `acceptance.md` 中声明）。
2. **薄包装落位**：新增 `adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py`（配套单测 `test_tier1_prose_lint.py`，5/5 通过）。
   - 内部直接调用上游 `writing_skill.scanner.scan_text`，再按档位 1 规则表重分类为 `HARD` / `REVIEW` / `EXEMPT`，并输出 `upstream_hard_findings` 便于审计对照；
   - 自动注入 `external_skills/writing-skill/src` 到 `sys.path`，无需手写 `PYTHONPATH`。
3. **调用方式**：
   ```bash
   python3 adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py <article.md>
   python3 adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py <article.md> --json
   ```

---

## 二、「硬」「稳」25 处原文命中逐条分类与精确规则

上游 `rules.py` 注释写明本意是禁「单字作评价用（硬理由、硬门槛、硬核；做稳、求稳）」，但正则写成 `硬(?![件盘编币])` 与 `(?<!平)稳(?![定态])`，误伤大量普通词与日常动词。

### 2.1 单字「稳」12 处原文命中（0 处评价性 AI 腔，100% 普通固定词/动宾）

| # | 篇目 | 词形 | 分类 | 原句摘录 |
|---:|---|---|---|---|
| 1 | `art_02` 大哥的信誉 | 维稳 | 普通固定词 | 觉得政府要来托底**维稳**，行情企稳反弹指日可待。 |
| 2 | `art_02` 大哥的信誉 | 企稳 | 普通固定词 | 觉得政府要来托底维稳，行情**企稳**反弹指日可待。 |
| 3 | `art_10` 牛市？骗人的啦 | 稳市 | 官方固定词 | 今天证监会说了，要加力发挥“国家队”**稳市**作用…… |
| 4 | `art_11` 终于停下来了 | 企稳 | 普通固定词 | 上午11点过后所有指数开始**企稳**反弹，一路向上…… |
| 5 | `art_14` 莽夫冲锋 | 稳住 | 普通动宾 | 先不说官军能不能把大盘推上去，至少**稳住**大盘的任务确实达成了。 |
| 6 | `art_15` 逼捐 | 企稳 | 普通固定词 | 我之前一直有一个观点，房价不**企稳**的情况下，消费也起不来。 |
| 7 | `art_17` 又成鱼肉了 | 稳市 | 官方固定词 | “完善资本市场**稳市**机制，促进资本市场平稳健康发展”。 |
| 8 | `art_24` 破案了 | 稳住 | 普通动宾 | 要求不要集中大额抛售，以此**稳住**股市。 |
| 9 | `art_24` 破案了 | 维稳 | 普通固定词 | 官方也没有觉得可以马放南山，**维稳**救市的操作还在进行中。 |
| 10 | `art_25` 终于还是暴雷了 | 稳住 | 普通动宾 | 把摊子撑起来，同时也是**稳住**客户，维护秩序。 |
| 11 | `art_25` 终于还是暴雷了 | 稳住 | 普通动宾 | 但是对外出口大增，**稳住**了销售市场。 |
| 12 | `art_28` 真刺激 | 维稳 | 普通固定词 | 暗示有大资金入场抄底**维稳**才导致了a股深V翻盘。 |

*对照 AI 稿（2 处）：`nuwa/writer-2.md`「工资就是你**最稳**的资产」、`nuwa/style/writer-2.md`「**比较稳**的分法大概是这样」——2/2 均为评价性形容词，应留 `HARD`。*

### 2.2 单字「硬」13 处原文命中（0 处评价性 AI 腔，12 处普通词/口语动词 + 1 处口语比喻动词）

| # | 篇目 | 词形 | 分类 | 原句摘录 |
|---:|---|---|---|---|
| 1 | `art_04` 黑客进入股市了 | 硬性 | 固定形容词 | 设置了好几条**硬性**指标门槛，挡住了一些不自量力的城市 |
| 2 | `art_06` 终于道歉了 | 硬刚 | 口语动词 | 像这种车媒玩命**硬刚**头部车企的事件，我猜以后可能很难再有了。 |
| 3 | `art_08` 等枪响 | 硬一下 | 口语比喻动词（模糊） | 开盘装腔作势**硬**一下，一个小时后就软了…… |
| 4 | `art_09` 替你们试毒去了 | 硬扛 | 口语动词 | 对面**硬扛**着压力咬牙加息，期盼着cpi数据回落。 |
| 5 | `art_13` 死扛最怕什么 | 硬扛 | 口语动词 | 单一行业指数不要**硬扛**，一旦遇到历史级别的行业周期…… |
| 6 | `art_16` 羊毛虽小，也值得薅 | 硬兜 | 口语动词 | 有时候跌狠了官军**硬兜**1000亿照样稀里哗啦…… |
| 7 | `art_18` 内幕狗也栽了 | 硬兜 | 口语动词 | 遇到大跌想要**硬兜**的话甚至要10%。 |
| 8–11 | `art_19` 这条路真不容易（×4） | 硬分叉 | 区块链技术专词 | 搞不好就又会出现一次**硬分叉** / 他当年就想搞**硬分叉**（共 4 处） |
| 12 | `art_22` 投了个好胎 | 硬伤 | 固定名词 | 开机广告只是电视诸多**硬伤**里最无关紧要的那个。 |
| 13 | `art_29` 砸人饭碗，如 | 硬卡死 | 口语动词 | 人民币汇率主要交给市场决定，不会**硬卡**死某个固定数字…… |

*对照 AI 稿（3 处）：`nuwa/writer-1.md`「**硬说**只会误导你」、`nuwa/writer-2.md`「**硬要**从代码层面分析」、`blog/2026-12-03`「拿一句原则**硬顶**完整的操作说明」——3/3 均为口语「强行…」动词，属上游误伤。*

### 2.3 档位 1 最终规则（已落地 `tier1_prose_lint.py`）

- **单字「稳」**：
  - **仍 HARD**：程度副词 + 稳（`很/更/最/挺/蛮/够/太/真/超/颇/极/比较/相当/非常/十分/足够/相对/略/偏 + 稳`）及评价动补（`[做求图走跑打控干写]得?稳`）；
  - **放行**：`稳定/稳态/平稳/稳住/企稳/维稳/稳市/稳健/稳步/稳妥/稳固/稳当/安稳/沉稳/站稳/坐稳/拿稳/抓稳/扶稳/踩稳/托稳/稳中/稳居/稳赚/稳赢/稳操`；
  - **降 REVIEW**：其余未分类单字「稳」。
- **单字「硬」**：
  - **仍 HARD**：程度副词 + 硬（`很/更/最/挺/蛮/够/太/真/超/颇/极/特别/非常/相当/确实/偏 + 硬`）、商业黑话/评价搭配（`硬核/硬门槛/硬理由/硬逻辑/硬约束/硬指标/硬条件/硬标准/硬需求/硬本事/硬功夫/硬实力/硬通货/硬道理/硬骨头/硬仗/硬招/硬菜/硬货/硬活/硬底气/硬支撑/硬壁垒/硬护城河/硬价值/硬能力/硬杠杠/硬杠杆`）及评价动补（`[打做拼]得硬`）；
  - **放行**：技术/物理/固定词（`硬件/硬盘/硬编码/硬币/硬分叉/硬伤/硬性/硬着陆/生硬/僵硬/坚硬/硬着头皮/嘴硬/...`）及日常口语「硬 + 动词」（`硬扛/硬撑/硬刚/硬兜/硬卡/硬塞/硬凑/硬逼/硬说/硬要/硬顶/...`）；
  - **降 REVIEW**：其余未分类单字「硬」（如 `art_08` 的「硬一下」）。

---

## 三、O5 豁免扩充与 `quotes` 判定

- **`number_density`（原 WARNING）→ 档位 1 豁免（已加进 O5）**：31 篇原文 28/31（90.3%，157 处）命中；复盘与数据论证天然含多数字，改由 `WRITING_VOICE.md` §3.8「每个承重数字配参照物、配不出的删」把关。
- **`bei_passive`（原 REVIEW）→ 档位 1 豁免（已加进 O5）**：31 篇原文 28/31（90.3%，85 处）命中；口语「被砸/被套/被禁」极自然，单个「被」不该报 REVIEW。连续被动排比仍由 `passive_parallelism`（HARD）把守。
- **`quotes`（原 REVIEW）→ 不豁免，保留 REVIEW**：
  - 31 篇原文命中 18/31（58.1%，30 处），其中约 12 处为直接引语/政策原话/模拟对话（如「“呐，我也不愿意的，都是底下小弟们逼的。”」），约 18 处为概念词加引号（如「“托而不举”」「“平准基金”」「“速成车”」）；
  - 31 篇 AI 稿命中 12/31（38.7%，55 处），大量是 AI 习惯性给概念加引号（如 `「超级智能」`、`「以价换量」`、`「开机率」`、`「年化营收」`）；
  - 作为 REVIEW 不阻断 `hard_findings`，保留可有效提醒主编区分直接引语与伪强调。

---

## 四、全部 21 条 Lint 规则逐条审查结论表

| # | 规则 ID | 原级别 | 31 篇原文命中（篇数 / 次数） | 31 篇 AI 稿命中（篇数 / 次数） | 规则本意 | 档位 1 结论 | 证据与说明 |
|---:|---|---|---:|---:|---|---|---|
| 1 | `em_dash` | HARD | 2/31 (6.5%) / 2 | 0/31 (0%) / 0 | 禁破折号停顿 | **保留 HARD** | 原文 93.5% 零使用；仅 `art_20`、`art_22` 各 1 处（`痛点——即…`、`形容——神乎其技`），属本站有意收紧底线。 |
| 2 | `quotes` | REVIEW | 18/31 (58.1%) / 30 | 12/31 (38.7%) / 55 | 禁概念词引号，只留直接引语 | **保留 REVIEW** | 见第三节；AI 稿大量给概念词加引号，保留 REVIEW 性价比高。 |
| 3 | `bracket_gloss` | HARD | 3/31 (9.7%) / 4 | 2/31 (6.5%) / 2 | 禁中英词典式括号互注 | **收紧匹配（保留 HARD）** | 原文 4 处中 3 处为股票/期货代码（`hk8007`×2、`lh2703`），补白名单 `[A-Za-z]{1,4}\d{2,6}` 后仅剩 `art_27` 真互注；AI 稿 2/2 真互注（`本地存储（localStorage）`、`工程底座（Harness）`）全拦。 |
| 4 | `eval_label` | HARD | 0/31 (0%) / 0 | 0/31 (0%) / 0 | 禁「很+形容词：」标签 | **保留 HARD** | 0 误伤，干净底线。 |
| 5 | `polarity` | HARD | 3/31 (9.7%) / 4 | 0/31 (0%) / 0 | 去极化、去剧烈修辞 | **档位 1 降为 REVIEW** | 原文直给风格自然出现（`art_11` 绝不可能、`art_22` 根本不是、`art_29` 最残酷/绝不允许）；AI 稿 0 命中。降 REVIEW 交主编防过度戏剧化。 |
| 6 | `meta_preamble` | HARD | 1/31 (3.2%) / 1 | 0/31 (0%) / 0 | 禁元评论脚手架（具体来说/总而言之等） | **保留 HARD** | 原文仅 `art_27` 1 处（`总而言之`），误伤极低，有效防 AI 汇报腔。 |
| 7 | `not_x_but_y` | HARD | 3/31 (9.7%) / 3 | 2/31 (6.5%) / 2 | 防模板化「不是 X，而是 Y」 | **档位 1 降为 REVIEW** | 原文自然用于口语纠偏（`art_06` 也不是开了什么脑洞，而是…、`art_15`、`art_29`）；AI 稿 2 处降 REVIEW 仍显式标出，不漏审。 |
| 8 | `when_clause` | HARD | 5/31 (16.1%) / 6 | 1/31 (3.2%) / 1 | 防英文 when 直译「当…时」 | **收紧匹配 + 部分降级** | 原文 6 处中 4 处为正则 bug（`当年/当时…的时候`）；其余 2 处与 AI 稿 1 处均为口语「在…的时候」。排除时间名词 `当[年时前地下初晚天日月]`，「在…的时候」降 REVIEW，「当…时」留 HARD。 |
| 9 | `banned_word` | HARD | 22/31 (71.0%) / 39 | 8/31 (25.8%) / 11 | 抓 AI 腔空词/套话/战争隐喻 | **精确改写 + 部分降级** | 「硬/稳」25 处按第二节精确分流；11 个原文自然词（算账/账本/撑不住/一地鸡毛/击穿/结构性/值得/值得一提/毫无疑问/需要注意的是/这意味着）降 REVIEW；其余 60+ 重度 AI 词（核心约束/打穿/直白/赋能/颠覆/拆解/收口/很稳/我们认为等）留 HARD。 |
| 10 | `number_density` | WARNING | 28/31 (90.3%) / 157 | 12/31 (38.7%) / 38 | 防报数流水账 | **档位 1 豁免（O5）** | 原文 90.3% 误伤；改由 §3.8 参照物纪律把关。 |
| 11 | `single_sentence_paragraph` | REVIEW | 31/31 (100%) / 252 | 21/31 (67.7%) / 46 | 防说明书式单句段连排 | **档位 1 豁免（O5 已有）** | 原文 44% 为 50–90 字长溜单句段；≤20 字电报体连排另有提案。 |
| 12 | `embedded_links` | REVIEW | 31/31 (100%) / 0 | 28/31 (90.3%) / 16 | 长文 ≥3 个行内链接 | **档位 1 豁免（O5 已有）** | 公众号不支持外链。 |
| 13 | `bare_url` | HARD | 0/31 (0%) / 0 | 0/31 (0%) / 0 | 禁正文裸 URL | **保留 HARD** | 0 误伤，公众号同样不能出现裸 URL。 |
| 14 | `english_density` | REVIEW | 0/31 (0%) / 0 | 1/31 (3.2%) / 1 | 防英文引文墙（单段 >20 英文词） | **保留 REVIEW** | 原文 0 误伤；AI 稿抓到 `openbmc/writer-1.md` L35（21 英文词接口清单），合理提示。 |
| 15 | `repeated_url` | REVIEW | 0/31 (0%) / 0 | 0/31 (0%) / 0 | 防同一 URL 重复挂链 | **保留（档位 1 低频）** | 0 误伤，无需改动。 |
| 16 | `domain_anchor` | REVIEW | 0/31 (0%) / 0 | 0/31 (0%) / 0 | 防域名当锚文本 | **保留（档位 1 低频）** | 0 误伤，无需改动。 |
| 17 | `h2_count` | REVIEW | 31/31 (100%) / 0 | 16/31 (51.6%) / 78 | 控 H2 数量（1–4） | **档位 1 豁免（O5 已有）** | 档位 1 零 H2，用 `……` 换气。*注：反而缺一条「档位 1 出现 H2 应报警」的反向检查，见提案。* |
| 18 | `title_book_marks` | HARD | 0/31 (0%) / 0 | 0/31 (0%) / 0 | H1 不加书名号 | **保留 HARD** | 0 误伤，干净底线。 |
| 19 | `bei_passive` | REVIEW | 28/31 (90.3%) / 85 | 14/31 (45.2%) / 32 | 提示单个「被」字句 | **档位 1 豁免（O5）** | 原文 90.3% 命中，日常口语「被砸/被禁/被套」极其自然；连续被动排比由 `passive_parallelism` 兜底。 |
| 20 | `passive_parallelism` | HARD | 0/31 (0%) / 0 | 0/31 (0%) / 0 | 禁连续 ≥3「被」或「被…、被…」 | **保留 HARD** | 0 误伤，精准防英文被动排比。 |
| 21 | `char_count` | REVIEW | 31/31 (100%) / — | 20/31 (64.5%) / — | 长文 ≥2000 汉字 | **档位 1 豁免（O5 已有）** | 档位 1 单题 800–1300 字，夜报 1200–2000 字。 |

---

## 五、主人拍板全收的删除/放行与新增规则（已全部落地 `tier1_prose_lint.py`）

### 5.1 豁免与放行（2 项，已落地）

1. **`repeated_url` 与 `domain_anchor`**：公众号正文不支持外链（`embedded_links` 已豁免、`bare_url` 仍硬拦），归入 O5 `EXEMPT`（共 8 项）。
2. **6 个非 AI 腔日常/金融实词直接放行**：`算账`、`账本`、`撑不住`、`一地鸡毛`、`击穿`、`结构性`（`banned_word_review` 精简为 5 个轻过渡词：`值得`、`值得一提`、`毫无疑问`、`需要注意的是`、`这意味着`）。

### 5.2 新增档位 1 机械规则 P1–P8（已全部落地，31 篇原文 + 31 篇 AI 稿实测）

对照 `WRITING_VOICE.md` 第三节之二、第四、五、六、七节，全部留在 `tier1_prose_lint.py` 档位 1 包装层（上游零改动）：

| 规则 ID | 针对的 AI 腔 | 落地级别 | 原文命中（/31） | AI 稿命中（/31，次数） | 级别理由与检测口径 |
|---|---|---|---:|---:|---|
| `P1. bold_overuse` | 加粗金句泛滥（>2 处）或独立加粗句 | **HARD** | **0/31** | **6/31（42 处）** | 0 误伤，精准拦加粗墙与口号句（§3之二 / §5）。 |
| `P2. ending_homework` | 结尾给读者布置作业 | **HARD** | **0/31** | **5/31（6 处）** | 0 误伤，拦截号召式收尾（§3.11）。 |
| `P3. transition_cliche` | 过渡套话 / 翻译腔转折 / 假熟络 | **HARD** | **0/31** | **5/31（7 处）** | 排除原文偶现「说到底」后 0 误伤，精准拦空转场（§2 / §3.4 / §3之二）。 |
| `P4. report_relay` | 改写英文帖的转述汇报句 | **REVIEW** | **0/31** | **4/31（8 处）** | 0 误伤；改写需结合语境压成直接事实，交主编审改（§4.4）。 |
| `P5. advisor_parallel` | 顾问排比 / 总分总加粗路标 | **HARD** | **0/31** | **1/31（4 处）** | 0 误伤，拦截 `**先说…**/**再说…**` 与 `先说结论：`（§5）。 |
| `P6. tier1_h2_forbidden` | 档位 1 误用 `##` 小标题 | **HARD** | **0/31** | **18/31（78 处）** | 31 篇原文 100% 零 H2，反向补齐上游 `h2_count` 盲区（§5）。 |
| `P7. self_elevation_and_slang` | 自我抬高 & 熟络表演词 | **HARD** | **0/31** | **2/31（3 处）** | `(?<!的)家人们` 避开亲属用法，0 误伤（§2 / §3之二）。 |
| `P8a. exclamation_mark` | 非引语感叹号 | **REVIEW** | **1/31（1 处）** | **0/31（0 处）** | 排除引号与 `>` 引用块后自动放行 `art_26`；仅余 `art_13` 1 处情绪句「退钱！」，设 REVIEW 保证原文 `hard=0` 不跌破 27/31，同时零遗漏提醒按 §6.6 改句号。 |
| `P8b. source_spam` | 同源「据XX…」重复 ≥2 次 | **REVIEW** | **0/31** | **1/31（1 处）** | 限定句首/标点后排除「数据」「根据」，0 误伤；交主编合并重复来源（O1 第 11 项）。 |

*注：「拟人化俏皮话」（如「去哄它」「跳出来说话」）依赖语义理解，不适合纯正则硬拦，继续由 `WRITING_VOICE.md` §3之二 + 冷读/主编把关。*

---

## 六、两头验证结果与完整文件清单

### 6.1 核心数字对照

| 验证端 | 指标 | 原版上游 lint | 档位 1 基础校准 | 档位 1 + P1–P8 终版 (`tier1_prose_lint.py`) | 变化与判读 |
|---|---|---:|---:|---:|---|
| **人类端（31 篇原文）** | `hard_findings = 0` 通过率 | **6 / 31（19.4%）** | 27 / 31（87.1%） | **27 / 31（87.1%）** | **+67.7pp，不降反稳**（硬命中 59 → 5 次；P1–P7/P8b 全 0 误伤，P8a 仅 1 处 REVIEW） |
| **人类端（31 篇原文）** | 仍被 `HARD` 拦下的篇目 | 25 篇 | 4 篇 | **4 篇** | 仅剩 `art_20`（破折号）、`art_22`（破折号）、`art_24`（评价性「很稳」）、`art_27`（中英互注+「总而言之」），全为真底线。 |
| **AI 端（31 篇 AI 稿）** | `HARD` 拦截篇数 / 命中数 | **10 / 31 篇（16 次）** | 6 / 31 篇（7 次） | **23 / 31 篇（147 次）** | 较原版硬拦篇数 +13 篇、命中数 **9.2×**（含 REVIEW 共标出 **26 / 31 篇**），精准抓住旧稿 H2 墙、加粗金句、套话与布置作业。 |

### 6.2 AI 端 HARD 命中下降的 9 处逐条核查

| # | AI 稿文件 | 原命中 | 档位 1 处理 | 是否误伤与理由 |
|---:|---|---|---|---|
| 1 | `runs/20261225-nuwa-maobidao/writer-1.md` | `[硬]` 硬说只会误导你 | 放行 | **是误伤**：口语动词「强行说」，非评价性「硬」。 |
| 2 | `runs/20261225-nuwa-maobidao/writer-2.md` | `[硬]` 硬要从代码层面分析 | 放行 | **是误伤**：口语动词「强行要」，非评价性「硬」。 |
| 3 | `blog@d69d950/2026-12-03-agent-context-onboarding.md` | `[硬]` 拿一句原则硬顶完整的操作说明 | 放行 | **是误伤**：口语动词「强行顶替」，非评价性「硬」。 |
| 4 | `runs/20261225-nuwa-maobidao/style/writer-1.md` | `[when_clause]` 在被裁或者想换方向的时候 | 降 REVIEW（仍标出） | **是误伤**：自然中文口语「在…的时候」，非英文 when 翻译腔。 |
| 5 | `runs/20261221-ai-2027-value-retention/writer-1.md` | `[算账]` 结果一算账，工资一分没涨 | 降 REVIEW（仍标出） | **是误伤**：日常口语动词，原文也用。 |
| 6 | `runs/20261225-nuwa-maobidao/style/writer-1.md` | `[算账]` 多半已经不是在算账，是在跟自己赌气 | 降 REVIEW（仍标出） | **是误伤**：同上。 |
| 7 | `runs/20261225-nuwa-maobidao/writer-1.md` | `[值得]` 所以这事值得琢磨的是… | 降 REVIEW（仍标出） | **是误伤**：带具体宾语的正常判断，非空洞的「值得关注/值得一读」。 |
| 8 | `runs/20261225-nuwa-maobidao/writer-2.md` | `[not_x_but_y]` 不是某一家倒霉，而是行业风控整体偏松 | 降 REVIEW（仍标出） | **非误伤**（真对比句式）；但仍作为 REVIEW 标出，且该篇已被 `[稳] 最稳` 的 HARD 拦住。 |
| 9 | `runs/20261225-nuwa-maobidao/style/writer-2.md` | `[not_x_but_y]` 最该防的不是赚少了，而是一次犯错把底子打穿 | 降 REVIEW（仍标出） | **非误伤**（真对比句式）；但仍作为 REVIEW 标出，且该篇已被 `[打穿]` + `[稳] 比较稳` 两个 HARD 拦住。 |

*保留 HARD 的 7 处真 AI 腔命中：`openbmc/writer-1` (`本地存储（localStorage）`)、`year-end-letter/writer-2` (`工程底座（Harness）`)、`bcherny/writer-4` (`直白`)、`af2an-ding/writer-1` (`核心约束`)、`nuwa/writer-2` (`最稳`)、`nuwa/style/writer-2` (`打穿`、`比较稳`)。*

### 6.3 验证用到的全部文件清单（共 62 篇）

- **人类端（31 篇）**：`/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-nuwa-maobidao/calibration/articles/art_01.md` 至 `art_31.md`（切分自 `contexts/survey_sessions/猫笔刀历史公众号文章/2026-12-24（30）历史文章.md`）。
- **AI 端 — `liudan-runs` 初稿与 nuwa 作答稿（23 篇）**：
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261218-openbmc-ai-assistant/writer-1.md`, `writer-2.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261221-ai-2027-value-retention/writer-1.md`, `writer-2.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261222-2026-year-end-letter/writer-1.md`, `writer-2.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261224-bcherny-claude-code-today/writer-1.md`, `writer-2.md`, `writer-3.md`, `writer-4.md`, `writer-5.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-af2an-bing/writer-1.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-af2an-ding/writer-1.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-af2an-jia/writer-1.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-af2an-v2/writer-1.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-af2an-yi/writer-1.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-bcherny-v6/writer-1.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-bcherny-v6-lean/writer-1.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-bcherny-v6-opus/writer-1.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-nuwa-maobidao/writer-1.md`, `writer-2.md`
  - `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261225-nuwa-maobidao/style/writer-1.md`, `style/writer-2.md`
- **AI 端 — `contexts/blog/content/` git 历史最早版本（8 篇）**：
  - `d69d950:contexts/blog/content/2026-12-03-agent-context-onboarding.md`
  - `7c82314:contexts/blog/content/2026-12-12-model-tiering-weekend-lab.md`
  - `9a1c2bb:contexts/blog/content/2026-12-18-openbmc-ai-assistant-liuxiaopai.md`
  - `9a1c2bb:contexts/blog/content/2026-12-18-openbmc-ai-assistant.md`
  - `2edb423:contexts/blog/content/2026-12-21-ai-2027-value-retention.md`
  - `906d84e:contexts/blog/content/2026-12-22-2026-year-end-letter-from-ai-partners.md`
  - `173d2b5:contexts/blog/content/2026-12-24-claude-code-today-workflow.md`
  - `173d2b5:contexts/blog/content/2026-12-25-agent-friendly-to-native.md`

---

## 七、已落地改动汇总

1. `adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py`（新增）：档位 1 Gate 1 lint 薄包装，不改上游，落实 O5 八项豁免、「硬/稳」精确分级、6 个日常词放行、`when_clause`/`bracket_gloss` 误伤修复、降级规则与新增 P1–P8。
2. `adhoc_jobs/2026/20261211-orca-writing-bot-liudan/test_tier1_prose_lint.py`（新增）：7 组单元测试覆盖硬/稳分流、O5 八项豁免、6 日常词放行、quotes 保留、正则修复与 P1–P8（全绿）。
3. `rules/skills/writing_skill_local_overlay.md`（更新）：本机运行契约接入 `tier1_prose_lint.py`；O5 扩充为八项豁免、精准分级与新增 P1–P8 摘要。
4. `rules/WRITING_VOICE.md`（更新）：第七节改为档位 1 校准口径并同步 6 放行词与 P1–P8 对照表；落实上一轮校准三处微调（§3.1 标题 5 汉字/约 6 字符；§3.4 清单行豁免；§3.6 追问钱收窄，§9 第 5 问二选一）。
5. `contexts/survey_sessions/猫笔刀历史公众号文章/style_distill/lint_review.md`（本报告）。
