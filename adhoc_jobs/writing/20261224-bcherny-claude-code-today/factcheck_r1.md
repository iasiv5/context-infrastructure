`DRIFT_COUNT: 4`
结论：`MINOR_FIX`

全文核心论点、主要数字（2024、95%、5%、5 遍、90 分位 <5 分钟、<500 毫秒）、型号与功能名（Opus 4 / 4.8 / 5.6、Projects、Tag、auto mode、`/permissions`、`.claude/skills/` 与 `verify`、MCP、Routines、`/code-review medium/low`、`docs/PRODUCT.md` / `DESIGN.md` / `SECURITY.md`）及归属关系均准确，存在 4 处细节限定词/措辞漂移，最小修正即可通过：

1. **第 1 段**
   - **原句**：`常见画面是这样：笔记本上开四五个终端标签页，同一份代码仓检出好几份副本……`
   - **漂移类型**：新增未在原帖出现的具体数字
   - **源材料依据**：原帖 1/ 为 `a bunch of terminal tabs`（`source_contract.md` F03 为「一堆终端标签页」），未出现「四五个」这一具体数量。
   - **建议最小修正**：将「四五个」改为「好几个」或「一堆」。

2. **第 6 段**
   - **原句**：`半年前，他把开发全搬到了云端。`
   - **漂移类型**：判断强度与限定条件（丢失约数限定词）
   - **源材料依据**：原帖 2/ 为 `About six months ago I switched all my work to running in the cloud`，`source_contract.md` F08 明确为「大约半年前」。
   - **建议最小修正**：改为`大约半年前，他把开发全搬到了云端。`

3. **第 9 段**
   - **原句**：`**第一块是自检手段，他特意强调，这是唯一一条今年和去年同样没过时的经验。**`
   - **漂移类型**：判断强度与限定条件（或然表述绝对化）
   - **源材料依据**：原帖 4/ 为 `This might be the one tip that is still as relevant today as it was a year ago.`，`source_contract.md` F14 明确为「可能是唯一一条今天和一年前同样重要的建议」。
   - **建议最小修正**：改为`**第一块是自检手段，他特意强调，这可能是唯一一条今年和去年同样没过时的经验。**`

4. **第 19 段**
   - **原句**：`别只让它修一条测试，让它修掉所有不稳定测试并每周守住。`
   - **漂移类型**：新增/混用细节（窄化原意）
   - **源材料依据**：原帖 12/ 原文为 `Instead of fixing a test, have it fix all the tests and keep them fixed.`（`source_contract.md` F37：「不要只修一个测试，让它修掉所有测试并长期保持不挂」）。草稿把 6/ 中的「不稳定测试」和「每周」混入此处，既窄化了「所有测试」，也加入了 12/ 未提及的「每周」。
   - **建议最小修正**：改为`别只让它修一条测试，让它修掉所有测试并长期保持不挂。`