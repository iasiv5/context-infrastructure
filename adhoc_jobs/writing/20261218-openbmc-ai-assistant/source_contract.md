# Source Contract — 20261218-openbmc-ai-assistant

所有数字、SHA、URL、路径、日期、机制均来自已两轮评审核证的 `source_draft.md` 及主人 2026-12-18 拍板口径，严禁改动或脑补。

## 一、核心落地事实
- 平台：AST2700 真实板卡上常驻运行。
- 后端开源仓：`bmc-llm-agent-oss`（Apache-2.0 协议），URL：`https://github.com/iasiv5/bmc-llm-agent-oss`，目前 5 个 commit，顶端 `ae23a90`（并行工具调用 SSE 修复），固件构建脚本把版本钉死在这个 SHA 上以保证构建可复现。
- 前端定制分支：`openbmc-ast2700-a0` 的 `webui-vue` 分支，URL：`https://github.com/iasiv5/openbmc-ast2700-a0/tree/webui-vue`，19 个 commit（顶端 `b33eebbecc`），随固件镜像一起构建。
- 实测日期：2026-12-16。

## 二、请求链路与鉴权（含主人 2026-12-18 拍板修正口径）
- 五层链路：① 浏览器里的 OpenBMC WebUI（新增 AI 助手页）→ ② 同源反向代理（解决浏览器跨域，前端 agent 地址写成固定常量，用户不用填 URL）→ ③ BMC 本机常驻服务 `bmc-agent.service`（Node.js 加载单文件 `agent.mjs`）→ ④ pi-ai 调用选定的大模型 provider → ⑤ 通过 SSE（服务端推送事件）流式把文字回复、工具调用和命令输出实时推回前端，让排障过程全程可见。
- **鉴权口径（主人 2026-12-18 拍板）**：
  - 复用 WebUI 登录态作入口门禁：用户登录 OpenBMC 网页后台（bmcweb）后拿到的 `SESSION` cookie 就是调用 AI 的凭证，普通用户不用输入大模型 API key；agent 收到请求后，拿这个 cookie 值当 `X-Auth-Token` 去调本机 bmcweb 的 `/redfish/v1/Managers/bmc`，返回 200 才放行，WebUI 一登出就立刻失权。
  - **严格禁止写「AI 能做的事严格不超过登录用户本身」**！真实边界是：WebUI 会话只做入口门禁（任何持有有效 WebUI 会话的人都能调用），而后端工具面实际以 root 权限执行（等价于 root shell），并未区分普通只读用户与管理员的细粒度角色。
  - 排障错误码：401 是会话失效（重新登录即可）；403 是会话有效但权限不足，或在反代部署下触发 CSRF 校验失败（`X-XSRF-TOKEN` 失配的 POST 请求会回 `403 cross-origin denied`），两者要分开查。
  - 大模型 API key 由管理员在网页里的 provider 配置抽屉单独填写，与 WebUI 登录会话解耦。

## 三、后端架构（bmc-llm-agent-oss）
- 技术底座：基于 pi-agent-core（agent 循环）与 pi-ai（模型 provider 抽象），用 `npm install` 加 esbuild 打包成单个自包含文件 `agent.mjs`，实测约 4.3MB（4,470,335 字节），不用随板携带 node_modules。仓库自带类型检查（`npm run typecheck`）、离线单测与 HTTP 集成测试。
- 四件诊断工具：`run_command`（执行命令）、`read_file`（读文件）、`write_file`（写文件，具备修改能力，也是安全风险源之一）、`read_journal`（查系统日志）。能直接调动 `journalctl`、`/proc`、`/sys` 和 D-Bus 查询等 BMC 排障入口。
- 模型接入（10 + 2）：10 个内置官方 provider（默认 `zai-coding-cn` 智谱 Coding Plan，另含 `deepseek`、`openai`、`anthropic`、`google`、`openrouter`、`kimi-coding`、`moonshotai-cn`、`minimax-cn`、`qwen-token-plan-cn`），外加 `openai-compatible` / `anthropic-compatible` 两个自定义兼容端点，离线环境接 vLLM 或 Ollama 不用改代码。
- 配置三文件分离：`config.json`（只读运营配置：端口、TLS、默认模型、CORS）、`credentials.json`（0600 权限，运行时 API key，网页或接口可改，免重启生效）、`custom-providers.json`（0600 权限，自定义端点），三者均可环境变量重定向。
- HTTP 接口（4 个）：`GET /healthz`（免鉴权存活）、`GET /providers`（返回 12 个 provider 与激活状态）、`POST /providers/:id`（保存并立刻探测连通性）、`POST /chat`（SSE 流式，推送 `text | tool | tool_result | error | done` 五类事件，支持并行工具调用的 toolCallId 匹配；前端可选带最多 20 条或 32KB 的多轮历史，BMC 服务端保持无状态）。
- README 明文四条安全边界：工具面等价于 root shell；任何持有有效 WebUI 会话的人都可调用；只应部署在可信管理网、实验室开发板（EVB）或受控环境；系统日志和命令输出按不可信数据处理，但提示词注入（prompt injection）在模型层无法彻底杜绝。

