# 外部写作 Skill 本地 overlay 路由（iasi 专属）

> 这个文件是 **iasi 专属的**，不属于上游 main 同步范围。main 上的 5 个写作 skill 文件（`workflow_external_writing.md` 等）在 PR #86 之后已经是转发桩，只指向 GitHub。AI agent 不会自动 fetch GitHub URL，所以读桩文件拿不到任何操作流程。
>
> 本文件告诉 AI：**写公众号 / 外部分析文章前，去读本地 clone 的完整 skill 内容。**

## 完整 skill 内容位置

本地 clone：`external_skills/writing-skill/`（独立 git repo，不进主仓 `.gitignore`）。

| skill 文件 | 完整内容在 | 用途 |
|---|---|---|
| 外部写作工作流 | `external_skills/writing-skill/skills/workflow_external_writing.md` | 公众号 / 外部分析文章操作主干 |
| 内部写作工作流 | `external_skills/writing-skill/skills/workflow_internal_writing.md` | 内部 memo / 决策文档 |
| prose 诊断词汇表 | `external_skills/writing-skill/skills/bestpractice_external_prose.md` | Manager 查阅（不进 Writer 上下文） |
| Thesis Catalog | `external_skills/writing-skill/skills/reference_writing_thesis_catalog.md` | L1-L8 启发性分析视角 |
| Prose Lint CLI | `external_skills/writing-skill/skills/external_prose_lint.md` | CLI 用法 |
| **Root 路由** | `external_skills/writing-skill/skills/writing_workflows.md` | 入口，路由 internal vs external |

## AI agent 行为规则

写公众号或外部分析文章时：

1. **先读 root 路由**：`external_skills/writing-skill/skills/writing_workflows.md`
2. **按它路由到 external writing workflow**：读 `external_skills/writing-skill/skills/workflow_external_writing.md` 的完整内容
3. **prose lint CLI**：调用命令见下文「本机运行契约」（旧文「CLI 已安装」指 Windows 工作机，Linux 服务器上未安装，勿直接跑 `external-prose-lint`）。
4. **不要读主仓 `rules/skills/` 下那 5 个桩**——它们只是转发链接，没有内容

## 更新方式

```powershell
# 上游有更新时
cd external_skills/writing-skill
git pull           # 拉上游最新
pip install -e .   # 重装（如果 src/ 有变化）
```

## 本机运行契约（iasi 专属，2026-11-08 实测）

Linux 服务器上 Antigravity CLI（gemini-4-argon-high）与 voice-lora 服务不存在（它们只在工作机上）。缺席时按以下降级执行：

- **写手与冷读**：用调用方 harness 的 fresh-context sub-agent（同一模型档位也可，隔离靠会话）；voice rewrite 由写手 prompt 里的文风硬约束替代。
- **密度门降级**：≤1 处/千字在降级管线上不可达（2026-11-08 实测 8 稿 7 读，下限 ≈2.8 处/千字）。放行线改为：冷读 SHIP + 定性门全过（口吻、thesis 复述、进入理由、数字回收）+ 密度 ≤3 处/千字且连续两轮稳定。要破 1 处/千字，回工作机跑 Antigravity + voice-lora 全链路。
- **源材料落盘**：「读取输入」一步的完成标准是源材料已存为 `draft-*.md` 文件。分享链接（如微信录音笔 share_token）易失效，源材料不能只活在对话上下文里。
- **lint 调用**（宿主 python3 无 pip、ensurepip 被禁，勿走 pip install；PYTHONPATH 直跑已验证）：

```bash
# 档位 1（AI 猫笔刀，默认）：走薄包装，自动应用 O5 豁免与硬/稳精确分级（不改上游 clone）
python3 adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py <文章路径>

# 档位 2 / 通用长文：直跑上游原版 CLI
PYTHONPATH=external_skills/writing-skill/src python3 -m writing_skill.external_prose_lint_cli <文章路径>
```

## 档位 1 · AI 猫笔刀覆盖规则（iasi 专属，2026-12-25 随 WRITING_VOICE v2.0 定稿）

公众号文章按 `rules/WRITING_VOICE.md` 档位 1（AI 猫笔刀）写作时，以下条目**覆盖**上游 `workflow_external_writing.md` 的对应要求；未提到的步骤（源材料落盘、选题查重、source_contract、事实零漂移、主编不自审、Gate 1 硬零项、冷读密度机械计算）照旧。档位 2（开源发布 / 硬核技术说明）不适用本节。上游 clone 不改，所有差异只写在这里。

