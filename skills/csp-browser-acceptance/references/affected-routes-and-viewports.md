# 受影响入口与宽高验收

按影响列出「入口 × 状态 × 视口 × 预期」，保留通过、失败或未验证的证据。优先覆盖改动页面和共用同一组件的入口；有原缺陷时保留其复现路径，验证修复后在同一路径通过。涉及状态或持久化时，沿真实操作验证请求、反馈和读回；首页通过不能替代子路由、直接访问或刷新。

## 同时改变宽和高

- 从用户设备或宿主的实际内容区取宽高；视情况补一个同宽更高的对照、横屏手机或窄高窗口。浏览器窗口尺寸不等于页面视口，嵌入页记录内外两层实际尺寸。
- 判断横向溢出、内外两层是否都在垂直滚动、粘滞区是否遮住控件。滚动列表、长文表格等允许按设计滚动；只有设计要求首屏可用的关键控件才断言初始可见。对必须在滚动后可用的控件实际滚动、聚焦或点击，确认可达及无遮挡。
- 结合截图和可观察的几何/交互判据。CSS 的 `overflow-y: auto` 只表示允许滚动，要结合 `scrollHeight` 和 `clientHeight`；在已知有设计内滚动的页面不要直接把差值判为缺陷。
- 对主题滚动条或细字，比较同主题、缩放、像素比和位置下的同一区域；用局部截图和真实计算样式定位，多考虑浏览器/系统覆盖式滚动条及高对比度模式。改布局断言时可在独立夹具制造要抓住的遮挡或溢出，确认正确与错误样本能被区分。

## 把布局问题变成可失败的检查 | Make layout checks fail on known defects

- 根据项目设计为四向内缩、列表可用高度和分页空隙定判据。分别测内容块和文字，区分本来要铺满的布局壳。到实际可横向滚动的元素上读 `scrollWidth - clientWidth`，确认其 `overflow-x`；外层恰好为 0 不能代替内层读数。
- 从路由表列出受影响入口，写清未测项。确认加载和过渡都已结束再取稳定读数；超时、缺元素或隐藏标签页中的残留动画要另行标记。用旧版或隔离夹具中的已知缺陷跑一次，证明同一判据会报错；阈值由项目设计决定。
- Set project-specific limits for insets on all four sides, usable list height and pagination gaps. Measure both content blocks and text; an intentionally full-width shell is a separate case. Measure horizontal overflow on the element that actually scrolls and check its computed `overflow-x`.
- Derive the affected route list from the router and report omissions. Check that loading and transitions settle before recording geometry. Mark timeouts, missing elements and stale animations in hidden tabs separately. Run the same check against a known defect from the previous build or an isolated fixture.

## 数据表格的量测完整性 | Table-specific measurement checks

使用 Qoder schema v3 时，从独立来源声明预期页面、表名以及行列索引，再与实测集合比较。虚拟列表须在 coverage 与量测中明确标记，并为预期行和实测行提供唯一、稳定的 `rowId`，同时核对行索引与行 ID 集合；虚拟窗口复用 DOM 行时，不能只凭可见行索引声称覆盖完整。coverage manifest 必须是独立文件，若它与量测文件是同一文件，即使使用别名路径也必须拒绝。只有内联 coverage 或未采集到滚动窗口，覆盖结论为 `INCONCLUSIVE`。新增或移动控件还需在真实视口检查其相对同组控件的位置、邻近内容有无遮挡，并保留截图或坐标。

页面键必须与独立 coverage manifest 使用同一种稳定路由标识。pathname 路由默认仅使用 `location.pathname`，排除查询参数；只有路由身份确实依赖查询状态时，才显式加入经脱敏、规范化的参数白名单。不得直接并入 `location.search`，也不得把凭据、会话值或任意用户数据纳入键。hash 路由使用项目 router 提供的规范化路径键。避免用 `location.href`、origin 或端口作为 page key。

只在受影响入口包含数据表格或网格时使用本节。先从路由和真实状态确定要检查的表格、弹窗、页签、语言、主题和视口。没有表格的普通页面验收不需要执行表格判据。把产品约定与机器可测条件分开，只有用户或项目已有的要求才成为阈值。