## 四、前端演进与镜像集成（含主人 2026-12-18 拍板压缩口径）
- 前端演进（webui-vue 分支 19 个 commit）：
  - 搭起聊天页与流式接收：支持无历史时的居中引导页与有会话时的常驻输入区；因为对话接口是 `POST /chat` 且浏览器原生的 `EventSource` 只支持 GET 且不方便带认证头，改用 `fetch` 配合 `ReadableStream` 手工解析 SSE。
  - 接通免 Token 会话鉴权并修反代子路径部署坑：401 跳转带上部署前缀（防裸跳 `/login` 离开 WebUI）、路由放进标准布局并受登录守卫保护、补齐会话过期横幅、过期后禁用输入区、401 错误提示做 30 秒节流（避免会话过期时一批在途请求同时失败引发弹窗风暴）。
  - 视觉与交互按 Carbon 风格重做，加上 10+2 的 provider 配置抽屉（选模型、填 key、保存即测连通）和基于浏览器本地存储（localStorage）的历史会话抽屉（上限 50 条，不上传服务器，支持导出 Markdown 或 JSON 方便贴进工单归档，支持多轮续聊），并适配并行工具调用匹配，使 AI 助手页与原生 WebUI 视觉统一。
- 固件镜像集成（进只读分区 rofs，不占可写分区 rwfs）：
  - 构建期引入官方 arm64 预编译的 Node.js v22.21.1，裁剪（OE strip）后未压缩体积约 97MiB，是镜像增量的绝对大头；后端构建出 4.3MB 的 `agent.mjs` 装进只读分区 `/usr/share/bmc-agent/`。
  - **体积压缩口径（主人 2026-12-18 拍板）**：97MiB 是 Node.js 裁剪后的未压缩二进制体积；2026-12-16 实测，整张只读固件镜像（rofs）经 `squashfs-xz` 压缩后为 64.1MiB，落在 80MiB 门限以内。
  - 双路径部署：系统服务默认启动只读分区里的 `agent.mjs`，同时在可写分区留出 `/var/lib/bmc-agent/` 作为热替换位。开发调试时直接拷贝新文件即可生效、免刷机；正式发版则只需在固件构建里更新开源仓版本号（SRCREV）重跑构建。构建期唯一的外网依赖是编译阶段能访问 npm 仓库。

## 五、限制、适用场景与下一步
- 三个现实限制：工具面等价于 root shell、缺少操作审计层、API key 以 0600 权限明文存盘。只适合可信管理网和实验室环境，不该暴露给不可信网络；操作审计与密钥加密已列入后续完善计划。
- 三个最顺手的场景：服务起不来时让 agent 直接翻系统日志找报错；接口行为异常时先问一句摸清脉络再动手；接手陌生板卡时快速摸清机器当前状态。
- 下一步：已筛出两个不依赖 AI、可独立回馈上游 openbmc/webui-vue 的通用修复（401 带部署前缀重定向、401 提示节流），计划后续提交。
