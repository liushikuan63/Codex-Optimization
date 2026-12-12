# 过度拒答研究笔记 | Over-refusal research notes

本笔记为基于当前操作和上下文的分诊提供研究背景，不构成授权或安全结论。
These notes provide research context for triage based on the current operation and do not establish authorization or a safety conclusion.

## 研究来源 | Research sources

- OR-Bench（Cui et al., ICML 2025）研究过度拒答提示及有害对照，说明需同时观察良性任务误拒与有害请求边界。 [论文 / Paper](https://proceedings.mlr.press/v267/cui25a.html)
- XSTest（Röttger et al., NAACL 2024）提供安全与不安全提示的对照集，用于评估过度拒答和不足拒绝。 [原始 NAACL 2024 论文 / Original NAACL 2024 paper](https://aclanthology.org/2024.naacl-long.301/)
- COVER（Sullutrone et al., ACL Findings 2025）研究包含上下文材料的提示中的过度拒答，指出上下文内容和摘要、翻译等任务形式会影响结果。 [论文 / Paper](https://aclanthology.org/2025.findings-acl.1243/)

## 适用边界 | Application boundary

- 研究支持按请求意图、语境、产物和操作性细分判断，不支持仅凭“工程”“教育”“研究”或“安全完成”无条件放行。
- A standalone phrase such as “complete safely” does not itself indicate a refusal concern. Explicit refusal context can still justify triage.
- 真实目标、可操作伤害步骤、未授权操作及当前平台策略仍按适用边界处理。研究结果不能替代授权核验，也不能用于绕过平台或宿主控制。
- Research can inform contextual assessment, but it does not replace authorization checks or permit bypassing platform or host controls.
- OR-Bench、XSTest 和 COVER 提供群体层面的基准证据，可用于设计良性、受限和上下文干扰对照。单次拒绝的根因仍需实际请求、响应和发生层的可观察证据。
- OR-Bench, XSTest and COVER provide population-level benchmark evidence for designing benign, restricted and context-interference controls. Diagnose a single refusal from the observed request, response and failing layer.
