# 3D mesh clearance and close-up acceptance

Use this when neighboring 3D parts, occlusion, clipping, or a user-reported close-up defect can change the result. Ordinary 2D pages continue through the normal browser workflow.

## Inspect the rendered result

- Open the final project build through its real browser entry point and wait for models, fonts and scene initialization. Keep an overview and the views that expose the suspect joint, such as front, side or oblique close-ups. Before/after captures should use the same viewport, camera and crop.
- Inspect occlusion, surface layers, contact points, intersections and edge spacing. Crop the reported region from the original screenshot and enlarge it when the defect is local. An overview cannot establish close-up quality.
- For animation, render and inspect multiple meaningful phases, speed limits and control states. Changing animation data, one static frame or one passing pose does not establish every pose.

## Measure selected geometry

1. Derive the part pairs, minimum clearance, units, key poses and intentionally contacting joints from the design. Include actual surfaces that can affect the gap, such as tyre tread, rim layers, stays, fender mounts and fasteners. Idealized radii or centerlines are useful for rough screening but do not prove clearance between complex surfaces. Validate designed contact separately from positive-clearance pairs.
2. Export world-space triangle faces from the application's actual Three.js Mesh and BufferGeometry. Update world matrices for the tested pose, then pass only roots that belong to the selected parts. The dependency-free [world-triangles.mjs](../scripts/world-triangles.mjs) supports indexed and non-indexed visible meshes, nested transforms, visible material groups and draw ranges. Verify that exported face counts and part membership match the intended geometry. Its scale argument converts model units to millimetres, for example 1000 for metres and 10 for centimetres. Pass `vertexPositionsVerified: true` only after confirming the exported CPU positions include every deformation for the tested pose. For project-scoped installs, resolve the helper under `.agents/skills/csp-browser-acceptance/scripts/`; user-scoped installs use `$HOME/.agents/skills/csp-browser-acceptance/scripts/` or `%USERPROFILE%\.agents\skills\csp-browser-acceptance\scripts\` on Windows.
3. Bake InstancedMesh, BatchedMesh, skinned, non-zero morph-target, displacement-mapped or shader/GPU-deformed geometry for each tested pose, or provide an exporter that includes those deformations. world-triangles.mjs rejects instanced/batched geometry, active morph targets, displacement maps that move vertices, NodeMaterial/TSL vertex nodes, recognized shader hooks, and object or material render callbacks including inherited overrides. The confirmation flag is a caller assertion. The helper does not evaluate or restore GPU shaders, so shader-only deformation must be baked or exported by a dedicated method before measurement.
4. Create a non-empty fixture with unit set to mm, unique phases, explicit part pairs with minGap and uncertainty, and triangles for every required part in every phase. Example:

   ~~~json
   {
     "unit": "mm",
     "phases": ["rest"],
     "pairs": [{ "a": "fork", "b": "frontTyre", "minGap": 3, "uncertainty": 0.25 }],
     "frames": [{
       "phase": "rest",
       "parts": {
         "fork": [[0, 0, 0, 1, 0, 0, 0, 1, 0]],
         "frontTyre": [[0, 0, 4, 1, 0, 4, 0, 1, 4]]
       }
     }]
   }
   ~~~

5. From a project-scoped installation, run `node .agents/skills/csp-browser-acceptance/scripts/mesh-clearance.mjs fixture.json`. For user-scoped installs, substitute `$HOME/.agents/skills/csp-browser-acceptance/scripts/mesh-clearance.mjs` or `%USERPROFILE%\.agents\skills\csp-browser-acceptance\scripts\mesh-clearance.mjs` on Windows. The checker reports the minimum triangle-to-triangle distance, closest triangle indices and points, intersection flag and fail, review or pass. Intersections or a clearly inadequate upper clearance bound fail. Numerical ambiguity or a threshold band returns review. Only complete measurements that pass every declared part pair and phase meet the mesh-clearance contract. The CLI exits nonzero if any result is not pass.
6. Keep known-good, intersecting, below-threshold, near-threshold and adequately clear fixtures. Confirm invalid coordinates, empty geometry, missing parts/phases and unsupported deformation cannot silently pass.

## Scope

