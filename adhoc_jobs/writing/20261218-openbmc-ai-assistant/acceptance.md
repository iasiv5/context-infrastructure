# Acceptance Report — 20261218-openbmc-ai-assistant

- **任务路由**：5. 润色与渠道改写（接入外部文章双门禁）
- **定稿路径**：
  - `/home/ubuntu/workspace/context-infrastructure/contexts/blog/content/2026-12-18-openbmc-ai-assistant.md`
  - `/home/ubuntu/workspace/context-infrastructure/adhoc_jobs/writing/20261218-openbmc-ai-assistant/article.md`
- **配套架构图（已同步修正鉴权链第 3 步）**：
  - `/home/ubuntu/workspace/context-infrastructure/adhoc_jobs/writing/20261218-openbmc-ai-assistant/architecture.html`
- **字数**：2253 汉字（`external_prose_lint_cli` 统计）
- **独立上下文执行**：重起草（`writer-1`）、两轮事实核查（`factcheck-1/2`）、四轮盲冷读（`coldread-1/2/3/4`）均经 `run_subagent.sh` 派给 fresh-context 无工具 `github-copilot/gemini-4-neon:medium` 独立进程完成，零自审；运行日志见 `/home/ubuntu/workspace/.dsh-research/liudan-runs/20261218-openbmc-ai-assistant/runs.tsv`。

---

## 一、来源方事实核证与独立事实核查修订记录

### 1. 盲冷读暴露并经来源方（IPDD开发小能手（207））亲跑确认的 3 处底稿修正
1. **权限口径修正**：底稿 §2 原句「AI 能做的事严格不超过登录用户本身」与 §3/§6「工具面等价于 root shell；任何持有有效 WebUI 会话者都可调用」存在矛盾。经来源方源码核证（`bmc-agent.service` 显式 `User=root`，无 WebUI 角色鉴权）并由主人拍板，全文及 `architecture.html` 统一修正为：**复用 WebUI 登录态作入口门禁（只验会话有效性，200 放行，登出即失权），工具面以 root 权限执行、不区分细粒度角色**。
2. **体积压缩口径补清**：明确交代 `约 97MiB` 为 `nodejs-bin` 官方 arm64 预编译二进制经 OE strip 后的未压缩体积，`64.1MiB` 为 2026-12-16 实测的整张只读固件镜像经 `squashfs-xz` 压缩后的体积（落在 80MiB 门限以内）。
3. **EventSource 弃用原因修正**：改为两因并列——根本原因是 `EventSource` 只支持 GET、不能携带 JSON 请求体，调不了 `POST /chat`，次要原因是也无法设置自定义认证头。

### 2. 独立事实核查记录（`factcheck_r1.md` / `factcheck_r2.md`）
- **`factcheck-1`**（初轮润色 vs `source_draft.md`）：全部数字、13 个 SHA、URL、机制 100% 一致；检出 1 处轻微增补（「底部」），已删。
- **`factcheck-2`**（公号重起草 `writer-1` vs `source_contract.md`）：全部数字、版本、路径、接口、工具与模型接入 100% 一致；检出 2 处机制表述微偏，主编已通过 `edit` 全部收回：
  1. 「不需要把 BMC 数据搬运到任何外部系统」（与默认调用外部云端大模型冲突）→ 改为「不用额外部署外置运维服务器去远程拉取板卡状态」。
  2. 「`write_file`……也是工具面权限等同于 root shell 的原因之一」（因果微偏）→ 改为「`write_file` 具备修改本机文件的能力，也是后面要直面的安全风险源之一」。

---

## 二、Gate 1（机械扫描）完整输出

命令：
`PYTHONPATH=/home/ubuntu/workspace/context-infrastructure/external_skills/writing-skill/src python3 -m writing_skill.external_prose_lint_cli /home/ubuntu/workspace/context-infrastructure/adhoc_jobs/writing/20261218-openbmc-ai-assistant/draft-article.md`

结果：**`hard=0 && LINT_EXIT=0`（通过）**

