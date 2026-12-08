---
name: csp-delivery-evidence
description: 将需求和最终证据逐项对齐，补齐交付文档、发布审计与安装包验收；用于有运行行为变化、明确上线评审或实体交付，不用于纯文字校对。
---

# 从需求到交付证据

- 从当前需求、已知回归和实际调用路径列出验收项。记录证据来自哪个源码或产物版本、如何取得，以及哪些重要边界未覆盖。
- 对跨模块、高风险或明确要求覆盖面的改动，沿用项目现有特性清单、路由文档或验收说明作为轻量入口索引，只维护本次受影响的用户旅程。对照实际 diff 标出新增、行为变化、移除和纯内部变化，并追踪共享接口的现有消费者；只有源码或真实路径证明确有遗漏或过期时才更新索引。每条受影响旅程记录真实入口、目标实例与版本、用户操作、可观察结果/副作用、证据位置及安全清理方式，然后选择与改动范围相称的真实路径实测。没有既有地图时从现有文档和测试定位，不为每个项目另建全量地图或重复台账。
- 已确认文档或验证 harness 漂移并修正后，重跑受影响的真实路径；保留首次失败，避免无条件重复。逐项标明已验证、修正后复验或受阻/未验证，并给出对应证据；fixture、自测和宿主真实调用分别报告。
- 按 [最终证据与就绪性](references/final-evidence-and-readiness.md) 检查遗漏项、旧入口和对照场景；部署就绪性评审按作用范围选择检查项。
- 同步受影响的设计注释、现有 Wiki 和运维说明，写清失败恢复、兼容边界和关键不变量。
- 涉及安装、升级或生成可读目录、索引等派生文件时，按 [派生元数据事务验收](references/derived-metadata-transactions.md) 检查写入和失败路径。
- 实体发布包记录制品哈希、源码、系统架构、安装命令和退出结果。在兼容环境安装并运行关键流程；隔离夹具、脚本自测和独立实装各自报告。

按场景查找：[任务示例 / Worked examples](references/applied-methods.md)。

## English

Map requirements to evidence from the final revision. For cross-module, high-risk or explicitly broad changes, reuse an existing feature list, route guide or acceptance document as a lightweight index of affected user journeys. Compare the actual diff for new, changed, removed and internal paths, and trace consumers of shared interfaces. Record each affected journey's real entry point, target instance and version, user action, observable result or side effect, evidence location and safe cleanup. Update the index only when source or a real path proves it is missing or stale. If no map exists, use current docs and tests instead of creating a full map or duplicate ledger for every project. Re-run an affected real path after a confirmed docs or harness repair, preserve the first failure, and mark each item verified, repaired-and-retested or blocked/unverified with evidence. Report fixtures, self-tests and host calls separately. Cover old entry points, recovery and a negative control. Check derived indexes and receipts after interrupted writes. Install the actual release independently, record its hash and run a critical flow.
