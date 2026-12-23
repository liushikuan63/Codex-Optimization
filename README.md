# Codex-Optimization

**一套按需使用的 Codex 开发工具包。** 用项目规则说明团队怎么工作，用技能引导一次具体任务，用可选的 MCP 连接查阅公开文档。

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](docs/install.md)

[English](README.en.md) | 简体中文 · [安装说明](docs/install.md) · [技能清单](docs/skills.md) · [来源索引](inventory.json)

## 下载

无需克隆仓库。在[发布页](https://github.com/liushikuan63/Codex-Optimization/releases/latest)下载 ZIP 和同名的 `.sha256` 校验文件，解压 ZIP 即可开始。历史版本见[全部发布](https://github.com/liushikuan63/Codex-Optimization/releases)。

| 版本 | 主要变化 | 下载 |
| --- | --- | --- |
| 0.3.8 候选 | 为 `csp-learning-review` 增加 [Harness² 递归自进化与防污染门禁](skills/csp-learning-review/references/harness-evolve.md)（6 项离线只读模式与完整回放）；`upgrade` 支持从 `0.3.7`（含 schema-3 保留子集）零卸载升级 | 本地候选包 |
| 0.3.7 候选 | 新增[自进化候选对照与组合复测](skills/csp-learning-review/references/compare-probes.md)，补充 Canvas/WebGL 多视角与近景验收、Three.js 世界坐标三角面导出器和网格间隙检查器，加入阈值与极端尺度正反例 | 本地候选包 |
| 0.3.6 候选 | 适配 Qoder v0.4.4 的 8 类分诊与 schema-v3 表格覆盖契约，补强来源/归档恢复审查，并提供只读 ASAR 字节搜索 helper。Qoder 源提交 `f7c15213249753077a5277c25f992855f1596727` 与逐文件哈希已固定，本地核心 ZIP SHA-256 `323112511a105d95d0ff3d552f63bd000ec35a29b4fbdfd6331f72aa6e39fa09`，公开 ZIP 读回仍待验证 | 候选验证中 |
| 0.3.5 | 记忆摄入、召回与存储处置边界；Codex hooks 写入与导入拒绝、读取扫描；按需误拒分诊与修复分诊；受影响数据表格的 fail-closed 量测约定 | [发布包](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.5/Codex-Optimization-v0.3.5.zip) · [版本说明](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.5) |
| 0.3.4 | 明确视觉等价迁移的基线与差异对照 | [发布包](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.4/Codex-Optimization-v0.3.4.zip) · [版本说明](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.4) |
| 0.3.3 | 跨模块/高风险改动的用户旅程索引、范围实测与漂移修正复验 | [发布包](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.3/Codex-Optimization-v0.3.3.zip) · [版本说明](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.3) |
| 0.3.2 | 只读核对技能安装位置、版本和冲突；补充双语交付与浏览器验收规则 | [发布包](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.2/Codex-Optimization-v0.3.2.zip) · [版本说明](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.2) |
| 0.3.0 | 32 项双语技能、22 条项目规则；发布时核对来源清单和 ZIP 内容 | [发布包](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.0/Codex-Optimization-v0.3.0.zip) · [版本说明](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.0) |
| 0.2.0 | 首次提供双语指南、项目规则示例和 MCP 示例 | [版本说明](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.2.0) |

## 包里有什么

| 内容 | 数量 | 何时使用 |
| --- | ---: | --- |
| [技能](docs/skills.md) | 35 | 为一次任务选择做法，例如评审迁移、排查页面一直加载、验收发布包 |
| [项目规则](rules/README.md) | 22 条，中英文各一份 | 把团队长期遵守的条款放进项目的 `AGENTS.md` |
| [MCP 示例](mcp/README.md) | 2 | 需要当前的 OpenAI 或第三方库文档时，选择相应连接 |
| [Codex hooks 适配器](hooks/codex-memory-safety.config.toml) | 3 个事件 | 接入 Codex CLI 的 SessionStart、PreToolUse 和 PostToolUse |

技能、规则、MCP 示例和 hooks 适配器可以单独使用。安装器只安装技能；规则由项目选择，MCP 与 hooks 由使用者单独配置。

## 快速开始

在解压目录打开终端。把 `<项目目录>` 换成一个已经存在的项目路径，预览、安装并核对：

```text
python scripts/manage_skills.py plan --project "<项目目录>"
python scripts/manage_skills.py install --project "<项目目录>"
python scripts/manage_skills.py verify --project "<项目目录>"
```

在目标项目里打开新的 Codex 会话，试一句：“用 $csp-plan-review 看看这个迁移方案：有没有测试通过、旧客户端却读不到数据的情况？” 技能安装在该项目的 `.agents/skills`。

## 环境与使用范围

安装器和 hooks 适配器需要 Python 3.12 或更高版本；只有截图裁切工具依赖 Pillow。运行自进化比较器、Harness² 自进化分析器、3D 网格导出和间隙检查脚本需要 Node.js 18 或更高版本，技能安装本身不依赖 Node.js。面向所有项目的安装、旧版升级、修改冲突和卸载见[安装说明](docs/install.md)，其中也说明如何在真实 Codex CLI 中启用 hooks。哪些做法取自 Qoder，哪些只适用于原工具，见[来源与适用范围](docs/provenance.md)。

[开发与验证](docs/development.md) · [版本记录](CHANGELOG.md) · [MIT 许可证](LICENSE)。本项目独立维护，并非 OpenAI 官方发行版。

## 其他独立分享包

这些仓库面向不同客户端，安装方式和权限边界各自独立：

- [ClaudeCode-Optimization](https://github.com/liushikuan63/ClaudeCode-Optimization) — Claude Code 按需技能、提示 hook 与可选恢复网关。
- [Qoder-Optimization](https://github.com/liushikuan63/Qoder-Optimization) — Qoder rules、skills、hooks、commands 与 MCP 模板。
- [DSH-Optimization](https://github.com/liushikuan63/DSH-Optimization) — portable DSH NEXT workflow、guarded repairs and layered acceptance.
