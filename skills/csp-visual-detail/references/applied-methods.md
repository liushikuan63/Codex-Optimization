# 任务示例 | Worked examples

下表按来源列出本技能吸纳的具体做法。每项用目标项目自己的数据验证。
Each row identifies a method retained from its source. Use representative data from the target project.

| 来源技能 / Source | 中文操作示例 | Worked example |
| --- | --- | --- |
| `image-detail-inspect` | 先从全图记录原始像素坐标。对同一矩形做整数倍放大，比较改前改后，保留透明通道和原图。 | Record source pixel coordinates on the full image. Use the same rectangle and integer zoom on both revisions, retaining the alpha channel and originals. |
| `image-result-visual-verify` | 核对生成或处理图像时保留未压缩原图和处理参数，按真实输出尺寸检查目标细节；缩略图、摘要或文件有效性不能替代视觉结果检查。 | For generated or processed images, retain the original and processing parameters, then inspect target details at the output's actual dimensions. A thumbnail, digest or valid file cannot replace visual review. |
