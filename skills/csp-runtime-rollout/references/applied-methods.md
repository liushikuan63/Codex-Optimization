# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `desktop-update-push-triage` | 把状态文件、同次日志和运行版本绑定到一个尝试，分开 hold、下载和安装失败。仅按当前 updater 版本和错误证据核缓存链接、安装器参数与回退。 | Bind the state file, same-attempt logs and running version to one attempt. Separate hold, download and install failures. Check cache links, installer arguments and rollback against the current updater version and error evidence. |
| `global-config-smoke-runner` | 修改工具配置后，在隔离配置目录运行与变更相关的检查，保留各自退出状态；分清配置错误、检查器误判和平台差异。 | After changing tool configuration, run the relevant checks with an isolated configuration directory. Preserve individual outcomes and distinguish config defects, checker errors and platform differences. |
| `nginx-config-builder`, `systemd-java-service-centos7`, `senior-devops` | 在目标软件版本上检查配置语法、工作目录与启动身份。先在测试实例重载或重启，再用应用读请求检查服务和回退版本。 | Validate syntax, working directory and service identity against the deployed software version. Reload or restart a test instance, then check an application read and rollback version. |
| `user-side-deploy-verify` | 从用户拿到的包在干净环境安装，启动实际应用并检查运行版本；选一个经过真实入口的核心读写流程，记录未验证的平台。 | Install the user-facing artifact in a clean environment and check the running version. Exercise one core workflow through the real entry and identify platforms not tested. |
| `fatjar-redeploy-verification`, `legacy-java-webapp-boot-verification` | 换装或无法完整构建的旧应用要核实目标进程归属、工件摘要和依赖版本；启动后用本次启动的日志信号、实际业务读取及不存在路径对照确认，而不是依赖追加日志中的旧 Started 行。 | For an artifact swap or legacy app that cannot be fully built, verify process ownership, artifact digest and dependency versions. After startup, use a fresh startup signal, a real business read and a nonexistent-path control instead of an old appended Started line. |
| `silent-failure-bisect` | 上游报告成功但效果缺失时，逐段对齐请求、产物、运行进程和最终副作用；若加临时探针，记录位置并在结论前确认已从仓库和目标移除。 | When an upstream stage reports success but the effect is missing, align the request, artifact, running process and final side effect. If a temporary probe is added, record its location and verify it is removed from source and target. |
| `target-host-verification` | 部署前沿实际入口追到代理目标、监听进程、运行版本和应用实际连接的数据库；别名、文件名或计划中的主机不能代替运行时读回。 | Before deployment, trace the real entry through its proxy target, listening process, running version and database connection used by the application. Aliases, filenames and planned hosts do not substitute for runtime readback. |
