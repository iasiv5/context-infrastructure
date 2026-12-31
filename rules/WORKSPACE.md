# WORKSPACE.md - 目录路由速查

目标：让 AI 每轮 session 都能快速知道"去哪里找/放什么"。**找任何文件前先查这里。**

## 路由规则

### 项目与代码
- 写文章的任务留档：`adhoc_jobs/writing/<YYYYMMDD>-<slug>/`（brief、草稿、验收、审阅记录）；成稿进 `contexts/blog/content/<YYYY-MM-DD>-<slug>.md`
- 写代码 / 工具类一次性项目：`adhoc_jobs/<project>/`
- 存量留档（不搬迁，新内容按上面两条走）：`adhoc_jobs/articles_archive/`（2026-05 及更早的文章）、`adhoc_jobs/2026/`（2026-05 起的文章与讲稿，以及两个 orca bot 项目目录）；`adhoc_jobs/scripts_archive/`、`adhoc_jobs/webpage/` 是早期迁移来的零散归档
- 工具脚本：`tools/`（fork 自有 `tools/check_repo_health.py`、`tools/install_overlays.py`、`tools/cold_read_gate.py`、`tools/render-cards.sh`、`tools/heartbeat_hook.sh`，单元测试在 `tools/tests/`；其余为上游带来的个人工具）
- 定时任务：`periodic_jobs/`
- 外部 skill overlay 清单与一键安装：`.github/deps.yml` + `python tools/install_overlays.py`（没有 `python` 命令的机器用 `python3`；新机器 setup 先跑它，`--check` 只校验）
- 本机临时产物（.gitignore 排除，可随时重建）：`local-tests/`（卡片渲染输出）、`.cache/`（字体缓存）

### 知识与记录
- 文章成稿：`contexts/blog/content/`（任务留档在 `adhoc_jobs/writing/`）
- 通用调研报告：`contexts/survey_sessions/`
- WRITING_VOICE 证据底稿：`contexts/survey_sessions/猫笔刀历史公众号文章/`（31 篇语料与 `style_distill/` 蒸馏文档）
- 语气档案 / 写作声线事实源（WRITING_VOICE，AI 猫笔刀）：`rules/WRITING_VOICE.md`
- 每日日志：`contexts/daily_records/`
- 设计文档归档：`docs/specs/`、`docs/plans/`（2026-05 至 06 的历史设计与计划，均已落地，其中引用的旧路径以当时为准）；`docs/SKILL_ECOSYSTEM.md`、`docs/CRONTAB.md` 是上游文档
- AI 会话归档：`contexts/ai_sessions/<source>/`（使用 ai_session_export 生成；搜索流程见 `rules/skills/ai_session_search_archive.md`）

### 系统与规则
- 可复用技术方案 / Skill：`rules/skills/`
- 斜杠命令两入口（Claude Code / DeepSeek Harness）：`.claude/commands/<n>.md` + `.dsh/skills/<n>.md`（DSH 入口是带 `name`/`description` frontmatter 的裸 .md，命令即 skill，`/name` 即调用；两入口互不引用、内容靠手工保持同步，共同事实只放中立合同如 `periodic_jobs/` SOP）
- 核心公理（Axioms）：`rules/axioms/`
- 记忆系统：`contexts/memory/` + `periodic_jobs/ai_heartbeat/`

### 独立子仓（.gitignore 排除跟踪，物理相邻但 git 独立）
- `ob-harness/` → OpenBMC harness 专用仓（自带 heartbeat：`ob-harness/contexts/memory/OBSERVATIONS.md`；主仓 observer 只记指针条目，子仓细节去子仓记忆查）
- `external_skills/` → 外部 skill 本地 clone + overlay（writing-skill、ai-agent-cli-skill 等；overlay 机制见 `rules/skills/bestpractice_external_skill_overlay.md`）
- `m/` → iasi 插件 marketplace 子仓（brainstorming/grilling/writing-plans 等 skill 的上游）
- `adhoc_jobs/harnessmm_mechanism/` → harnessmm 专用仓（远端 iasiv5/harnessmm；嵌套在 adhoc_jobs 下但 git 独立，自带 `.venv`）

## 命名规则
- 写作任务目录与文章文件：日期前缀 + 小写 slug（`20261227-xqc-ai-labor/`、`2026-12-27-xqc-big-labor.md`），标题可含中文
- 其余目录与文件名：小写，用下划线或连字符
- 临时一次性项目：`tmp_<name>/`

## Python 环境
- 根目录 `.venv/` 为工作区级环境，用 `uv pip install` 管理依赖
- 没有 `.venv` 的机器（如 Linux 服务器）：心跳 preflight 与 `tools/check_repo_health.py` 只依赖标准库，用系统 `python3` 直接跑；需要 pytest 的测试要先装依赖
- 需要隔离时在 `adhoc_jobs/<project>/.venv/` 建独立环境

## 快速查询

- `iasi.AI 编辑部` / `orca-writing-bots` → `adhoc_jobs/2026/20261203-orca-writing-bots-team/`（Orca 公众号写作 4-Bot 同步脚本 `orca_team_sync.py`、`team.json` 与 `templates/*.SOUL.md.tmpl`）+ `tools/cold_read_gate.py`（Gate 2 群外自动化真盲读脚本）
- `流丹` / `liudan` → `adhoc_jobs/2026/20261211-orca-writing-bot-liudan/`（本机极简单兵写作 Orca Bot：0 自定义 skill、薄 `SOUL.md`、极简 `MEMORY.md`、`gate2_density.py` 与 `orca_bot.py`）

<!-- 随着你的项目增长，在这里添加活跃项目的快捷路由 -->
<!-- 格式：- `project-name` → `adhoc_jobs/project_name/` (说明) -->
<!-- 示例：- `weather monitor` / `weather_monitor` → `adhoc_jobs/weather_monitor/`（家庭气象数据采集与告警） -->