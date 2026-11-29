# 双源 Demo 融合冲突矩阵

> 目的：在任何代码迁移前暴露入口、状态、坐标、渲染、资源、依赖和验收冲突。优先级是审计风险分级，不代表 AI 有权自行决定架构。

## 1. 冲突总表

| ID | 优先级 | 冲突域 | 当前证据 | 影响 | 解决门 |
|---|---|---|---|---|---|
| C01 | P0 | App 入口 / Namespace | 两个工程 namespace 都为 com.example，均有 com.example.MainActivity | 直接复制必然冲突，主题、R、BuildConfig 也需统一 | 人工批准唯一目标 namespace / applicationId |
| C02 | P0 | AI Orb 渲染路径 | AIOrbScene 有共享完整 Orb + Task Perimeter 路径；当前 MainActivity Task Tab 实际进入 Tab2WaterWorldCanvas | 不知道要复用哪套球体 / GL 管线，直接复制会引入重复场景 | 人工选定完整 Orb V3 路径或 WaterWorld 路径 |
| C03 | P0 | 能量因果闭环 | TaskEnergyController 只有发射 / 外围循环；P2 Return / Dissolve / Species Reveal 仅见设计合同 | 无法满足“Orb 发出所有光效，最终回收、解体、揭晓” | 冻结 Unified Orb Energy State Machine |
| C04 | P0 | 全局时间轴 | Orb KF06 检查点 7,200 ms；视觉合同 6,000 ms；Fish 动画窗口 2,600 ms + 1,000 ms 稳定门 | 动画顺序、揭晓时机和稳定门互相竞争 | 人工冻结唯一时钟和阶段时间 |
| C05 | P0 | 图片 / Mask / Contour 坐标 | AI Orb 使用 PhotoFrameGeometry / PhotoUvTransform；Fish 使用 EXIF Loader / ImageCoordinateMapper / SAM resize mapping | 轮廓和水光可能偏移、缩放或镜像 | 冻结统一 PhotoGeometry / Coordinate Contract |
| C06 | P0 | 识别结果身份 / Handoff | Fish 有 taskId、photoGenerationId、cropIdentity、contourIdentity、modelSha；Orb P2 合同要求 session / attempt / image / species 身份和消费确认 | 切图、重试或旧推理回调可能污染当前动画 | 建立不可变 RecognitionResultSnapshot 和 session identity |
| C07 | P1 | 外围水光重复实现 | AI Orb L1–L4 GLES；Fish WaterOverlayShader 是独立 AGSL 过程效果 | 两套光效若各自播放，会破坏 Orb 是唯一能量源的因果关系 | 人工选择主渲染体系；另一套删除或纳入 Orb 状态 |
| C08 | P1 | 鱼体描边渲染与能量来源 | FishContourGlowCanvas 使用 Compose / Android Canvas 和自己的 AnimationTimelineController | 视觉可复用，但目前不是 Orb 发出的能量 | 共享 Orb Energy Progress / Global Clock |
| C09 | P1 | CPU / Native Memory 竞争 | YOLOX ONNX、SlimSAM Encoder / Decoder ONNX、TFLite 分类器并行；AI Orb GLES / WaterWorld 多 Render Target | 可能出现 CPU 饱和、内存峰值、掉帧和 GPU 内存竞争 | 目标设备 profiling 和明确资源预算 |
| C10 | P1 | WaterWorld 大体积资源 | WaterWorld V2.1 子树约 982 MB，资产包 65.4 MB | APK 体积和启动解包成本不必要增加 | 默认不迁移，除非人工确认产品需要 |
| C11 | P1 | 模型 / 素材授权 | SlimSAM 清单声明 Apache-2.0；YOLOX、TFLite 和部分 Orb 材质授权信息不完整 | 可能阻止公开分发或正式发布 | 补齐来源、许可、再分发权记录 |
| C12 | P1 | 构建与依赖 | 两者 Gradle 基线相近，但 AI Orb 当前自定义资源任务失败 | 不能以依赖版本相同推断目标工程可构建 | 先修复并验证选中的资源构建链 |
| C13 | P1 | CI / 真机验收覆盖 | Fish 当前 CI 通过；API36 Instrumentation 2/2，但不是完整 Orb + Mask + Result；AI Orb 当前 Main CI 失败 | 缺少融合后完整端到端证据 | 建立新的目标仓库 CI / API36 测试合同 |
| C14 | P1 | 诊断资源体积 | Fish CI 生成约 1.49 GB Diagnostics / Evidence ZIP | 测试归档污染资源和交付 | 只保留必要、可复现、体积受控证据 |
| C15 | P2 | 模块粒度 / 代码职责 | Fish ViewModel 与诊断 Recorder 较大；AI Orb 包含多个历史渲染路径 | 直接迁移会把旧结构和历史负担带入新仓库 | 按人工批准的最小架构重组，不整体复制 |
| C16 | P0 | 动态照片输入到 Orb GL 的桥接 | PhotoTextureRenderer 有 uploadCustomPhotoBitmap，但 AIOrbScene 当前 Task draw 仍走内置 fishing_photo.webp；Main Task Tab 则由 WaterWorld Canvas 接收 URI | 选中照片无法直接进入完整 V3 Orb Task 渲染路径 | 新增 GL Thread 图片上传 API，并将 PhotoPicker / CameraX 的归一化图像、photoGenerationId 和纹理身份绑定 |
| C17 | P1 | SlimSAM Manifest 文件大小元数据 | Git Tree 两个 ONNX 实际大小合计比 slimsam_model_manifest.json 的 size_bytes 多 2,399 bytes；运行时 SHA 有校验 | 资源清单可能产生错误体积 / 资产报告，迁移后难以审计 | 复制前同步 Manifest size_bytes，并用实际文件 SHA / bytes 重新生成清单 |
| C18 | P1 | 测试证据边界 | Fish API36 2/2 只跑 YOLOX + TFLite；SlimSAM 四图真实 ONNX 回归在 CI 主机 JUnit；没有 API36 Mask / Contour / Orb 端到端证据 | 容易把模型单项通过误判为完整设备流程通过 | 融合仓库新增 API36 完整检测 / 分类 / 分割 / 轮廓 / 能量 / Result Instrumentation |
| C19 | P1 | 模型 / 字体 / Orb 视觉资源许可 | Fish 有 Cinzel / Plus Jakarta Sans 字体；YOLOX、TFLite、Orb 部分视觉素材缺少完整再分发证据 | 可能阻止 APK 对外发布或仓库公开 | 为每项生产资源记录来源 URL、版本、许可、归属和再分发权限；未确认项标 BLOCKED |

