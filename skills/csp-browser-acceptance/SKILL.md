---
name: csp-browser-acceptance
description: 验收页面交互、受影响布局、表格量测、Canvas/WebGL 视觉效果、3D 网格间隙、SPA 白屏/转圈、静态资源错误响应或浏览器 E2E 回归。明确视觉等价迁移使用 csp-visual-parity。
---

# 浏览器验收

- 先确认改动、实际入口、受影响的共用组件和验收条件。核对 dev server、URL 和构建来自目标 checkout；使用项目已有的浏览器工具。
- 真实操作检查提交、反馈、请求及读回；使用语义定位、步骤结束条件和隔离数据。首个失败保留请求、控制台和截图。因重跑转绿单列，不能宣称已修。
- 布局和共用组件按 [受影响入口与宽高验收](references/affected-routes-and-viewports.md) 选择入口、状态和宽高；细边、小字号或细微差异可调用 `csp-visual-detail`。动画/SVG/主题按 [动效与主题](references/motion-and-theme.md) 验收。
- 改动影响数据表格、数据网格或列表操作区时，使用同一引用中的量测完整性约定。只核受影响的表格场景，不把它设成所有 UI 任务的固定门禁。普通布局/交互修复沿本技能；只有用户明确要求相对指定基线视觉等价时才使用 `csp-visual-parity`。
- 白屏、持续转圈或刷新后卡住时按 [SPA 启动排查](references/spa-startup-triage.md) 检查文档版本、模块响应、初始化 API 和加载状态。
- 静态图片、字体或 chunk 异常时分别检查 URL、Content-Type、响应正文和资源版本；HTTP 200 返回入口 HTML 不证明静态资源成功。对于 Electron 窗口持续转圈，结合本次用户操作、请求与应用日志、可见提示及遮罩状态追踪，不以一次连接快照推定云同步或设备根因。
- Canvas、WebGL 和 3D 场景使用最终浏览器渲染做视角总览及高风险接合处近景，修复前后保持视口和镜头可比；动态作品抽查多个关键相位及控制边界。按 [网格间隙与近景验收](references/mesh-clearance.md) 对真实世界坐标三角面检查指定部件对。
- 报告通过、失败、未验证及原因；替身数据不证明真实账号、外部交付或原生端通过。

按场景查找：[任务示例 / Worked examples](references/applied-methods.md)。

## English

Exercise the actual route and a user action. Check the build, console, network, affected viewport sizes and failure states. For a spinner, inspect the document version, module response bodies and startup requests. Preserve the first failure and distinguish fixture results from real-account acceptance.

For a failed image, font or chunk, check its URL, content type, response body and asset version. An HTTP 200 response containing the entry document does not prove that a static resource loaded. For an Electron spinner, correlate the triggering action, requests, application logs, visible message and loading-overlay lifecycle. One connection snapshot does not identify a cloud-sync or device cause.

For Canvas, WebGL and 3D scenes, inspect the final browser rendering from representative views and close-ups of high-risk joints. Keep viewport and camera comparable before and after a repair, and sample key animation phases and control boundaries. Use [mesh-clearance and close-up acceptance](references/mesh-clearance.md) to measure selected world-space triangle pairs. A screenshot and a clearance result establish different outcomes.

For an affected data table or grid, validate the measurement contract in [affected routes and viewports](references/affected-routes-and-viewports.md). Use this only for the affected table scenarios, not as a blanket gate for every UI task. Keep ordinary layout and interaction fixes in browser acceptance. Use `csp-visual-parity` only when the user explicitly asks for equivalence with a named baseline.
