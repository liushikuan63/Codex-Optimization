# Sources and scope

[简体中文](provenance.md) · [Home](../README.en.md)

This edition combines the maintainers’ portable Codex skills, the general working agreement, the [fixed Qoder v0.3.8 revision](https://github.com/liushikuan63/Qoder-Optimization/tree/7a5e5e5c592d126760257daf5d7d00f4ffaa58ce), and selected methods from Cursor’s pstack plugin at [commit faa9c56](https://github.com/cursor/plugins/tree/faa9c56d0f8034ef75948c7f0dc411ff2d950251/pstack). The [inventory](../inventory.json) maps Qoder source skills to installed workflows or gives a specific reason for keeping them upstream. pstack methods were rewritten into existing workflows. To find what you can actually use, start with the [skill directory](skills.en.md) or the [project rule template](../rules/AGENTS.en.example.md).

The pack groups related practices by task. For example, the message-delivery workflow asks you to redeliver after commit but before acknowledgement and check for a single business effect. It does not install Kafka, RabbitMQ or an upstream client. The browser workflow checks the response type of a startup script so that a successful HTML fallback does not count as JavaScript loading correctly.

In the inventory, `adapted` means selected portable methods, not a complete copy of the upstream skill, assets or scripts. `upstream-only` means the named tool or procedure is not shipped; both languages give the reason. The rule mapping records reusable principles rather than another host’s absolute paths, account settings, permissions or hooks. The two optional [MCP examples](../mcp/README.en.md) are independent of skill installation.

Version 0.3.2 adapts Qoder's plain-language delivery guidance, prior troubleshooting evidence and layout checks using known failures. Its receipt-based check takes inspiration from the [DSH-Optimization deployment guide](https://github.com/liushikuan63/DSH-Optimization/blob/fa1a2c9246984cb226d54e9a0fde00fe140d7d03/docs/deployment.md) and runs in this pack's Python installer.

Version 0.3.3 adapts pstack methods for verifying non-obvious safety facts and evidence strength, identifying performance limiters and end-to-end impact, distinguishing recorded design history from inference, and strengthening prevention for recurring defects. The pstack MIT license and copyright notice are retained in the [license notice](../notices/LICENSE-pstack.txt).

The `visual-parity` method in Qoder v0.3.8 comes from Cursor’s pstack plugin at the fixed [commit cdc384e8](https://github.com/cursor/plugins/tree/cdc384e8db8b16cd19717e2d12ed5597c10eaeeb/pstack) and is adapted into `csp-visual-parity`. Its MIT license text and copyright notice are retained in the [license notice](../notices/LICENSE-pstack.txt).

The project and reviewed Qoder revision use the [MIT License](../LICENSE). The Codex workflows are written for this pack. The upstream local engineering skills also credit ECC and Compound Engineering; their notices are retained in [ECC](../notices/LICENSE-ECC.txt) and [Compound Engineering](../notices/LICENSE-CE.txt). The pack does not redistribute third-party design libraries or the upstream tool collection.
