---
name: csp-performance-evidence
description: 用于已有指标的性能或成本优化。 Use for measured latency, throughput, memory or cost changes.
---

# 性能与成本测量 | Performance and cost measurement

固定工作负载、提交、硬件、并发和冷暖缓存条件。保留基线原始样本、分位数和结果正确性；从查询次数、阶段耗时或剖析结果找瓶颈。

一次只改变一个因素。同一输入做前后对照，包括错误路径、资源消耗和输出语义。用于方案选择或性能结论时，确认两侧配置、构建和缓存状态符合目标环境，负载工具没有先成为瓶颈，计时段也实际完成目标工作。用剖析或计数器指出限制结果的资源或路径，并测量局部改动对端到端耗时的影响。比较次数和顺序应足以揭示噪声、缓存状态或机器漂移。只需要粗略估计时可以用单次运行，但须标明单个样本且没有运行间波动估计。差异没有超过噪声就报告收益未确认。请求数是成本代理指标，实际费用需要账单依据。达到目标或剩余假设已无法在任务预算内区分时结束。

按场景查找：[任务示例 / Worked examples](references/applied-methods.md)。

## English

Fix the workload, revision, hardware, concurrency and cache state. Keep raw baseline samples, relevant percentiles and output checks. Locate the bottleneck using query counts, stage timings or a profile.

Change one factor per comparison. Use identical inputs and verify error behavior, resources and output semantics. For a decision or performance claim, confirm both sides use target-relevant builds, settings and cache state, the load generator is not the limiter, and the timed region performed the intended work. Use profiles or counters to identify the limiting resource or path, then measure the change's effect on end-to-end latency. Choose enough samples and an ordering that expose noise, cache state or machine drift. One run may answer a requested ballpark when labeled as one sample with no run-to-run variability estimate. A difference within the noise is inconclusive. Request volume is a proxy for cost, and actual savings need billing evidence. Stop on target or when the remaining hypotheses cannot be distinguished within the task budget.
