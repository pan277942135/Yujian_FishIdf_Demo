# P0-02A｜双源复用排除矩阵 V1.0

## 冻结规则

本表只登记 26KF 中出现的双源能力并排除本轮静态提取。源仓库为只读，严格锁定源 Commit；不得把后续源 Main 更新自动替换为所列版本。当前操作不读取或复制两个源仓库的二进制/代码/截图。后续迁移必须重新满足来源、SHA256、文件大小、许可证/再分发和依赖闭包审计。

## AI-Orb-Demo｜锁定 Commit 620d0e9acf8f9d85184294d15de1e9fb232e4419

Repository：pan277942135/AI-Orb-Demo

| Component ID | 26KF Occurrences | 负责能力 | 后续消费者 | 本轮处理 |
|---|---:|---|---|---|
| CMP_AI_ORB_SCENE | 18 | AIOrbScene V3 / TASK_PERIMETER_DEMO 场景与实时能量状态 | Recognition UI 单一 GLES Host | SOURCE_REUSE_RESERVED；只留引用 |
| CMP_ORB_CORE | 15 | Orb V3 内核 | Orb renderer | SOURCE_REUSE_RESERVED；不裁截图 |
| CMP_ORB_GLASS_OPTICAL | 15 | 玻璃、折射与光学材质 | Orb renderer | SOURCE_REUSE_RESERVED；不生成替代静态材质 |
| CMP_ORB_TASK_ENERGY | 18 | 主/副 Task Energy 状态与能量流 | TASK_PERIMETER_DEMO 控制器/渲染器 | SOURCE_REUSE_RESERVED；动画状态不拆成 PNG |
| CMP_PERIMETER_WATERLIGHT | 16 | 识别照片 L1–L4 外围水光；KF21 还显示结果页面环境 | 识别照片渲染器与结果页环境 | SOURCE_REUSE_RESERVED；结果环境仍需后续与锁定源实现界限审查 |

映射依赖优先回看 docs/audit/SOURCE_ASSET_INVENTORY.md 和 docs/audit/SOURCE_FEATURE_MATRIX.md。AI Orb 中的 32 张 Volume Z-slice、材质、Shader、Task Energy 控制与渲染依赖属于后续直接迁移审计/执行，不属于 P0-02A 输出资源。禁止使用 Tab2 的 underwater 背景或 WaterWorld 整体场景替代本母版。

## Fish-Mask-Gold-Contour-Lab-Demo｜锁定 Commit d838a8a716c221ca01a76fcd7d44d101c7d4b893

Repository：18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo

| Component ID | 26KF Occurrences | 负责能力 | 后续消费者 | 本轮处理 |
|---|---:|---|---|---|
| CMP_FISH_BODY | 6 | 用户照片中的真实鱼主体区域（不是 Mask） | PhotoGeometry + Fish runtime contour input | SOURCE_REUSE_RESERVED；照片本身是动态输入，不提取鱼体 PNG |
| CMP_FISH_MASK | 0 | 真实模型分割 Mask | SlimSAM/Fish contour pipeline | SOURCE_REUSE_RESERVED；当前母版无可观察实例，不补造 Occurrence |
| CMP_GOLD_CONTOUR | 5 | 模型 Mask 派生的闭合真实金色 Contour | FishContourGlowCanvas | SOURCE_REUSE_RESERVED；不得截取或重画轮廓 |
| CMP_CONTOUR_GLOW | 5 | 真实绘制反馈产生的 Contour Glow | FishContourGlowCanvas / runtime receipt | SOURCE_REUSE_RESERVED；不得从光效截图建图 |

直接迁移应保留真实模型 Mask 身份、闭合 Contour、FishContourGlowCanvas 的回执及 PhotoGeneration/PhotoGeometry 一致性。禁止用鱼体静态轮廓 PNG、矢量描边或简单高斯模糊替代。

## 独立页面资源与动态槽边界

| 26KF 内容 | 本轮主分类 | 后续表达 | 独立提取决定 |
|---|---|---|---|
| Back arrow、camera viewfinder corner marks | STATIC_VECTOR | Android VectorDrawable / Compose Path | 共享矢量候选，不抠 PNG |
| Page header/title、camera tray/zoom/capture control、photo/result card shell、metadata/action layout | NATIVE_COMPOSE | Jetpack Compose + Shape/Gradient specs | 建共享家族/明确 variant |
| Viewport/page geometry | GEOMETRY_ONLY | JSON geometry specs | 不生成位图 |
| 用户照片、首页渔获照片、相机画面 | DYNAMIC_SLOT | Runtime bitmap/CameraX + measured crop slot | 只保留容器/裁切框，严禁固定示例图 |
| Recognition status、fish species glyph、record metadata values | DYNAMIC_SLOT 或包含动态值的 Compose layout | Runtime strings / result snapshot | 不烘焙文字或未知字体 |
| 背景色、水纹、前景草、气泡、透明卡面 | UNRESOLVED background candidates | 先做逐层审计，再依据证据使用 Shape/Gradient/Texture spec | 当前均标 BACKGROUND_RECONSTRUCTION_REQUIRED；不直接裁切 |
| 所有母版/KF/Viewport/overlay | REFERENCE_ONLY | QA 基线 | 禁止生产引用 |

本轮没有确认任何可直接导出的 RASTER_STATIC 资产。静态 UI 需要在新结构中按可观测边界重建；扁平化背景无法无损抠图必须作为重建项，并通过独立视觉审查。

## P0-02B 使用门

1. 先锁定 26KF source SHA 和组件映射 SHA，不修改本清单来源。
2. 每个可迁移二进制/源码资源需追加源 commit、原路径、大小、SHA256、许可证状态、目标路径、运行时消费者、重复用途。
3. Orb/Fish 内容只按以上冻结源版本迁移；不得以静态图或另一 Demo 的页面效果替代。
4. 动态槽先打通实际业务数据身份，再做视觉复刻；无用户输入或模型结果时使用空/占位状态，不加载母版照片。
5. 无法证明原像素透明/背景独立时标 RECONSTRUCTION_REQUIRED，禁止冒充透明 PNG。
