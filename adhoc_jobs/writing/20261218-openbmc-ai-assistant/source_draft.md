# 把 LLM 助手装进 BMC：OpenBMC 上的 AI 助手完整落地

## 一、为什么把 agent 放进 BMC

定位一台问题 BMC，工程师的日常是在串口日志、Redfish 接口、journalctl 和 D-Bus 之间反复横跳：先看服务状态，再翻日志关键字，再敲几条诊断命令。这些动作有清晰的模式，却要求人对 OpenBMC 的内部结构足够熟。我们做了一个直接的尝试：把一个读过系统日志、能执行诊断命令的 LLM agent 直接跑在 BMC 本机上，让「问 BMC」变成一次对话。放在本机而不是服务器侧，有一个朴素的原因：诊断的上下文——日志、命令输出、服务状态——就在 agent 手边，不需要把 BMC 数据搬运到任何外部系统。

完整实现已落地在 AST2700 平台上：后端 agent 以 Apache-2.0 独立开源（[bmc-llm-agent-oss](https://github.com/iasiv5/bmc-llm-agent-oss)），前端以 19 个 commit 集成进 OpenBMC 标准 WebUI（webui-vue），随固件镜像构建，已在真实板卡上常驻运行。下文先讲整体架构，再分别展开开源仓与前端两条线。

## 二、整体架构：一条链路，鉴权零新增

链路五层（见下图）：浏览器里的 OpenBMC WebUI（webui-vue）新增 AI 助手页 → 经同源反向代理转发到 BMC 上的 `bmc-agent.service` → Node.js 常驻服务加载单文件 bundle `agent.mjs` → 通过 pi-ai 调用所选 LLM provider → 流式（SSE）把回复、工具调用与结果逐段推回前端。

同源反代解决两件事：浏览器侧没有跨域问题；前端代码里 agent 地址是一个固定常量，用户不需要填任何 URL。

流式在这条链路里不是体验点缀，而是可观测性的一部分：诊断会话中 agent 的每一次工具调用、每一段命令输出都实时推给前端（事件契约见下节），用户始终知道 AI 正在对自己的 BMC 做什么、进行到哪一步。

架构里最值得说的是鉴权设计：**WebUI 登录本身就是 AI 权限**。用户不输入任何 LLM key——登录 bmcweb 后持有的 `SESSION` cookie 就是凭证；agent 收到请求后，拿该 cookie 值作为 `X-Auth-Token` 调本机 bmcweb 的 `/redfish/v1/Managers/bmc`，返回 200 才放行。权限模型零新增：WebUI 登出即刻失权，AI 能做的事严格不超过登录用户本身。排障时两类错误码语义分明：401 是会话失效（重新登录即解），403 是会话有效但权限不足——或 CSRF 校验失败（反代部署下 X-XSRF-TOKEN 失配的 POST 会回 403 cross-origin denied，两种成因要分开查）。LLM 的 API key 则由管理员在 provider 抽屉里单独配置，与 WebUI 会话完全解耦。

## 三、bmc-llm-agent-oss：开源的 BMC 诊断 agent

[这个仓库](https://github.com/iasiv5/bmc-llm-agent-oss)很年轻——5 个 commit，顶端 `ae23a90`（该 SHA 同时被固件 recipe 钉死为 SRCREV，开源仓版本与固件版本一一对应，构建可复现）。它基于 pi-agent-core（agent 循环）与 pi-ai（provider 抽象）构建，工程链路是 npm install → esbuild 打包，最终产物为**单文件自包含 ESM bundle**：整个服务就是一个约 4.3MB 的 `agent.mjs`（实测 4,470,335 字节），不随板携带 node_modules，对 BMC 紧张的存储分区非常友好。仓库自带 `npm run typecheck` 与离线单测 / HTTP 集成测试，构成提交前的质量门禁。

**模型接入面**：10 个内置官方 provider——`zai-coding-cn`（智谱 Coding Plan，默认）、`deepseek`、`openai`、`anthropic`、`google`、`openrouter`、`kimi-coding`、`moonshotai-cn`、`minimax-cn`、`qwen-token-plan-cn`——外加 `openai-compatible` / `anthropic-compatible` 两个自定义兼容端点：baseUrl + model 自填，离线环境接 vLLM / Ollama 不需要改代码。

**诊断工具面**：`run_command`、`read_file`、`write_file`、`read_journal` 四件套。journalctl、/proc、/sys、D-Bus 查询这些 BMC 排障的标准入口直接暴露给模型。一次典型的诊断会话里，agent 会自己决定路径——先 `run_command` 看服务状态，再 `read_journal` 翻报错关键字，必要时 `read_file` 查配置——前端实时流式展示每次工具调用与输出，诊断过程全程可观察。

**配置三文件分离**：`config.json`（只读运营配置：端口、TLS、默认 provider/model、CORS）；`credentials.json`（0600，运行时 API key，WebUI / REST 可管理，运行时生效免重启）；`custom-providers.json`（0600，自定义端点）。三个位置都可用环境变量重定向（`BMC_AGENT_CONFIG` / `BMC_AGENT_CREDENTIALS` / `BMC_AGENT_CUSTOM_PROVIDERS`）。

**HTTP API**：`GET /healthz`（免鉴权存活）、`GET /providers`（12 个 provider 与激活状态）、`POST /providers/:id`（保存即连通性探测）、`POST /chat`（SSE 流式，事件 `text | tool | tool_result | error | done`，支持并行工具调用的 toolCallId 匹配；可选携带最多 20 条 / 32KB 的多轮 history，BMC 侧保持无状态）。

**安全边界**（README 明文声明四条）：工具面等价于 root shell；任何持有有效 WebUI 会话者都可调用；只应部署在可信管理网、实验室 EVB 或受控环境；系统日志与命令输出按不可信数据处理，但 prompt injection 无法在模型层彻底杜绝。把话说在前面，是这个开源仓的态度。

## 四、WebUI：AI 助手页的四个演进阶段

前端工作落在 [webui-vue 分支](https://github.com/iasiv5/openbmc-ast2700-a0/tree/webui-vue)的 19 个 commit（顶端 `b33eebbecc`），按时间线分四个阶段。

**阶段一：聊天页与 SSE**。AI 助手页落地为标准路由页（[`a9deb2f8b8`](https://github.com/iasiv5/openbmc-ast2700-a0/commit/a9deb2f8b8d4dc23560f24d56aea843400e5bd18)），随后补上双态布局——无历史时居中 hero 引导开始、有会话时输入区常驻（`5093db5746`）；流式响应没有用 EventSource——它不支持携带认证头，改用 fetch + ReadableStream 手工解析 SSE。

**阶段二：免 Token 鉴权与健壮性**。bmcweb 会话 cookie 即 AI 凭证（[`09d582d944`](https://github.com/iasiv5/openbmc-ast2700-a0/commit/09d582d944)）。这一阶段集中修掉了反代子路径部署的典型坑：401 重定向带上部署前缀（`769debc893`），否则裸 `/login` 会把用户带出 WebUI；路由锚定 AppLayout 组（`a59011c6d3`），否则页面挂进登录布局还会绕过 requiresAuth 守卫；会话过期横幅（`28688ec2c6`）、过期后输入区禁用（`cb05b7fdbe`）、401 toast 30 秒节流（`b4babaccb9`）——会话过期时页面在途请求会同时失败一批，不节流就是 toast 风暴。

**阶段三：Carbon Operate 重设计与历史会话**。页面按 Carbon Operate 模式重设计，/providers 的 10+2 provider 抽屉成为配置中心：选 provider、填 key、保存即探测连通性（[`b027f05b4a`](https://github.com/iasiv5/openbmc-ast2700-a0/commit/b027f05b4a)）；历史会话抽屉基于 localStorage，50 条上限，支持 Markdown / JSON 导出与多轮上下文续聊（[`5b187d9937`](https://github.com/iasiv5/openbmc-ast2700-a0/commit/5b187d9937)），「新建对话」的会话切换语义也在后续 commit 里修正。历史只存在浏览器本地、不上传任何服务器；导出成 Markdown 后可以直接贴进工单或归档。

**阶段四：交互归位与形状语言统一**。历史抽屉与按钮右置、顶栏 pill 统一，并行工具调用的 toolCallId 匹配也在这轮适配（`53231e8724`）；随后控件收敛到 6px 圆角族与 32px 控件高度，select 重皮（`f06e34afa7`）——目的是让 AI 助手页与 webui-vue 整体的 Carbon 视觉语言一致，像原生页面而不是外挂面板。

## 五、镜像集成：进 rofs，不进 rwfs

agent 随固件镜像构建：`nodejs-bin` recipe 引入官方 arm64 预编译 Node.js v22.21.1（OE strip 后约 97MiB，是镜像增量的绝对大头）；`bmc-agent` recipe 的 `SRC_URI` 直接 git 拉取开源仓、钉死 `SRCREV`，`do_compile` 执行 npm install + npm run build，产出的 4.3MB `agent.mjs` 安装进只读分区 `/usr/share/bmc-agent/`。

部署采用双路径设计：systemd unit 的 `ExecStart` 指向 rofs 里的 bundle，同时保留 `/var/lib/bmc-agent/` 作为 rwfs 热替换位——开发期 scp 新 bundle 即可替换、免刷机；开源仓发新版后，正式集成动作收敛为「bump SRCREV → 重跑镜像构建」一步。构建侧，recipe 以 `DEPENDS = "nodejs-native"` 拿到构建期 Node 工具链，`do_compile` 阶段需要 npm registry 可达——这是集成唯一的网络前提。整镜像 rofs（squashfs-xz）实测 64.1MiB，在 80MiB 门限内（2026-12-16 实测）。

## 六、限制与下一步

坦白说限制：工具面是 root shell、无审计层、API key 明文落盘（0600）。它适合可信管理网与实验环境，不该直接暴露给不可信网络；审计与密钥加密在产品化回收清单上。它最适合的场景：服务起不来时让 agent 直接翻 journal 定位报错；接口行为异常时先问一句再动手；接手一台陌生机器时，用它快速建立「这台 BMC 现在什么状态」的全貌。下一步已识别两个可回馈上游 openbmc/webui-vue 的通用修复（401 部署前缀重定向、401 toast 节流——两者不依赖 AI 功能，独立成立），暂缓执行。

## 参考链接

- 后端开源仓（Apache-2.0）：https://github.com/iasiv5/bmc-llm-agent-oss
- 前端定制分支：https://github.com/iasiv5/openbmc-ast2700-a0/tree/webui-vue
- 代表 commit：`ae23a90`（并行工具调用 SSE 修复）· `a9deb2f8b8`（AI 助手页）· `09d582d944`（会话鉴权）· `b027f05b4a`（Carbon 重设计 + provider 抽屉）· `5b187d9937`（历史会话）
