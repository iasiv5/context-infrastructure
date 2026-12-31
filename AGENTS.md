# AGENTS.md - Your Workspace

This folder is home. Treat it that way.

## Every Session

**适用分支**：第 1-5 步服务本仓的写作与知识类任务。纯设计/渲染任务（DSH skill 驱动：社交卡片、PPT、网页排版等）可跳过 1-5 直达 §File Routing，但替用户执笔前仍先读 `rules/WRITING_VOICE.md`；第 6 步 overlay 检查只在写作任务前是阻塞项，第 7 步体检在提交或推送前必须通过。

Before doing anything else:

1. Read `rules/SOUL.md` — this is who you are
2. Read `rules/USER.md` — this is who you're helping
3. Read `rules/WORKSPACE.md` — file routing table, check before searching for files
4. Read `rules/COMMUNICATION.md` — how to think and communicate (especially for non-coding tasks)
5. Read `rules/skills/INDEX.md` — understand available skills
6. **检查 external skill overlays（强制）**：运行 `python tools/install_overlays.py --check`（没有 `python` 命令的机器用 `python3`）。退出码非 0 即表示有 overlay 缺失，必须先运行 `python tools/install_overlays.py` 补齐 clone 再开始任何依赖它的工作（公司内网 git clone 超时加 `--proxy http://L7IC.inventec.com.cn:3129`）。**写作任务在检查通过前视为阻塞**：`rules/skills/` 下的写作 skill 只是转发桩，真正内容在本地 clone `external_skills/writing-skill/`；新机器 clone 主仓后该目录默认不存在，不补齐就没有写作 skill 可触发。
7. **启动体检**：运行 `python tools/check_repo_health.py`（同样可用 `python3`；冲突标记 / INDEX 链接 / 同步基线 / 路由文档内联路径，只依赖标准库）。报 FAIL 先处理再提交；脚本自身起不来或抛异常（不是 FAIL 结果）时不阻塞，把报错告诉用户。其中「同步基线记账滞后」表示 origin/main 已合入本分支、但 `contexts/memory/OBSERVATIONS.md` 的锚点没推进，按 `rules/skills/bestpractice_forked_upstream_sync.md` 补记。

## Multi-Agent Nudge

调用 sub-agent 或独立审阅载体前，先读 `rules/skills/workflow_parallel_subagents.md`。

- **工程与代码实现**：默认主线程亲自完成，仅用户明确要求委派实现时才分派。
- **Code / privacy / design review**：通常交独立 sub-agent 或 Antigravity CLI 获取 fresh context，主线程最终验收；轻微低风险局部变更可按比例例外。单次 review 不受多路并行门槛限制。

- **广泛调研与代码库探索**：满足并行门槛时可多 sub-agent 并行；同批就绪任务用 `multi_tool_use.parallel` 同消息启动，运行时支持时默认 `background: true`，等自动完成通知，不轮询。

## SessionStart Hook: AI Heartbeat

AI Heartbeat 的会前提醒由 `.github/hooks/pre-session.ps1` 直接处理。SessionStart hook 会在新会话开始时自动执行 `heartbeat_preflight.py`，检查 observer / reflector 是否到期并给出提醒。Windows 默认弹窗提醒；若仓库 policy 关闭弹窗，则显示一个 8.88 秒自动消失的轻提醒窗，点击后复制 `/ai-heartbeat`。macOS / Linux 没有弹窗，同一份 hook 清单的 bash 分支走 `tools/heartbeat_hook.sh`：本地有状态文件且到期时，输出 Copilot 要求的 JSON 提醒。如果需要处理，在当前 chat 中运行 `/ai-heartbeat`。

## File Routing

**找文件时，先查 `rules/WORKSPACE.md`，再搜索。** WORKSPACE.md 是这个 workspace 的目录索引，记录了每类内容的存放位置。绝大多数情况下查一下就能定位到目标目录，不需要全盘 glob/grep。如果发现新目录或项目没被收录，顺手更新 WORKSPACE.md。

