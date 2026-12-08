# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `local-db-migrations`, `postgresql-table-design` | 用旧版本应用和含空值、重复值的代表性样本演练新约束与索引。区分在线兼容阶段和不可逆步骤，测量锁与回填窗口。 | Rehearse new constraints and indexes with the old app and representative nulls and duplicates. Separate the compatible rollout stage from irreversible steps and measure lock and backfill windows. |
| `multischema-data-routing-recovery` | 同库多 schema 出现数据分叉时，比较应用连接的 search_path 与连接初始化配置，按稳定键增量补齐权威 schema；校验唯一键、列漂移和序列后再重启复验。 | When data diverges across schemas in one database, compare the application's search path with connection initialization settings. Reconcile the authoritative schema by stable key, check unique keys, column drift and sequences, then verify after restart. |
