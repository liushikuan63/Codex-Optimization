---
name: csp-repair-contract
description: 用于故障或回归需要确定修复范围、选择可逆恢复、验证受影响调用方时。Use for repair triage when the cause, scope, rollback or caller acceptance needs a decision. A review-only request stays read-only.
---

# 修复分诊与验收

1. 从一次失败的用户操作入手，记录预期结果和首个可观察差异。沿实际调用方定位失败点，分别列出已证实的原因和还需检验的假设。只保留诊断所需的脱敏证据。
2. 说明当前授权覆盖的对象、兼容要求、可能的副作用和恢复方法。根因待查时，可以先执行已获授权的可逆恢复并验证效果。比较确实会改变结果的选项，例如回滚可立即恢复服务，但旧客户端仍可能重现故障。
3. 从受影响的正常入口验证修复。复测原失败输入，加一项能揭露相邻回归的对照，并检查消费者看到的结果。说明复现条件、实际结果以及剩余限制。修复共享边界时尤其要检查旧数据、重试和并发行为中与故障有关的部分。

用户只要求审查时，交付根因证据和建议范围。安装、上线或数据变更按当前任务的授权执行。示例见 [任务示例 / Worked examples](references/applied-methods.md)。

## English

Start with the failed user action and its expected result. Trace the real caller to the first observed difference, distinguishing confirmed causes from hypotheses. Keep the relevant evidence free of credentials and personal data.

Identify the authorized scope, compatibility conditions, side effects and recovery path. An authorized, reversible recovery can proceed while the cause is under investigation. Compare options when their effects differ in practice. Replay the failing input through the normal entry point, check an adjacent control case and observe the result at the affected consumer. Include relevant legacy-data, retry or concurrency behavior when a shared boundary changes. For review-only work, return the evidence and proposed repair scope. The host's existing permissions apply to deployment and data changes.