### O1. brief.md 改用 AI 猫笔刀模板（取代「4–6 个问题驱动 H2 + 每节字数 + 配图位置」；2026-12-25 四稿对照后减负）

上游要求 brief 写 4–6 个 H2 骨架，这是公众号稿出现幻灯片小标题感的源头。档位 1 的 brief 只答下面 11 项，写短；四稿对照显示，规划写得越满，写手套路越多（不给规划的稿反而高 5 分），所以每项一两行即可，不替写手安排招式：

1. **体裁**：A 单题长聊（800–1300 字）或 B 夜报拼盘（主事 + 2–4 条编号碎片，1200–2000 字）。
2. **标题候选**：3 个，每个 8–14 字，保留一个主语或锚词 + 一个反常钩子，不用冒号、不塞结论、不加书名号。此条同时满足上游「标题自明」。
3. **开场那件事**：第一句写什么（时间锚 + 具体事件/动作/数字），对应 WRITING_VOICE 第三节第 2 条的哪一种开场。
4. **读者与入口**：读者是谁、此刻在关心什么、从哪里接上（上游验收标准 1 的入口比较和门槛测试写在这里）。如果材料里确有一个被说歪的口径或常见误解，可以记下备用；**不强制安排纠偏**，全篇最多一次。
5. **主线与取舍**：一句话写出本篇主线（读者关心的判断、误解或成本，不是原帖目录）；从 source_contract 挑进主事的 1–2 条；并成一句人话的；进编号碎片的；**明确不写的那 70%**（逐条列）。改写英文原文时，预估转述篇幅占比，必须 ≤ 40%（WRITING_VOICE 第四节）。
6. **「我」的在场素材**：主人真实的亲测、用法、踩坑、查证动作（只能来自 source_contract 或主人当次提供，不能编）。没有就写「无」；正文显式查证动作全篇最多 1–2 次，其余靠独立判断体现在场。
7. **钱从哪来**：这件事里谁出钱、谁赚走、普通团队照搬要多付什么（WRITING_VOICE 第三节第 6 条）。
8. **判断与数字**：每个要进正文的判断标「确认 / 我猜 / 不写」；每个承重数字配哪个分母、熟悉物或现场算法，配不出的删。
9. **收尾**：待观察节点 / 克制判断 / 一件具体的实用提醒，三选一；不写号召读者「下次先问自己一句」式的布置作业。
10. **一致性**：删掉的材料如果在前文被数过（几层、几条、几个人），前文的数量和结构词要一起改。
11. **来源交代**：第三方来源全篇交代一次（首次出现时），后文不再重复「据……整理」。

### O2. 作者一手经历可以做入口

上游「作者一手经历只当证据，不做入口」和「作者自己的认知更正当钩子」两条，在档位 1 **放宽**：可以用「我今天……」「我前天说……」「我也这么干过」开场。约束：开场的经历必须在 3 句内接上读者自己也会遇到的事，不能写成作者日记；经历必须真实（O1 第 6 项）。

### O3. 证据边界与写稿过程自白分开处理（主人 2026-12-25 裁定）

- **禁止**：交代写稿过程或偷懒动作的句子（「具体参数不抄了」「我懒得复制粘贴」「上面这段我从新闻里复制的」「本文由 Y 触发」「在查看 X 后发现」）。
- **允许，不限次数**：交代信息本身证据边界的句子（「原文没写具体账单，我也没查到」「这部分公开数据不全」），归入 WRITING_VOICE 第三节第 7 条置信度。
- 冷读回读密度严格机械计算，主编**不得以任何理由手动扣除**回读点。

### O4. Gate 3 · 风格保真盲评（新增，跨模型家族 + 成对盲比，校准观察期）

Gate 2 只量阅读负担，量不出「像不像」：2026-12-24 的 v5 稿冷读密度 2.07/千字、SHIP，主人评价仍只是接近及格。因此档位 1 在 Gate 2 之后加一道盲评：

