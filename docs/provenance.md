# 来源与适用范围

[English](provenance.en.md) · [返回首页](../README.md)

这一版结合了维护者使用的可移植 Codex 技能、通用工作约定、[Qoder v0.4.0 固定版本](https://github.com/liushikuan63/Qoder-Optimization/tree/150c86a1d099911ccb38c83b002cee8ce2d2890d)、[Qoder v0.3.9 表格清单提交](https://github.com/liushikuan63/Qoder-Optimization/tree/a1d5bb98b54dee6b19f5609099930d34eeba398a)，以及 Cursor 插件仓库 pstack 在提交 [faa9c56](https://github.com/cursor/plugins/tree/faa9c56d0f8034ef75948c7f0dc411ff2d950251/pstack) 中的少量方法。[来源清单](../inventory.json)逐项记录 Qoder 技能源自哪里、对应哪个可安装技能，或为什么保留在上游。pstack 的方法已重新表述并融入现有工作流。要找实际用法，先看[技能目录](skills.md)或[项目规则模板](../rules/AGENTS.zh-CN.example.md)。

相近的方法按任务合并。例如，“消息投递与重试”会让你模拟业务已提交、消息尚未确认的情况，重投后检查业务是否只执行一次；使用这项技能不需要安装上游整套 Kafka 或 RabbitMQ 工具。“浏览器验收”会检查启动脚本实际返回什么，避免把返回 HTML 的 HTTP 200 当成脚本加载成功。

清单中，`adapted` 表示抽取了可复用的方法，原技能、素材和脚本并未整套移植。`upstream-only` 表示包中没有该工具或流程，两种语言都给出原因。规则对照保留通用做法；机器路径、账号设置、宿主权限和 hook 仍属于原环境。两份可选的 [MCP 接入示例](../mcp/README.md) 独立于技能安装。

清单中的上游内容与目录哈希标识已审阅的固定输入。每项适配的范围由目标技能、示例和本页说明共同记录。清单还包含发布流水线的 Chrome 就绪检查，该提交与 v0.4.0 的技能和规则字节一致。本轮还审阅了排版、UI、冒烟运行器和视觉比对的上游变化，保留其工具与固定像素阈值在原宿主内。Codex 包沿用项目现有工具及任务给定的量测契约。

0.3.2 将 Qoder 的通俗交付说明、已有排障证据和布局负对照整理进双语规则与技能。安装后用收据核对文件的做法参考 [DSH-Optimization 的部署说明](https://github.com/liushikuan63/DSH-Optimization/blob/fa1a2c9246984cb226d54e9a0fde00fe140d7d03/docs/deployment.md)；核对由本包的 Python 安装器实现。

0.3.3 将 pstack 中对非显然安全事实与证据强度的核验、性能限制因素与端到端影响、设计历史记录区分、重复缺陷防护层级等做法，分别适配进现有 Codex 技能。仓库的 pstack MIT 许可与版权声明保存在 [许可证说明](../notices/LICENSE-pstack.txt)。

Qoder v0.3.8 中的 `visual-parity` 方法取自 Cursor 插件仓库 pstack 的固定提交 [cdc384e8](https://github.com/cursor/plugins/tree/cdc384e8db8b16cd19717e2d12ed5597c10eaeeb/pstack)，经适配后纳入 `csp-visual-parity`。对应的 MIT 许可文本与版权声明见[许可证说明](../notices/LICENSE-pstack.txt)。

0.3.5 将来源核验、授权和反例复核扩展到记忆摄入与召回，并加入可选的 Codex CLI hooks 适配器。适配器通过宿主支持的 `SessionStart`、`PreToolUse` 和 `PostToolUse` command handler，对能识别到的记忆写入和导入默认拒绝，对读取及读取结果附加非权威提示；复合 MCP 包装器中的嵌套 JSON 与可识别的 Base64 JSON 也会受有界扫描，扫描不完整时拒绝写入。它不直接读写、隔离或删除 Codex 原生记忆、SQLite 或 MCP 存储。未经过宿主实际接线和信任确认的环境仍需单独验收。

0.3.5 还将 Qoder v0.3.9 中表格量测 schema fail-closed、判据目标范围、固定列滚动证据、RTL 逻辑对齐、截断文本可达性、容差和命令参数校验等方法适配进浏览器验收参考。路由只覆盖受影响的表格或网格；本包不附带量测器或断言脚本，普通布局验收与明确视觉等价的 `csp-visual-parity` 仍按各自适用范围处理。

0.3.5 新增 `csp-benign-request-triage`，依上游 MIT 许可将 Qoder 0.4.0 的分诊方法重写为双语 Codex 技能。它保留具体操作、引用数据、现实影响、授权与安全替代边界，使用标准技能发现及 `$csp-benign-request-triage` 点名入口。分诊遵循当前适用的平台策略、指令与宿主权限，已有 hooks 继续承担记忆来源上下文、工具守卫和结果扫描职责。最终语义拒答由模型及宿主决定，实际发现和回复行为须在目标会话核验。来源固定于提交 `5037f0ca096d19d7e254a34cab69abc01c3a708a` 的技能正文及正反例。[Qoder 分诊源码](https://github.com/liushikuan63/Qoder-Optimization/tree/5037f0ca096d19d7e254a34cab69abc01c3a708a/skills/benign-request-triage)。

0.3.6 按 Qoder v0.4.1 的修正更新分诊来源，固定于提交 `a70012e9f35a5144ca4fd53640b456288e4d0ad9`。孤立的“安全完成”措辞不会单独触发技能，明确拒答语境仍会进入分诊。新增的研究笔记附上 XSTest 原始 NAACL 2024 论文链接，并说明研究结论不构成授权或无条件放行依据。Codex 目标宿主中的技能选择、hooks 实际派发和模型行为仍须在真实会话验收。[Qoder v0.4.1 分诊源码](https://github.com/liushikuan63/Qoder-Optimization/tree/a70012e9f35a5144ca4fd53640b456288e4d0ad9/skills/benign-request-triage)。

0.3.6 候选保留既有 Qoder v0.4.2 分诊输入与历史固定基线 `e01e633f481d37d1da8fe5011017ec417172ebf9` / tag `v0.4.2`。本轮 Qoder v0.4.4 差异固定到提交 `f7c15213249753077a5277c25f992855f1596727`，本地核心 ZIP SHA-256 为 `323112511a105d95d0ff3d552f63bd000ec35a29b4fbdfd6331f72aa6e39fa09`，30 个来源 Git blob 哈希、26 个核心包成员、4 个仅来源测试文件与 MIT LICENSE SHA-256 `b22c4b160b3009d41a626c558dcee2e824bddc255752eb33df63c58c591c8149` 记录于 `inventory.json`。[Qoder v0.4.4 固定源码](https://github.com/liushikuan63/Qoder-Optimization/tree/f7c15213249753077a5277c25f992855f1596727)。v0.4.4 远端资产读回校验仍为 pending，不能将本地构建哈希当作公开下载证据。[历史 v0.4.2 分诊来源](https://github.com/liushikuan63/Qoder-Optimization/tree/e01e633f481d37d1da8fe5011017ec417172ebf9/skills/benign-request-triage) 仅适用于该固定基线。旧 v0.4.2 pin 只证明历史基线，不证明候选差异来源。Qoder 仓库使用 MIT，根目录 `LICENSE` 保留对应许可和版权声明。

新增或补强的上游分诊内容按 Codex 现有入口落点，覆盖范围如下。

| 上游方法 | Codex 落点与已适配内容 |
| --- | --- |
| `desktop-update-push-triage` | `csp-runtime-rollout` 按同次状态、日志和运行版本分层；区分 hold、下载、安装，并要求按当前 updater 证据核缓存与安装参数 |
| `diagnose-github-actions-quota` | `csp-ci-evidence` 固定 `run_attempt`，按 attempt 分页读 jobs，并从对应 `check_run_url` 读 annotations |
| `diagnose-windows-webview2-blank-window` | `csp-desktop-verification` 以窗口、PID/创建时间、父子进程、`--user-data-dir` 和同次日志核归属；代理行为依运行参数和请求证据判断 |
| `electron-app-stuck-spinner-triage` | `csp-browser-acceptance` 对齐触发操作、请求、日志、界面文案与遮罩生命周期，不用单一连接快照定根因 |
| `spa-loading-hang-triage`、`static-asset-breakage-triage` | `csp-browser-acceptance` 分开检查入口/分包/首个业务请求及静态资源正文、类型、字节和 SPA 回退假 200 |
| `realtime-channel-delivery-triage` | `csp-event-delivery` 只在协议定义时使用 echo，业务订阅、MQ 触发及隔离回执逐段验收 |
| `verify-ui-in-browser` | `csp-browser-acceptance` 声明 schema-v3 独立 coverage manifest、唯一 `page/name`、预期行列集合和稳定路由 key；本包不附带量测采集器或上游断言脚本 |
| `electron-asar-code-forensics`、`hid-device-protocol-probe` | `csp-desktop-verification` 提供 `asar-peek.cjs` 的只读字节搜索/受限声明定位，另适配 HID 错误码来源、同步 I/O 取消线程和主动探测边界；本包不提供 ASAR 解包/执行或 HID 探针 |

`asar-peek.cjs` 是按本包边界改写的上游 MIT 适配，来源方法文件为 `electron-asar-code-forensics` 中的 `asar-peek.cjs`。它只搜索原始字节并尝试定位受限 JavaScript 声明边界，不解析 ASAR 目录、不抽取成员，也不执行应用代码。自测只证明脚本夹具行为。归档格式、目标应用版本、实际加载路径和运行行为属于 host/environment-boundary，需由目标主机上的应用包、日志或受控流程独立确认。v0.4.4 固定源码 URL、公开发布页、逐文件哈希及 MIT LICENSE 哈希已记录于 `inventory.json`；核心 ZIP 已按公开发布页在 2026-12-14T17:06:04Z 完成字节读回，SHA-256 为 `323112511a105d95d0ff3d552f63bd000ec35a29b4fbdfd6331f72aa6e39fa09`，验证范围为 core ZIP only。辅助资产因 CDN 返回 HTTP 502 仍未验证。

这批方法不使 Codex 具备 Qoder 的 Continuity、Context Governor、SQLite 隔离器或自动归档恢复器。`csp-learning-review` 提供来源核验、已授权维护入口的事务隔离检查、精确归档成员核对和 `EXDEV` 恢复阶段验收条件；实际存储操作仍依赖目标宿主受支持的维护入口。memory hook 只处理经过现有 hook 的工具事件，不绑定 transcript/checkpoint 原文字节，不拦截 Codex 内部自动持久化。技能路由例与 JSON hook 测试分别覆盖人工说明和脚本行为，自动派发、host trust 与真实客户端效果须在目标会话另验。当前适配落点如下。

| 能力 | Codex 可用入口与验收范围 |
| --- | --- |
| 模型拒答、平台/服务控制、权限、上下文与连接故障分层 | `csp-benign-request-triage` 的双语步骤及正反例，按实际响应确定层次，保留根因未知状态 |
| 当前文件身份/字节、会话/原文范围和助手笔记复核 | `csp-learning-review`、`csp-task-handoff` 与 memory hook 提示，通过目标宿主支持的读取入口核验 |
| 事务内扫描与隔离、精确归档成员、EXDEV 恢复阶段及部分目标冲突 | `csp-learning-review` 中的维护能力验收条件，执行能力由目标宿主维护入口提供 |
| 工具级记忆写入/导入拒绝和读取提示 | `codex-memory-safety.py` 的 bounded stdin 检查，沿现有三个 Codex hook 事件执行 |

SQLite/Continuity/Context Governor 的具体隔离器、恢复器和文件读取身份机制保留在 Qoder 宿主内。Codex 实装验收分别记录技能发现与采用、hook 信任与派发以及工具执行效果，固定包与脚本测试各自保存证据。

0.3.5 还将修复分诊适配为 `$csp-repair-contract`，把已授权的可逆恢复、故障证据和调用方验收写进双语技能及 R10 规则模板。表格验收参考同步了 v3 独立覆盖清单与控件落位。技能目录和来源清单覆盖该固定版本的两项分诊。[上游修复分诊](https://github.com/liushikuan63/Qoder-Optimization/tree/150c86a1d099911ccb38c83b002cee8ce2d2890d/skills/repair-contract)

本工程和上述 Qoder 版本使用 [MIT 许可证](../LICENSE)。技能按 Codex 的用法编写。上游的部分工程技能还注明来自 ECC 和 Compound Engineering，两份许可分别保存在 [ECC](../notices/LICENSE-ECC.txt) 和 [Compound Engineering](../notices/LICENSE-CE.txt)。包内不分发第三方设计素材库或上游的整套工具。
