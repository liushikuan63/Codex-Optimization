# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `continuation-state-audit`, `long-task-merge-takeover` | 接手时读出当前分支、未提交文件、合并状态和仍在运行的测试；与交接记录核对后，只执行第一个未验证步骤。 | Read the current branch, uncommitted files, merge state and active tests. Reconcile them with the handoff before running the first unverified step. |
| `goal-driven-execution`, `injected-context-slimming` | 把长任务写成可失败的完成条件。交接只带仍有效的约束、证据位置和第一项未完成工作；后台进程必须读到退出结果才能解除后续依赖。 | Give a long task falsifiable completion criteria. Carry forward only active constraints, evidence locations and the first unfinished action. Wait for actual exit results before releasing dependent work. |
| `context-continuity-verification` | 会话交接只保留授权、来源版本、已完成和未完成步骤及可辨识的下一步结果；原生会话归档或压缩机制须在实际接收端单独验证，不能由摘要推定已加载。 | A handoff carries authorization, source revision, completed and pending work, and a distinguishable next result. Verify native archive or compaction behavior at the receiving host instead of assuming a summary was loaded. |
| `interrupted-test-repair` | 测试中断后先复现首个失败并保留既有备份，将实现缺陷与过期断言/夹具分开；只修可证实的问题，再跑受影响套件并报告退出码。 | After an interrupted test run, reproduce the first failure and preserve existing backups. Separate implementation defects from stale assertions or fixtures, repair only confirmed issues, then run the affected suite and report its exit code. |
