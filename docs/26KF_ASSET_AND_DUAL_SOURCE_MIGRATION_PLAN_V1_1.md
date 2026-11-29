# Work P0｜26KF 页面资源拆解与双源实现直接迁移 V1.1

> 本文件是 26KF 专项分支的总体执行路线与阶段边界合同。它不授权 Codex 一次性执行全部工作；每个 Work 必须单独下发、单独实施、单独测试、单独提交和单独审视。

## 0. 当前状态

- Status: `IN_PROGRESS`
- Parent Issue: [#13｜26KF 页面资源拆解与双源实现直接迁移 V1.1](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/13)
- Repository: `pan277942135/Yujian_FishIdf_Demo`
- Dedicated branch: `feature/26kf-assets-and-dual-source-migration`
- Branch base Main SHA: `23cf9e6d3e3e22023dfacb517a3a60965cc02afb`
- Main remains the independent product-development line.
- This branch is an explicitly authorized, task-scoped exception to the default Main Only policy. No other task may use this exception.

## 1. 唯一输入与锁定来源

### 1.1 26KF 母版

- 唯一高保真视觉输入：`design/references/26KF_HighRes_Overview.png`
- 原始尺寸：2048 × 1327
- 文件大小：5,121,802 bytes
- SHA256：`55fae4da07a9d7880b535d470c71bc7f123e7a608810fe5dfe989055a3060e53`
- Git blob SHA：`9f13dd41755b4d83b1c8a9c078063bb537756a30`
- 必须保留原始 PNG 字节，不得覆盖、重绘、压缩替代或修改母版。

### 1.2 AI Orb 直接复用源

- Repository: [pan277942135/AI-Orb-Demo](https://github.com/pan277942135/AI-Orb-Demo)
- Locked source commit: `620d0e9acf8f9d85184294d15de1e9fb232e4419`
- 核心复用：`AIOrbScene V3 / TASK_PERIMETER_DEMO`、Orb V3 内核、Volume Z-slice、材质/光学、Task Energy、L1–L4 照片外围水光及其完整必要依赖。
- 32 张 WebP Volume Z-slice 是空间体积切片，不得当作 32 帧动画处理。

### 1.3 Fish Contour 直接复用源

- Repository: [18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo)
- Locked source commit: `d838a8a716c221ca01a76fcd7d44d101c7d4b893`
- 核心复用：真实 Mask 后处理与质量门、闭合 Contour Geometry、`FishContourGlowCanvas`、金色轮廓材质/绘制、稳定绘制回执及其完整必要依赖。

## 2. 总体执行路线：8 个独立 Work

执行原则：每次只给 Codex 当前一个 Work。前置 Work 未通过 ChatGPT 审视，不启动依赖 Work。每个 Work 有独立 Issue、Task ID、范围、测试、交付物和验收结论。

| 顺序 | Work | 唯一主目标 | 主要交付 |
|---|---|---|---|
| 1 | **P0-01｜26KF 视觉结构提取** | 从唯一母版建立完整页面/关键帧/组件结构地图 | KF01–KF26 索引、区域地图、组件关系图、坐标清单 |
| 2 | **P0-02｜页面静态资源拆解** | 提取和重建非 Orb / 非 Fish Contour 的静态页面资源 | 背景、UI、图标、卡片、照片容器、几何、资源 Manifest |
| 3 | **F2-01｜AI Orb 源码与资源依赖审计** | 审计 Orb 完整迁移依赖闭包 | 文件映射、依赖图、资源清单、SHA、许可状态、目标消费者映射 |
| 4 | **F2-02｜AI Orb 完整实现直接迁移** | 将锁定源版本的 Orb 与外围水光实现迁入目标工程 | 可构建/可运行的 Orb 模块、必要资源、迁移记录和模块测试 |
| 5 | **F4-01｜Fish Contour 源码与资源依赖审计** | 审计 Fish 轮廓绘制完整迁移依赖闭包 | 文件映射、依赖图、Mask/Contour/Canvas 资源清单、SHA、许可状态 |
| 6 | **F4-02｜Fish Contour 完整实现直接迁移** | 将真实 Mask/Contour/金色绘制实现迁入目标工程 | 可构建/可运行的 Contour 模块、必要资源、迁移记录和模块测试 |
| 7 | **F5-01｜Orb × Fish Runtime 接口集成** | 接通两套既有实现所需的统一身份、几何和能量事件 | 动态照片桥接、PhotoGeometry、Session 身份、Mask/Contour 消费、能量事件接口 |
| 8 | **P0-03｜26KF 完整资源归档与交付** | 完成静态页面重组、全量校验和专项交付 | 重组对照、Manifest、SHA256SUMS、ZIP、QA 报告、最终 PR 输入 |

### 2.1 P0-01｜26KF 视觉结构提取

只分析唯一母版，不修改生产 Kotlin、Renderer、模型、状态机或构建配置。

必须完成：
1. 核验母版尺寸、格式、文件大小、SHA256 和 Git blob SHA。
2. 识别并编号 KF01–KF26；每帧记录原图像素坐标与边界。
3. 标注每帧所属页面、流程阶段、可见元素、状态差异和前后帧变化。
4. 区分共享组件、仅状态变化的组件、真正独立的视觉对象。
5. 标注被遮挡、无法无损提取或需要重建的区域，不得臆造隐藏像素。
6. 输出 SVG 区域地图、关键帧索引 JSON、组件映射 JSON 和可读审计报告。

验收：26 帧全部有可追溯坐标和组件映射；原始母版未变化；没有将 26 帧误当成 26 套独立页面资源。

### 2.2 P0-02｜页面静态资源拆解

只处理 Orb 和 Fish Contour 以外的页面资源。

允许处理：
- 页面背景及底层静态环境
- 导航、按钮、图标、卡片、边框
- 原生文字内容、字体样式和排版参数
- 用户照片容器、裁剪区域、圆角、定位和布局几何
- 页面间共享组件和资源命名

要求：
1. 能用 Compose / Vector 表达的优先保留可编辑结构；需要位图时才导出 PNG/WebP。
2. 透明资源必须检查 Alpha、边缘污染、裁切和尺寸。
3. 每项资源记录 source_bbox、所属 KF、用途、输出路径、SHA256 和 Runtime consumer。
4. 共用组件只提取一份；不同状态优先由 UI 状态控制，不重复导出近似图片。
5. 真实用户照片、动态文字、Orb、外围水光、Mask 和鱼体轮廓不得静态烘焙。
6. 形成可重组页面的静态资源包和资源清单。

验收：静态页面可由拆分资源重组；资源坐标可追溯；无 Orb / Fish Contour 重复造轮子；资源无缺失、错误透明边缘或重复副本。

### 2.3 F2-01｜AI Orb 源码与资源依赖审计

以锁定的 AI-Orb-Demo Commit 为只读输入。只审计，不迁移目标生产代码。

必须覆盖：
- AIOrbScene V3 / TASK_PERIMETER_DEMO 的实际入口和调用路径
- Orb Core、GLES Host、Renderer、Shader、材质和光学实现
- 32 张 Volume WebP、Caustics、Glass Environment 等必要资源
- Task Energy、L1–L4 Perimeter WaterLight 的 Controller、几何和状态依赖
- 线程、生命周期、动态照片纹理上传桥接和 GL 资源所有权
- Gradle/Android/图形 API 兼容性及必要依赖
- 源文件 SHA256、大小、许可证和再分发状态

必须区分生产必需、适配必需、测试必需、QA-only 和明确不迁移内容。不得复制完整 WaterWorld、整个源工程、历史 APK/ZIP 或无关证据归档。

验收：形成无遗漏的依赖闭包；每项迁移候选都有源路径、锁定 Commit、SHA、许可状态、目标路径和消费者；未确认许可项标记 BLOCKED，不得假定可分发。

### 2.4 F2-02｜AI Orb 完整实现直接迁移

严格按 F2-01 已审计并批准的迁移清单执行。

必须直接迁移真实源码、Shader、必要材质和资源；保留 Orb V3、Task Energy、L1–L4 既有视觉表现。允许包名、接口、线程、生命周期、照片纹理和统一几何的必要适配。

禁止：
- 重写 Orb 核心或用截图/视频/静态球体替代。
- 将 32 张 Volume Z-slice 当作动画帧。
- 迁移完整 WaterWorld 或无关 Tab。
- 未经批准改变 Shader、材质、色彩、光学或外围水光表现。
- 在本 Work 中实现 Fish Contour 或完整跨模块揭晓状态机。

验收：目标工程可构建；Orb 场景能够使用实际照片纹理入口；必要资源 SHA 与来源一致；Orb / L1–L4 独立 Smoke 与基础测试通过；视觉对照证明复用效果未被无故改变。

### 2.5 F4-01｜Fish Contour 源码与资源依赖审计

以锁定的 Fish-Mask-Gold-Contour-Lab-Demo Commit 为只读输入。只审计，不迁移目标生产代码。

必须覆盖：
- `FishContourGlowCanvas` 的实际绘制入口与调用路径
- 真实 Mask 生成、后处理、质量门和拒绝分支
- 闭合 Contour Geometry、路径跟踪与闭合校验
- 金色轮廓材质、绘制进度和实际稳定回执
- 照片坐标、裁剪、缩放和 Canvas 映射
- 线程、Bitmap/Path 生命周期、依赖和必要测试
- 源文件 SHA256、大小、许可证和再分发状态

验收：形成完整依赖闭包和迁移映射；明确哪些属于识别模型链路、哪些属于轮廓绘制必需；许可未知项标记 BLOCKED。

### 2.6 F4-02｜Fish Contour 完整实现直接迁移

严格按 F4-01 已审计并批准的清单迁移真实 Mask/Contour/Canvas 绘制实现。

允许统一照片坐标、接口、生命周期和绘制进度回执；不得重写 FishContourGlowCanvas、伪造 Mask、用固定 BBox 或静态描边替代。

验收：目标工程可构建；真实 Mask 能通过质量门并产生闭合 Contour；FishContourGlowCanvas 能消费真实轮廓；实际绘制回执可观测；对应单元测试和真实样本 Smoke 通过。

### 2.7 F5-01｜Orb × Fish Runtime 接口集成

本 Work 只新增两个源 Demo 尚未具备的跨模块编排，不重写 Orb 或 Fish Renderer。

集成至少覆盖：
- 同一用户照片身份和 PhotoGeometrySnapshot
- sessionId / attemptId / photoGenerationId 及旧回调隔离
- 动态照片进入 Orb GL Texture 的受控桥接
- 真实 Mask / Contour 进入 Fish 绘制组件
- Orb Energy 与外围水光、鱼体绘制的事件/进度关联
- 真实绘制稳定回执成为后续能量回收的必要门
- Energy Return → Orb Dissolve → Species Reveal 的新增状态编排
- UNKNOWN / NO_FISH / MASK_REJECTED / TIMEOUT / CANCELLED 等非成功分支不伪造揭晓
- 结果消费不可变真实识别快照

验收：两个 Renderer 保持原实现；同一照片身份和几何贯通；无旧任务污染；事件顺序由真实回执驱动；失败分支有测试；跨模块集成 Smoke 通过。

### 2.8 P0-03｜26KF 完整资源归档与交付

1. 汇总 P0-01 / P0-02 的页面资源和 F2/F4 的迁移清单。
2. 按 KF01–KF26 对应关系重组静态页面。
3. 对照唯一母版生成逐帧重组图、Overlay 和差异报告。
4. 检查重复资源、缺失资源、Alpha 污染、错误裁剪、尺寸和坐标偏差。
5. 生成统一 Asset Manifest、Runtime Reuse Matrix、SHA256SUMS。
6. 生成 ZIP 并执行解压、文件数量、大小和 SHA256 完整性验证。
7. 更新 README / 专项计划 / Issue，记录最终专项 Commit 和全部未验证项。
8. 全部 Work 通过后更新 Main，解决冲突并进行最终完整回归，再创建一个最终 PR。

验收：ZIP 可独立解压和校验；静态页面可重组；迁移来源和许可可追溯；所有 26KF 关键帧有映射；最终 PR 的 Exact-HEAD CI 通过。

## 3. 依赖与启动顺序

依赖关系：
- P0-01 → P0-02
- F2-01 → F2-02
- F4-01 → F4-02
- F2-02 + F4-02 → F5-01
- P0-02 + F2-02 + F4-02 + F5-01 → P0-03

可在同一专项分支按依赖顺序逐个执行；不得因路线存在就并行修改同一分支。每个 Work 开始前必须有独立 GitHub Issue 和明确的 Codex 指令。当前只授权创建专项分支和冻结总体路线，不代表已授权一次性启动所有 Work。

## 4. 专项分支与 Main 隔离合同

### 4.1 专项分支

- 唯一专项分支：`feature/26kf-assets-and-dual-source-migration`
- 创建基线：`23cf9e6d3e3e22023dfacb517a3a60965cc02afb`
- 仅承载本计划列出的 8 个 Work、必要的迁移合同、测试和交付证据。
- 不得把其他无关产品功能、模型变更或临时修复带入此分支。

### 4.2 Main 独立推进

- Main 继续承载常规 F1 和其他产品开发，不等待本专项完成。
- 本专项所有实现提交只进入专项分支；不得直接写 Main。
- Main 上的并行开发不应被本专项重置、覆盖或回退。
- 在 P0-02 后、F5-01 前和最终合并前检查 Main 新增提交。
- 需要同步时，以正常 merge 将最新 Main 合入专项分支；先审查冲突和语义影响，禁止 force push、reset、覆盖 Main 或丢弃任一方工作。
- 专项分支不向 Main 中途回灌任何部分成果。

### 4.3 最终合并

- 8 个 Work 全部通过独立审视后，读取最新 Main 并同步到专项分支。
- 解决冲突后，重新执行完整构建、基础测试、适用的模型/集成测试、资源校验和 Exact-HEAD CI。
- 只有最终验收通过，才创建唯一最终 PR：专项分支 → Main。
- PR 需由用户/ChatGPT 审视；未经明确批准不得自动合并。
- 合并后核验 Main merge commit、分支差异、CI 和交付资产。专项分支保留作为审计历史，除非用户另行要求删除。

## 5. 统一禁止事项

- 不一次性让 Codex 执行全部 8 个 Work。
- 不跨 Work 偷跑；前置验收未通过不进入下一项。
- 不以源 Demo 的 CI PASS 代替目标工程测试。
- 不以复制文件数量代替依赖闭包完整性。
- 不以静态截图、录屏、预渲染视频替代运行时实现。
- 不擅自更换锁定源 Commit 或从源仓库最新 Main 混入不同版本代码。
- 不改变冻结的 Orb / L1–L4 / FishContourGlowCanvas 视觉效果。
- 不将未知许可证状态写成可再分发。
- 不将 NOT RUN / BLOCKED 写成 PASS。
- 不将模拟器结果写成真机通过。

## 6. 单 Work 交付模板

每个 Work 完成后至少提交：
1. Task ID、Issue URL、专项分支名称和完整 HEAD SHA。
2. 实际变更文件清单及增删统计。
3. 来源 Commit、源路径、目标路径、资源大小和 SHA256 映射。
4. 许可证/再分发核验状态。
5. 实际执行的构建和测试命令、测试数量及结果。
6. 截图、关键帧、Overlay、日志或其他必要证据。
7. PASS / FAIL / BLOCKED / NOT RUN 明细。
8. 未解决问题、风险和下一 Work 建议。
9. ChatGPT 五项交付审视结论。

## 7. 最终专项完成定义

以下条件全部满足，专项才可标记 DONE：
- [ ] P0-01 至 P0-03、F2-01 至 F2-02、F4-01 至 F4-02、F5-01 共 8 个 Work 全部完成并审视通过。
- [ ] 26KF 母版原始字节未改变，26 个关键帧全部映射。
- [ ] 页面静态资源可以独立重组，Manifest 和 SHA256SUMS 完整。
- [ ] Orb 和 Fish Contour 均迁移真实实现及必要依赖，没有重复造轮子。
- [ ] 源 Commit、文件来源、SHA、许可和目标消费者可追溯。
- [ ] 两个模块在目标工程可验证，集成身份、坐标和事件链正确。
- [ ] 完整回归和最终 Exact-HEAD CI 通过；未执行的真机验收明确保留给人工，不得虚报。
- [ ] 最终 PR 已获批准并合入 Main；合并 SHA 和 Main 状态已归档。