- 量测必须带页面/路由、表格身份、状态和采集条件。核对输出 schema、必需字段、预期列/行及控件范围。缺失字段、必需坐标缺失、非有限数值（NaN、Infinity）、空的非预期样本或不匹配的表格选择器是量测失败，不能当作零差异或通过。空态只有在它本身是预期验收状态并有对应判据时才可通过。
- 每个判据都量测它声明的对象。比较表头与同列单元格；按钮换行只量测操作单元格内同一可见按钮组，不把行内其他控件纳入。没有操作按钮的表格不应被要求通过按钮判据，也不应被当作脚本报错。
- 量测中显式声明是否存在固定列及其位置；缺少声明不能推断为“没有固定列”。只在存在固定列时检查遮挡，并记录实际滚动容器和是否滚到最右；没有 `scrolledToEnd` 证据时，对固定列遮挡标记未验证。边界量测目标应是可见内容，而不是误用整个单元格边缘代替文本边缘。
- Element Plus 等嵌套滚动组件要核对实际产生位移的内层视口。确认视口宽度和滚动范围均为正值，布局稳定后重新读取范围与位置。范围变化或未到边界时再定位一次。范围为零、持续变化、RTL 滚动适配器明确失败或仍未到边界时，保留未验证状态。
- 对齐判据要遵循页面方向和逻辑 `start/end`，不能把 RTL 的逻辑对齐硬编码成物理 `left/right`。只有在同一条件下采集到有效文字/元素边界，才能做像素位置比较。
- 省略或截断必须与预期完整文本比较。仅有一个非空 `title` 不证明它包含完整内容或对用户可达。按交互设计实际用键盘和触屏触发 tooltip/说明，核对完整文本、焦点可见、可关闭且不遮挡关键内容；若不存在可操作提示，报告未通过或未验证。
- 阈值必须来自任务、用户或项目契约。检查容差本身是有限、非负且与其他选项无歧义；配置无效时测试输入失败。若项目断言 CLI 提供 `expect-pass` 与 `expect-fail` 等预期模式，应将它们定义为互斥参数。缺失、重复或同时指定都应报告参数错误，不能回退为通过。不得为了得到绿灯临时增大容差、改变数据或省略失败字段。
- 对新增断言或量测器，用隔离的正确与缺陷样本确认两者结果不同。前置构建本来通过时不制造人为缺陷；可用已知夹具校准。输出每个判据的对象、输入/截图、结果和未验证原因。量测数据只能支持它实际覆盖的范围。

本节定义验收契约，不表示分享包自带表格采集器或断言脚本。优先复用项目已有浏览器工具；真实交互仍需实际走读。明确视觉等价的基线、采集和 diff 判据使用 `csp-visual-parity`。

以下读数用于定位视口和滚动归属，可在当前页面执行。用项目真实定位器选取实际的滚动面板和关键控件；数值只是证据，结合产品约束及交互判断。

```js
function readLayout(panel, control) {
  const root = document.scrollingElement;
  const box = control?.getBoundingClientRect();
  const metrics = element => element && ({
    width: element.clientWidth,
    contentWidth: element.scrollWidth,
    height: element.clientHeight,
    contentHeight: element.scrollHeight,
    overflowY: getComputedStyle(element).overflowY,
  });
  return {
    viewport: { width: innerWidth, height: innerHeight },
    root: metrics(root),
    panel: metrics(panel),
    control: box && { top: box.top, bottom: box.bottom },
  };
}
```

