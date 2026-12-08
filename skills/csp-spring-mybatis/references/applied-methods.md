# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `local-spring-mybatis`, `springboot-patterns`, `springboot-verification`, `spring-boot-test-patterns` | 先用窄测试定位映射问题，再经实际 Spring 代理和测试数据库验证事务回滚、参数绑定和结果字段；报告哪些依赖是替身。 | Use a focused test to isolate mapping issues, then exercise a real Spring proxy and test database for rollback, parameter binding and result fields. Identify mocked dependencies. |
| `mapper-sql-live-dry-run` | 执行 Mapper SQL 前，用应用实际连接身份确认主机和 schema，检查参数绑定、NULL/LEFT JOIN、分组与稳定排序；先确认语句只读，需执行的变体放隔离库验证。 | Before executing Mapper SQL, use the application's actual connection identity to confirm host and schema, then check bound parameters, NULL/LEFT JOIN behavior, grouping and stable ordering. Confirm the statement is read-only first, and test executable variants in an isolated database. |