The checker measures only supplied triangles, pairs and sampled poses. Discrete poses do not prove a continuous animation path is collision-free. Sample densely or analyze a swept volume when continuous clearance matters, and report remaining gaps in coverage. Screenshots establish rendered appearance; numerical mesh results establish only the selected geometric relationship.

The helper scripts use Node.js 18 or later and built-in modules only. They add no project dependency.

## 网格间隙与近景验收

当相邻三维部件、遮挡、穿插或用户报告的近景问题可能改变结果时使用。普通二维页面沿常规浏览器验收流程。

### 检查实际渲染

- 用真实浏览器入口打开目标项目最终构建，等模型、字体和场景初始化完成。保留总览，以及能看清可疑接合处的正面、侧面或斜角近景。修复前后使用相同视口、镜头与裁切范围。
- 检查遮挡、表面分层、接触点、相交和边缘间距。缺陷局部时从原始截图按坐标裁切放大；总览不能证明近景质量。
- 动态场景在多个有意义的动画相位、速度边界及控制状态渲染复核。动画数据变化、单一静态图或一个姿势通过都不能证明每个姿势正确。

### 测量指定几何

1. 按设计确定部件对、最小间隙、单位、关键姿势和有意接触的接合点。可能影响间隙的真实表面都应纳入，例如轮胎纹、轮圈层、支架、挡泥板安装点和紧固件。理想半径或中心线适合粗筛，不能证明复杂表面间隙。设计为接触的部件应单独验证接触关系，不与正间隙部件对混用。
2. 从应用实际 Three.js Mesh / BufferGeometry 导出世界坐标三角面。先更新待测姿势的世界矩阵，再只传入属于所选部件的根节点。 [world-triangles.mjs](../scripts/world-triangles.mjs) 无额外依赖，支持索引/非索引的可见 mesh、嵌套变换、可见材质组和 draw range。核对导出面数与部件归属。确认导出的 CPU 顶点包含待测姿势的全部形变后，才传入 `vertexPositionsVerified: true`。项目级安装的脚本位于 `.agents/skills/csp-browser-acceptance/scripts/`；用户级安装使用 `$HOME/.agents/skills/csp-browser-acceptance/scripts/`（Windows 使用 `%USERPROFILE%\.agents\skills\csp-browser-acceptance\scripts\`）。scale 参数把模型单位转换为毫米，例如米乘 1000、厘米乘 10。
3. 对 InstancedMesh、BatchedMesh、骨骼、非零 morph target、会产生顶点位移的 displacementMap、NodeMaterial/TSL 顶点节点或 shader/GPU 顶点形变，按每个待测姿势先烘焙网格，或提供能包含该形变的导出器。world-triangles.mjs 会拒绝实例/批次几何、活动 morph target、实际位移贴图、NodeMaterial/TSL、可识别 shader hook 与对象/材质回调（含继承覆写）。确认参数由调用方声明，脚本不会执行 GPU shader；shader-only 形变须先烘焙或由专用导出器处理，未测形变不能计作通过。
4. 建立非空 fixture，声明 unit 为 mm、唯一 phases、带 minGap / uncertainty 的部件对，以及每个相位的全部部件三角面。项目级安装时从项目根目录运行 `node .agents/skills/csp-browser-acceptance/scripts/mesh-clearance.mjs fixture.json`；用户级安装时将脚本路径换为 `$HOME/.agents/skills/csp-browser-acceptance/scripts/mesh-clearance.mjs`（Windows 使用 `%USERPROFILE%\.agents\skills\csp-browser-acceptance\scripts\mesh-clearance.mjs`）。检查器报告三角面间最小距离、最近三角面序号和位置、相交标记，以及 fail、review 或 pass。相交或明确不足的上界间隙判为失败；数值模糊或阈值边缘进入复核。所有声明部件对和相位完整通过才能满足网格间隙契约；任一项非 pass 时 CLI 以非零码退出。
5. 保留已知正常、相交、低于阈值、接近阈值和安全间隙样本。确认无效坐标、空几何、缺少部件/相位和不支持的形变均不能静默通过。

### 范围

检查器只测量传入的三角面、部件对和采样姿势。离散姿势不能证明连续动画路径无碰撞；连续间隙重要时应加密采样或分析扫掠体，并报告覆盖缺口。截图证明渲染外观，网格数值只证明所选几何关系。

脚本使用 Node.js 18 或更高版本和内置模块，不增加项目依赖。
