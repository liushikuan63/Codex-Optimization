# 开发与验证

[English](development.en.md) · [返回首页](../README.md)

每项技能放在独立目录，目录名与 `SKILL.md` 的 `name` 一致。简介写清何时该用、何时不必用。详细步骤放在 `references/`，避免让主页挤满边界条件。

修改脚本时，说明依赖、参数、会写入的文件，以及遇到冲突会怎样。尽量保留能区分正常与异常的用例，例如同名技能存在时，安装失败且原文件不变。改动中英说明时，两份一起更新。

```text
python -m pip install -r requirements-visual.txt
python -m unittest discover -s tests -v
```

测试在临时项目里运行安装、卸载、只读核对、引用检查和 Codex hook JSON 夹具。hooks 适配器只在标准输入上工作，不打开活动 memory 或 SQLite。`--help` 不会加载 `config.toml`，因此不能用来验收 hook 配置。实机验证需用隔离的 `CODEX_HOME` 和临时项目启动新会话，再分别确认 `SessionStart`、读取提示和写入拒绝。Codex 是否发现技能、是否加载项目规则，以及 MCP 是否能实际查一次文档，都要单独验证；出现在列表里只能说明已登记。

自进化比较器、三角面导出和网格间隙脚本需要 Node.js 18 或更高版本，不增加 npm 依赖。Python 测试套件在 Node 可用时会运行其回归用例，CI 固定 Node 22；本地缺少 Node 时该项会明确标为跳过。

## 说明怎么写

首页沿用 Qoder 的阅读顺序：先说这个包有什么用，给出下载入口和内容清单，再给首次安装命令。把升级、排错和来源细节分别放进专题说明。中英文使用同一顺序、版本、数量和例子；新增技能或规则时，同时更新两份清单和发布说明。命令尽量让读者只需替换一个项目路径，并说明执行后能看到什么。

## 发布检查

另取一份上游仓库，用下面的命令核对。也可以指向上游新版，先看到哪些条目需要复核，再更新清单。维护者发布前可加 `--personal-skills` 和一个或多个个人技能目录，并用 `--personal-rules` 指向本机工作约定；本机文件无需上传。来源有变化时，先审阅实际修改，再更新对应的记录。提交改动后运行：

```text
python -X utf8 scripts/check_coverage.py --upstream /path/to/Qoder-Optimization
python -X utf8 scripts/build_release.py --output Codex-Optimization.zip
```

输出文件请用新路径。构建器只从已审阅的 `HEAD` 生成 ZIP，存在已跟踪改动或未忽略的未跟踪文件时会拒绝构建，避免归档漏掉尚未纳入提交的 hook。脚本逐项比对 ZIP 文件的名称和内容。CI 在 Windows 和 Linux 上运行检查，按 `inventory.json` 中的 `upstream.release_tag` 取得公开的上游版本，并核对其完整提交 SHA、技能目录树和已审阅内容哈希。独立 checkout 需包含对应 tag 引用，可执行 `git fetch origin tag v0.4.2` 后检出清单中的精确提交。tag 缺失、指向其他提交或内容变化都会失败。Codex 发布 tag 还需与 `VERSION` 一致。正式发布前，从 ZIP 安装到干净项目，执行 `verify` 核对收据和文件，并确认 Codex 能发现技能、能读到所选的规则模板。

## 问题排查

如果安装前已有同名技能，换一个项目试用，或先处理原有技能。若安装被中断，用 `verify` 确认目标路径和冲突；先备份自己的内容，确认归属后再处理残留。不要把整个技能目录当成包的文件一并删除。

发布前检查本次提交和 ZIP，确认没有本地账号、密钥和工作区数据。版本见 `VERSION`。
