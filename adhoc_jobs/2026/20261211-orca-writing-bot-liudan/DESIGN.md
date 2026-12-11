# 流丹（liudan）— 本机极简 Orca 写作 Bot 设计

- **日期**：2026-12-11
- **命名**：**流丹**（出自《滕王阁序》「飞阁流丹」，亦取《万妖图录传》画境第二阶）
- **形态**：单 Bot（`claude` 运行时）+ **0 自定义 skill** + **薄 `SOUL.md`** + **极简 `MEMORY.md`** + 一个确定性小脚本 `gate2_density.py`
- **权威资产目录**：`adhoc_jobs/2026/20261211-orca-writing-bot-liudan/`

---

## 核心设计

1. **0 自定义 skill 起步，单一事实源留在仓库**：写作工作流、语言底线、语气档案、锐评命令、本机降级契约全部已在 `context-infrastructure` 仓库中维护。`流丹` 的 `SOUL.md` 只做路由索引与本机门禁约束，不重抄上游文档，避免 `git pull` 后漂移；等实跑 2–3 篇出现高频痛点后再按需沉淀 skill。
2. **单 Bot 主编 + fresh-context sub-agent**：本机无 Antigravity CLI、无 `copilot` CLI、无 `voice-lora`。`流丹` 主线程担任主编与门禁裁决者；外部文章的起草、事实核查与盲冷读派给独立上下文 sub-agent，严禁自审放行。
3. **两条确定性机械门**：
   - **Gate 1**：`PYTHONPATH=external_skills/writing-skill/src python3 -m writing_skill.external_prose_lint_cli <article>`（要求 `hard_findings=0 && EXIT=0`）。
   - **Gate 2**：独立冷读 sub-agent 落盘报告后，用本目录 `gate2_density.py` 机械算回读密度（本机降级放行线：`TERMINAL_VERDICT: SHIP` + 四项定性全过 + 密度 `≤ 3.0 处/千字` 且连续两轮稳定；修复上限 3 轮）。
4. **已知词表冲突**：上游 lint 禁词表（78 词）把 `收口` 和单字 `硬` 列为硬禁词，而语气档案里 `收口` 是常用词。默认裁决：**机械门优先于语气档案**，正文自动改用 `收拢 / 收尾`，不改动上游 `external_skills/writing-skill` 克隆。
5. **与 `高小白（Seoul）` 边界**：`高小白` 负责通用运维、提醒与飞书文档；`流丹` 专职写作台，交付终点永远是本地 Markdown 文件，绝不自动外发或 `git push`。

---

## 安装与校验

```bash
# 1. 在 Orca 聊天点击「Create bot」接受卡片（或手动重新发卡）
python3 adhoc_jobs/2026/20261211-orca-writing-bot-liudan/orca_bot.py propose

# 2. 部署 SOUL.md 与初始 MEMORY.md（可选同时设模型与 effort）
python3 adhoc_jobs/2026/20261211-orca-writing-bot-liudan/orca_bot.py install --model glm-5.4 --effort max

# 3. 核验 overlay、lint CLI 与同步状态
python3 adhoc_jobs/2026/20261211-orca-writing-bot-liudan/orca_bot.py check
```
