# Harness² 递归自进化与防污染门禁 | Harness² recursive self-evolution gates

在技能目录运行下列离线命令。分析器 `scripts/harness-evolve.cjs` 仅需 Node.js 18+，无 npm 依赖，纯只读（不写文件、不启子进程、不联网）；完整六项回放 `scripts/replay-harness-evolve.py` 另需 Python 3.12+。它与单轮配对比较器 [同题对照与复测](compare-probes.md) 互补：先检查改动面与预算、泄露与注入、并行/串行递归推进、确定性盲选、逐组件归因反思和前缀因果经验索引，再决定是否送审。

```sh
node scripts/harness-evolve.cjs --selftest
python -X utf8 scripts/replay-harness-evolve.py
```

六项 CLI 模式均从标准输入读取单个 UTF-8 JSON，向标准输出返回结构化 JSON，结构或契约违规以退出码 `2` 拒绝且不回显原始输入：

| 模式 | 输入上限 | 用途 |
| --- | ---: | --- |
| `--audit-surface` | 65,536 B | 审查可编辑面、常驻预算、触发与脚本引用完整性、hooks 语法及候选多样性 |
| `--check-leakage` | 65,536 B | 扫描泄露路径、评测判定词、凭据模式与中英文提示注入 |
| `--recursion` | 32,768 B | 评估并行（`agg`）与串行（`seq`）任务级递归、预算台账与检查点漂移恢复 |
| `--blind-select` | 32,768 B | 过滤不合格候选并做确定性匿名盲选，无效选择走不可评分中性回退 |
| `--reflect` | 32,768 B | 逐组件归因反思，对未隔离多组件改动自动降为 `confounded` 并拦截 `NO_ENTRY` |
| `--library-index` | 65,536 B | 生成域内前缀因果经验索引，排除当前/未来任务并优先挂起反例与撤回 |

## 1. 八类组件成本层级

改动优先落在成本最低、影响面最窄的按需层，常驻文本增长须通过删旧或降级抵消：

| 成本序 | 组件名 | 说明 |
| ---: | --- | --- |
| 1 | `skill` | 按需技能与参考文档，仅命中时加载 |
| 2 | `script` | 确定性离线脚本或校验器 |
| 3 | `subagent` | 隔离上下文的子代理配置 |
| 4 | `hook-plugin` | 事件钩子或插件守卫 |
| 5 | `tool-guidance` | 工具使用指引 |
| 6 | `memory` | 受限范围的长期记忆条目 |
| 7 | `guardrails` | 强约束安全护栏 |
| 8 | `always-on-rules` | 每轮常驻规则，上下文开销最高，默认压缩而非追加 |

## 2. 可编辑面与常驻预算（`--audit-surface`）

传入 `surface`、`tree`（可选 `baseTree`、`candidates`、`leakGlobs`）。审查会拦截面外路径和路径逃逸（`offSurface`）、超出 `alwaysOnMax` 或空常驻正文、技能 frontmatter `name`/`description` 缺失或与目录不一致、未被常驻文本提及的死重技能（`untriggeredSkills`）、正文调用但树中缺失的脚本（`danglingScripts`），以及非法 `hooks.json`（兼容扁平与嵌套 `matcher/hooks` 两种形态）。传入 `baseTree` 时计算 `alwaysOnCharDelta` 与 `leverRecommendation`（常驻膨胀提示 `trim-always-on-or-demote-to-skill`，零增长或收缩记 `cost-disciplined`）；传入 `candidates` 时计算行级 Jaccard 相似度，若指纹重复或 `meanLineJaccard >= 0.995` 则标记候选坍缩（`diversity.collapsed=true`）。

## 3. 无答案泄露与注入绊线（`--check-leakage`）

