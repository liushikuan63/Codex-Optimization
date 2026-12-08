---
name: csp-learning-review
description: 用于经授权把可复用经验写成规则或技能。 Use for maintaining reusable instructions, not for recording every interaction.
---

# 经验采纳与回退 | Review and roll back learned practices

先确认允许记录的范围和暂停状态。明确偏好、项目事实、待验证推测分别处理；查旧证据和反例，同一故障重试只算一次。保留触发条件、证据、适用范围与例外。

优先更新已有条目。若同类缺陷已重复出现，先追到首个错误决策，再用能复现已观察故障条件的案例判断更早或更结构化的约束能否阻止复发，例如数据模型/架构、类型或 CI。选择能拦住根因的最窄层级，只有更轻量的机制会漏掉它时才增加约束。用回归案例确认历史行为失败、新约束通过，并记录案例来源和例外。保存原文，在一个适用例和一个不适用例上验证；记录版本与回退范围。用户后来改了同一文件，只撤回自己的改动。这个流程不授予记忆、费用、后台监听或外部写入权限。

按场景查找：[任务示例 / Worked examples](references/applied-methods.md)。

## English

Check the authorized scope and pause state. Separate explicit preferences, project facts and guesses. Look for contrary observations and count retries of one incident once. Retain the trigger, evidence, scope and exceptions.

Prefer an existing entry. For a repeated class of defect, trace the first wrong decision and use a case that reproduces the observed failure conditions to check whether an earlier or more structural constraint, such as the data model, type system or CI, can prevent recurrence. Choose the narrowest layer that reliably catches the root cause, and add a stronger guard only when a lighter mechanism would miss it. Confirm the historical behavior fails and the new constraint passes against the regression case, then record its source and exceptions. Snapshot the entry and check a matching and a nonmatching task. Record the version and rollback boundary, preserving later user edits. This procedure grants no memory, spending, monitoring or external-write permissions.
