# Codex-Optimization

**An opt-in toolkit for working with Codex.** Project rules describe how a team works, skills guide a specific task, and optional MCP connections provide current public documentation.

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](docs/install.en.md)

English | [简体中文](README.md) · [Install guide](docs/install.en.md) · [Skill catalog](docs/skills.en.md) · [Source index](inventory.json)

## Download

No clone required. Download the ZIP and its matching `.sha256` file from the [latest release](https://github.com/liushikuan63/Codex-Optimization/releases/latest), then extract the ZIP. See [all releases](https://github.com/liushikuan63/Codex-Optimization/releases) for older versions.

| Version | Highlights | Download |
| --- | --- | --- |
| 0.3.8 candidate | Adds [Harness² recursive self-evolution gates](skills/csp-learning-review/references/harness-evolve.md) (6 read-only CLI modes and offline replay) to `csp-learning-review`; registers `0.3.7` (`be796a3`, including schema-3 retained selections) for zero-uninstall upgrades | Local candidate ZIP |
| 0.3.7 candidate | Adds [paired workflow probes and composition replay](skills/csp-learning-review/references/compare-probes.md), multi-view Canvas/WebGL close-up acceptance, a Three.js world-space triangle exporter and mesh-clearance checker, with threshold and extreme-scale regression fixtures | Local candidate ZIP |
| 0.3.6 candidate | Adapts eight Qoder v0.4.4 triage areas and the schema-v3 table-coverage contract, strengthens provenance/archive-recovery review, and adds a read-only ASAR byte-search helper. Source commit `f7c15213249753077a5277c25f992855f1596727`, the local core ZIP candidate SHA-256 `323112511a105d95d0ff3d552f63bd000ec35a29b4fbdfd6331f72aa6e39fa09`, and all 30 source-file hashes are pinned. Public asset byte verification remains pending | Candidate validation in progress |
| 0.3.5 | Memory intake, retrieval and store-handling boundaries; Codex hooks for write and import denial and read scanning; on-demand benign request and repair triage; fail-closed measurements for affected data tables | [ZIP](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.5/Codex-Optimization-v0.3.5.zip) · [Release notes](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.5) |
| 0.3.4 | Baseline and difference checks for migrations with an explicit visual-equivalence requirement | [ZIP](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.4/Codex-Optimization-v0.3.4.zip) · [Release notes](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.4) |
| 0.3.3 | A user-journey index, scoped live checks and drift-repair re-verification for cross-module and high-risk changes | [ZIP](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.3/Codex-Optimization-v0.3.3.zip) · [Release notes](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.3) |
| 0.3.2 | Read-only checks for installed skills, version and conflicts, plus bilingual delivery and browser acceptance guidance | [ZIP](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.2/Codex-Optimization-v0.3.2.zip) · [Release notes](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.2) |
| 0.3.0 | 32 bilingual skills, 22 project rules, and checks that compare the source inventory with the release ZIP | [ZIP](https://github.com/liushikuan63/Codex-Optimization/releases/download/v0.3.0/Codex-Optimization-v0.3.0.zip) · [Release notes](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.3.0) |
| 0.2.0 | First bilingual guides, project rule examples and MCP examples | [Release notes](https://github.com/liushikuan63/Codex-Optimization/releases/tag/v0.2.0) |

## What's included

| Component | Count | When to use it |
| --- | ---: | --- |
| [Skills](docs/skills.en.md) | 35 | Choose a workflow for a task, such as reviewing a migration, diagnosing a loading page or testing a release |
| [Project rules](rules/README.en.md) | 22, in both languages | Choose standing team agreements for the project's `AGENTS.md` |
| [MCP examples](mcp/README.en.md) | 2 | Look up current OpenAI or third-party library documentation |
| [Codex hooks adapter](hooks/codex-memory-safety.config.toml) | 3 events | Connect SessionStart, PreToolUse and PostToolUse in Codex CLI |

Skills, rules, MCP examples and the hooks adapter work independently. The installer adds skills. Each project chooses its rules, and each user configures MCP connections and hooks.

## Get started

Open a terminal in the extracted folder. Replace `<project-folder>` with an existing project directory. Preview, install, then verify:

```text
python scripts/manage_skills.py plan --project "<project-folder>"
python scripts/manage_skills.py install --project "<project-folder>"
python scripts/manage_skills.py verify --project "<project-folder>"
```

Open a new Codex session in that project and try: “Use $csp-plan-review to find a way this migration could pass its tests while an old client can no longer read its data.” Project skills live in `.agents/skills`.

## Requirements and limits

The installer and hooks adapter need Python 3.12 or later. Only the screenshot crop tool needs Pillow. Running the workflow comparator, Harness² self-evolution analyzer, 3D mesh exporter and clearance checker requires Node.js 18 or later. Skill installation itself does not require Node.js. The [install guide](docs/install.en.md) covers account-wide installation, upgrades, conflicts and removal, and the real Codex CLI hook setup. See [sources and scope](docs/provenance.en.md) for what was adapted from Qoder and what still needs the original tool.

[Development and testing](docs/development.en.md) · [Changelog](CHANGELOG.md) · [MIT License](LICENSE). This is an independent project, not an official OpenAI distribution.
