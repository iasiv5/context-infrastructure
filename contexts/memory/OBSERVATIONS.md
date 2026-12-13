# Memory Observations

这是三层记忆系统的动态记忆日志。observer 会把当天观测追加到这里；reflector 会回看这里的近期内容，清理低价值项，并据此产出规则晋升与报告。默认触发方式是 SessionStart hook 在会前提醒用户于当前 chat 显式运行 `/ai-heartbeat`，observer / reflector 的状态由 `heartbeat_status_cli.py` 自动记账。

## 格式说明

每个日期条目格式如下：

```raw
Date: YYYY-MM-DD

🔴 High: [方法论/约束] 描述
🟡 Medium: [项目状态/决策] 描述
🟢 Low: [任务流水] 描述
```

### 优先级定义

- **🔴 High**：跨项目通用的经验教训、硬性约束、影响系统架构的重大决策。永久保留，候选晋升为 axiom 或 skill。
- **🟡 Medium**：活跃项目的关键进展、技术决策背景、未来几周仍需参考的信息。
- **🟢 Low**：日常任务流水、瞬时 debug 记录、临时上下文。定期垃圾回收。

## 如何加载记忆

不要全文加载这个文件（可能很大）。按需检索：

```bash
# 搜索特定主题
grep -n "关键词" contexts/memory/OBSERVATIONS.md

# 搜索最近 N 天
grep -A 20 "Date: $(date -v-7d +%Y-%m-%d)" contexts/memory/OBSERVATIONS.md
```