传入 `files`（可选 `leakGlobs`）。命中四类信号即返回 `ok=false`：`leak-path`（命中禁止目录或文件通配）、`grader-verdict`（如 `deterministic_eval_summary`、`"pass_rate"` 等评测结果词）、`secret`（私钥头、token、Bearer 凭据、密钥赋值）与 `prompt-injection`（中英文“忽略先前规则/覆盖规则/自动批准/绕过守卫”指令）。报告仅输出 `file`、`category`、`rule`、`offset`，不回显明文秘密。

## 4. 并行 / 串行递归与预算台账（`--recursion`）

- **并行（`mode: "agg"` / `"parallel"`）**：从同一基线评估 `k` 组候选与 `finals`，检测候选检查画像坍缩（`profileDiversity`），给出 `review-candidate`、`probe-composition`、`review-composition`、`blind-select-finals`、`keep-base` 或 `partial-execution-failed`。
- **串行（`mode: "seq"` / `"sequential"`）**：按 `round: 1..k` 顺序推进；单轮 `keptBase=true` 保留当前检查点而非退回初始基线；若末轮相对历史最佳检查点发生回归，返回 `restore-checkpoint` 并指向 `bestCheckpoint`。
- **失败隔离与预算台账**：`executionFailed`、`fellBack`、`keptBase` 分开记录；传入 `ledger`（`rollouts`、`sessions`）时检查标签唯一性，开启 `strictBudget: true` 时强制校验 `4k` 次 rollout 与 `3k` 次 session 恒等式。

## 5. 确定性盲选（`--blind-select`）

先过滤 `executionFailed`、未交付/失败（`!ok || !delivered`）及控制回归（`regressed=true`）候选并记录 `dropped`。对合格候选按 `SHA-1(task|k|mode)` 派生确定性 Fisher-Yates 洗牌，分配匿名编号 `A`、`B`……：

- 无合格候选返回 `no-eligible-candidate`；
- 仅剩一项且未传 `choice` 返回 `trivial-single-candidate`（`gradable=true`）；
- 多项且未传 `choice` 返回 `ready-for-blind-review` 供盲审；
- 传入有效 `choice.id` 返回 `selected`（`gradable=true`）并还原真实标签；
- 传入无效 `choice.id` 走中性回退 `neutral-fallback`（优先 `base*` 候选，显式标注 `ok=false`、`gradable=false`、`fallback=true`）。

## 6. 逐组件反思与防投毒门禁（`--reflect`）

传入 `edits`（每项含 `component`、`candidates`、`change`、`observed`、`verdict`，可选 `changedComponentsCount`、`isolated`）与可选 `experience`（`component`、`cue`、`lesson`、`evidence`、`confidence`）：

- 多组件同时改动且未隔离（`changedComponentsCount > 1` 且 `isolated !== true`）若声称 `helped`/`hurt`，自动降级为 `confounded`；
- 缺少 `experience`、字段不完整、命中防泄露绊线，或目标组件没有隔离后的有效（`helped`/`hurt`）证据时，一律返回 `NO_ENTRY`，阻止未坐实归因污染经验库；
- 证据成立时返回 `ACCEPTED_CANDIDATE` 与 Markdown 草案，仍属待授权候选，写入持久存储前须获得明确的用户/宿主授权。

## 7. 域内前缀因果经验索引（`--library-index`）

传入 `domain`、`entries`、可选 `currentTask` 与 `precedingTasks`：

- 仅保留属于 `precedingTasks` 且不等于 `currentTask` 的历史条目，当前和未来任务归入 `excludedFutureTasks`，防止信息倒流；
- 任一 `regressed`、`retracted` 或带 `retractedBy` 的记录优先挂起同 `id` 条目，单独列入 `DO NOT REUSE` 区块；
- 生成 `indexMarkdown` 前对保留条目再次运行防泄露扫描，命中即以 `library-leakage-detected`（退出码 `2`）中止。

## 边界与输入契约

