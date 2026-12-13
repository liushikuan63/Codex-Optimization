# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `kafka-best-practices`, `rabbitmq-expert` | 明确分区或队列的顺序范围、确认点和重投责任。让业务提交后、确认前中断，再次投递，检查业务只生效一次。 | Define ordering scope, acknowledgement point and redelivery ownership. Interrupt after the business commit but before acknowledgement and verify a single effect after redelivery. |
| `mongodb-atlas-stream-processing`, `spring-boot-event-driven-patterns`, `spring-events` | 画出事件与源事务的先后关系；模拟事务回滚和消费者重启，核验下游没有已回滚或重复的效果，水位能从持久化位置恢复。 | Map event publication against the source transaction. Exercise rollback and consumer restart; check no rolled-back or duplicate effects reach the destination and the checkpoint resumes correctly. |
| `mq-delivery-truth-verification` | 用消息唯一指纹和发送、接收时间窗配对 broker 两端观察；连接存在或日志沉默都不能单独证明消息已投递或未投递。 | Pair broker-side send and receive observations using a unique message fingerprint and time window. A connection or silent logs alone does not prove delivery or non-delivery. |
| `realtime-channel-delivery-triage` | WebSocket 握手成功不表示订阅已收到事件；沿代理升级、服务端订阅、发布触发和客户端终端事件逐段核对，并与消息队列的独立确认点区分。echo 仅在服务端协议定义了探测帧和响应时使用。MQ 回执注入默认使用隔离 broker、测试主题和合成记录；生产注入需要当前任务明确授权及可回滚范围。 | A successful WebSocket handshake does not prove a subscribed event arrived. Trace proxy upgrade, server subscription, publish trigger and client terminal event, keeping these separate from queue acknowledgements. Use echo only when the server protocol defines the probe frame and response. By default, inject MQ receipts into an isolated broker and test topic with synthetic records. Production injection requires explicit authorization for the current task and a rollback scope. |
