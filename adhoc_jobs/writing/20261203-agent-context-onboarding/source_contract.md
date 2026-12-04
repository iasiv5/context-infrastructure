# Source Contract · 20261203-agent-context-onboarding

> 本契约只收录可与 D:\_context-infrastructure 仓库对照验证的事实。写手引用任何数字、路径、归属前，以本契约为唯一基准；正文不得出现本契约之外的新事实断言。

## A. 仓库事实（本文的主证据）

A1. 仓库根 `AGENTS.md` 是 agent 会话入口，规定每次会话启动先读 5 份文件：`rules/SOUL.md`、`rules/USER.md`、`rules/WORKSPACE.md`、`rules/COMMUNICATION.md`、`rules/skills/INDEX.md`。

A2. 写作类任务启动前强制运行 `python tools/install_overlays.py --check`，退出码非 0 视为阻塞（overlay 缺失则写作 skill 不可用）。

A3. 三层记忆架构（`AGENTS.md` §Memory System）：
- L3：`rules/` 下所有文件，全局约束，每次会话被动加载；
- L1/L2：`contexts/memory/OBSERVATIONS.md`，动态记忆，agent 主动检索。

A4. 公理库 `rules/axioms/INDEX.md`：共 43 条，分五类：AI/Agentic 13 条、技术决策 9 条、管理/工作哲学 10 条、信任与验证 5 条、跨域隐喻 6 条。公理定位：从个人经历提炼的决策原则，是思考层（为什么），区别于 skills（执行层，怎么做）。

A5. SessionStart hook 自动执行 `heartbeat_preflight.py`，检查 observer（L1，当天观测）与 reflector（L2，每周反思）是否到期并提醒。

A6. 外部写作管线（本仓实际运行）：五契约 = `source_contract.md`、`writing_brief.md`、`audience_contract.md`、`voice_contract.md`、`content_map.md`；四阶段 = 结构稿 `draft.md` → 事实回查 → 声线重写 `naturalize.md` → 事实漂移核查；双终局 Gate = `external_prose_lint_cli` 机械扫描 + 独立盲冷读，冷读返回 BLOCK 时禁止放行。

A7. 语气档案 `contexts/profiles/iasi_voice_profile.md`：基于 87 篇本人文章样本建档（2026-11-02 复审 v2，标准为 `rules/COMMUNICATION.md` 语言底线 + humanizer-zh 31 条模式）。

## B. 主人身份事实（`rules/USER.md`）

B1. 固件专家（BIOS/BMC 方向）、AI 实践者、IASI.AI 公众号主理人。
B2. 当前项目与关注点：Agentic Coding 最佳实践；固件开发 Harness engineering（把 AI 集成进 BIOS/BMC 开发流程）。

## C. 可引用的已发布内容（引用时按原句，不得改写意思）

C1. 20260617 Harness Engineering 演讲稿原句：「模型会越来越强，各家最终都会用上差不多水平的模型。真正拉开差距的，是 Harness 做得好不好。」

C2. 20260829 ob-harness 实战原句（踩坑战例）：「最开始想省事，直接对整个目录建软链。实测表明，DSH 会遍历目录下的每一个文件，`.claude/skills/` 里的文档全被误当成 Skill 候选去解析，直接刷了一屏的 Warning。桥必须逐条搭建。」

## D. 待主人补充的素材（正文如需再启用）

D1. 固件场景第一手 Agent 翻车与修复战例（BMC/BIOS 具体故事）：暂无素材，短文默认不启用；若主人提供，进 H2-3。
D2. 固件场景的约束（vendor BSP 的喂法、NDA 文档模型看不见、板子不在手上的验证鸿沟）在正文中处理为经验共鸣式描述（读者亲历），不做量化断言，不虚构具体战例。

## E. 强度约束

E1. 「上下文工程 = 新人管理」是本文 thesis（观点），不是测量结论；不得写成「实测证明」。
E2. 仓库事实只描述「我在自己环境里这么做」，不外推为「所有人必须这么做」。