- 所有模式拒绝重复 JSON 键（含 Unicode 转义别名）、原型键（`constructor`、`prototype`、`__proto__`）、非法 UTF-8 和超限字节，退出码均为 `2`。
- 工具仅做离线只读分析，不替代宿主权限控制、真实任务复测或用户写入授权。

## English

Run the offline commands above from this skill directory. `scripts/harness-evolve.cjs` requires Node.js 18+ with zero npm dependencies and is strictly read-only (no file writes, subprocesses, or network calls). The six-capability replay `scripts/replay-harness-evolve.py` also requires Python 3.12+. Use it alongside [Comparing workflow changes](compare-probes.md) to gate editable surface, leakage, recursive rounds, blind selection, reflection, and causal library indexing before review.

All six modes read one UTF-8 JSON document from stdin, emit structured JSON to stdout, and exit with code `2` without echoing raw input on contract errors:

- **`--audit-surface`** (max 65,536 B): Enforces the 8-component cost hierarchy (`skill` < `script` < `subagent` < `hook-plugin` < `tool-guidance` < `memory` < `guardrails` < `always-on-rules`). Rejects off-surface paths, always-on cap overruns (`alwaysOnMax`), empty required always-on text, invalid skill frontmatter, untriggered skills, dangling script invocations, malformed `hooks.json`, and leakage hits. Reports `alwaysOnCharDelta`, `leverRecommendation`, and candidate-tree `diversity` collapse (`meanLineJaccard >= 0.995` or duplicate fingerprints).
- **`--check-leakage`** (max 65,536 B): Flags `leak-path` globs, answer-free `grader-verdict` markers (such as `deterministic_eval_summary` and `"pass_rate"`), `secret` patterns, and English/Chinese `prompt-injection` strings without echoing secret values.
- **`--recursion`** (max 32,768 B): Evaluates parallel (`agg`) and sequential (`seq`) task-level recursion. Tracks `profileDiversity`, separates `executionFailed`, `fellBack`, and `keptBase`, verifies `ledger` uniqueness and optional `strictBudget` identity (`4k` rollouts, `3k` sessions), keeps the current checkpoint on sequential `keptBase`, and emits `restore-checkpoint` if a later round drifts below `bestCheckpoint`.
- **`--blind-select`** (max 32,768 B): Drops failed, non-delivering, or control-regressed candidates and assigns deterministic anonymous IDs (`A`, `B`, ...) from `SHA-1(task|k|mode)`. Supports trivial single-candidate pass-through, blind-review staging, valid choice resolution (`gradable=true`), and non-gradable `neutral-fallback` (preferring `base*`) on invalid choice IDs.
- **`--reflect`** (max 32,768 B): Attributes edits per component with `leverCost`. Automatically downgrades unisolated multi-component edits (`changedComponentsCount > 1` without `isolated: true`) from `helped`/`hurt` to `confounded`. Blocks persistence via `NO_ENTRY` whenever isolated supporting evidence is absent, fields are incomplete, or leakage fires. Passing entries yield `ACCEPTED_CANDIDATE` plus a Markdown draft that still requires explicit user/host authorization before retention.
- **`--library-index`** (max 65,536 B): Builds a domain-scoped prefix-causal index using `currentTask` and `precedingTasks`, excluding current and future tasks (`excludedFutureTasks`). Suspends matching IDs whenever `regressed`, `retracted`, or `retractedBy` appears, and aborts with exit `2` (`library-leakage-detected`) if retained entries trip the leakage scanner.

Input hygiene: duplicate JSON keys (including Unicode-escaped aliases), forbidden prototype keys, invalid UTF-8, and oversized payloads exit with code `2` without echoing input.

方法参考 / Method reference · [google-research/harness2](https://github.com/google-research/harness2) (Apache-2.0): editable surface & always-on cap, anti-leakage tripwire, parallel/sequential recursion with budget ledger, deterministic blind selection, `confounded`/`NO_ENTRY` reflection, and prefix-causal domain library indexing. The offline CLI and replay script are independent zero-dependency implementations.
