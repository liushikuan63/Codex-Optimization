# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `production-readiness-audit`, `verify-before-claim` | 逐项写明通过、失败、不适用或未验证，附最终版本证据；用会失败的反例检查验收是否真的区分了行为。 | Mark each requirement passed, failed, not applicable or unverified with evidence from the final version. Try a failing control to see whether the check distinguishes behavior. |
| `share-package-release`, `ship-clean-pr` | 逐项核对提交、最终差异、归档内容和目标产物的摘要；PR 说明给出实际结果、验证和剩余边界，不把工作区文件当作已发行。 | Compare the commit, final diff, archive contents and artifact digest. Describe actual behavior, validation and limits in the PR; a local workspace file is not release evidence. |
| `create-verification-skill` | 新应用确有反复验收需求时，从真实用户入口、操作、可观察结果和隔离清理方式形成最小验证说明；源码路径变化后复核入口。 | When an application needs repeatable acceptance, derive a minimal guide from real entry points, actions, observable results and isolated cleanup. Recheck paths when the source changes. |
| `generated-artifact-content-audit` | 结构校验通过后再读包内实际内容，检查空章节、命令与版本自相矛盾、悬空文件名及声明未接线；缺陷修生成源后重建并复查成品。 | After structural checks pass, inspect the artifact itself for empty sections, contradictory commands or versions, dangling filenames and unconnected claims. Fix the generator, rebuild and inspect the output again. |
| `offline-install-kit` | 任务确实要求离线分发时，将许可和来源明确的官方资产与摘要一并打包；在隔离目录安装并验证版本，不把本机凭据或整份配置复制进包。 | When offline distribution is required, package official assets with clear licenses, source references and digests. Install in an isolated directory and verify the version without copying local credentials or full configurations. |
