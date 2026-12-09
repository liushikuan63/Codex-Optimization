---
name: csp-visual-parity
description: "仅在界面迁移、重构或双实现中，用户明确要求相对指定参考保持视觉等价时使用；普通新界面、视觉润色和一般缺陷修复不触发。 Use only for an explicit visual-equivalence requirement against a named reference. Skip new UI, design polish and ordinary bug fixes."
---

# 视觉等价对照 | Visual parity

仅当任务明确要求界面迁移或并行实现与指定原版、基线或参考界面保持视觉等价时使用本技能。它不建立全局截图门禁。

正例是“把设置页迁到新框架，并保持旧版各状态下的视觉结果一致”或“比较两个实现，确认用户要求的页面达到像素级一致”。反例是“设计一个新的设置页”“美化现有页面”或“修复移动端溢出”，这些请求分别采用新的设计、设计评审或普通浏览器验收流程。

## 流程

1. 明确等价范围和参考来源。记录要比较的页面或组件、用户要求保留的状态、视口，以及允许的有意差异。已有实现只有在任务指定或用户确认其为参照时才作为视觉基线。若任务明确要求的新行为与参考冲突，记录这项差异并按明确要求验收。
2. 在迁移或改写前冻结基线。优先从未经修改的原实现或已知版本采集。保留源码版本、构建、路由、状态、视口和截图路径。基线截图不可为了通过比较而改写。没有可信基线且无法从原版本重新采集时，报告 `inconclusive`，不要声称达到等价。
3. 用同一项目入口、浏览器和截图工具采集新旧实现。匹配视口宽高、DPR、缩放、主题、语言、滚动位置、字体加载、内容数据和目标状态，并等待异步内容和动画进入指定状态。若为同条件采集确需适配现有截图运行器，只改采集适配并对两边使用同一路径，保留运行器差异和原始截图。不要为此增加全局截图依赖。
4. 使用项目已有图像 diff、覆盖层或截图比较方式。先检查尺寸和整图，再检查发生变化的区域。实际查看原图、叠图和差异图。像素指标用于定位差异，不能替代对用户可见结果的复核。
5. 只按任务要求判定精度。明确要求像素级一致时，核对必需区域尺寸相同且差异像素为零。仅在用户或项目已明确 mask/容差契约时应用相应规则，并记录契约、坐标和原因，保留完整未遮罩差异图与差异计数。一般“视觉等价”沿用用户或项目已明确的判据，不另设全局阈值。不得自行增加无依据的遮罩、改测试数据、使用 CSS 覆盖或削弱断言来消除差异。
6. 按页面或组件和状态记录参考/候选版本、采集条件、原图路径、差异图或 diff 结果、掩码与容差、人工复核结论。未解释的范围内差异为 `fail`。基线或采集条件不可靠时为 `inconclusive`。只有已覆盖范围都满足事先确定的判据时才报告 `pass`。

真实交互和受影响宽高的浏览器流程使用 [浏览器验收](../csp-browser-acceptance/SKILL.md)。小字号、细线和局部像素可用[图像细节检查](../csp-visual-detail/SKILL.md)。有意改版或设计质量评审使用[界面设计与排版](../csp-ui-design-review/SKILL.md)。

按场景查找：[方法来源与适配 / Method source and adaptation](references/applied-methods.md)。

## English

Use this workflow only when a migration or parallel implementation has an explicit requirement to match a named existing UI, baseline or reference. It does not add a repo-wide screenshot gate.

Positive examples include “move the settings page to a new framework and preserve the old visual results across its states” and “compare both implementations for the requested pixel-exact match.” Negative examples include “design a new settings page,” “polish the existing page,” and “fix mobile overflow.” Those use new-design, design-review or ordinary browser-acceptance workflows.

1. Define the scope and reference. Record the pages or components, states, viewport and intentional differences. Treat an existing implementation as the visual baseline only when the task names or confirms it. When an explicit new requirement conflicts with the reference, document the difference and follow the explicit requirement.
2. Freeze the baseline before migration or rewriting. Capture an unmodified original implementation or a known build. Keep its source revision, build, route, state, viewport and screenshot path. Do not edit the baseline to pass a comparison. If no trustworthy baseline exists and the original cannot be captured, report `inconclusive` and make no parity claim.
3. Capture both implementations through the same project entry point, browser and screenshot tool. Match viewport dimensions, DPR, zoom, theme, locale, scroll position, loaded fonts, content data and target state. Wait for asynchronous content and motion to settle. If an existing screenshot runner needs an adapter for equivalent capture, change only the capture path, use it on both implementations and retain the runner diff and raw screenshots. Do not add a global screenshot dependency.
4. Use the project's existing image diff, overlay or comparison tools. Check image dimensions and the full image before inspecting changed regions. Review the originals, overlay and diff at actual size. Pixel metrics locate differences but do not replace review of the user-visible result.
5. Apply only the precision the task requires. For an explicit pixel-identical requirement, verify matching dimensions and zero differing pixels within every required region. Apply a mask or tolerance only under a contract already defined by the user or project. Record the contract, coordinates and rationale, and retain the complete unmasked diff and counts. For ordinary visual equivalence, use established user or project criteria without inventing a global threshold. Do not add unsupported masks, alter test data, apply CSS overrides or weaken assertions to erase a difference.
6. Record the reference and candidate versions, capture conditions, original image paths, diff output, masks and tolerances, and review result for every in-scope page or component and state. An unexplained in-scope difference is `fail`. Unreliable baselines or capture conditions are `inconclusive`. Report `pass` only when every covered item meets its predeclared criterion.

Use [browser acceptance](../csp-browser-acceptance/SKILL.md) for real interactions and affected viewport flows. Use [image detail inspection](../csp-visual-detail/SKILL.md) for tiny text, thin lines and local pixels. Use [interface design and typography](../csp-ui-design-review/SKILL.md) for intentional redesign and design-quality reviews.
