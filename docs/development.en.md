# Development and testing

[简体中文](development.md) · [Home](../README.en.md)

Put each skill in its own folder and match that folder name in the `name` field of `SKILL.md`. Its description should say when it helps and when to skip it. Put detailed steps in `references/`.

For script changes, explain dependencies, arguments, what the script writes, and how it handles conflicts. Keep cases that distinguish expected behavior from failure. For example, installing over an existing skill should fail without changing its files. Update the Chinese and English guides together.

```text
python -m pip install -r requirements-visual.txt
python -m unittest discover -s tests -v
```

The tests run installs, removals, read-only verification, link checks and Codex hook JSON fixtures in temporary projects. The hooks adapter only reads standard input and never opens active memory or SQLite. `--help` does not load `config.toml`, so it cannot verify hook configuration. For host verification, use an isolated `CODEX_HOME`, start a new session in a temporary project, then confirm `SessionStart`, a read warning and a write denial. Check skill discovery, project instructions and a real MCP documentation query separately. Appearing in a list only shows registration.

The workflow comparator, triangle exporter and mesh-clearance scripts require Node.js 18 or later and add no npm dependencies. The Python suite runs their regression tests when Node is available. CI pins Node 22, and a local run without Node reports the case as skipped.

## Writing the guides

Follow the reading order used by Qoder: say what the pack is for, offer a download, list what is included, then show the first install commands. Keep upgrades, troubleshooting and sources in their own guides. Use the same order, version, counts and examples in both languages. When adding skills or rules, update both catalogs and the release notes. Examples should need only a project path and tell readers what to expect.

## Release checks

Compare the candidate with an independent checkout of the upstream repository. The release check takes a path, so it can also inspect an updated upstream before its revision is accepted. The optional `--personal-skills` argument takes one or more local skill roots; compare the maintainer's own sources before release without sharing personal files. Use `--personal-rules` for the local working agreement. Review changed sources before updating their recorded hashes. Once the changes have been committed, run:

```text
python -X utf8 scripts/check_coverage.py --upstream /path/to/Qoder-Optimization
python -X utf8 scripts/build_release.py --output Codex-Optimization.zip
```

Build into a new output path. The builder archives only the reviewed `HEAD` and refuses tracked changes or non-ignored untracked files, so a hook that has not entered the commit cannot silently disappear from the ZIP. The command checks the file list and contents inside the ZIP. CI runs on Windows and Linux, checks out the public upstream version named by `upstream.release_tag` in `inventory.json`, and verifies its full commit SHA, skill trees and reviewed content hashes. An independent checkout needs that tag reference. Fetch it with `git fetch origin tag v0.4.2`, then check out the exact inventoried commit. A missing tag, a tag pointing to another commit or changed content fails verification. A Codex release tag must also match `VERSION`. Install the ZIP into a clean project and run `verify` to confirm the receipt and files. Separately confirm Codex discovers its skills and reads each chosen rule template before publishing.

## Troubleshooting

If a skill with the same name is already installed, try the pack in another project or resolve the conflict first. After an interrupted install, run `verify` to identify the target directory and any conflicts. Back up your own files and confirm which files belong to the pack before removing any. Do not delete the whole skills folder.

Before publishing, inspect the commit and the ZIP for account data, secrets, or local workspace files. See `VERSION` for the current version.
