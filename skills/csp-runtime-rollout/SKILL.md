---
name: csp-runtime-rollout
description: 服务或 Windows 桌面客户端更新、运行实例与构建版本不一致时使用，包括 electron-updater/NSIS 分阶段排查。 Use for rollout, update and rollback diagnosis.
---

# 服务与客户端升级 | Service and client rollout

1. 记录正在服务的版本、工件校验值、启动入口、配置来源和回退点。通过应用自身读回运行版本，不从文件名推断。
2. 区分发现更新、下载、完整性检查、安装、重启和迁移。保留首次失败的阶段与退出状态；用已知正常版本作对照。
3. 沙箱中分别演练正常升级、中断、旧配置和回退，读取一条实际业务记录。若数据格式不可逆，先验证可恢复备份；切换生产流量按既有授权执行。
4. 对桌面更新，将状态文件、日志和运行版本对应到同一次尝试。按当前 updater 和产品版本核对缓存链接策略、安装器参数和错误阶段；旧状态、单个产品个案或相邻框架经验不能直接推广到其他客户端。
5. 将无更新/hold、下载失败和安装失败分开。核对 assignment 与清单、下载阶段、临时包字节和错误、重启后的运行版本；浏览器 `no-cors` 的 opaque 响应不证明下载成功。自动更新与手动安装是不同路径，分别验收。
6. 仅当当前产品版本的策略和错误证据确认链接缓存被拒时才考虑改缓存入口。先记录解析目标和 reparse 类型，保留原目标与回退映射；修改、关闭运行中的用户实例、调整 ACL 或启动安装器都须在当前授权范围内。按产品实际支持的参数核对退出码，随后从进程、程序文件和安装登记等适用版本源读回结果。
7. 安装器参数按当前产品实际采用的框架解析，不能把 NSIS 的 `/S`、`/D=` 或某次 `EACCES` 结果推广到所有安装器。保留参数字节、启动入口、权限提示和退出码。

按场景查找：[任务示例 / Worked examples](references/applied-methods.md)。

## English

1. Record the running version, artifact hash, launch entry, config source and rollback point. Read the version from the running application.
2. Separate discovery, download, integrity check, install, restart and migration. Preserve the first failed stage and exit status. Compare with a known good release.
3. Exercise upgrade, interruption, old settings and rollback in a representative environment. Read a real application record. For an incompatible format, verify that a backup restores before switching versions.
4. For desktop updates, correlate state files, logs and the running version to the same attempt. Check cache-link policy, installer arguments and failure stage for the current updater and product version. Do not generalize a stale state, one product case or an adjacent framework's behavior to other clients.
5. Separate no-update/hold, download and install outcomes. Check the assignment and manifest, download stage, temporary artifact bytes and errors, and the running version after restart. An opaque `no-cors` response does not prove a successful download. Accept automatic updates and manual installation as separate paths.
6. Consider changing a cache entry only when the current product policy and error evidence show that it rejects the path. Record the resolved target and reparse type, preserve the original target and rollback mapping, and keep changes to a running instance, ACL or installer within current authorization. Verify supported installer arguments and exit status, then read back applicable runtime, file and uninstall-registration versions.
7. Parse installer arguments according to the framework used by the current product. Do not generalize NSIS `/S`, `/D=` or one `EACCES` result to every installer. Preserve the argument bytes, launch entry, permission prompts and exit code.