## 2. 关键冲突详解

### C01｜两个 App 入口与 Namespace 冲突

两个源工程均为单一 Android App Module，均使用 namespace com.example，并有 com.example.MainActivity。applicationId 分别为：
- AI Orb：com.aistudio.aiorbdemo.vxkrmq
- Fish Mask：com.yujian.fishmasklab

虽然 applicationId 不同，但直接复制源码会出现 MainActivity、主题、R / BuildConfig 生成包和资源命名冲突。目标仓库必须由人工确认新的 namespace 和 applicationId；不得沿用任一源工程作为未经评审的默认值。

### C02｜完整 AI Orb 与 WaterWorld 球体不是同一条渲染路径

AIOrbScene 中存在完整 AI Orb V3 + Photo + Task Energy + Perimeter 的 TASK_PERIMETER_DEMO 路径；但当前 MainActivity 的 Task Tab 实际使用 Tab2WaterWorldCanvas / Tab2WaterWorldSceneRenderer。该路径会加载 WaterWorld 场景，并把 Orb Fluid Volume 作为 WaterWorld 球体内部子层渲染。

这意味着“仓库中存在完整 Orb 代码”不等于“当前 Task Tab 已经显示完整 Orb”。必须由人工明确选择：
- 复用 AIOrbScene 的完整 V3 Orb 共享渲染路径；或
- 保留 WaterWorld 生态球，并确认它就是最终产品视觉主体。

两套场景不能未经评审叠加。

### C03｜Orb 能量发射与回收缺少运行时闭环

现有 TaskEnergyController 的 6KF 是 ORB_RELEASE → BOTTOM_CONTACT → BOTTOM_SPLIT → SIDE_ASCEND → TOP_JOIN → PERIMETER_LOOP。它可以表达发射和外围循环，但不能表达鱼体轮廓能量发射、能量回流、Orb 解体和结果揭晓。

源设计合同已有 ORB_RETURN / ORB_TO_NAME / SPECIES_REVEAL / RESIDUE_SETTLE，但当前运行时尚未形成对应闭环。目标工程必须把“Orb 是唯一能量源”落实为可观察、可测试的状态和事件，而不是用多个独立动画拼接。

