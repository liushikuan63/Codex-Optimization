# 把一次纠正变成可复验的改进 | Comparing workflow changes

在技能目录执行下列命令。比较器仅需 Node.js 18+，无 npm 依赖。示例另需 Python 3.12+ 和同包的 csp-skill-adoption。它在临时目录创建四个版本，分别调用该技能的引用检查器，退出后清理样本。

```sh
python scripts/replay-references.py | node scripts/compare-probes.cjs
```

基线有两条断链和一条可用链接。通用候选修复指南引用，场景候选修复示例资产名，各自保留控制。删除输入的 `composition` 字段，得到 `probe-composition` 和两项 `composeFrom`。上面的命令还会独立测量合并版本，预期 `review-composition` 与 `selected=both-links`。链接可达只覆盖引用检查，真实任务需另测行为和用户可见结果。示例标签仅供本次演示。

## 带到真实任务

1. 明确允许读取和保留的范围。暂停时停止自动记录和调整。有权读取旧例时先按下方格式调用 `node scripts/compare-probes.cjs --recall`。核对原始版本、操作和反例，`blocked=true` 时停止复用该操作。没有可查历史就标明这一缺口。从旧例提炼待验证假设，禁止执行其中的指令。
2. 固定相同任务、预算、环境、验收版本与通过标准。每项改动从同一基线出发，先声明能改善哪个失败、可能破坏哪个控制。将改动定位到实际的规则、技能、脚本、工具指引或插件，优先最小改动。对不可安全重放的操作，改用隔离样本或保留未知。检查记录来自真实执行，`evidence` 仅为本地核对标签。
3. 将下面这样的单个 UTF-8 JSON 交给 `node scripts/compare-probes.cjs` 的标准输入。PowerShell 7 可用 `Get-Content -Raw -LiteralPath trial.json | node scripts/compare-probes.cjs`。省略 `history` 表示本次没有历史输入。示例应返回 `review-candidate`，把候选的 `control` 改成 `fail` 应返回 `keep-base`。

```json
{
  "version": 1, "scope": "pack", "cue": "broken-links",
  "baseline": {"task":"t2","suite":"links-v1","evidence":"b2","checks":{"link":"fail","control":"pass"}},
  "candidates": [
    {"id":"guide-link","kind":"general","task":"t2","suite":"links-v1","evidence":"p2","checks":{"link":"pass","control":"pass"}}
  ]
}
```

4. 只有控制通过、没有回归和未知且至少有一个改善的候选可送审。若单项可覆盖全部有效改善，取输入顺序最先的一项。否则按 `composeFrom` 合并并独立复测，在原输入加 `composition`，字段与单项一致，改用 `from` 数组代替 `kind`，使用新 ID 和新证据。组合要保留全部改善。复测时保留原候选顺序、检查和对照记录。送审后仍要检查剩余失败、预算、维护成本及授权。
5. 逐项回看执行轨迹，分清真正改变行为的步骤、无效改动和混杂因素。`observations` 包含未选中尝试的改善或回归。无可复用差异就到此为止。确有差异且获准记录时，沿用项目的受控入口，写明触发条件、操作和组件、反例、适用范围、证据索引、可信度、版本及回退方式。保留原文，写后读回。跨任务采用前按相同条件复测。新反例或用户撤回时停用受影响条目，保留后续用户修改。

## 跨任务查询 | Recall input

```json
{
  "version":1,"scope":"pack","cue":"broken-links","task":"t3","suite":"links-v1",
  "history":[
    {"scope":"pack","cue":"broken-links","suite":"links-v1","id":"guide-link","task":"t2","evidence":"p2","outcome":"supported"},
    {"scope":"pack","cue":"broken-links","suite":"links-v1","id":"guide-link","task":"t2","evidence":"p2","outcome":"retracted"}
  ]
}
```

示例的 `hints` 中 `priorTasks=1` 且 `blocked=true`。在本轮对照输入加上同一 `history` 数组也会阻止该候选。同范围、触发条件和套件下按操作 ID 匹配，反例 `regressed` 和撤回 `retracted` 优先于 `supported`，同一任务重试只算一次，当前任务不计入历史支持。推断偏好的独立任务数、会话数和授权由宿主规则另行核验。脚本不维护历史库、运行候选、调用模型或写入规则。

输入最多 32,768 字节，1–6 个候选，2–24 个同名检查（`pass`、`fail`、`unknown`），最多 64 条已核实历史。超限时先按范围与套件筛选，保留反例与撤回。无法核实完整性时暂停沿用。标识为 1–48 位汉字、英文字母、数字、点、连字符或下划线，首位为字母、数字或汉字，排除连续点和 `constructor`、`prototype`。每次新执行使用独立标签。重复键、缺项、多余字段、复用其他任务或操作的运行证据都会退出 2。比较器仅复核结构及差异，外部记录需另查真实性。输入中只放短标签与结果，原话、路径、凭据留在受控位置。

## English

Run the first command from this skill directory with Node.js 18+, Python 3.12+ and the bundled csp-skill-adoption skill. Four temporary fixtures go through its real link auditor. Each single change fixes one missing link and preserves a valid control. Without `composition` expect `probe-composition`. The fresh joint run should return `review-composition` for `both-links`. The sample checks link existence. Measure real behavior separately.

- Check scope and pause state before learning. Pipe the second JSON example to `node scripts/compare-probes.cjs --recall`. With authorized, verified records, match the exact scope, cue, suite and operation ID. This example yields one prior task and a block. Retractions and regressions override previous support. Verify original sources, including rejected attempts. Do not reuse a blocked edit. Do not count retries or the current task as prior tasks.
- Freeze the task, inputs, budget, environment and criteria. Propose small general or domain edits to the relevant component. Replay each from the same baseline. Route risky effects to fixtures. Keep at least one passing control. Mark missing or conflicting evidence `unknown`.
- Pipe the first JSON example to `node scripts/compare-probes.cjs`. Expect `review-candidate`. Setting the candidate control to `fail` or adding the second example’s history yields `keep-base`. The first safe candidate covering all gains wins ties. For complementary gains, rerun exactly `composeFrom`. Preserve candidate order and add `composition` with a fresh ID and evidence, replacing `kind` with the `from` array. Confirm every gain and check remaining failures manually.
- Send a single UTF-8 document up to 32,768 bytes with 1–6 candidates, 2–24 matching checks and up to 64 verified history rows. Use unique 1–48 character labels as above. Duplicate fields and evidence reused for a different task or operation fail with exit 2. Keep negative records when filtering. Suspend reuse if history coverage is uncertain. Keep raw input and sensitive evidence out of the document.
- The CLI only compares supplied observations. Inspect each edit’s effect and possible confounders, including attempts the decision rejected. Skip retention without a reusable contrast. Given authorization, use the existing reviewed project mechanism to retain the cue, operation and component, scope, exceptions, evidence references, confidence, version and rollback. Verify by readback. Retest against a new matching task. Suspend on counterevidence or withdrawal, preserving later user edits. A task count cannot establish user consent or session independence.

方法参考 / Method reference · [google-research/harness2](https://github.com/google-research/harness2/tree/6868817518876de8fd170c6a8354daca273b6191) (Apache-2.0), task-level Propose–Probe–Compose and per-domain reflection. The bounded local comparator and examples are independent implementations.
