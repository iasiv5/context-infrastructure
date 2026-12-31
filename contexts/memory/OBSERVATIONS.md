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

# 先列出所有日期头，定位后再看某一天的内容
grep -n "^Date:" contexts/memory/OBSERVATIONS.md
grep -A 20 "Date: YYYY-MM-DD" contexts/memory/OBSERVATIONS.md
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

Date: 2026-10-04 ~ 2026-12-11（2026-10-25 / 11-08 / 12-31 reflector 合并归档）

🟡 Medium: [iasi 跟踪 main 第 14~19 次同步锚点] #14 `72a0bd9`←`e2d50ae`（11 提交 PR #99–#104，iOS skills 外部化到 ios-development-skill）；#15 `7ba1000`←`0656c59`（9 提交 PR #105–#109，零冲突）；#16 `4abd542`←`bb5bebe`（9 提交 PR #110–#114，零冲突）；#17 `9702efd`←`c747317`（18 提交 PR #115–#126：9 个 skill 生态条目 + compressor.md 迁出外部 repo；唯一实质冲突 AGENTS.md 2 hunks 逐段合并——Sub-agent 模型路由取 fork、高能力模型工作模式采纳 main #118 委派澄清，处置基准见 `9702efd` commit message）；#18 `ab5f207`←`cbb596f`（2 提交 PR #127，零冲突）；#19 `75891bf`←`6811a4f`（2 提交 PR #128：SKILL_ECOSYSTEM.md 新增 live2d-modifier-skill 条目，零冲突纯增益）；#20 `6fe16eb`←`74511fb`（6 提交 PR #129–#131：reflector 两段式 propose/apply、GPT-6.2 SOL 路由、微信真机操作 skill 收录；#17 以来首次实质冲突 4 处同根因——main 原地升级 fork 已归档的 v0 legacy 脚本区，全部保留 fork 删除，处置基准 `6fe16eb` commit message）；#21 already-up-to-date 零新增提交（无 merge commit）。已知分叉点清单三类：首位 AGENTS.md 两节（Sub-agent 模型路由 / 高能力模型工作模式），其次 INDEX.md fork 专属条目区，第三 v0 legacy 脚本区（main 在旧路径原地改，fork 已归档/迁移）；当前同步基线锚定 `79962a2`，overlay writing-skill `cf0bcc0`（PR #39 rules.py 属 src 层变更，主力机待 `pip install -e .` 重装，本机无 pip），其余各次 overlay refresh 均完成。

<!-- 2026-10-25 reflector GC：将 05-27~08-24 的 21 个条目折叠为 6 条合并记录（ob-harness 里程碑链 / harness engineering 叙事线 / harness 互检方法论 / skill 与写作体系里程碑 / LLM cache billing / EU CRA 背景），详情以子仓 memory、adhoc_jobs 文章本体与 rules/skills 文件为权威；10-04/10-08/10-16 三次同步摘要折叠为 #14~#16 锚点单条（沿用 09-07 GC"保留近期锚点、折叠历史摘要、当天新鲜观测不折叠"口径），10-09 GHC prompt 格式条目保留。被删 🔴（05-29 种子骨架、05-31 心跳状态闭环、06-04 跨平台重构、06-09/06-13 ob 爆发期与 V1.1、06-15 internal writing 构架、07-29 双设计轨道）均已由 SOP/入口文件/skill 文件/子仓 memory 固化，或已并入上方里程碑链。无 🟢 条目需要回收；未新增 rules/ 晋升（本次 merge 分叉点处置已由 bestpractice_forked_upstream_sync 流程 + commit message + memory 清单覆盖）。observer 因当天条目已存在记 skipped。继承 2026-09-07/09-15 两轮 GC 注记所涉条目均已消化。-->

<!-- 2026-11-08 reflector GC：#17（10-25）与 #18（11-02）两条全文折叠并入上方「第 14~18 次同步锚点」单条（沿用 09-07 / 10-25 GC 口径：保留近期锚点、折叠历史摘要、当天新鲜观测不折叠），#17 的 AGENTS.md 冲突处置要点与已知分叉点清单保留在锚点行内，权威处置基准仍是 `9702efd` commit message；10-09 GHC prompt 格式条目继续保留（迁移已由 .claude/commands/ 结构固化，下次 GC 可评估丢弃）；无 🟢 条目需要回收；无新 rules/ 晋升（同步流程与 overlay 陷阱均已由 bestpractice_forked_upstream_sync / bestpractice_external_skill_overlay 固化）；当天 #19 新鲜观测不折叠。-->

<!-- 2026-12-11 reflector GC：#19（11-08）折叠并入上方「第 14~19 次同步锚点」单条（沿用 09-07 / 10-25 / 11-08 口径），#19 的 overlay refresh 细节（writing-skill df2f0a0→35f100f 内容层变更）以 `b5ddcbf` commit 为权威；11-08 GC 预留评估的 10-09 GHC prompt 格式条目本轮丢弃——迁移已由 .claude/commands/（ai-heartbeat / wen-zhang-rui-ping 双命令就位）结构固化，记忆层不再保留指针；#20（12-07）与 #21（12-11 当天）保留为近期新鲜观测；无 🟢 条目需要回收；无新 rules/ 晋升（同步流程、overlay 陷阱、已知分叉点清单均已由 bestpractice_forked_upstream_sync / bestpractice_external_skill_overlay / 6fe16eb commit message 固化；上游两段式 reflector 设计维持「已记未采」，待主人决策是否采纳为 /ai-heartbeat 演进方向）。observer 因当天条目已存在记 skipped。-->