```text
# external-prose-lint: /home/ubuntu/workspace/context-infrastructure/adhoc_jobs/writing/20261218-openbmc-ai-assistant/draft-article.md
cjk_chars=2253 | prose_paragraphs=22 | h2=4 | md_links=4 | images=0 | bare_urls=0 | quotes=0 | single_sentence_paragraphs=3 | number_density_paragraphs=2 | numbers_total=39 (≈17/千汉字)
findings=2 (hard=0) — CLI 不做最终判断；每条 finding 后附 skill 要求，请逐条回答问题并改稿后重跑。

## FINDINGS（需处理）

### [single_sentence_paragraph] count=3 [REVIEW] (prose_paragraphs=22)
Locations:
  L11: 为了让运维人员打开网页就能直接排障，这套助手直接融入了 OpenBMC 原生网页后台。整条请求链路分成五层：
  L33: 配置拆成三份文件，各自隔离：`config.json` 放端口和默认模型等只读运营配置；`credentials.json` 以 0600 权…
  L51: 这套方案在实验室板卡上已经能日常跑通，但对照写在 [bmc-llm-agent-oss](https://github.com/iasiv5/…
说明：L11 与 L51 为列表引导句，L33 为三份隔离配置文件的并列总述，保留以利扫读。

### [number_density] count=2 [WARNING]
Locations:
  L41: 反代部署坑段落（401 / 403 / 30 秒，均为必要故障状态码与节流阈值）
  L45: 固件体积段落（v22.21.1 / 97MiB / 4.3MB / 2026-12-16 / 64.1MiB / 80MiB，为核证体积与日期标注，不可删）

## INFO（统计，默认不阻断）
- [em_dash] count=0 | [quotes] count=0 | [bracket_gloss] count=0 | [eval_label] count=0
- [polarity] count=0 | [meta_preamble] count=0 | [not_x_but_y] count=0 | [when_clause] count=0
- [banned_word] count=0 (lexicon_size=78) | [embedded_links] count=4 | [bare_url] count=0
- [english_density] count=0 | [repeated_url] count=0 | [domain_anchor] count=0
- [h2_count] count=4 | [title_book_marks] count=0 | [bei_passive] count=0 | [passive_parallelism] count=0
- [char_count] count=2253 (汉字字数达标 (2253 字))
LINT_EXIT=0
```

---

## 三、Gate 2（独立盲冷读与密度门）记录

4 轮完整记录（前 3 轮单调收敛，第 4 轮在未改稿状态下复验双 `SHIP` 通过）：

- **Round 1**（`cold_read_r1.md`）：`REREAD_COUNT=18` | `density=8.20/千字` | `TERMINAL_VERDICT=BLOCK`（暴露底稿权限矛盾、97MiB/64.1MiB 口径缺失、`EventSource` 原因不完整及 commit 流水账过密；经主人与来源方核证后派 `writer-1` 重写）。
- **Round 2**（`cold_read_r2.md`）：`REREAD_COUNT=10` | `density=4.84/千字` | `TERMINAL_VERDICT=BLOCK`（硬矛盾清零；主编 `edit` 压平 10 个英文 provider ID 墙、4 个接口长句墙、补全 `ASPEED AST2700` 与 `pi-ai` 前置说明、对齐标题与正文范围、收回未交代的「内存」与「不可信数据防护」埋点）。
- **Round 3**（`cold_read_r3.md`）：`REREAD_COUNT=3` | `density=1.33/千字` | **`TERMINAL_VERDICT=SHIP`**。
- **Round 4（复验，未改稿）**（`cold_read_r4.md`）：`REREAD_COUNT=5` | `density=2.22/千字` | **`TERMINAL_VERDICT=SHIP`**。

`gate2_density.py` 严格两轮稳定模式输出（**PASS，EXIT=0**）：
```text
=== GATE 2 DENSITY CHECK (cjk_chars=2253, threshold=3.00/千字, mode=2-round-stable) ===
Article: /home/ubuntu/workspace/context-infrastructure/adhoc_jobs/writing/20261218-openbmc-ai-assistant/draft-article.md
  Round 1 [coldread-3.md]: REREAD_COUNT=3 | density=1.33/千字 | TERMINAL_VERDICT=SHIP -> PASS
  Round 2 [coldread-4.md]: REREAD_COUNT=5 | density=2.22/千字 | TERMINAL_VERDICT=SHIP -> PASS
GATE2_RESULT: PASS
```

---

## 四、残余风险（来自 R3/R4 冷读）

1. **MB/MiB 单位混用**：沿用来源底稿核证口径写了 `约 4.3MB（4,470,335 字节）`，其余固件体积为 `MiB`（按二进制 4,470,335 字节 ≈ 4.26MiB，十进制 ≈ 4.47MB）；因来源方已冻结该数字，未擅自改数，如需统一单位可在发文前微调。
2. **403 排障简略**：第三节提及反代跨站校验失配会返回 403，但篇幅聚焦于 401 修复，未展开 403 具体配置排查步骤。
3. **root 权限后续缓解路线未展开**：第四节列出了操作审计与密钥加密的后续计划，未说明针对 root shell 风险本身是否规划只读模式或命令确认机制（底稿无此规划，故未编造）。
