# Installation guide

[简体中文](install.md) · [Home](../README.en.md) · [Skill catalog](skills.en.md)

## Download and verify

Download the ZIP and its `.sha256` file from the [same release](https://github.com/liushikuan63/Codex-Optimization/releases/latest). On Windows, run `Get-FileHash -Algorithm SHA256 -LiteralPath 'Codex-Optimization-v0.3.5.zip'` and compare the result with the checksum. On Linux, run `sha256sum -c Codex-Optimization-v0.3.5.zip.sha256` in the download directory. Substitute the filename for your version. Extract the verified archive, then open a terminal in the folder containing `VERSION` and `scripts`.

## Choose where to install

Run `python --version` and check that you have 3.12 or later. Start with one project. Preview the destination and any name conflicts, then install:

```text
python scripts/manage_skills.py plan --project "<project-folder>"
python scripts/manage_skills.py install --project "<project-folder>"
```

Use an existing project directory. This writes to its `.agents/skills`. To make the skills available across projects for your account, replace `--project "<project-folder>"` with `--user` in both commands. A conflicting directory or an existing receipt stops installation and preserves the existing files.

## Check that it works

Run `python scripts/manage_skills.py verify --project "<project-folder>"` or use `--user` to check your account installation. The command reads existing files and prints the checked directory, the pack and receipt versions, and conflicting paths. Exit codes:

| Exit code | Status | Meaning |
| --- | --- | --- |
| 0 | `VERIFIED` | The receipt and skill files in the selected scope match this pack |
| 2 | `NOT_INSTALLED`, `CONFLICT`, `DIFFERENT_VERSION` | Nothing installed here, a conflict, or a receipt from another version |
| 1 | `BLOCKED` or error | Invalid receipt, unsafe path, or a file read error |

Unrelated skills are ignored. A matching folder without a receipt does not count as an installation from this pack. `verify` does not repair edited files or confirm Codex has discovered the skills.

Open a new Codex session in the project. Find `csp-plan-review` in the skill list and try it with a plan. To adopt rules, select the clauses you want from the [rules guide](../rules/README.en.md). For documentation lookup, choose a connection from the [MCP guide](../mcp/README.en.md) and try a query. Install Pillow with `python -m pip install -r requirements-visual.txt` only if you use the screenshot crop script.

## Connect Codex hooks

Codex CLI 0.175.0 and later support command hooks. Copy the three groups in [`hooks/codex-memory-safety.config.toml`](../hooks/codex-memory-safety.config.toml) into the `[hooks]` section of a user or project `config.toml`, replacing `<PACK_DIR>` with the sharing package's absolute path and writing path separators as forward slashes. The script path is quoted to support directories containing spaces. Windows uses `commandWindows`; Linux and macOS use `command`. Codex asks to trust reviewed hook content on first use. Do not replace that review with `--dangerously-bypass-hook-trust`.

The adapter denies identifiable Codex memory writes, SQLite writes and imports in `PreToolUse`, and adds an untrusted-source warning to memory reads and scanned `PostToolUse` results. It scans only bounded hook JSON, never reflects tool input or results, and never opens an active SQLite file. Set `CODEX_MEMORY_ROOTS` to add explicit memory roots, separated by semicolons on Windows. `CODEX_HOME` identifies the default `memories`, `memories_v2` and SQLite paths.

Source warnings ask for verification of current file identity, bytes, session and original range through a supported entry point, treating caller-supplied hashes as claims to check. Assistant-authored notes and derived summaries require original evidence. The script's executable checks cover host-provided stdin events. Verify file identity and content at the actual reading entry point. `csp-learning-review` and `csp-task-handoff` provide the review steps. Qoder implements Continuity, Context Governor, SQLite transactions and archive recovery in its own host. This Codex pack carries the portable provenance review and maintenance-acceptance conditions.

The guard also denies tool-mediated changes to files named `codex-memory-safety.py` or `codex-memory-safety.config.toml`. It does not verify that stored text corresponds to transcript lines, checkpoint sections or archive members, and it does not intercept Codex-internal automatic persistence. For persisted or restored content, use the target host's supported source entry point to verify record type, body, session/workspace/message identifiers, time, range and current source bytes. Recomputed record IDs or integrity fields do not replace binding the stored body to its source.

If scanning exceeds its string, depth or input-size bound, `PreToolUse` denies the call and `PostToolUse` emits a generic incomplete-scan warning. Paths are identified from host-visible target fields, the event working directory and explicit configuration. Bounded command checks cannot resolve hidden environment expansion or targets constructed inside a program. SQLite reads recognize `SELECT`, `EXPLAIN` and an explicit allowlist of read-only PRAGMAs; an unknown PRAGMA is denied for a recognized store. File content outside operation fields remains data. The adapter covers tool calls that pass through these hook events. It does not intercept Codex-internal automatic persistence, automatic injection or other memory lifecycle paths that do not pass through tool hooks, and it does not replace the host's hook trust mechanism.

Run the package fixture checks first:

```text
python -X utf8 -m unittest tests.test_codex_memory_safety -v
```

Help commands do not load `config.toml`. For host verification, put the hook groups in a separate `CODEX_HOME` and start a new session from a temporary project. Confirm the `SessionStart` context, a non-authoritative warning when reading a fixture memory file, and a denial when a write or import targets the same file. Confirm the first-use trust prompt only after reviewing the config and script. If the host did not load the config, trust the hook, or expose its target path, fixture results do not establish a real interception.

In a real host, record skill discovery, skill adoption, hook trust, event dispatch and final tool outcomes separately. Static positive and negative routing examples review the skill instructions, while JSON tests check script responses. Verify automatic persistence, internal summarization and platform-level semantic refusals against the current host behavior.

## Update or remove

Use the new pack to update **the skills already installed**. Use the original `--project "<project-folder>"` or the account scope `--user`. Check each if both are installed. [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) lists same-named skills separately. Find `csp-learning-review` and check the path and description for each copy.

~~~text
python scripts/manage_skills.py verify --user
python scripts/manage_skills.py upgrade --user
python scripts/manage_skills.py verify --user
~~~

`upgrade` recognizes releases 0.1.0 through 0.3.6 and the 0.3.7 candidates b8cf0b1 and be796a3 (including schema-3 upgraded installations retaining 0.1.0–0.3.4 skill selections such as the 33 skills from 0.3.4). It checks the receipt, known release hashes and installed files, then creates and reads back a full backup of those files and the receipt at `.agents/csp-backup-*.zip` before updating changed files. Local edits or unknown builds stop the upgrade. An installation with 33 skills from 0.3.4 keeps 33 skills. Verification prints the original selection. Repeating an up-to-date upgrade skips the backup and file changes.

To roll back, use the new pack to `verify` that the files are still intact, uninstall the managed set, extract the backup into the same `.agents/skills` directory and verify with the old pack. After an interruption such as a power loss, compare the files with the backup before restoring affected files.

From the pack directory, run:

```text
python scripts/manage_skills.py uninstall --project "<project-folder>"
```

Use the same project path or `--user` as the original installation. To switch to the full set of 35 skills, uninstall the old version first. After removal succeeds, run `plan`, `install` and `verify` from the new pack. Removal stops if a managed file was edited. Back up your edits outside the skill directory before choosing whether to keep the customized copy or restore the original and upgrade. For interrupted installations, see [troubleshooting](development.en.md#troubleshooting).
