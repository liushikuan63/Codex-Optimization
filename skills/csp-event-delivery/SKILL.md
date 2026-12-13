---
name: csp-event-delivery
description: 变更消息生产、消费、确认或重放时使用。 Use for queues, consumers and outbox delivery; skip ordinary synchronous calls.
---

# 消息投递与重试 | Message delivery and retries

1. 画出生产、持久化、业务提交、确认四个时刻，标出哪个组件负责重试。按实体选择顺序键；并行消费者不保证全局顺序。
2. 明确幂等键、去重范围和保留期限。数据库提交成功但确认失败时重投同一消息，验证只出现一次业务效果。
3. 校验坏消息进入隔离队列、重试有上限、消费者重启能从正确位置恢复。用积压年龄、处理速率和重复数判断恢复，不只看队列长度。
4. 实时通道的 echo/心跳只按服务端协议约定的探测帧和响应执行。成功仅证明本次探测往返，不证明业务订阅、推送或 MQ 触发链正常。协议未定义回包时不发送任意文本期待响应。回执或业务消息注入默认限于隔离 broker、测试主题和合成记录；生产目标只在当前任务明确授权且目标、影响和回滚范围已确定时操作，归属不明时保持只读。

按场景查找：[任务示例 / Worked examples](references/applied-methods.md)。

## English

1. Trace publish, persistence, business commit and acknowledgement. Name the retry owner. Define ordering per entity; multiple consumers do not imply global order.
2. Specify the idempotency key, its scope and retention. Deliver the same message after a successful commit but before acknowledgement and check for one business effect.
3. Verify a poison message is isolated, retries are bounded and restart resumes at the intended position. Measure oldest-message age, throughput and duplicates alongside queue depth.
4. Probe realtime-channel echo or heartbeats only with frames and responses defined by the server protocol. Success proves that probe round trip only, not business subscription, push or MQ trigger health. Do not send arbitrary text expecting a response when the protocol defines none. By default, inject receipts or business messages only into an isolated broker, test topic and synthetic record after verifying target ownership. Touch production targets only when current task authorization and the target, impact and rollback scope are explicit. Remain read-only when ownership is uncertain.
