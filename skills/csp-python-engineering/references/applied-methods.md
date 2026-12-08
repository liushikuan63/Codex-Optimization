# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `async-python-patterns` | 取消正在等待的任务，检查超时由哪一层处理、子任务是否退出、连接是否归还，再运行下一次请求。 | Cancel a waiting task. Check timeout ownership, child task exit and connection release before sending a second request. |
| `python-anti-patterns`, `python-error-handling`, `python-type-safety` | 把外部输入先当作未知值校验；测试缺字段、类型不符和异常清理。让错误带着可定位的上下文返回，避免吞异常后返回正常值。 | Validate external input as unknown. Exercise missing fields, invalid types and cleanup after exceptions. Return errors with useful context rather than swallowing them as normal values. |
| `python-backend-guidelines`, `python-programmer`, `python-project-structure`, `python-testing-patterns` | 从干净环境安装产物并通过公开入口调用；区分可编辑安装与发行包，再隔离时间、临时文件和测试间共享状态。 | Install the built artifact into a clean environment and call its public entry point. Distinguish editable from packaged installs and isolate time, temporary files and shared test state. |
| `coverage-analysis` | 把覆盖率用于定位未覆盖分支，和变异测试、缺陷复现及真实使用路径互相校验；覆盖率数字本身不作为目标。 | Use coverage to locate untested branches and cross-check it with mutation tests, defect reproductions and real entry paths. Treat the percentage as a signal, not a goal. |
| `fastapi-templates` | 创建 FastAPI 项目时，依照仓库声明的 Python/FastAPI 版本组织依赖注入、异步取消和错误响应；先检查项目已有脚手架，不额外引入一套模板依赖。 | When creating a FastAPI project, follow its pinned Python and FastAPI versions for dependency injection, async cancellation and error responses. Check existing scaffolding before adding template dependencies. |
| `property-based-testing` | 有稳定不变量时，用往返、幂等或独立 oracle 属性生成边界输入；保留随机种子和缩减后的反例，并限制运行预算。 | For stable invariants, generate boundary cases around round trips, idempotency or an independent oracle. Preserve the seed and minimized counterexample, and bound the run budget. |
