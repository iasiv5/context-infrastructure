# ob-harness 事实核对记录

- 日期：2026-12-21
- 对象：讲稿《2027 趋势展望（二）｜Agent Native：让仓库自己会教 Agent》原稿里关于 ob-harness 的 14 条陈述
- 方式：只读核对 worker（Orca dispatch `ctx_1a1210dc907f`，补发 `ctx_2366a217e963`），逐条读 `/home/ubuntu/workspace/ob-harness` 取证，未改动该仓库任何文件
- 结论：13 条一致，1 条不一致（C3），1 条建议补全（C12）。两处都已改进定稿。

| # | 讲稿陈述 | 结论 | 证据 |
|---|---|---|---|
| C1 | ob-harness 是 OpenBMC 开发工作台，用 Claude Code、Copilot 或 DeepSeek Harness 打开即可自然语言驱动 | 一致 | README.md:21 |
| C2 | 场景索引里同一能力对应 `./ob build` 和「帮我构建 romulus 的镜像」 | 一致 | README.md:38 表格第 2 行；路由依据 AGENTS.md:39-41「ob 优先」、README.md:50 |
| C3 | AGENTS.md 只有 50 行 | 不一致 | `wc -l` 实测 55 行 |
| C4 | 开工先读 5 份核心规则：我是谁、在帮谁、目录在哪、怎么沟通、有哪些技能 | 一致 | AGENTS.md:9-13；`rules/01_SOUL.md`、`02_USER.md`、`03_WORKSPACE.md`、`04_COMMUNICATION.md`、`05_KNOWHOW_INDEX.md` |
| C5 | 其余按需检索；找文件先查路由表再搜索，不全盘 grep | 一致 | AGENTS.md:19、AGENTS.md:48、01_SOUL.md:58 |
| C6 | 环境动作都走 `./ob`，先看 `--help`，不手写 bitbake | 一致 | README.md:60、AGENTS.md:41 |
| C7 | 退出码 3 = 前置缺失，补齐后重试 | 一致 | README.md:133-138、`rules/knowhow/bestpractice_06-ob_first.md`「exit-code 契约」节 |
| C8 | 改完重建镜像、部署 QEMU、跑基线探测，形成 Agent 自己能走完的闭环 | 一致（拼合口径） | README.md:47-48 场景 11/12、bestpractice_06 按码回退协议；仓库里没有单句原话 |
| C9 | `ob` 自身由四层测试 + 质量门禁 + CI 兜底 | 一致 | README.md:61；四层为 protocol / unit / orchestration / integration |
| C10 | 先找根因，再做最小改动，再跑可执行验证 | 一致 | AGENTS.md:36 |
| C11 | docs/specs、docs/plans 是冻结的历史决策记录，刻意排除出语义索引 | 一致 | `rules/03_WORKSPACE.md`:28-29、33-34；`.vscode/settings.json`:7-8 |
| C12 | 判断现状以代码、recipe、配置、日志为准 | 一致，但漏了 service | `rules/03_WORKSPACE.md`:35 原文「以代码、recipe、service、配置、日志为准」 |
| C13 | Skill 写目标 + 验收标准 + 可用资源 + 输出规格，不写步骤；渐进式披露 | 一致 | `rules/knowhow/bestpractice_01-knowhow_writing.md`、`rules/05_KNOWHOW_INDEX.md`:55-58 |
| C14 | ob-harness 是独立外挂仓库，混放个人公理、偏好与 OpenBMC 领域知识 | 一致（结构证据） | README.md:28、`rules/03_WORKSPACE.md`:14、45；`rules/axioms/`、`rules/02_USER.md`、`contexts/knowhow/`、`rules/knowhow/`、`.claude/skills/` |

## 已落进定稿的修正

- C3：「只有 50 行」改为「只有 50 来行」，投影同步。行数会随 AGENTS.md 的改动变化，这个写法到 59 行都成立；要写精确值就填 55。
- C12：「以代码、recipe、配置、日志为准」补上 service，投影与讲稿同步，与规则原文一致。

## 主讲人知悉即可

- C7：主表退出码为 0 成功、1 失败、2 用户取消、3 前置缺失。`test-qemu` 另有一套：0 全部适用 AR 通过，1 有适用 AR 失败（BMC 不满足基线，并非工具损坏），3 前置缺失或探测中基础设施错误。
- C8：exit 3 时规则要求读 `ob` 打印的 remedy line，照它补前置再重跑，不转手动。可以作为 P8「会说话的接口」的现成例子。
- C14：「外挂」是讲稿的概括，不是仓库原话。
