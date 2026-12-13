# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `electron-app-stuck-spinner-triage` | 对齐触发操作、同次请求与应用日志、界面文案和遮罩清除条件。单个连接快照不能区分网络、设备或客户端接收问题；只从受支持的页面加载和桌面入口分诊。 | Correlate the triggering operation, same-attempt requests and application logs, visible wording and overlay-clearing conditions. One connection snapshot cannot distinguish network, device or client receive-path causes. Route only from supported browser-loading and desktop entry points. |
| `spa-loading-hang-triage` | 保存一次卡住的导航：依次检查入口文档、模块响应类型和首个业务请求，再观察加载状态是否退出。用正常导航作对照。 | Capture one stuck navigation. Check the entry document, module response type, first business request and loading-state reset in order. Compare with a working navigation. |
| `local-browser-e2e`, `verify-ui-in-browser` | 从真实页面操作控件并读回结果；按路由、状态、视口选择布局检查。表格量测只对受影响表格启用，要求 schema 和数值有效、控件范围匹配、RTL 使用逻辑方向，固定列先滚到底，截断提示核对全文与键盘/触屏可达；用已知正确和缺陷样本校准判据。 | Operate real controls and read back results; select layout checks by route, state and viewport. Apply table measurements only to affected tables, require valid schema and values, match the measured controls to the predicate, use logical alignment in RTL, scroll to the end before fixed-column checks, verify full truncated text and keyboard/touch access, and calibrate predicates with known-good and defective samples. |
| `cross-frame-drag-drop-verification` | 拖拽跨 iframe 时记录源和目标所属 document、事件终点及坐标换算；用区域外释放与 Escape 取消作负例，最后读回保存载荷并刷新页面。 | For a drag across iframes, record each source and target document, the terminal event and coordinate conversion. Use outside-release and Escape cancellation as negative controls, then read back the saved payload after refresh. |
| `headless-spa-screenshot` | 无头页面截图为空壳时，用隔离浏览器配置等待目标数据和渲染标记，再保存渲染后 DOM 与截图；只凭定时延迟到期不算页面就绪。 | When a headless SPA screenshot shows only a shell, use an isolated browser profile and wait for target data and a render marker before saving the DOM and screenshot. A timer expiring is not proof of readiness. |
| `static-asset-breakage-triage` | 静态资源失败时从页面解析的真实 URL 跟到最终响应，核对状态、Content-Type、字节和浏览器解码；再用不存在路径辨别 SPA 回退假 200。 | For a broken static asset, trace the URL parsed by the page to the final response and check status, content type, bytes and browser decoding. Compare with a nonexistent path to detect SPA fallback 200s. |