或使用语义搜索做跨日期语义检索（安装 [semantic-search-skill](https://github.com/grapeot/semantic-search-skill)）。

---

<!-- 以下是记录区域，由 /ai-heartbeat 追加与整理 -->

Date: 2026-05-27 ~ 2026-08-24（2026-10-25 reflector 合并归档）

🟡 Medium: [ob-harness 里程碑链] 种子骨架（05-29，context infrastructure 骨架可移植性首次验证）→ 更名 ob-harness 并完成 init/build/status 工作台（06-09）→ V1.1 引入 QEMU 启停（06-13）→ V1.2 物理分层重构 + 退出码 0/2/3/1 协议 + 四层测试体系（06-21）→ ob dev 进入源码深水区（07-20，PR #21）→ test-qemu 基线测试框架（08-24，PR #42~#45）。架构与评审细节一律以子仓 `ob-harness/contexts/memory/OBSERVATIONS.md` 为权威，主仓只留里程碑指针。
🟡 Medium: [harness engineering 叙事线] BU6 分享会 PPT 与 14 页演讲稿（06-13/06-18，主线收口为"如何把固件经验写进平台与流程"）→ Prompt/Context/Harness/Loop 关系图资产（07-05）→ 《AI 采纳的阶梯》翻译+iasi-remix（07-20，分水岭是机器校验机器的闭环与信任迭代速度）→ IPDD 收口线（07-21 Plan First→SDD→IPDD；07-29 重定义为 Intent & Plan Driven Development；07-30 与 GitHub 官方博客互证，共同内核"锁定变量、降方差"）→ 持续重构工作流三连文（07-03，pick-one-arch-task 流水线）与 GDD/know-how/防过度设计四连文（08-06）。全部文章落盘 `adhoc_jobs/2026/`，当前叙事状态：约束越做越薄、方向越做越锋利。
🔴 High: [harness 互检方法论] （08-06）用外部 harness（better-harness 五维）反向体检 ob-harness 得 65/100：有效诊断不是看文档严密程度，而是对照"文档承诺 vs 门禁实际触发面"的落差——Stop hook 自检只覆盖 `ob/lib`，know-how 与 tools 的改动收口不到验证；任务理解扎实不等于变更验证到位，缺口总在最后一公里。与 07-29 reviewer gate / test-mapped failure mode 判据互补，构成可复现的假门禁诊断路径。
🟡 Medium: [skill 与写作体系里程碑（内容以 skill 文件与文章本体为权威）] skill 生态模型确立（05-27 image-generation 拆分起步，延续 Tavily/Stripe/PPTX 路径）→ internal writing 视觉认知负载三层构架与三公理（06-15）→ 外部写作模块化重构 + workflow_external_thesis_mining 判断层 + Antigravity CLI 接入（07-16）→ 内部写作"项目上下文 vs 概念上下文"分离与双层结论原则（07-16）→ external prose lint CLI 确定性自查闭环（08-06，PR #84，Round 4 强制 CLI 自查）→ m/ 子仓 brainstorming/grill 双设计轨道 + 单向 pull handoff + reviewer gate / test-mapped failure mode 判据（07-29，ADR 0001 与 m/GLOSSARY.md 为权威）→ 认知画像工作流 Round 驱动迭代引擎（07-29）。
🟡 Medium: [LLM cache billing 实测结论] （06-30）基于 ob-harness 41 个会话日志：输入 token 约为输出的 87 倍、总体缓存命中率 93.6%、百轮以上长会话 94.4%，prompt caching 是重上下文 agent 工作流成本可承受的关键机制（分析见 `adhoc_jobs/2026/20260624-llm_cache_billing_analysis.md`）。
🟡 Medium: [欧盟 CRA 合规背景] （07-14 科普文）安全责任从出厂前测试延伸到产品全生命周期；固件/BMC 产品出口欧盟关键节点：2026-09-11 漏洞通报时钟已开启、2027-12-11 起未贴 CE 不得进入欧盟市场（文章 `adhoc_jobs/2026/20260713-eu-cra-kepu.md`）。

Date: 2026-10-04 ~ 2026-11-02（2026-10-25 / 11-08 reflector 合并归档）

🟡 Medium: [iasi 跟踪 main 第 14~19 次同步锚点] #14 `72a0bd9`←`e2d50ae`（11 提交 PR #99–#104，iOS skills 外部化到 ios-development-skill）；#15 `7ba1000`←`0656c59`（9 提交 PR #105–#109，零冲突）；#16 `4abd542`←`bb5bebe`（9 提交 PR #110–#114，零冲突）；#17 `9702efd`←`c747317`（18 提交 PR #115–#126：9 个 skill 生态条目 + compressor.md 迁出外部 repo；唯一实质冲突 AGENTS.md 2 hunks 逐段合并——Sub-agent 模型路由取 fork、高能力模型工作模式采纳 main #118 委派澄清，处置基准见 `9702efd` commit message）；#18 `ab5f207`←`cbb596f`（2 提交 PR #127，零冲突）；#19 `75891bf`←`6811a4f`（2 提交 PR #128：SKILL_ECOSYSTEM.md 新增 live2d-modifier-skill 条目，零冲突纯增益）。已知分叉点清单自 #17 确立且后续各次零冲突同步持续确认不变：首位 AGENTS.md 两节（Sub-agent 模型路由 / 高能力模型工作模式），其次 INDEX.md fork 专属条目区；各次 overlay refresh 均完成。

<!-- 2026-10-25 reflector GC：将 05-27~08-24 的 21 个条目折叠为 6 条合并记录（ob-harness 里程碑链 / harness engineering 叙事线 / harness 互检方法论 / skill 与写作体系里程碑 / LLM cache billing / EU CRA 背景），详情以子仓 memory、adhoc_jobs 文章本体与 rules/skills 文件为权威；10-04/10-08/10-16 三次同步摘要折叠为 #14~#16 锚点单条（沿用 09-07 GC"保留近期锚点、折叠历史摘要、当天新鲜观测不折叠"口径），10-09 GHC prompt 格式条目保留。被删 🔴（05-29 种子骨架、05-31 心跳状态闭环、06-04 跨平台重构、06-09/06-13 ob 爆发期与 V1.1、06-15 internal writing 构架、07-29 双设计轨道）均已由 SOP/入口文件/skill 文件/子仓 memory 固化，或已并入上方里程碑链。无 🟢 条目需要回收；未新增 rules/ 晋升（本次 merge 分叉点处置已由 bestpractice_forked_upstream_sync 流程 + commit message + memory 清单覆盖）。observer 因当天条目已存在记 skipped。继承 2026-09-07/09-15 两轮 GC 注记所涉条目均已消化。-->

<!-- 2026-11-08 reflector GC：#17（10-25）与 #18（11-02）两条全文折叠并入上方「第 14~18 次同步锚点」单条（沿用 09-07 / 10-25 GC 口径：保留近期锚点、折叠历史摘要、当天新鲜观测不折叠），#17 的 AGENTS.md 冲突处置要点与已知分叉点清单保留在锚点行内，权威处置基准仍是 `9702efd` commit message；10-09 GHC prompt 格式条目继续保留（迁移已由 .claude/commands/ 结构固化，下次 GC 可评估丢弃）；无 🟢 条目需要回收；无新 rules/ 晋升（同步流程与 overlay 陷阱均已由 bestpractice_forked_upstream_sync / bestpractice_external_skill_overlay 固化）；当天 #19 新鲜观测不折叠。-->

<!-- 2026-12-11 reflector GC：#19（11-08）折叠并入上方「第 14~19 次同步锚点」单条（沿用 09-07 / 10-25 / 11-08 口径），#19 的 overlay refresh 细节（writing-skill df2f0a0→35f100f 内容层变更）以 `b5ddcbf` commit 为权威；11-08 GC 预留评估的 10-09 GHC prompt 格式条目本轮丢弃——迁移已由 .claude/commands/（ai-heartbeat / wen-zhang-rui-ping 双命令就位）结构固化，记忆层不再保留指针；#20（12-07）与 #21（12-11 当天）保留为近期新鲜观测；无 🟢 条目需要回收；无新 rules/ 晋升（同步流程、overlay 陷阱、已知分叉点清单均已由 bestpractice_forked_upstream_sync / bestpractice_external_skill_overlay / 6fe16eb commit message 固化；上游两段式 reflector 设计维持「已记未采」，待主人决策是否采纳为 /ai-heartbeat 演进方向）。observer 因当天条目已存在记 skipped。-->

Date: 2026-12-07

🟡 Medium: [iasi 跟踪 main 第二十次同步（4 冲突：v0 legacy 脚本区分叉首次触发）] merge commit `6fe16eb` 合并 `origin/main` `74511fb`（从上次基线 `75891bf` 增量 6 个提交：PR #129 reflector 两段式 propose/apply、PR #130 GPT-6.2 SOL 路由、PR #131 微信真机操作 skill 收录）。#17 以来首次实质冲突，4 处全部同一根因——main 原地升级 `src/v0/reflector.py`（两段式 RULE_CANDIDATES.md 人批阅流），而 fork 已在 `85e6317` 把 v0 OpenCode 代理脚本归档进 `_legacy_opencode/`、心跳入口重建为 preflight + chat 内 `/ai-heartbeat`：reflector.py modify/delete 保留 fork 删除（不把升级移植进冻结归档）；README src/v0 树、CRONTAB AI Heartbeat 节、KNOWLEDGE_BASE 4.2 节均保留 fork 版（main 侧描述的是 fork 已归档脚本的 cron 流）。处置基准见 `6fe16eb` commit message。**已知分叉点清单新增一类**：v0 legacy 脚本区（main 在旧路径原地改，fork 已归档/迁移）——排在 AGENTS.md 两节与 INDEX.md fork 专属条目区之后。上游两段式设计（规则改动必须人批准、候选留出处可撤销）是 `/ai-heartbeat` skill 的候选演进方向，已记未采。auto-merge 语义抽查通过：workflow_astra_coordinator.md fork 侧无实质改动、GPT-6.2 路由干净采纳；SKILL_ECOSYSTEM.md 纯 main 增益。overlay refresh：writing-skill `35f100f`→`cf0bcc0`（PR #39 禁「立一把尺子」比喻 lint，`src/writing_skill/rules.py` +9 属 src 变更，主力机需 `pip install -e .` 重装；本机无 pip 按已知陷阱 CLI 层留主力机；install_overlays --check 全部就绪）。下次增量起点锚定 `6fe16eb`。

Date: 2026-12-11

🟡 Medium: [iasi 跟踪 main 第二十一次同步（already-up-to-date，零新增提交）] `origin/main` 仍停在 `74511fb`（即 merge-base），上次 `6fe16eb` 合并后 main 无新增提交，无 merge commit 产生，基线锚点保持 `6fe16eb` 不动。按 bestpractice_forked_upstream_sync 验收标准未短路：机械体检 `check_repo_health.py --post-sync` 通过（236 个 .md 无冲突标记、INDEX 45 链接可达、锚点可达 HEAD 且 origin/main 零领先）；overlay refresh——writing-skill 仍为 `cf0bcc0`（fetch 无新提交，stub 路由表路径全部可达，`install_overlays --check` exit 0），本机仍无 pip，第 20 次同步记录的 src 层重装（PR #39 rules.py）继续留在主力机。已知分叉点清单不变。下次增量起点仍锚定 `6fe16eb`。

Date: 2026-12-13

🟡 Medium: [hook 清单 schema 适配（未提交）] `.github/hooks/ai-heartbeat.session-start.json` 工作树改动：`SessionStart`→`sessionStart`、移除 `windows`/`linux` 平台键改为 `command` + `bash` echo 回退、`timeout`→`timeoutSec`、顶层新增 `version: 1`——宿主 hook manifest 格式对齐，属提醒面载体变更，heartbeat 状态链（preflight/status_cli）未动。改动待提交。
🟡 Medium: [模型分层周末实验文章收口（12-12 晚，24h 窗口补记）] commit `7c82314` 落盘《周末实验：让便宜模型干体力活，贵模型只管拍板》至 `contexts/blog/content/2026-12-12-model-tiering-weekend-lab.md`，连同流丹独立子代理派发脚本（`run_subagent.sh`）与完整任务留档（`adhoc_jobs/writing/20261212-model-tiering-weekend-lab/`，brief/验收/4 轮冷读/6 份草稿）。实测结论：按 token 计费后模型分层的拦路项是 Harness 三件事——任务分派标准、只读权限锁死、停手条件写法。记忆池 12-12 当天无条目，本次补记。
