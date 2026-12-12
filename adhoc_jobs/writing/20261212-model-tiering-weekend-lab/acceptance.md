# Acceptance Report — 20261212-model-tiering-weekend-lab

- **定稿路径**：
  - `~/workspace/context-infrastructure/contexts/blog/content/2026-12-12-model-tiering-weekend-lab.md`
  - `~/workspace/context-infrastructure/adhoc_jobs/writing/20261212-model-tiering-weekend-lab/article.md`
- **字数**：3020 汉字（`external_prose_lint_cli` 统计）
- **独立上下文执行**：起草（`writer-1`）、事实核查（`factcheck-n-1`）、盲冷读 3 轮（`coldread-1/2/3`）均由 `run-role.sh` 派给 fresh-context 无工具 `pi -p` 独立进程完成，零自审。

---

## 一、事实核查与修订记录（`factcheck-n-1`）

独立事实核查员共报出 3 处漂移，主编全部采纳并通过 `edit` 局部修正：

1. **口径/主语（范围扩大）**：`长文起草和终稿验收` → `长文起草和盲冷读（不看任何背景材料、只读最终正文的独立验收）`（与合同及第 4 节口径一致）。
2. **无依据新增**：删去合同未记载的「它在 Prompt 里反复叮嘱这两个角色只准看、不准改」，改为「把事实核查和盲冷读两个只读环节单拎出来，却给它们配了工具白名单 `-t read,bash`」。
3. **口径微调**：`当天我们在 pi 1.10.0 上碰上了 3 个坑` → `当天我们在 pi 1.10.0 上整理出 3 个坑`（与第 3 个坑为读源码提前发现、未实际踩到保持一致）。
4. 顺手将机器人代词「她」统一为「它」。

---

## 二、Gate 1（机械扫描）完整输出

命令：
`PYTHONPATH=~/workspace/context-infrastructure/external_skills/writing-skill/src python3 -m writing_skill.external_prose_lint_cli ~/workspace/context-infrastructure/adhoc_jobs/writing/20261212-model-tiering-weekend-lab/draft-article.md`

结果：**`hard=0 && EXIT=0`（通过）**

```text
# external-prose-lint: ~/workspace/context-infrastructure/adhoc_jobs/writing/20261212-model-tiering-weekend-lab/draft-article.md
cjk_chars=3020 | prose_paragraphs=30 | h2=5 | md_links=2 | images=0 | bare_urls=0 | quotes=4 | single_sentence_paragraphs=1 | number_density_paragraphs=5 | numbers_total=67 (≈22/千汉字)
findings=5 (hard=0) — CLI 不做最终判断；每条 finding 后附 skill 要求，请逐条回答问题并改稿后重跑。

## FINDINGS（需处理）
- [quotes] count=4 [REVIEW]：剩余 4 处均为原话/参数直接引述（`model="opus"`、高小白停手条件原话、流丹作业原话「即停」等），合理保留。
- [single_sentence_paragraph] count=1 [REVIEW]：L71 为第 5 节清单前的引导句，保留以利扫读。
- [number_density] count=5 [WARNING]：本文核心为价格与本机实测实验笔记，保留必要对照数字。
- [embedded_links] count=2 [REVIEW]：源材料中仅 1 条官方外部 URL（GitHub Docs Copilot 定价页），已按规则就地嵌入 2 次（不超过同一 URL 最多 2 次上限），不编造额外链接。
- [h2_count] count=5 [REVIEW]：按 Brief Gate 放行的 5 节问题驱动骨架（分派 / 门控 / 停手 / Harness 坑 / 5 条清单）保留。

## INFO（统计，默认不阻断）
- [em_dash] count=0 | [bracket_gloss] count=0 | [eval_label] count=0 | [polarity] count=0
- [meta_preamble] count=0 | [not_x_but_y] count=0 | [when_clause] count=0 | [banned_word] count=0 (lexicon_size=78)
- [bare_url] count=0 | [english_density] count=0 | [repeated_url] count=0 | [domain_anchor] count=0
- [title_book_marks] count=0 | [bei_passive] count=0 | [passive_parallelism] count=0
- [char_count] count=3020 (汉字字数达标 (3020 字))
LINT_EXIT=0
```

---

## 三、Gate 2（独立盲冷读与密度门）记录

4 轮完整记录（前 3 轮修稿单调收敛，第 4 轮在未改稿状态下复验双 `SHIP` 通过）：

- **Round 1**（`cold_read_r1.md`）：`REREAD_COUNT=9` | `density=3.10/千字` | `TERMINAL_VERDICT=BLOCK`（修订：补回收「首轮猜难度」、交代工具与术语、补 Claude Code 过渡句、拆分长局限段；由主编 `edit` 完成）。
- **Round 2**（`cold_read_r2.md`）：`REREAD_COUNT=8` | `density=2.60/千字` | `TERMINAL_VERDICT=BLOCK`（修订：消除 5 次实测与 1–2 次表述矛盾、导语交代两套工具环境、去掉未铺垫的「批改」与无编号节号、去重局限声明、补清 4GB 内存留余量逻辑；由主编 `edit` 完成）。
- **Round 3**（`cold_read_r3.md`）：`REREAD_COUNT=6` | `density=1.99/千字` | **`TERMINAL_VERDICT=SHIP`**。
- **Round 4（复验，未改稿）**（`cold_read_r4.md`）：`REREAD_COUNT=5` | `density=1.66/千字` | **`TERMINAL_VERDICT=SHIP`**。

`gate2_density.py` 严格两轮稳定模式输出（**PASS，EXIT=0**）：
```text
=== GATE 2 DENSITY CHECK (cjk_chars=3020, threshold=3.00/千字, mode=2-round-stable) ===
Article: ~/workspace/context-infrastructure/adhoc_jobs/writing/20261212-model-tiering-weekend-lab/article.md
  Round 1 [cold_read_r3.md]: REREAD_COUNT=6 | density=1.99/千字 | TERMINAL_VERDICT=SHIP -> PASS
  Round 2 [cold_read_r4.md]: REREAD_COUNT=5 | density=1.66/千字 | TERMINAL_VERDICT=SHIP -> PASS
GATE2_RESULT: PASS
```

---

## 四、残余风险（来自 R3 冷读）

1. 文中同时出现两套实验环境（Claude Code + 智谱 GLM 与 `pi` + Copilot Gemini 4），对陌生读者仍有轻微切换感。
2. 开篇抛出 2 倍单价差，正文只呈现了 5 次短例子读数，完整长文对照省钱数字（本篇试验数据）尚未写进正文——若后续发续篇可直接补上真实账单对照。
