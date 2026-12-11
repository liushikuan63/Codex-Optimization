# 任务示例 | Worked examples

| 来源 / Source | 中文示例 | Worked example |
| --- | --- | --- |
| `repair-contract` | 导入器升级后旧格式预览为空。保留出错样本，分别比较解析输出和界面计数。若已有回滚授权，可恢复上一版本再查根因。修复后从实际导入入口预览旧样本，再验证一个新格式对照。 | After an importer update, preview shows no rows for a legacy file. Compare the parsed rows with the UI count. An authorized rollback can restore service while the cause is investigated. Verify the fix through the import entry with both the failing file and a current-format control. |

“只评审迁移方案”使用计划评审，交付评审意见。“修复空预览，同时保留新格式支持”适用上述修复分诊。An explicit review of a migration plan stays with plan review. A request to fix the preview while preserving the new format calls for repair triage.

本方法依 MIT 许可改写自 Qoder 0.4.0。Adapted under MIT from the pinned Qoder release. [Qoder repair-contract](https://github.com/liushikuan63/Qoder-Optimization/tree/150c86a1d099911ccb38c83b002cee8ce2d2890d/skills/repair-contract)
