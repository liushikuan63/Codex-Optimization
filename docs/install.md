# 安装说明

[English](install.en.md) · [返回首页](../README.md) · [技能清单](skills.md)

## 下载并校验

从[同一版本的发布页](https://github.com/liushikuan63/Codex-Optimization/releases/latest)下载 ZIP 和 `.sha256` 文件。Windows 可用 `Get-FileHash -Algorithm SHA256 -LiteralPath 'Codex-Optimization-v0.3.5.zip'`；Linux 可在下载目录运行 `sha256sum -c Codex-Optimization-v0.3.5.zip.sha256`。校验一致后解压，在包含 `VERSION` 和 `scripts` 的目录运行下面的命令。其他版本请替换文件名。

## 选择安装位置

先运行 `python --version`，确认版本至少为 3.12。试用时建议装进单个项目：先用 `plan` 检查路径和同名冲突，再用 `install` 写入。

```text
python scripts/manage_skills.py plan --project "<项目目录>"
python scripts/manage_skills.py install --project "<项目目录>"
```

项目目录须已存在。项目安装写入 `.agents/skills`；希望当前账号的所有项目都能用时，将两条命令里的 `--project "<项目目录>"` 都换成 `--user`。同名目录或旧收据会使安装停止，已有文件保留。

## 确认能用

先运行 `python scripts/manage_skills.py verify --project "<项目目录>"`，或用 `--user` 核对当前账号安装。命令只读，输出实际检查的目录、本包和安装收据中的版本，以及冲突路径。退出码：

| 退出码 | 状态 | 含义 |
| --- | --- | --- |
| 0 | `VERIFIED` | 所选位置内的收据和技能文件与本分享包匹配 |
| 2 | `NOT_INSTALLED`、`CONFLICT`、`DIFFERENT_VERSION` | 此处未安装、文件有冲突，或收据属于另一版本 |
| 1 | `BLOCKED` 或错误 | 收据无效、路径不可安全读取，或发生读文件错误 |

本地其他技能会被忽略；同名目录即使内容相同，缺少安装收据也不算本包的安装。`verify` 不会修复修改过的文件，也不能确认 Codex 已发现技能。

在目标项目新开 Codex 会话，从技能列表找 `csp-plan-review`，再给它一份方案试用。想采用规则，按[规则说明](../rules/README.md)合并适用条款；想接入文档查询，按 [MCP 说明](../mcp/README.md)选择连接并实际查一次。仅运行截图裁切脚本时，才需要 `python -m pip install -r requirements-visual.txt`。

## 接入 Codex hooks

Codex CLI 0.175.0 及后续支持 command hooks。复制 [`hooks/codex-memory-safety.config.toml`](../hooks/codex-memory-safety.config.toml) 中的三组配置到用户或项目 `config.toml` 的 `[hooks]` 区域，把 `<PACK_DIR>` 替换成分享包的绝对路径，并将路径分隔符写成正斜杠。命令已将脚本路径加引号，因此支持带空格的目录。Windows 使用 `commandWindows`，Linux 和 macOS 使用 `command`。首次启动时由 Codex 对已审阅的 hook 内容建立信任，不要用 `--dangerously-bypass-hook-trust` 代替审查。

适配器在 `PreToolUse` 中拒绝能识别到的 Codex memory 写入、SQLite 写入和导入操作，在 `PreToolUse` 的读取路径以及 `PostToolUse` 的读取结果中附加不可信来源提示。它只扫描 bounded hook JSON，不回显工具输入或结果，也不打开活动 SQLite。通过 `CODEX_MEMORY_ROOTS`（Windows 用分号分隔）可补充明确的 memory 根目录；`CODEX_HOME` 用于识别 Codex 的默认 `memories`、`memories_v2` 和 SQLite 路径。

来源提示要求通过受支持入口复核当前文件身份、字节、会话与原文范围，并将调用方自报哈希作为待核对声明。助手笔记和派生摘要需追到原始证据。脚本的可执行检查范围是宿主提供的 stdin 事件，文件身份与内容需要在实际读取入口核验。`csp-learning-review` 和 `csp-task-handoff` 提供相应审查步骤。Qoder 的 Continuity、Context Governor、SQLite 事务和归档恢复由其原宿主实现，Codex 包提供的可迁移部分是来源审查与维护能力验收条件。

守卫也会拒绝通过这些工具修改名为 `codex-memory-safety.py` 或 `codex-memory-safety.config.toml` 的文件。它不验证存储正文是否与 transcript 行、checkpoint 区段或归档成员对应，也不拦截 Codex 内部自动持久化。遇到持久记录或恢复内容时，沿目标宿主提供的来源入口核对记录类型、正文、session/workspace/message 标识、时间、范围和当前源字节。记录自身重算后的 ID 或 integrity 字段不能代替正文与来源的绑定核验。

扫描超出字符串、深度或输入大小上限时，`PreToolUse` 会拒绝该调用，`PostToolUse` 会给出通用未完整扫描提示。路径根据宿主暴露的目标字段、事件工作目录和显式配置目录识别；命令字符串只按有界规则检查，无法识别隐藏的变量展开或程序内部构造的目标。SQLite 读取识别 `SELECT`、`EXPLAIN` 和明确的只读 PRAGMA 清单；未知 PRAGMA 按目标操作拒绝。操作字段以外的文件内容按数据处理。该适配器只覆盖经过这些 hook 事件的工具调用，不拦截 Codex 内部自动持久化、自动注入或其他未经过工具 hook 的记忆生命周期，也不替代宿主自身的 hook trust。

先用本包的夹具核对脚本：

```text
python -X utf8 -m unittest tests.test_codex_memory_safety -v
```

帮助命令不会加载 `config.toml`。验证真实宿主时，将 hook 配置放入独立的 `CODEX_HOME`，并从临时项目启动新会话。确认 `SessionStart` 提示出现，用只读工具读取测试 memory 文件能看到非权威提示，用写入或导入工具指向同一文件会被拒绝。首次信任提示只在审阅配置与脚本后确认。宿主未加载配置、未获 hook trust 或工具隐藏了目标路径时，不把脚本测试结果当作真实拦截证据。

真实宿主验收分别记录技能发现、技能采用、hook 信任、事件派发和最终工具结果。候选包中的静态路由正反例用于审查技能说明，JSON 测试验证脚本响应。自动持久化、内部摘要和平台层的语义拒答仍按当前宿主行为单独核验。

## 升级与卸载

从新包目录更新**已经安装的技能**。项目安装用同一个 `--project "<项目目录>"`，用户安装用 `--user`。两处都装过时分别检查。[Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) 会分别列出项目和用户目录的同名技能。在列表中查找 `csp-learning-review`，确认目标路径和说明均为新版。

~~~text
python scripts/manage_skills.py verify --user
python scripts/manage_skills.py upgrade --user
python scripts/manage_skills.py verify --user
~~~

`upgrade` 允许更新已核对的 0.1.0 至 0.3.6 发行版以及 0.3.7 的 b8cf0b1、be796a3 候选（包括保留 0.1.0–0.3.4 技能选择的 schema-3 安装，例如 0.3.4 的 33 项）。它核对收据、旧版文件摘要和磁盘内容，先在 `.agents/csp-backup-*.zip` 保存并回读完整旧文件和收据，再更新有变化的文件。已有定制或来源无法匹配时会停止。0.3.4 的 33 项升级后仍为 33 项，核验会显示原选择版本。重复升级已匹配的内容会直接结束。

回退时先用新包执行 `verify`，确认没有后续修改，再用它卸载已管理的技能，把本次备份解压到原 `.agents/skills` 目录并用旧版核验。若更新因断电等意外中断，先核对差异和备份，再恢复受影响的文件。

从分享包目录运行：

```text
python scripts/manage_skills.py uninstall --project "<项目目录>"
```

使用与原安装相同的项目路径或 `--user`。如需改为完整安装当前版的 35 项，先卸载旧版，确认卸载成功，再从新版目录依次运行 `plan`、`install` 和 `verify`。卸载发现被修改的文件就会停止。先把自己的改动备份到技能目录外，再决定保留定制版还是恢复原版后升级。若安装被中断，见[问题排查](development.md#问题排查)。
