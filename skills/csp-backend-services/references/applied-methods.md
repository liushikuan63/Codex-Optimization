# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `java-architect`, `java-quality` | 从对外请求追到实际事务、线程池和下游调用。用依赖变慢、异常退出的请求检查资源释放与错误传播是否符合契约。 | Trace a real request to its transaction, worker pool and downstream calls. Use slow-dependency and error-exit cases to verify cleanup and error propagation. |
| `nodejs-backend-patterns` | 让一次下游请求超时或被调用者取消，确认请求上下文、监听器与连接清理完毕；检查关闭时是否等待在途请求。 | Time out or cancel a downstream request. Check cleanup of request context, listeners and connections, and whether shutdown drains active requests. |
| `spring-aop`, `spring-boot-actuator`, `spring-boot-cache`, `spring-boot-resilience4j` | 通过真实代理或应用请求验证切面和缓存是否生效；在依赖变慢时核对超时、重试和熔断的责任层，分别读取存活与就绪状态。 | Verify aspects and caching through a real proxy or application request. With a slow dependency check which layer owns timeouts, retries and circuit breaking, and read liveness and readiness separately. |
| `in-process-full-chain-verification` | 在进程内验证可控的服务全链时，报告内存数据库、替身客户端或动态代理各覆盖了哪一段；再经真实应用入口单独确认未被替身覆盖的边界。 | When an in-process harness exercises a controllable service chain, report which segments use an in-memory database, substitute client or dynamic proxy. Verify boundaries outside those substitutes through the real application entry separately. |
| `intermittent-hang-ab-triage` | 偶发挂起先保留首轮耗时和完整输出，按同一输入比较单一变量；区分命令本身与管道/日志收集造成的阻塞，并确认子进程和资源实际退出。 | For an intermittent hang, preserve the first duration and full output, then compare one variable with identical input. Separate command behavior from pipe or log-capture blocking and verify child processes and resources exit. |
| `remote-control-plane-review` | 审查远程任务状态机时，覆盖超时、重复提交、拒绝和启动后退出；用状态读回和副作用标识确认调用未被接受、已接受或执行完成。 | For a remote-task state machine, cover timeout, duplicate submission, rejection and exit after start. Use state readback and side-effect identifiers to distinguish unaccepted, accepted and completed calls. |