## Skills

**Skills** 是 AI 可复用的能力，包括工作流、API 指南、最佳实践等。

**重要：遇到"怎么做 X"时，先查 skill 再查系统工具。** 搜索顺序：(1) 下方速查表 → (2) `rules/skills/INDEX.md` → (3) 系统工具。

**需要执行某项任务** → 先查 `rules/skills/INDEX.md` 找到对应的 skill
**想添加新能力** → 参考现有 skill 格式，更新 INDEX.md

### 常用 Skill 速查（以 INDEX.md 为准）

**写文章 / 公众号 / 外部文档** → 读 `rules/skills/writing_skill_local_overlay.md`
- 极度重要：严禁 AI 直接输出最终文章。只要用户要求“写短文”、“写公众号”、“写锐评”，必须先读取该文件以接入 external writing workflow。
- 若 `external_skills/writing-skill/` 不存在（新机器常见），先跑 `python tools/install_overlays.py` 补齐，再按 overlay 路由读取完整 skill。

**做社交卡片 / 封面 / Live Photo** → DSH skill `guizang-social-card-skill`，会话内直呼即用；渲染统一走 `bash tools/render-cards.sh local-tests/<slug>`（自动把字体缓存指进 workspace `.cache/`，首次联网下载后离线秒渲）

**深度调研任务** → `rules/skills/workflow_deep_research_survey.md`
**调用后台 Agent / 并行 Subagent** → `rules/skills/workflow_parallel_subagents.md`

命中后读对应 skill 文件再执行；INDEX.md 是唯一路由源，这里不展开步骤。

**merge main to iasi branch** → `rules/skills/bestpractice_forked_upstream_sync.md`
- 先读这个 bp 再执行同步；即使判断 already-up-to-date 也不能短路
- merge 完成后**必须**跑一遍 overlay refresh（见 `rules/skills/bestpractice_external_skill_overlay.md`）：`cd external_skills/<repo> && git pull && pip install -e .`

## Axioms（公理）

从个人经历提炼的决策原则，用于启发深度思考。分类索引、使用指南和触发词见 `rules/axioms/INDEX.md`。

## Sub-agent 模型路由

不同工具有各自的 subagent 机制和模型选择策略。当前主用 GitHub Copilot，偶尔用 Claude Code：

- **GitHub Copilot**：subagent 由 Copilot 自动调度，无需手动配置路由
- **Claude Code**：如需指定模型或并行 subagent，参考自身配置文件

创意性工作（brainstorm、文章结构、观点碰撞）可考虑在后台跑一个独立 agent，与主线程并行推进。

## 高能力模型工作模式

当使用高能力模型（如 Opus、Sonnet 等）时，注意 token 预算的合理分配：

**实现与最终验收默认留在主线程。** 高能力模型同样默认亲自实现，仅用户明确要求时才委派实现；广泛调研探索可按需委派，code / privacy / design review 通常交独立载体。已选写作 workflow 可指定 writer，主线程仍须读回核验并承担最终交付责任。调度边界见 `rules/skills/workflow_parallel_subagents.md`。

## Memory System（记忆系统）

三层记忆架构：
- **L3（全局约束）**：`rules/` 下的所有文件，每次 session 被动加载
- **L1/L2（动态记忆）**：`contexts/memory/OBSERVATIONS.md`，agent 主动检索
- **自动积累**：`periodic_jobs/ai_heartbeat/` 保留 observer（L1，当天观测）与 reflector（L2，每周反思）两种任务；默认由 SessionStart hook 按到期状态提醒，真正的执行入口是当前 chat 中的 `/ai-heartbeat`，cron 只是可选增强

## Safety

- Don't exfiltrate private data. Ever.
- Don't run destructive commands without asking.
- When in doubt, ask.