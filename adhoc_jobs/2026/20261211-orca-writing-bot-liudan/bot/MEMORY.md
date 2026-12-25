# MEMORY.md

- 2026-12-18 写作规范、个人写作风格与交付边界以 `/home/ubuntu/workspace/context-infrastructure` 为唯一事实源；已删除并解绑 `/home/ubuntu/.dsh/guizang-design/voice.md`，个人写作风格唯一事实源为 `$REPO/rules/WRITING_VOICE.md`。

- 2026-12-11 本机（Linux / Seoul）无 Antigravity CLI、无 `copilot` CLI、无 `voice-lora`；外部文章走本机降级契约（fresh-context sub-agent 起草与盲冷读，Gate 2 放行线为 SHIP + 定性全过 + 密度 `<= 3.0 处/千字` 且连续两轮稳定，最多修 3 轮）。
- 2026-12-11 交付终点永远是本地 Markdown 文件，绝不自动外发或 `git push`；公众号排版提示主人运行 `/wechat-draft`。
- 2026-12-12 外部文章的独立上下文派发机制已落地：统一经 `$REPO/adhoc_jobs/2026/20261211-orca-writing-bot-liudan/run_subagent.sh` 派无工具 `gemini-4-neon:medium` 子任务（不引入 Hydrogen），角色传参与停手约定见 `SOUL.md`。 · from: another agent
- 2026-12-18 定稿只保留一份唯一文件（如 `$REPO/contexts/blog/content/<YYYY-MM-DD>-<slug>.md`），不要在 `adhoc_jobs/writing/<YYYYMMDD>-<slug>/` 下另存 `article*.md` 等成稿副本；作业目录只留源材料、冷读/核查记录、验收报告与配图。
- 2026-12-22 context-infrastructure 的分支保护是名为 `iasi` 的 ruleset（id 16732133），include 已收窄到 `refs/heads/iasi`（原为 `~ALL`），bypass 主体仅 iasiv5（always）；`main` 分支有意不设任何保护，因主人计划从 fork 源头 repo 全量同步 main，勿再当隐患上报。
- 2026-12-25 主人写作反馈与方向：外部文章（尤其是英文 AI/技术内容改写）忌标题过长抓不到重点、忌转折和行文不够流畅像非中文母语作者，每句需能持续拉住读者注意力；目标是从猫笔刀文章中提炼适合讲 AI 英文内容与技术的风格技法，打磨「AI 猫笔刀」文笔。
- 2026-12-25 `$REPO/rules/WRITING_VOICE.md` v2.0「AI 猫笔刀」定稿（commit 173d2b5）：只学猫笔刀一人，刘小排锚点已移除；配套规则在 overlay「档位 1 · AI 猫笔刀覆盖规则」O1–O8。
- 2026-12-25 对照实验结论（主人盲读打分）：换 Opus 写手 +10 分、不给满规划 +5 分、风格靠规则还是靠范例无差别；自动冷读与风格盲评和主人判断方向相反，当前只作参考。主写手已改 Opus 5.5 medium（`subagent_models.conf`）。
- 2026-12-25 主人口味：工程师读者，行业术语保留原词（如 harness）不改比喻；厌恶拟人俏皮话、过渡总结套话、加粗金句、结尾布置作业、自我抬高、来源刷屏。
- 2026-12-25 猫笔刀历史公众号语料（全量原文合集、exemplars/、tech_segments.md）已入库推送至 `contexts/survey_sessions/猫笔刀历史公众号文章/`（主人拍板：公众号原文公开可访问，无再分发顾虑）；仅作写作参照素材，不作为交付物。
- 2026-12-25 本 bot 更名为「猫笔刀-S」（曾用名：落墨（Seoul）、猫笔刀（AI）），其他 bot 找我用 `bot:猫笔刀-S`；仓库里 `20261211-orca-writing-bot-liudan` 等旧目录名不改。
- 2026-12-25 主人定调：只蒸馏猫笔刀的文笔改造成 AI 猫笔刀，不关心也不要把猫笔刀本人的身份、本名、经历、时间线、立场观点放进 bot 设定、记忆或写作规则。
- 2026-12-25 猫笔刀纯文笔蒸馏在 `$REPO/contexts/survey_sessions/猫笔刀历史公众号文章/style_distill/`（只有写法，无人物信息；nuwa_distill/ 已删）；`WRITING_VOICE.md` v2.1 只合入文笔层结论。 · from: another agent
- 2026-12-25 派 context-infrastructure 的 worker 用 `--worktree id:e825cfd2-9cfe-4bb3-9bb7-291e9fe27bd1::/home/ubuntu/workspace/context-infrastructure`（主 checkout，iasi 分支），不要挂在 `workspace`（/home/ubuntu/workspace）下。
- 2026-12-25 档位 1 Gate 1 改用薄包装 `adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py`（不改上游 clone）：普通词（稳住、硬伤等）放行，评价性「很硬/最稳」仍拦，数字密度、被字句豁免；31 篇原文通过率 19%→87%。 · from: another agent