### C04｜三个时间系统需要统一

- AI Orb 6KF：KF06 代码检查点 7,200 ms。
- AI Orb 总视觉合同：13 stages / 6,000 ms，模型等待上限 60,000 ms。
- Fish 动画：2,600 ms 视觉窗口，Contour Stability 另需 1,000 ms 连续真实绘制回执。

这些值属于不同合同和实现，不能直接相加或随意压缩。人工必须冻结目标 Demo 的总时间、模型等待上限、轮廓稳定门和 P2 阶段时长。实现时只保留一个 Monotonic Global Clock，模型异步完成事件不得篡改已经发生的时间顺序。

### C05｜图片坐标合同必须只有一套

Fish 的坐标链涉及 EXIF 修正、显示 Bitmap、推理工作图、YOLOX ROI、SlimSAM 1024 Resize / Padding、Mask 回原图和屏幕显示映射。AI Orb 的照片路径则有 PhotoFrameGeometry、PhotoUvTransform 和 GL Texture UV。

目标工程必须定义一个唯一的 PhotoGeometry Snapshot，明确：
- 原始图片身份和 EXIF 方向。
- 显示图片尺寸、推理图片尺寸。
- YOLOX 坐标、SAM 坐标、Mask 坐标。
- 轮廓坐标、Photo Display Rect、GL UV。
- Resize、Padding、Crop 和旋转变换顺序。

外围水光、Mask、轮廓必须消费同一份几何快照。

### C06｜识别结果需要不可变身份和防乱序

Fish 已经使用 taskId / photoGenerationId / cropIdentity / contourIdentity / modelSha 等字段防止旧图片结果污染新图片。AI Orb P2 设计合同要求更完整的 session / attempt / image / species 身份及消费确认。

目标工程应建立不可变 RecognitionResultSnapshot，至少包含 sessionId、attemptId、photoGenerationId、photoSha256、modelVersions、speciesKey、displayName、confidence、detectionBox、maskIdentity、contourIdentity 和 terminalStatus。Orb 动画和 Result UI 必须消费同一份 Snapshot。

### C07 / C08｜两套光效必须归属于 Orb

AI Orb 的 L1–L4 是外围水光系统；Fish 的 WaterOverlayShader 是独立 AGSL 效果，FishContourGlowCanvas 是独立轮廓描边动画。它们目前都没有统一的 Orb Energy ID / Energy Progress。

目标要求不是“同时显示两套光效”，而是让外围光效和鱼体描边都能证明由同一个 Orb 能量状态发出，并在结束时回收。Fish 的描边几何可以复用，但动画进度必须由统一能量控制器驱动。

### C09｜端侧 AI 与 GPU 视觉必须做资源预算

Fish 模型文件约 23.8 MB，但运行时还包含 ONNX Session、Tensor、1024 图像输入、两路 256×64×64 FP32 Embedding、TFLite Interpreter、Bitmap 和后处理缓存。当前 YOLOX / SlimSAM / TFLite 主要使用 CPU。AI Orb 同时会使用 GLES 3D Texture、玻璃光学和多个 Render Target。

必须在目标设备测量 cold / warm latency、PSS、Native Heap、CPU 利用率、GPU Frame Time、掉帧和图片切换取消行为。不能仅以模型文件小或 CI 通过推断真机资源足够。

## 3. 人工必须决策的项目

| 决策 | 选项 / 影响 |
|---|---|
| 目标 Orb 渲染路径 | 完整 AIOrbScene V3 Orb；或 WaterWorld 生态球 |
| WaterWorld 是否纳入 | 默认不纳入；若保留则增加资源和 GPU 负担 |
| UI / 渲染宿主 | Compose + GLES 分层；或统一 GLES 渲染 |
| 鱼体轮廓绘制 | 保留 Compose Canvas 并接入 Orb 时钟；或迁移到 GLES |
| P1 内部探测阶段 | 按用户最终体验确认是否需要 |
| 总动画时间 | 6,000 ms 合同；还是重新冻结新 Demo 时间 |
| 模型组合 | YOLOX + SlimSAM + 15 类 TFLite 是否全部纳入 |
| 目标设备 / 最低 API | 决定 GLES / AGSL / CameraX 兼容范围 |
| 模型与素材许可 | 未确认前不纳入正式发布 |

本矩阵只指出冲突和决策门，不代替人工批准。