来源：Qoder-Optimization [verify-ui-in-browser](https://github.com/liushikuan63/Qoder-Optimization/tree/9f39002a6e6713f1eb5c868ab61ad8608a1771a5/skills/verify-ui-in-browser)，MIT。表格量测完整性还吸收了 Qoder v0.3.9 [数据表格布局清单](https://github.com/liushikuan63/Qoder-Optimization/blob/a1d5bb98b54dee6b19f5609099930d34eeba398a/skills/verify-ui-in-browser/references/table-layout-checklist.md) 中的可迁移判据，并按 Codex 包已有浏览器/视觉分工改写。

## Measurement integrity for data tables

For Qoder schema v3, declare the expected page, table name and row and column indexes independently of the capture, then compare the sets. Virtualized tables must be marked in both coverage and measurements, carry unique stable `rowId` values for expected and measured rows, and match both row-index and row-ID sets. Visible indexes alone do not prove coverage when the virtual window recycles DOM rows. Keep the coverage manifest in a separate file and reject it if it resolves to the same file as the measurements, including through an alias path. Inline coverage alone or a missing scroll window leaves coverage `INCONCLUSIVE`. For a moved control, inspect its position within its group and any overlap with adjacent content in the actual viewport. Retain a screenshot or coordinates. [Qoder v0.4.0 measurement contract](https://github.com/liushikuan63/Qoder-Optimization/blob/150c86a1d099911ccb38c83b002cee8ce2d2890d/skills/verify-ui-in-browser/scripts/measurement-contract.cjs)

Use the same stable route key in the capture and independent coverage manifest. For a pathname router, default to `location.pathname` and exclude query parameters. Include query state only when route identity requires it, using an explicit allowlist whose values are scrubbed and normalized. Never append raw `location.search` or include credentials, session values or arbitrary user data. For hash routing, use the project's normalized router key. Do not use `location.href`, origin or port as the page key.

Use this section only when an affected route contains a data table or grid. Derive the table, dialog, tab, locale, theme, state and viewport from the changed behavior and actual routes. An ordinary page without a table does not need these table-specific checks. Keep product expectations separate from machine-measurable predicates. A threshold becomes binding only when the user or project has defined it.

- Attach the page or route, table identity, state and capture conditions to each measurement. Validate the output schema, required fields, expected rows and columns, and the measured control scope. A missing field or required coordinate, an unexpected empty sample, a non-finite value such as `NaN` or `Infinity`, or a selector that identifies the wrong table is a measurement failure. It cannot count as zero difference or pass. An empty state passes only when it is an expected acceptance state with its own predicate.
- Measure the object named by each predicate. Compare a header with cells in the same column. For button wrapping, measure only the visible button group inside the action cell. Do not include unrelated controls elsewhere in the row. A table without action buttons does not need the button-wrapping predicate and must not be reported as a measurement error for lacking buttons.
- Declare explicitly whether fixed columns exist and record their positions. Missing declaration is unknown, not evidence that there are no fixed columns. Check overlap only when fixed columns exist. Record the real scroll container and whether it reached the far edge. Without `scrolledToEnd` evidence, fixed-column overlap is unverified. Measure visible content boundaries rather than substituting the whole cell boundary for a text boundary.
- For nested scrolling widgets such as Element Plus, identify the inner viewport that actually moves. Require a positive viewport width and scroll range. Re-read the range and position after layout settles. Retry once if the range changes or the position falls short. Leave the boundary unverified for a zero or unstable range, an explicit RTL adapter failure, or a missed edge.
- Follow logical `start` and `end` alignment for the page direction. Do not hard-code physical `left` and `right` for RTL. Compare positions only when valid text or element bounds were captured under matching conditions.
- Compare an ellipsis or truncated value with its expected full text. A non-empty `title` alone does not prove that full content is available or reachable. Exercise the tooltip or help text with keyboard and touch according to the interaction design. Verify the full text, visible focus, dismissal and lack of obstruction. If no actionable disclosure exists, report failure or unverified status.
- Thresholds must come from the task, user or project contract. Validate that tolerances are finite, non-negative and unambiguous with other options. Invalid settings fail as input. If a project assertion CLI offers modes such as `expect-pass` and `expect-fail`, those modes must be mutually exclusive. Missing, repeated or simultaneous mode options are argument errors and must not fall back to pass. Do not enlarge tolerances, change data or omit failing fields just to get a green result.
- For a new measurement or assertion, use isolated known-good and defective samples to show that the predicate distinguishes them. Do not introduce an artificial defect when the existing build already passes. Report the measured object, input or screenshot, result and reason for anything unverified. Evidence supports only the checks it actually covers.

This section defines an acceptance contract. The share pack does not include a table collector or assertion scripts. Reuse the project's browser tools where available and still exercise real interactions. Use `csp-visual-parity` for an explicit visual-equivalence baseline, capture and diff requirement.

The methods are adapted from Qoder-Optimization [`verify-ui-in-browser`](https://github.com/liushikuan63/Qoder-Optimization/tree/9f39002a6e6713f1eb5c868ab61ad8608a1771a5/skills/verify-ui-in-browser), licensed under MIT. The measurement-integrity guidance also adapts portable predicates from Qoder v0.3.9's [data-table layout checklist](https://github.com/liushikuan63/Qoder-Optimization/blob/a1d5bb98b54dee6b19f5609099930d34eeba398a/skills/verify-ui-in-browser/references/table-layout-checklist.md), rewritten for this pack's browser-acceptance and visual-parity boundaries.