```bash
D=adhoc_jobs/2026/20261211-orca-writing-bot-liudan
python3 $D/style_blind_pack.py pack <article.md> contexts/survey_sessions/猫笔刀历史公众号文章/tech_segments.md --out-dir <结果目录>/stylecheck
$D/run_subagent.sh stylecheck <结果目录> $D/stylecheck_prompt.md <结果目录>/stylecheck/blind_packet.md
python3 $D/style_blind_pack.py score <结果目录>/stylecheck-N.md <结果目录>/stylecheck/blind_key.json
```

- **成对盲比**：默认 5 对，每对一段成稿、一段猫笔刀原文，随机放 A/B；评审只回答哪段更像原作者及把握。打包时两边统一做表面归一化（品牌大小写、编号前缀、`【】`、「图片」占位），参考池只选科技、AI、产品和社会机制段落，避开一眼可认的财经题材。
- **跨模型家族**：`run_subagent.sh` 自动给 stylecheck 选一个和本篇写手**不同家族**的模型（写手模型读结果目录 `runs.tsv` 里最近一条 writer 记录），同家族会直接报错。模型清单在 `subagent_models.conf`。
- **指标**：骗过率 = 评审把成稿段判成原作者的比例。≥ 40% 记 `PASS`，否则 `WATCH`。`blind_key.json` 不得传给任何子任务。
- **2026-12-25 降级为只记录**：四稿对照里，主人打分最高的 Opus 稿被盲评认得最准（把握 92.8），盲评与主人判断方向相反。在它和主人打分对上之前，Gate 3 只记录不判定，不据此返修。
- **校准观察期（前 3 篇）**：上线前先跑正对照（`--control ref`，两段都是原文，量评审在完全分不出时的基线）和负对照（v5 稿），确认评审有区分度。观察期内 Gate 3 只记录：`PASS/WATCH`、骗过率和「仿写破绽」全文记入 `acceptance.md` 交主人，不触发强制返修、不阻断交付；若 Gate 2 还有剩余轮次且破绽明显，最多据「仿写破绽」修 1 轮。等主人把这 3 篇的主观评分和骗过率对上，再决定阈值和是否升为硬门槛。

### O5. Gate 1 在档位 1 的八项豁免、精准分级与新增规则（2026-12-25 校准定稿）

上游 `external_prose_lint_cli` 不支持配置覆盖；档位 1 统一调用薄包装 `adhoc_jobs/2026/20261211-orca-writing-bot-liudan/tier1_prose_lint.py`（内部调用上游 `writing_skill.scanner.scan_text`，上游 clone 零改动），自动落实以下豁免、分级与新增拦截：

- **八项 `EXEMPT`（预期豁免，不计入 findings；主编不得为消掉它们凑字数、加小标题、加链接或强改口语）**：
  - `char_count < 2000`：档位 1 单题 800–1300 字，夜报 1200–2000 字。
  - `h2_count`：上游要求 1–4 个 H2，与档位 1 相反；档位 1 零 H2 由新增 `tier1_h2_forbidden` 反向硬拦。
  - `embedded_links < 3`、`repeated_url`、`domain_anchor`：公众号正文不支持外链，来源留在 source_contract。
  - `single_sentence_paragraph`：50 字以上的逗号长溜单句段预期豁免；叙事上的 20 字以内电报体短句段连排仍须合并（纯数据清单行除外）。
  - `number_density`：31 篇原文 90.3% 命中；数字质量改由 WRITING_VOICE §3.8 参照物纪律把关。
  - `bei_passive`：31 篇原文 90.3% 命中；单个口语「被」放行，但连续被动排比仍由 `passive_parallelism` 硬拦。
- **保留 `REVIEW`**：`quotes` 不豁免（直接引语可用，概念词引号仍需主编逐条核清）。
- **精确分级与降级（校准证明属猫笔刀本人写法）**：
  - 单字「硬」「稳」：普通词/技术词/日常口语动词（硬分叉、硬伤、硬扛、硬刚、硬兜、稳住、企稳、维稳、稳市等）放行；明确评价性用法（很硬、硬核、硬门槛、很稳、最稳、比较稳、走得稳等）仍 `HARD`；其余未分类单字降为 `REVIEW`。
  - 6 个日常/金融实词直接放行：算账、账本、撑不住、一地鸡毛、击穿、结构性。
  - `when_clause`：排除「当年/当时…的时候」正则误伤；「在…的时候」降为 `REVIEW`；英文直译「当…时」仍 `HARD`。
  - `bracket_gloss`：补全放行股票/期货/型号代码（如 `hk8007`、`lh2703`）；真中英互注仍 `HARD`。
  - `not_x_but_y`、`polarity` 及 5 个轻过渡词（值得、值得一提、毫无疑问、需要注意的是、这意味着）降为 `REVIEW`；其余重度 AI 腔禁词、破折号、元前导、标题书名号、裸 URL、被动排比仍 `HARD`。