<!-- 2026-12-31 reflector GC：#20（12-07）与 #21（12-11）折叠并入上方「第 14~21 次同步锚点」单条（沿用 09-07 / 10-25 / 11-08 / 12-11 口径），#20 的 4 冲突要点与 v0 legacy 分叉点类别保留在锚点行内，权威处置基准仍是 `6fe16eb` commit message；基线锚点 `6fe16eb` 与 overlay 主力机待重装事项上移锚点行；上游两段式 reflector 设计维持「已记未采」（见 12-11 GC 注记）。12-13 hook 清单条目修订陈旧「未提交」标注（已随 `e454b33` 提交）并压缩；模型分层补记条目保留；12-31 当天新鲜观测不折叠；无 🟢 需回收；无新 rules/ 晋升（v0 legacy 分叉点类别暂由锚点行 + `6fe16eb` commit message 承载，经下次 sync 实战验证后再议是否写入 bestpractice_forked_upstream_sync）。本轮 observer 实际执行并写入当天条目（非 skipped）。-->

Date: 2026-12-13

🟡 Medium: [hook 清单 schema 适配（已提交 `e454b33`）] `.github/hooks/ai-heartbeat.session-start.json` 宿主 hook manifest 格式对齐（`SessionStart`→`sessionStart`、移除平台键改 `command` + `bash` echo 回退、`timeout`→`timeoutSec`、顶层 `version: 1`），属提醒面载体变更，heartbeat 状态链（preflight/status_cli）未动。
🟡 Medium: [模型分层周末实验文章收口（12-12 晚，24h 窗口补记）] commit `7c82314` 落盘《周末实验：让便宜模型干体力活，贵模型只管拍板》至 `contexts/blog/content/2026-12-12-model-tiering-weekend-lab.md`，连同流丹独立子代理派发脚本（`run_subagent.sh`）与完整任务留档（`adhoc_jobs/writing/20261212-model-tiering-weekend-lab/`，brief/验收/4 轮冷读/6 份草稿）。实测结论：按 token 计费后模型分层的拦路项是 Harness 三件事——任务分派标准、只读权限锁死、停手条件写法。记忆池 12-12 当天无条目，本次补记。

Date: 2026-12-31

🟡 Medium: [猫笔刀历史文章合辑清点与修正] `contexts/survey_sessions/猫笔刀历史公众号文章/2026-12-24（31）历史文章.md` 实测含 31 篇文章块（30 篇正式日报 + 1 篇非正式抽奖推送《第二次抽奖》，后者自述"不影响今日推送"），文件名计数（30）→（31）更名；修正标题行日期笔误 `20266-12-07`→`2026-12-07`（commit `9d1314d`），现全部 31 条标题可被 `^2026-MM-DD《》` 严格正则解析。该语料目录（exemplars / style_distill / tech_segments / ai-maobidao-style-guide）是 WRITING_VOICE「AI 猫笔刀」公开署名声线的风格蒸馏源。
🟡 Medium: [contexts 旧产物清理 + voice 入口收尾] commit `ab734e0` 移除已完结 survey session 产物（copilot canvas / microsoft copilot 深挖、dsh-send-later-wechat 全套 7 件、writing-style-analysis）与空 thought_review 目录，共 10 文件 -852 行；commit `42bf026` 将 `rules/skills/INDEX.md` 语气档案入口由死链 `contexts/profiles/iasi_voice_profile.md` 切到 `rules/WRITING_VOICE.md`（延续 12-30 v2.3 路线）。3 commit 均已推送 origin/iasi。
🟡 Medium: [iasi 跟踪 main 第二十二次同步记账补录（12-25 主力机执行，12-31 发现账面缺失）] merge commit `79962a2` 已于 12-25 22:10 在主力机把 `origin/main` `f40be43` 合入 iasi（自上次基线增量 2 提交：PR #133 钢琴扒谱与弦乐编配技能收录），零冲突纯增益；但当时未做记忆池记账——无 #22 条目、锚点未推进，merge commit message 也未带惯例的 sync 范围注记。`check_repo_health.py` 报「origin/main 领先 2」即此账面滞后（`6fe16eb..origin/main` 计数，非真未同步；`iasi..origin/main` = 0 已验证）。本条补录并把锚点推进到 `79962a2`；overlay 本机复查 writing-skill 仍 `cf0bcc0` 且 `install_overlays --check` 全部就绪（PR #39 rules.py src 层重装事项继续留在主力机）。下次增量起点锚定 `79962a2`。
🟢 Low: 本机（Linux）无 `python` 命令，`python3`（3.12.3）可用；/ai-heartbeat SOP 的 `<PYTHON>` 在此机器取 python3，无需 .venv。
