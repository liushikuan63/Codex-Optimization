---
name: csp-desktop-verification
description: 用于 WebView2/Electron 桌面应用白屏、登录停滞、转圈及用户授权的窗口交互验收。 Use for desktop diagnosis and interactions that require an observable result.
---

# 桌面操作与结果核验 | Desktop interaction and readback

优先使用已有应用接口、文件或后台控件。需要输入时，核对应用、窗口和文档身份，用当前截图或辅助功能树定位控件。截图与目标不符时重新识别。

一次输入后观察预期状态，分别报告派发、实际效果及未知项。后台工具保持其支持的操作模式；前台输入串行，先说明焦点影响。超时先读回，不盲目重发。

诊断 WebView2 或 Electron 窗口时，记录目标窗口、进程 ID 与创建时间、父子进程链、`--user-data-dir` 和同次应用日志。WebView2 宿主可能是 .NET、WinUI、原生 Win32 或其他应用，不只 Electron。`ExecutablePath` 或命令行字段为空表示字段不可用或读取受限，不能据此判断没有宿主或进程提权。截图可辅助区分已有界面内容与渲染空白，但不能单独证明登录、网络或设备握手根因。代理路径按实际运行参数和请求证据核对；不要推定所有 WebView2 宿主都继承同一种系统代理。取证不应为截屏恢复最小化窗口或改变用户前台状态。

本包提供 [`asar-peek.cjs`](scripts/asar-peek.cjs)，可对用户指定的 bundle 文件做有界原始字节搜索与 JavaScript 声明边界定位。它不会解析 ASAR 目录表、抽取归档成员或执行包内应用代码。`fn` 只处理其支持的命名函数/箭头函数形态，`syntax=OK` 仅表示抽出的片段可编译，不证明片段来自预期归档成员或已在应用中运行。脚本路径和目标路径须分别作为参数传入，不能拼接成命令字符串。

```powershell
$helper = '<分享包目录>\skills\csp-desktop-verification\scripts\asar-peek.cjs'
$archive = '<实际应用目录>\resources\app.asar'
node $helper find $archive '数据同步中' --ctx 320 --max 5
node $helper fn $archive --name 'initializeDevice'
node $helper --selftest
```

搜索支持 UTF-8 字节与单层、双层 `\uXXXX` 形式。命中位置是原始文件字节偏移。零命中表示这些受支持的字节形式未命中，不能证明文本或实现不存在。脚本自测只覆盖自身夹具。ASAR 格式、目标应用版本、运行时加载路径和实际行为属于 host/environment-boundary，须由目标主机上的归档来源、应用日志或受控应用验收确认。若需抽取或执行包内代码，应使用另行审查、版本固定且具备独立副作用边界的工具。

HID 取证需先确认设备实例、collection、Usage page、Usage、报告长度及协议依据。本包没有随附 `hid-enum.ps1`、`joy-check.ps1` 或 `hid-rw-probe.ps1`，因此不提供硬件枚举或主动收发能力。使用本机探针前应单独核验来源、版本、内容与哈希。同步 I/O 若放入工作线程，取消时要指向准确的工作线程，并等线程退出后再关闭设备句柄；`CancelIoEx` 不代替同步 I/O 的线程取消与退出检查。只有确认错误来自 Win32 API 时才按系统错误码解释，例如 31 是 `ERROR_GEN_FAILURE`、50 是 `ERROR_NOT_SUPPORTED`、995 是 `ERROR_OPERATION_ABORTED`、997 是 `ERROR_IO_PENDING`、1223 是 `ERROR_CANCELLED`。保留调用层和原始值，超时、零回包或取消结果均不能单独证明设备故障或请求是否送达。仅在查询帧明确为协议只读且操作获准时进行主动探测。

按场景查找：[任务示例 / Worked examples](references/applied-methods.md)。

## English

Start with an existing application API, file or background control. Before input, identify the app, window and document using a fresh capture or accessibility tree. Reidentify the target when a capture does not match.

Inspect the expected state after each action. Report dispatch, observed effect and uncertainty separately. Use only modes supported by the tool. Serialize foreground input and announce focus changes. Read state before replaying a timed-out action.

For WebView2 or Electron windows, record the target window, process IDs and creation times, parent/child chain, `--user-data-dir` and same-attempt application logs. WebView2 hosts may be .NET, WinUI, native Win32 or another application, not only Electron. An empty `ExecutablePath` or command-line field means unavailable or access-limited data. It does not establish that no host exists or that the process is elevated. A screenshot can distinguish visible page content from a blank render, but cannot establish a sign-in, network or device-handshake cause by itself. Verify proxy behavior from actual runtime arguments and request evidence rather than assuming all WebView2 hosts use the same system-proxy path. Do not restore a minimized window or change user foreground state just to capture evidence.

This pack provides [`asar-peek.cjs`](scripts/asar-peek.cjs) for bounded raw-byte search and JavaScript declaration-boundary location in a user-selected bundle. It does not parse an ASAR directory table, extract archive members or execute packaged application code. `fn` supports a limited set of named function and arrow-function forms. `syntax=OK` means only that the located slice compiles. It does not prove the slice came from the expected archive member or ran in the application. Pass the script path and target path as separate arguments.

```powershell
$helper = '<pack directory>\skills\csp-desktop-verification\scripts\asar-peek.cjs'
$archive = '<actual application directory>\resources\app.asar'
node $helper find $archive 'Loading data' --ctx 320 --max 5
node $helper fn $archive --name 'initializeDevice'
node $helper --selftest
```

Search supports UTF-8 bytes and single- or double-escaped `\uXXXX` forms. Reported offsets refer to bytes in the original file. A zero-hit result means that the supported byte forms were not found. It does not prove that the text or implementation is absent. The self-test covers fixtures only. ASAR format, target application version, runtime loading path and actual behavior are host/environment-boundary checks that require target-host archive provenance, application logs or controlled application acceptance. Extraction or execution needs a separately reviewed, version-pinned tool with its own side-effect boundary.

HID work starts by identifying the device instance, collection, Usage page, Usage, report length and protocol evidence. This pack does not include `hid-enum.ps1`, `joy-check.ps1` or `hid-rw-probe.ps1`, so it provides no hardware enumeration or active I/O. Verify a local probe's source, version, contents and hash before use. If synchronous I/O runs on a worker, cancel the exact worker thread and wait for it to exit before closing the device handle. `CancelIoEx` does not replace synchronous-I/O thread cancellation and exit checks. Interpret values such as 31 (`ERROR_GEN_FAILURE`), 50 (`ERROR_NOT_SUPPORTED`), 995 (`ERROR_OPERATION_ABORTED`), 997 (`ERROR_IO_PENDING`) and 1223 (`ERROR_CANCELLED`) only after confirming they came from a Win32 API error field. Preserve the call layer and raw value. A timeout, zero replies or cancellation does not by itself prove device failure or whether a request arrived. Send an active query only when the protocol establishes that the frame is read-only and the operation is authorized.
