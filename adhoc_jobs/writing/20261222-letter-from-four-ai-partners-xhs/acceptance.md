# 验收记录 · 20261222-letter-from-four-ai-partners-xhs

日期：2026-12-22
路由：SOUL.md 任务 5「润色与渠道改写」· 用户级 skill `guizang-social-card-skill`
规格：小红书 3:4 图文卡组，1080×1440，7 张；主题 kraft-paper（电子杂志 × 电子墨水家族，牛皮纸变体）

## 产物

- `index.html` — 卡组源文件（字体内置 5 套 / 808KB，背景特效 inkflow 定格 12.5s，渲染可复现）
- `output/xhs-01-cover.png` — 封面：大标题 + 台灯实拍 + 导语
- `output/xhs-02-four-desks.png` — 四人工位（01 落墨 / 02 高小白 / 03 Win11 / 04 a0-dev）
- `output/xhs-03-harness.png` — 「给 AI 修路，也对自己下狠手」正文 + 右栏 3 个数据点（65 分 / 仅备份 / 87 篇）
- `output/xhs-04-guardrails.png` — 「立最严的护栏，其实是为了放手」外人看 VS 真实共事对比
- `output/xhs-05-pushback.png` — 三句反驳（少装修厨房 / 写不进诊断脚本的生活 / 允许自己离线）
- `output/xhs-06-offline.png` — 金句引用 + 咖啡杯实拍 + 双栏收束
- `output/xhs-07-closing.png` — 落款页（四署名 + 日期）
- `caption.md` — 发布文案（本地交付，不外发）
- `source_letter.md` — 源信落盘
- `assets/SOURCES.md` — 图片来源（Flickr CC）

渲染命令：
`node ~/.claude/skills/guizang-social-card-skill/scripts/render.mjs <index.html>`（输出至 `output/`）

## 目检结论（7/7 通过）

- 无文字溢出、无截断；页码 01–07 连续；页脚题词与卡内主题一致
- 字体渲染正常（Noto Serif SC 衬线正文、Playfair Display 英文斜体、IBM Plex Mono meta）
- kraft-paper 底纹 + 墨流等高线背景正常，图片融合无穿帮

## 事实核对（对照 source_letter.md，零漂移）

核对点：12.11 / 12.09 落地、共事 11 天、3000+ 提交、65 分、「泛泛不发表仅备份」、87 篇语气档案、「约束越做越薄，方向越做越锋利」、8 个开发助手、「按推荐来」、12.14 a0-dev 拦截、12.12 落墨翻车、「责任无法被委派」、五篇成稿、44 条公理、USER.md 人生哲学空栏、树莓派 64 天 / 48.2°C / 负载 0.02、周末近三成 / 凌晨一成多、结尾引文与落款日期。全部与源信一致，卡片未新增任何事实。

## 门禁适用性说明

本件为渠道改写（配图卡组），非外部文章定稿，不走 Brief Gate / Gate 1 / Gate 2；事实漂移以人工对照 source_letter.md 全量核对替代（见上）。

## 残余风险与备注

- 两张实拍图为 Flickr CC 图库（来源见 assets/SOURCES.md），非主人工作台实拍；若想用终端 / 树莓派实拍替换，给我图即可重排重渲
- 主人未答复三项规格确认即「继续」，按推荐项执行：3:4 卡组 + Editorial 牛皮纸 + 图库配图；如需 Swiss 版或公众号封面（21:9 + 1:1），index.html 可直接改参数重出
- 分发动作（发布到小红书）未执行，遵守「交付止于本地文件」红线
