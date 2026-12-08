# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `local-api-contracts`, `spring-boot-rest-api-standards` | 旧客户端用原请求再调用一次；核对错误体、分页边界与重试幂等性。成功状态码之外还要检查持久化结果。 | Repeat the original request using an old client. Check error shape, page boundaries and idempotent retries. Read the persisted result as well as the response status. |
| `api-doc-from-code-evidence` | 生成接口清单时，从前端调用与后端路由交叉确认 URL 和方法，再沿 Controller、DTO 校验、Service、Mapper、统一响应和代理前缀取证。源码不在目标仓库或运行环境中的字段标成未验证。 | For an API catalogue, cross-check frontend calls against backend routes, then trace controller, DTO validation, service, mapper, response wrapper and proxy prefix. Mark fields from unavailable sources unverified. |
| `reference-contract-to-domain-migration` | 参考接口迁到真实模型时，先证明主实体和子资源的归属，再映射聚合字段；生产空数据保持为空、失败保持为错误，分别读取持久化行和真实 API 响应。 | When adapting a reference contract to a real model, establish ownership of the primary entity and child resources before mapping aggregates. Preserve empty and error states, then read back persisted rows and the real API response. |