- **档位 1 新增规则（P1–P8，全部留在包装层）**：
  - `HARD`：`bold_overuse`（全文加粗 >4 处或独立加粗金句）、`ending_homework`（结尾布置作业）、`transition_cliche`（过渡套话/翻译腔转折/假熟络）、`advisor_parallel`（总分总加粗路标/先说结论）、`tier1_h2_forbidden`（正文出现 `##` 小标题）、`self_elevation_and_slang`（自我抬高与熟络表演词）。
  - `REVIEW`：`report_relay`（英文改写转述汇报句）、`exclamation_mark`（非引语感叹号，已排除引号与 `>` 引用块）、`source_spam`（同一来源「据XX…」重复 ≥2 次）。

### O6. writer 输入与模型

- writer 输入：`brief.md`、`source_contract.md`、`rules/WRITING_VOICE.md`。范例全文**改为可选**（四稿对照中「只给范例」与「给规则」得分相同），需要时再传 **1 篇猫笔刀范例全文**（`contexts/survey_sessions/猫笔刀历史公众号文章/exemplars/`）：体裁 A 用 `2026-12-05-这条路真不容易.md`，体裁 B 用 `2026-12-22-情况不妙.md`。范例已裁去私生活、仓位与资产段落，文件头 `LINT:` 行列出其中的 lint 禁词。
- writer 提示词写明：范例只学节奏、话题切换和查证习惯；范例里的事实一条都不能进正文；口头禅、粗口、财经黑话和 `LINT:` 行列出的词禁抄。
- **模型不写死**：各角色模型由 `adhoc_jobs/2026/20261211-orca-writing-bot-liudan/subagent_models.conf` 统一管理（2026-12-25 起主写手为 Claude Opus 5.5 medium：四稿对照中换 Opus 比基线高 10 分，为最大变量；以后随新模型更换）。换主写手或加新模型只改这个配置文件；同名环境变量可临时覆盖。stylecheck 永远自动避开写手的模型家族；factcheck、coldread 默认 Neon。

### O8. Gate 2 冷读读者改为目标读者与术语豁免（2026-12-25，2026-12-26 增补）

上游冷读提示词的读者是「地铁上的普通上班族」。档位 1 的读者是一线工程师和泛技术读者，四稿对照中冷读四稿全部卡在 bitbake、QEMU 这类固件术语上，且主人打分最高的稿冷读最差，说明读者设定不对。档位 1 冷读提示词里的读者身份统一改为：「一个在用 AI 写代码的一线软件或固件工程师，熟悉 Git、CI、命令行，不熟悉作者所在的具体项目」。其余提示词与放行线不变。标准文件：`adhoc_jobs/2026/20261211-orca-writing-bot-liudan/coldread_prompt_tier1.md`。

- **冷读术语豁免（2026-12-26）**：冷读因 AI/工程术语或主人自有工具名判 BLOCK 时，主编**不据此删除术语**（仍遵循 WRITING_VOICE §5 保留行业原词与自有工具名，必要时仅在首次出现处补极短括号全称或半句托底），而是交付时注明该阻塞项，并建议主人补对应真实工具截图或公众号旧文互链。

### O7. 档位 1 默认不生成 AI 概念配图，主动提醒补一手原图/截图与旧文互链（2026-12-26 修订）

上游验收标准 6（短文至少 1 张像素风 WebP 图 + 目视 Visual QC）和「配图」一节在档位 1 **不执行**——默认不生成复读正文的 AI 概念手绘图。当正文出现一手论文数据或主人亲历工具时，交付主动提醒主人补 1–2 张一手论文原图或真实工具面板截图，以及公众号旧文互链；只有主人明确点名要生成配图时，才走上游配图流程。

## 与 main 同步的关系

- main 上的 stub 文件 = **main 独占**，iasi 0 改动 → 合并 main 时零冲突
- 本 overlay 文件 + `external_skills/` clone = **iasi 专属**，main 看不到
- 两条线互不干扰