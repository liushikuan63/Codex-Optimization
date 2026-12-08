# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `counterexample-driven-plan-review` | 针对“迁移成功”构造一个能通过现有测试但让旧读者读错记录的案例；把能观察到这个失败的验收项加回方案。 | Find a case where the migration passes existing tests but an old reader gets the wrong record. Add the observation that would expose it to the acceptance criteria. |
| `blast-radius` | 对小型高影响改动先指出决定安全性的事实，再从引用位置推进到失败路径或实际运行；区分静态命中与脚本已执行，并给每条结论标路径和行号。 | For a small but consequential change, identify the fact that makes it safe and move from references to failure-path analysis or execution. Distinguish static hits from a script actually run and cite each finding. |
| `falsifiable-partition-assertions` | 校验分段或分区结果时，期望值从独立来源取得，逐区检查覆盖与遗漏，加入应当判红的负例，并保留原始基线。 | For partitioned results, derive expected values independently, check every partition for omissions, include a failing negative control and retain the unmodified baseline. |
| `interrogate` | 对抗式复核只读检查正确性、安全、性能和可复现性；每条保留意见附可复现的命令与输出，未验证的推断不当作缺陷结论。 | An adversarial review checks correctness, security, performance and reproducibility without editing. Retain findings with reproducible commands and output, and do not present unverified inferences as defects. |
| `mutation-control-verification` | 验证检查器时在隔离副本里一次破坏一个判定，确认恰当用例失败后恢复未变异基线；旧版本整体变红不能证明新判据有效。 | To test a checker, break one predicate at a time in an isolated copy and confirm the corresponding case fails before restoring the baseline. An older revision failing wholesale does not prove the new assertion works. |
