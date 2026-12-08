# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `memory-entry-update`, `self-evolution` | 只有在有授权和证据时才保留经验；更新正文时一并核对索引和简介。保留反例与回退点，分清项目做法和跨项目偏好。 | Retain lessons only with authorization and evidence. When editing an entry check its index and summary, retain counterexamples and a rollback point, and distinguish project practice from general preference. |
| `memory-link-and-credential-audit` | 检查本地可维护的规则链接时，同时解析文件名和声明名称；凭据发现只记录脱敏位置与处置边界，不在规则、日志或记忆里复制秘密。 | When checking links in maintained rules, resolve both filenames and declared names. For credentials, record only a redacted location and handling boundary, never copy a secret into rules, logs or memory. |
| `rule-enforcement-effectiveness-audit` | 检查规则是否可执行时，分别核对实际接线、触发条件和判据，并用应放行与应拦截用例验证；不存在的宿主 hook 不得推定已启用。 | To check whether a rule is enforceable, inspect wiring, trigger conditions and the actual predicate separately, then test both allowed and blocked cases. Do not assume a host hook is enabled when it is absent. |
