# 方法来源与适配 | Method source and adaptation

| 来源 / Source | 本包采用的做法 / Local adaptation | 边界 / Boundary |
| --- | --- | --- |
| `visual-parity` from Qoder-Optimization and Cursor plugins pstack visual-parity playbook | 复用可信基线、相同条件采集和逐项差异记录，并把像素级判定限定在明确要求的区域与精度。 | 用户或项目已明确 mask/容差契约时记录坐标与理由并保留完整原始差异；一般视觉等价沿用既有判据，不另设阈值。 |

来源 / Source: [pstack visual-parity playbook at commit cdc384e8db8b16cd19717e2d12ed5597c10eaeeb](https://github.com/cursor/plugins/blob/cdc384e8db8b16cd19717e2d12ed5597c10eaeeb/pstack/skills/poteto-mode/playbooks/visual-parity.md). pstack is MIT-licensed. See the [license at the same commit](https://github.com/cursor/plugins/blob/cdc384e8db8b16cd19717e2d12ed5597c10eaeeb/pstack/LICENSE).
