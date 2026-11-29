# Yujian_FishIdf_Demo｜26KF 全流程识别架构与业务流程设计 V1.0

- Contract ID：YUJIAN_26KF_RECOGNITION_ARCHITECTURE_V1_0
- Version：V1.0
- Status：FROZEN_FOR_IMPLEMENTATION
- Target repository：pan277942135/Yujian_FishIdf_Demo
- Target namespace / applicationId：com.yujian.fishidf.demo
- Target architecture：Android Native / Jetpack Compose / one App / one :app Gradle module
- Source baseline：AI-Orb-Demo 620d0e9acf8f9d85184294d15de1e9fb232e4419；Fish-Mask-Gold-Contour-Lab-Demo d838a8a716c221ca01a76fcd7d44d101c7d4b893
- Target Main baseline when this contract was prepared：e2461c8a3b3e0ee4ab0f9d2fa324c130b18544fe

> 本合同只冻结五项：目标工程目录与职责、双源迁移映射、三模型推理流程、三个核心数据合同、F1–F6 依赖和完成标准。它是架构和接口合同，不是生产代码已实现或验收通过的证明。

---

## 0. 合同效力、边界与权威关系

### 0.1 唯一目标工程

本项目唯一集成和交付目标是 Yujian_FishIdf_Demo。

**Yujian_App 完全排除。** 不读取、不迁移、不引用、不依赖其源码、模型、资源、测试、历史 Commit 或运行时行为；也不得以它的实现状态作为本合同的依据。

两个源 Demo 仅作为只读能力来源。迁入目标仓库后，生产源码、模型资产、资源、测试和交付证据均由 Yujian_FishIdf_Demo 独立维护。禁止 Git Submodule、跨仓库 Gradle 依赖和运行时跨仓库加载。

### 0.2 合同层级

按以下优先级执行：

1. docs/PROJECT_RULES.md：项目治理、权限、角色和 Git 工作流的最高规范。
2. docs/DESIGN.md 与用户冻结的 26KF 原图：产品流程和视觉基准。
3. docs/F1_INPUT_CONTRACT.md：F1 图片输入、EXIF、图片身份和 Bitmap 所有权合同。
4. **本合同：** 最终目录结构、源码迁移映射、三模型流程、数据接口、F1–F6 阶段依赖。
5. docs/TECHNICAL.md：高层技术摘要；详细实现以本合同为准。
6. docs/audit/FUSION_PROPOSAL.md 与 SOURCE_* 审计文档：锁定源代码的审计证据和历史候选方案，不得覆盖本合同已冻结的决策。

如发现冲突，先记录差异并停止受影响实现；不得由 Codex 自行改变模型、渲染路径、身份合同或状态门控。

### 0.3 锁定只读来源

| 来源 | 锁定 Commit | 本合同复用范围 |
|---|---|---|
| AI-Orb-Demo | 620d0e9acf8f9d85184294d15de1e9fb232e4419 | AIOrbScene V3、TASK_PERIMETER_DEMO、Orb V3、Task Energy、L1–L4 外围水光及必要资源 |
| Fish-Mask-Gold-Contour-Lab-Demo | d838a8a716c221ca01a76fcd7d44d101c7d4b893 | YOLOX、15 类 TFLite、SlimSAM Q8、MaskQualityGate、ContourGeometry、FishContourGlowCanvas 和稳定绘制回执 |
| Yujian_FishIdf_Demo | e2461c8a3b3e0ee4ab0f9d2fa324c130b18544fe | 唯一目标工程基线；已有 F1 输入壳和 PhotoInput |

源仓库后续 Main 更新不自动改变锁定版本。更换源 Commit 必须先经人工批准并更新合同。

### 0.4 不在本合同授权范围内

- 不重新训练、转换、量化或替换 YOLOX、TFLite、SlimSAM。
- 不重新设计或重写 AI Orb V3、玻璃/折射、Task Energy、L1–L4。
- 不重新设计或重写 FishContourGlowCanvas、Mask 后处理和闭合 Contour 算法。
- 不迁移完整 WaterWorld、历史 APK、巨型 ZIP、诊断归档或 QA-only 资源。
- 不在本轮冻结性能预算、准确率目标或未经实测的帧率数值。
- 不在本合同阶段修改生产代码、模型二进制、Shader 和视觉参数。

---

## 1. 产品业务流程与统一运行规则

### 1.1 端到端业务流程

~~~text
HOME
  → CAMERA / PHOTO_PICKER
  → PHOTO_LOADING
  → PHOTO_READY
  → ORB_RELEASE + PHOTO_PERIMETER
  → YOLOX_DETECTION
  → DetectionReady
       ├─ TFLite_CLASSIFICATION（独立异步分支）
       └─ SlimSAM_SEGMENTATION（独立异步分支）
  → MASK_POSTPROCESSING
  → MASK_QUALITY_GATE
  → CLOSED_CONTOUR_READY
  → CONTOUR_DRAWING
  → CONTOUR_STABLE（真实绘制回执连续 1 秒）
  → CLASSIFICATION_TERMINAL + SEGMENTATION_TERMINAL
  → ENERGY_RETURN
  → ORB_DISSOLVE / ORB_TO_GLYPH
  → SPECIES_NAME_REVEAL（仅真实有效分类结果）
  → RESULT_SNAPSHOT_HANDOFF
  → RESULT_CONSUMER_ACK
  → RESULT_HERO / RESULT_DETAIL
~~~

业务顺序由真实事件和硬门控驱动。动画不得代替模型完成、Mask 可信、轮廓绘制或 Result 接收；不能为了播放完整动画而制造假检测框、假 Mask、假轮廓或固定鱼种名称。

### 1.2 26KF 是视觉参考帧，不是 26 个独立页面或 26 个模型阶段

26KF 原图是唯一视觉基准。其画面顺序用于约束完整产品体验。P0-01 独立提取结果当前仍处于 PASS_CANDIDATE / 独立审视状态；其提取包未进入本次 Main 基线前，原始 PNG 仍是唯一视觉事实来源。以下分组用于业务映射，不把 Atlas 像素尺寸当成 Android dp，也不从缩略图臆造时间或响应式数值。

| 26KF 参考帧 | 业务含义 | 运行时责任 |
|---|---|---|
| KF01 | HOME | 首页和入口 |
| KF02 | CAPTURE_IDLE | 相机取景 / 选图入口 |
| KF03–KF09 | PHOTO_SCAN_01–07 | 用户照片稳定、Orb 激活、外围水光和真实识别进行中 |
| KF10 | PATH_TO_FISH | 真实检测目标路径 / 目标定位；无有效 ROI 时不得伪造定位 |
| KF11–KF14 | CONTOUR_DRAW_01–04 | 真实 Mask 转换出的闭合轮廓逐步绘制 |
| KF15 | CONTOUR_SETTLE | 真实绘制回执和连续稳定门 |
| KF16–KF17 | ORB_RETURN_01–02 | 同一任务能量从照片/轮廓回流 Orb |
| KF18 | GLYPH_FORM | Orb 连续转化为真实鱼种 Glyph |
| KF19–KF20 | GLYPH_HOLD_01–02 | 当前 Attempt 的真实鱼种名称稳定 |
| KF21 | RESULT_HERO | Result 页面接管 |
| KF22–KF26 | RESULT_DETAIL_01–05 | 同一结果快照的详情展示 |

KF01–KF26 只定义视觉参考状态和页面内容，不等于模型状态机，也不等于 13 个顶层视觉运动 Stage。Codex 必须保留两种标识，不能将 KF 编号直接作为模型 PipelineState。

### 1.3 13 个顶层视觉 Stage 与 P0/P1/P2 映射

统一运动合同采用 13 个顶层 Stage、标称 6,000ms。统一时钟起点是当前照片稳定的第一帧。模型等待上限为 60,000ms。

| 顶层 Stage | 名称 | 来源事件 / 含义 |
|---|---|---|
| 01 | ORB_RELEASE | Orb Core 发出任务能量 |
| 02 | ARRIVAL | 能量抵达照片底边中心 |
| 03 | BOTTOM_SPLIT | 能量沿照片底边左右分流 |
| 04 | SIDE_ASCEND | 两侧向上攀升 |
| 05 | TOP_CONVERGE | 两侧在照片顶部汇合 |
| 06 | PERIMETER_LOOP | L1–L4 沿照片外围持续循环 |
| 07 | PROBE_ARM / BRANCH_FORM | 照片内部探测分支建立 |
| 08 | INWARD_TRAVEL / NODE_ENGAGE | 探测能量沿真实探测路径进入节点 |
| 09 | TARGET_RESPONSE / ENERGY_RECYCLE | 真实目标响应并为后续回收准备 |
| 10 | ORB_RETURN | 标称 350ms |
| 11 | ORB_TO_NAME | 标称 850ms |
| 12 | SPECIES_NAME_REVEAL | 标称 800ms |
| 13 | RESIDUE_SETTLE | 标称 450ms，内部包含 Result Handoff |

P1 的六个子事件必须按原顺序执行；Stage 07–09 是将这些子事件归并到 13 个顶层 Stage 的实现映射，不得删减或重排子事件。P2 的四个标称时间合计 2,450ms。P0 六个关键状态和 P1 子事件的单独毫秒值，不得从旧 TaskEnergyController 的常量直接照搬；必须依据冻结的视觉运动合同和可核验的 26KF 时序证据。没有证据的阶段时间不得臆造。

**时间语义：**

- 6,000ms 是全部硬门控满足时的标称视觉活动时间，不是模型必须在 6 秒内完成的 SLA。
- 模型等待使用同一个会话时钟的绝对截止时间：照片稳定第一帧 + 60,000ms。
- 等待模型、真实 Mask 或真实绘制回执时，视觉 Stage 不得越过相应硬门；活动视觉进度可在门控处保持，墙钟等待继续计时。
- 60 秒内分类仍未到终态，进入 TIMEOUT；不得无限等待，也不得把等待完成伪装成模型成功。
- 全工程只有一个 RecognitionSessionClock；不得给 Orb、Contour、Glyph、Result 分别创建 SceneClock 或局部 Timer。

### 1.4 结果路线与失败语义

| 路线 | 条件 | 允许行为 |
|---|---|---|
| FULL_REVEAL | 分类 SUCCESS，且真实 Mask 可信、闭合轮廓已完成并连续稳定 1 秒 | 轮廓能量回收、Orb 解体、真实中文名称凝字、Result |
| ORB_ONLY | 分类 SUCCESS，但分割失败、Mask 被拒绝或没有可信轮廓 | 不绘制假轮廓；允许真实分类结果经 Orb Return / Glyph 进入 Result |
| STATIC_RESULT | 分类 CONFIRM 或 UNKNOWN | 不做确定性鱼种凝字；展示候选/未知状态，不把 Top-1 强行写成确认鱼种 |
| FAILURE | NO_FISH、模型错误、分类未完成超时、输入错误或取消 | 明确失败/未知/取消状态，不显示虚假鱼种，不进入成功 Result |

Mask 缺失不等于分类必然失败。分类成功也不能证明 Mask 可信。多鱼或目标不明确时不得静默挑选一个框并宣称识别成功；保留 MULTIPLE_FISH / REVIEW_REQUIRED 状态，后续交互另行冻结。

### 1.5 识别与视觉的因果关系

1. AI Orb Core 是唯一逻辑 Task Energy 来源。
2. L1–L4 外围水光、照片内部探测、鱼体轮廓绘画和能量回收必须属于同一 energyId。
3. 五条 Orb Resident 是 Orb 的常驻生命光丝，不等于 Task Energy；不得抽取 Resident 冒充任务能量。
4. 鱼体绘画只能消费 MaskQualityGate 接受的真实闭合 Contour。
5. 真实轮廓绘制完成后，必须由实际绘制回执连续稳定 1 秒；沿用源实现 150ms 最大 Draw Gap 规则，超出间隔或几何身份变化时重置稳定计时。
6. 能量回收只能发生在分类终态和对应结果路线的硬门控满足后；Orb 解体只能发生在回收完成后。
7. 鱼种 Glyph 必须由当前 Attempt 的真实分类结果生成；Glyph 与 Result 必须使用同一 speciesKey / displayNameZh。
8. Result Scene 必须校验 Snapshot 身份并返回 ACK；仅调用回调不等于交接成功。

---

## 2. 目标工程最终目录结构与模块职责

### 2.1 工程约束

- 保持当前 Android 单 App、单 :app Gradle Module。
- 保持 namespace / applicationId：com.yujian.fishidf.demo。
- 保持唯一 MainActivity 和 Jetpack Compose UI。
- 继续使用现有 F1 CameraX、Photo Picker、PhotoLoader 和 EXIF 归一化能力。
- 以 Kotlin package 分层，不因本 Demo 提前拆多个 Gradle Module。
- 核心识别全在设备本地运行；不新增云端识别依赖。
- 在目标现有依赖上仅增加真实模型所需依赖：ONNX Runtime Android 1.31.1、TensorFlow Lite 2.16.1。GLES 3.0 使用 Android 平台 API；不复制源 Demo 的 Firebase、Google Services、Secrets、KSP 或 WaterWorld 专用 Gradle 任务。

### 2.2 最终 Kotlin Package

~~~text
app/src/main/java/com/yujian/fishidf/demo/
├── MainActivity.kt
├── presentation/
│   ├── home/
│   │   └── HomeScreen.kt
│   ├── input/
│   │   ├── PhotoInputScreen.kt
│   │   └── CameraCaptureScreen.kt
│   ├── recognition/
│   │   ├── RecognitionScreen.kt
│   │   ├── RecognitionViewModel.kt
│   │   └── ProcessingStatus.kt
│   ├── result/
│   │   ├── ResultScreen.kt
│   │   └── ResultViewModel.kt
│   └── components/
├── input/
│   ├── CameraInputState.kt
│   ├── InputViewModel.kt
│   ├── PhotoLoader.kt
│   ├── PhotoInput.kt
│   ├── PhotoGeometry.kt
│   └── PhotoInputRepository.kt
├── domain/
│   ├── identity/
│   │   ├── RecognitionSession.kt
│   │   └── RecognitionEventIdentity.kt
│   ├── recognition/
│   │   ├── DetectionResult.kt
│   │   ├── ClassificationResult.kt
│   │   ├── SegmentationResult.kt
│   │   ├── MaskQualityResult.kt
│   │   └── RecognitionStatus.kt
│   ├── geometry/
│   │   ├── PhotoGeometrySnapshot.kt
│   │   ├── PhotoCoordinateMapper.kt
│   │   ├── MaskQualityGate.kt
│   │   └── ContourGeometry.kt
│   └── result/
│       ├── RecognitionResultSnapshot.kt
│       └── ResultHandoffAck.kt
├── runtime/
│   ├── model/
│   │   ├── ModelBundle.kt
│   │   ├── ModelAssetAudit.kt
│   │   └── ModelWarmupManager.kt
│   ├── detector/
│   │   └── YoloxFishDetector.kt
│   ├── classifier/
│   │   ├── FishSpeciesClassifier.kt
│   │   ├── FishClassifierPreprocessor.kt
│   │   ├── FishClassifierResult.kt
│   │   └── FishClassifierAssetAudit.kt
│   ├── segmentation/
│   │   ├── SlimSamSegmenter.kt
│   │   ├── SlimSamImageProcessor.kt
│   │   ├── SlimSamVisionEncoder.kt
│   │   ├── SlimSamMaskDecoder.kt
│   │   └── SlimSamMaskPostProcessor.kt
│   ├── pipeline/
│   │   └── RecognitionPipelineCoordinator.kt
│   └── lifecycle/
│       ├── NativeSessionGate.kt
│       └── RuntimeLifecycleOwner.kt
├── experience/
│   ├── RecognitionExperienceOrchestrator.kt
│   ├── RecognitionSessionClock.kt
│   ├── OrbEnergyController.kt
│   ├── OrbEnergySnapshot.kt
│   ├── RecognitionExperienceEvent.kt
│   └── ResultHandoffCoordinator.kt
├── render/
│   ├── orb/
│   │   ├── AIOrbCanvas.kt
│   │   ├── AIOrbScene.kt
│   │   ├── AIOrbMotionController.kt
│   │   ├── AIOrbCore.kt
│   │   └── 必要的 Orb V3 Renderer / Shader / Geometry
│   ├── photo/
│   │   ├── PhotoTextureRenderer.kt
│   │   └── PhotoRenderAdapter.kt
│   ├── perimeter/
│   │   ├── PerimeterWaterLightRenderer.kt
│   │   ├── PerimeterPathGeometry.kt
│   │   ├── PerimeterArcLengthTable.kt
│   │   └── TaskEnergyRibbonRenderer.kt
│   ├── contour/
│   │   ├── FishContourGlowCanvas.kt
│   │   ├── ContourDrawReceipt.kt
│   │   └── ContourStabilityTracker.kt
│   └── geometry/
│       ├── GlPhotoTransform.kt
│       └── RenderGeometryAdapter.kt
└── evidence/
    ├── RecognitionEventRecorder.kt
    ├── RuntimeDiagnostics.kt
    └── EvidenceExporter.kt
~~~

目录是最终职责边界，不要求为了目录而重复创建空文件。迁移时允许按源代码依赖闭包增减同一职责下的类；不得将不同职责重新堆回一个巨大 ViewModel 或 MainActivity。

### 2.3 Assets 与测试目录

~~~text
app/src/main/assets/
├── models/
│   ├── fish_detector_yolox_nano_v0_1.onnx
│   ├── recognition_pipeline_v1.json
│   ├── fish_classifier_v0_2.tflite
│   ├── fish_classifier_v0_2.metadata.json
│   ├── class_map.json
│   ├── tensor_contract.json
│   ├── model_release_contract.json
│   └── slimsam/
│       ├── onnx/
│       │   ├── vision_encoder_quantized.onnx
│       │   └── prompt_encoder_mask_decoder_quantized.onnx
│       ├── preprocessor_config.json
│       ├── config.json
│       ├── quantize_config.json
│       └── slimsam_model_manifest.json
├── orb_v3/
│   ├── volume/                  # 32 张 WebP 空间 Z-slice
│   ├── maps/
│   ├── optics/
│   └── manifest/
└── perimeter/
    ├── textures/                # L1–L4 实际运行纹理
    ├── geometry/
    └── motion/
~~~

~~~text
app/src/test/java/com/yujian/fishidf/demo/
  input/
  domain/
  runtime/
  experience/
  render/

app/src/androidTest/java/com/yujian/fishidf/demo/
  input/
  model/
  recognition/
  render/
  endtoend/
~~~

模型和 Orb 资产必须有 Manifest / SHA-256 校验。测试图片、调试截图、参考总览图、APK、Evidence ZIP 和历史归档不得进入生产 assets 或 APK。

### 2.4 模块职责与禁止越界

| 模块 | 负责 | 不负责 |
|---|---|---|
| presentation | 页面、交互、展示状态 | 直接执行模型、决定识别成功 |
| input | CameraX、Photo Picker、EXIF、PhotoInput、Bitmap 所有权 | 推理、动画状态 |
| domain | 身份、检测/分类/分割结果、Mask/Contour、坐标和终态 | UI、GL 绘制、Native Session |
| runtime | 模型校验、加载、推理、后处理、取消和关闭 | Orb 动画、页面跳转 |
| experience | 唯一业务状态机、统一时钟、能量事件、Result Handoff | 直接绘制 Shader 或执行模型 |
| render | 消费不可变快照并绘制 Orb/照片/外围水光/Contour | 自行推进业务状态、判定模型成功 |
| evidence | 记录可追溯事件、性能、错误和验收证据 | 改写业务结果 |

### 2.5 Runtime 生命周期

- 模型 Runtime 在 Application / App 级单实例持有；每张照片不重新创建整套模型 Session。
- 模型启动预热必须后台执行，不阻塞首页首帧和用户输入。
- 模型 Session 创建、Kernel Warmup、Inference Ready 是不同状态；READY 不得只代表文件存在。
- 每次新照片取消旧 Attempt；先取消协程并等待正在运行的 Native 操作退出，再释放其 Bitmap / Embedding / Session 引用。
- Bitmap、ONNX Session、TFLite Interpreter、GL Texture 均必须有明确 Owner 和 close/release 路径。
- 不得因取消协程就假设正在执行的 Native 推理已立即终止；必须通过 NativeSessionGate / join / closeAndAwait 保护生命周期。
- 不得为追求并行而擅自增加线程数、改变 Provider 或取消内存门控。

---

## 3. 双源源码迁移映射与复用边界

### 3.1 Fish-Mask-Gold-Contour-Lab-Demo → 目标工程

| 源文件 / 能力 | 目标 Package | 迁移策略 |
|---|---|---|
| runtime/RecognitionPipelineCoordinator.kt | runtime/pipeline | 复用检测→分类回调→SlimSAM→Mask→Contour 的真实流程；改为携带统一 Session/Attempt/PhotoGeneration/Event Sequence |
| runtime/YoloxFishDetector.kt | runtime/detector | 直接复用真实 ONNX 推理、预处理、解码和 NMS；不改模型 |
| runtime/FishSpeciesClassifier.kt | runtime/classifier | 直接复用 TFLite Interpreter、Tensor 校验、Softmax、Top-K 和 SUCCESS/CONFIRM/UNKNOWN 判定 |
| runtime/FishClassifierPreprocessor.kt | runtime/classifier | 直接复用检测 ROI Crop、Letterbox、224 输入和归一化 |
| runtime/FishClassifierAssetAudit.kt / FishClassifierResult.kt / FishClassifierTrace.kt | runtime/classifier | 直接复用资产合同、结果结构和诊断逻辑，身份字段适配目标 Session |
| runtime/SlimSamSegmenter.kt | runtime/segmentation | 直接复用 Encoder/Decoder Session、Embedding 缓存、Native 生命周期和真实推理 |
| runtime/SlimSamImageProcessor.kt / SlimSamVisionEncoder.kt / SlimSamMaskDecoder.kt / SlimSamMaskPostProcessor.kt | runtime/segmentation | 完整迁移实际预处理、Tensor、Prompt、Decoder 和 Mask 后处理依赖 |
| runtime/ModelAssetAudit.kt / NativeSessionGate.kt | runtime/model + runtime/lifecycle | 复用 SHA、Tensor、Session 创建/关闭和资源门控 |
| domain/MaskQualityGate.kt | domain/geometry | 直接复用几何可信度、候选 Mask 可信度和拒绝逻辑，不调低阈值 |
| domain/ContourGeometry.kt | domain/geometry | 直接复用真实边界追踪、闭合检查、简化和曲线几何 |
| domain/ImageCoordinateMapper.kt | domain/geometry | 迁移坐标映射算法，统一到目标 PhotoGeometrySnapshot |
| renderer/FishContourGlowCanvas.kt | render/contour | 直接复用现有金色绘制效果；只适配统一坐标、Contour Identity 和 OrbEnergySnapshot |
| renderer/AnimationTimelineController.kt 中的 ContourStabilityTracker | render/contour / domain | 复用真实 Draw Receipt、连续 1 秒稳定门和最大 Draw Gap；移除独立业务时钟 |
| app/FishMaskViewModel.kt | experience + runtime/pipeline | 只提取分类调度、Session/Generation 取消、结果门控和真实回执逻辑；禁止整体复制 1,000 行级 ViewModel |
| app/ExifPhotoLoader.kt / FishMaskHomeScreen.kt / CameraCaptureScreen.kt / MainActivity.kt | 不整体迁移 | 输入以目标 F1 为准；页面、Activity、ViewModel 不替换目标工程 |
| renderer/WaterOverlayShader.kt | 不迁移为第二外围系统 | 防止与 Orb L1–L4 产生两套独立光源 |

Fish 的真实 Mask、质量门、闭合 Contour、稳定绘制回执是必须复用的算法和行为；不得只复制 Canvas 外观而丢弃其真实 Mask 数据链。

### 3.2 AI-Orb-Demo → 目标工程

| 源文件 / 能力 | 目标 Package | 迁移策略 |
|---|---|---|
| orb/ui/AIOrbCanvas.kt | render/orb | 复用 GLSurfaceView Host 适配；接入目标唯一 Activity/Compose 页面 |
| orb/scene/AIOrbScene.kt | render/orb | 复用 AIOrbScene V3 / TASK_PERIMETER_DEMO 主渲染路径；不复制 MainActivity |
| AIOrbCore / AIOrbMotionController / AIOrbOrbitRibbons / AIOrbEnergyHighlights / AIOrbParticles / AIOrbPostProcessing / OrbFluidVolumeRenderer | render/orb | 直接迁移完整依赖闭包、保留原渲染顺序和材质 |
| orb/gl/CoreFluidShaders.kt / RibbonOpticsShaders.kt / ShaderUtils.kt | render/orb | 直接复用 Shader；不在迁移阶段修改视觉效果 |
| orb/v3/OrbVolumeTexture3D.kt / OrbWebpAssetLoader.kt / OrbV3AssetManifest.kt / MasterFidelityV32.kt / CrystalLensGeometry.kt / OrbCameraSnapshot.kt | render/orb | 直接复用 V3 资源加载、Volume、相机和光学合同 |
| task/PhotoTextureRenderer.kt / PhotoFrameGeometry.kt / PhotoUvTransform.kt / PhotoColorPipeline.kt | render/photo + render/geometry | 复用照片纹理、色彩和 UV 算法；必须接入用户真实 PhotoInput |
| task/TaskEnergyController.kt / TaskEnergyGeometry.kt / TaskEnergyRibbonRenderer.kt | experience + render/perimeter | 复用已有能量几何、路径和 Renderer；将状态推进权迁到唯一 OrbEnergyController |
| task/PerimeterWaterLightRenderer.kt / PerimeterPathGeometry.kt / PerimeterArcLengthTable.kt / PerimeterRibbonMeshBuilder.kt / TaskWaterLightShaders.kt | render/perimeter | 直接复用 L1–L4 外围水光和几何 |
| task/TaskSceneLayoutSnapshot.kt / Tab2LayoutGeometry.kt / OrbViewportTransform.kt / Tab2PerimeterGpuTextures.kt | render/geometry + render/perimeter | 适配到唯一 PhotoGeometrySnapshot；不得保留第二套权威照片坐标 |
| task/Tab2IndependentPerimeterController.kt | 不作为第二状态机迁移 | 目标仅使用 AIOrbScene / TaskEnergy / PerimeterWaterLight 唯一路径 |
| ui/Tab2WaterWorldCanvas.kt / Tab2WaterWorldSceneRenderer.kt / 完整 WaterWorld V2.1 | 不迁移 | 不是本产品所选的完整 AIOrbScene V3 主路径 |
| ui/AIOrbViewModel.kt / MainActivity.kt / Demo Tab / QA-only Debug UI | 不整体迁移 | 由目标工程 UI 和 Orchestrator 接管 |

**关键实现约束：** 源 AIOrbScene 当前在渲染帧内部持有并推进 TaskEnergyController。迁移后不得继续由 Renderer 自己推进业务状态。OrbEnergyController 是唯一状态所有者；AIOrbScene 只接收不可变 OrbEnergySnapshot，并将其投影为现有 Renderer 所需的渲染参数。TaskEnergySnapshot 如需保留，只能是渲染边界的只读适配对象，不得成为第二份状态机。

### 3.3 必须迁移与禁止迁移的资源

**Orb V3 必须迁移：**

- 32 张 fluid_color_z00–z31 WebP 空间 Z-slice；它们是 3D Volume Texture 的空间切片，不是 32 帧动画。
- emerald_distribution、caustics、glass_environment 等实际 Renderer 消费资源。
- ORB_V3_ASSET_MANIFEST、MASTER_FIDELITY_V32、SHA256SUMS 及其实际消费者所需描述文件。
- L1–L4 生产纹理、Normal、Flow、Droplet Atlas、闭合弧长 LUT 和 KF01–KF06 运动配置中实际被目标 Renderer 消费的文件。

**Fish 模型必须迁移：**

- YOLOX ONNX。
- TFLite 15 类模型及 metadata、class_map、tensor_contract、model_release_contract 和 AssetAudit 所校验的支持文件。
- SlimSAM Encoder / Decoder ONNX、preprocessor_config、config、quantize_config、manifest。
- 真实模型回归所需测试样本只进入测试资源，不进入生产 APK。

**明确禁止迁移：**

- 完整 WaterWorld V2/V2.1 场景、约 982MB 历史子树和其 ZIP。
- 源 Demo 的 MainActivity、整个 UI、Firebase/Secrets/Google Services 配置。
- 默认 fishing_photo.webp 作为产品照片；它只能作为明确标记的测试 Fixture。
- QA-only Master PNG、历史 APK、诊断 ZIP、Evidence ZIP、屏幕截图和重复参考资产。
- Fish 的独立 AGSL WaterOverlayShader 作为第二套照片外围光效。

### 3.4 资源与构建风险门

- 源 SlimSAM Manifest 中 Encoder/Decoder 的 size_bytes 与锁定 Git Tree 实际文件大小不一致：Manifest 分别记录 8,880,692 / 4,902,884 bytes；锁定源文件实际为 8,882,165 / 4,903,810 bytes，差异合计 2,399 bytes。目标迁移必须按实际字节重新生成 Manifest 并核验 SHA；不得改模型 SHA 来掩盖大小差异。
- 模型二进制的 SHA、文件大小、Tensor shape、dtype、预处理和 class order 必须成套核验。
- SlimSAM 清单声明 Apache-2.0；YOLOX、TFLite、Orb 部分材质/纹理的来源和再分发权仍需核验。未确认许可不得宣称可公开再分发。
- 只迁移源文件的真实依赖闭包，不复制源 Gradle 插件和自定义构建任务。目标 Gradle 版本以目标工程现有配置为准。
- 源 AI Orb 的 7,200ms PERIMETER_LOOP 检查点与 6,000ms 总视觉合同冲突；源 Fish 的 25,000ms model wait + 35,000ms inference timeout 也不能作为多个可叠加的目标截止时间。两者都必须按本合同统一时钟和截止时间适配。

---

## 4. 三模型真实推理业务流程

### 4.1 锁定模型组合

| 模型 | 锁定身份 | 真实运行方式 | 主要输入 / 输出 | SHA-256 |
|---|---|---|---|---|
| YOLOX-Nano | fish_detector_yolox_nano_v0_1.onnx；3,753,998 bytes | ONNX Runtime Android 1.31.1；CPU 默认 | 416×416；输出检测候选，NMS IoU 0.45 | 98257b953b0e9f8aa673572fe4a9749a730ed8a2c014a42b7c492a0e3592c9a1 |
| Fish Classifier | MODEL_CROP_M1_v0.2；fish_classifier_v0_2.tflite；6,244,908 bytes | TensorFlow Lite 2.16.1；CPU 1 thread | FLOAT32 NCHW [1,3,224,224] → [1,15] | 29c2f2fd1608178f023b8e35edf632c0dd685df4a7ae1c3562220a7352ccce18 |
| SlimSAM Encoder | Xenova/slimsam-77-uniform revision 5850ab45f587c112167512ffef949107115e26a0；8,882,165 bytes | ONNX Runtime Android 1.31.1；CPU | FLOAT32 [1,3,1024,1024] → embeddings / positional embeddings [1,256,64,64] | cce23c7b2e5d4f330932738fb67ba518e04b0d99ccdd1cccd22a7da4e01f2971 |
| SlimSAM Prompt/Mask Decoder | 同一 SlimSAM revision；4,903,810 bytes | ONNX Runtime Android 1.31.1；CPU | detection-derived prompts + embeddings → 3 个候选 Mask 与 IoU | cb90b279f549d2cab7fd6e20c38522438c65d84bdcca3d2a764cff7d857fdce2 |

模型文件实际总大小：23,784,881 bytes。目标工程必须重新计算实际 SHA 和 bytes，不以本表替代迁移后的校验报告。

### 4.2 YOLOX 检测

- 使用 F1 归一化后的同一张用户照片和 PhotoGeometry 身份。
- 保留源 pipeline 合同：输入 416；weak confidence 0.20；strong confidence 0.35；NMS IoU 0.45。
- 检测输出必须包含当前 Session/Attempt/PhotoGeneration 身份、真实 ROI、confidence、目标状态和坐标空间。
- ROI 必须通过统一 PhotoGeometry 映射；不能将 Letterbox 或模型输入坐标直接当成屏幕坐标。
- 没有有效鱼体候选时输出 NO_FISH；低置信度、多个目标、不完整鱼体或鱼体过小必须保留相应状态，不得伪造 READY。
- YOLOX 的真实 DetectionReady 是分类和分割的唯一启动事件；动画不能先于真实检测制造目标节点。

### 4.3 DetectionReady 后的双分支

~~~text
YOLOX DetectionReady
  ├─ Branch A: FishSpeciesClassifier
  │    ├─ 根据真实 Detection ROI 裁剪
  │    ├─ expandRatio = 0.15
  │    ├─ Letterbox 224×224
  │    ├─ padding RGB = [124,116,104]
  │    ├─ mean = [0.485,0.456,0.406]
  │    ├─ std  = [0.229,0.224,0.225]
  │    └─ TFLite inference → Top-3 / SUCCESS / CONFIRM / UNKNOWN
  │
  └─ Branch B: SlimSAM
       ├─ 使用同一 Detection 构建 Prompt
       ├─ 1024 输入预处理 / Padding
       ├─ Vision Encoder
       ├─ Prompt + Mask Decoder
       ├─ 3 个候选 Mask
       ├─ Mask Postprocess
       ├─ MaskQualityGate
       └─ ContourGeometry → 真实闭合 Contour
~~~

**必须保留的并行语义：**

1. YOLOX 完成检测后立即发出 DetectionReady。
2. DetectionReady 回调只负责调度独立分类任务；必须在 SlimSAM 预处理 / Encoder 开始前触发。
3. TFLite 分类在独立后台任务运行，不得阻塞 SlimSAM 主链。
4. SlimSAM 继续使用独立 ONNX Runtime Session 和其既有内存门控。
5. 两分支共享同一个 sessionId / attemptId / photoGenerationId / photoSha256 / photoGeometryId。
6. “异步并行调度”不等于保证 CPU 指令在所有设备上物理同时执行。TFLite 先保持 1 thread，SlimSAM 保持锁定源的线程与 Provider 策略；必须在目标 API36 环境测量 CPU、PSS、Native Heap、RSS 和耗时后，才可提出资源策略变更。
7. 不得因分类更快就跳过 Mask 质量门；也不得因 SlimSAM 更慢就延迟 DetectionReady 后的分类启动。

### 4.4 分类结果语义

分类器必须沿用源模型和分类策略：

- 输入 Tensor：FLOAT32 [1,3,224,224]。
- 输出 Tensor：FLOAT32 [1,15]。
- 输出经过 Softmax，校验有限值和概率和。
- 返回 Top-3、speciesKey、中文名、score、modelId、modelSha256、cropIdentity 和实际 latency。
- SUCCESS：Top-1 score ≥ 0.45 且 Top-1 与 Top-2 margin ≥ 0.12。
- CONFIRM：Top-1 score ≥ 0.45，但 Top-1 / Top-2 margin < 0.12。
- UNKNOWN：Top-1 score < 0.45。
- ERROR / CANCELLED 必须是明确终态，不得转换成 SUCCESS。

15 类及其顺序必须完全使用 class_map.json 和 model_release_contract.json；不得重新排序类别或硬编码中文名称。当前类别映射为：鳙鱼、青鱼、鳊鱼/武昌鱼、鲶鱼、鲤鱼、鲫鱼、草鱼、加州鲈、鳜鱼、白条、白鲢、黑鱼、罗非鱼、翘嘴鲌、黄骨鱼。

### 4.5 SlimSAM、MaskQualityGate 与 Contour

- SlimSAM 预处理必须保留源 1024×1024、RGB、Padding、坐标还原和 Tensor 合同。
- Encoder Embedding 缓存必须绑定 photoGenerationId、photoSha256、modelRevision 和输入几何；换图或新 Attempt 的不兼容缓存必须失效。
- Decoder 输出 3 个候选 Mask；候选排序沿用源评分语义：0.4×IoU + 0.3×Coverage + 0.3×Span。
- MaskQualityGate 必须执行候选几何可信度、Mask 可信度和边界完整性检查；任何拒绝结果都必须可观测。
- ContourGeometry 只接受通过质量门的真实 Mask，输出真实边界点、闭合状态、几何身份和原图坐标。
- 未闭合、孤立点、低覆盖、跨度异常或身份不匹配的轮廓不得进入金色绘画。
- 轮廓绘制必须记录实际 Draw Receipt；连续稳定 1,000ms 且 Draw Gap 不超过 150ms 才能触发 CONTOUR_STABLE。

### 4.6 全局截止时间与超时

目标工程采用唯一绝对截止时间：

~~~text
deadlineElapsedRealtimeNs =
  photoStableFrameElapsedRealtimeNs + 60_000_000_000
~~~

- 60,000ms 是从照片稳定第一帧开始的全局识别等待上限。
- YOLOX 模型等待、检测、分类模型加载/推理、SlimSAM 加载/推理、Mask 后处理和轮廓准备都必须遵守同一 deadline。
- 每个子阶段只使用 deadline 的剩余时间；禁止将多个 25s/35s/60s timeout 串联成超过 60s 的总等待。
- 源 Fish 的 25,000ms MODEL_WAIT_TIMEOUT 和 35,000ms INFERENCE_TIMEOUT 是源实现局部常量，不得直接叠加复制到目标工程。
- 如果 60 秒到期时分类已 SUCCESS、SlimSAM/Mask 尚未得到可信轮廓，可进入 ORB_ONLY；若分类仍未到终态，进入 TIMEOUT；若分类为 CONFIRM/UNKNOWN，进入 STATIC_RESULT。
- Timeout 必须取消当前 Attempt 的所有工作并等待 Native 操作安全退出；不能让迟到回调继续更新当前 UI / Orb / Result。

### 4.7 模型启动和资产校验

- 首页不等待模型初始化；启动后后台进行资产 SHA 校验、Session 创建和必要 Warmup。
- 模型 READY 必须经过文件存在、SHA、Tensor shape/dtype、Session 创建和 Smoke Inference 验证。
- 分类模型的 class_map、metadata、tensor_contract、model_release_contract 与模型二进制必须作为同一发布包校验。
- SlimSAM Encoder/Decoder、preprocessor_config、config、quantize_config 和 manifest 必须成套校验。
- 模型版本和 SHA 写入 RecognitionSession / ResultSnapshot / Evidence。
- 禁止静默回退到演示数据、假模型、远程 API 或旧照片结果。

---

## 5. 核心数据合同

所有数据对象均为不可变快照；更新通过 copy / 新事件产生。任何模型、Renderer 或 UI 不得私自拼接身份字段。

### 5.1 PhotoInput 与 PhotoGeometrySnapshot

PhotoInput 继续沿用 F1 已冻结语义：

~~~text
PhotoInput
  generationId: String
  sourceSha256: String
  canonicalWidth: Int
  canonicalHeight: Int
  display: Bitmap
  work: Bitmap
~~~

- sourceSha256 是原始编码字节 SHA-256，不因 EXIF 归一化改变。
- 每次新的 Photo Picker / CameraX 输入产生新的 generationId；同一文件再次输入也必须有新 generationId。
- canonical 图像是 EXIF 归一化后的唯一坐标基准。
- Display Bitmap 最长边 ≤ 2048px；Work Bitmap 最长边 ≤ 1024px；两者保持宽高比，不裁切。
- Bitmap Owner 是 Input / PhotoInputRepository；Compose 和 GL 只能在其有效期内消费，不得提前 recycle。

PhotoGeometrySnapshot 是同一照片在当前屏幕布局中的唯一几何合同：

~~~text
PhotoGeometrySnapshot
  geometryId: String
  photoGenerationId: String
  photoSha256: String
  coordinateContractVersion: Int
  canonicalWidth: Int
  canonicalHeight: Int
  displayWidth: Int
  displayHeight: Int
  workWidth: Int
  workHeight: Int
  viewportWidthPx: Int
  viewportHeightPx: Int
  displayRectInViewportPx: Rect
  cornerRadiusPx: Float
  canonicalToDisplay: Transform
  canonicalToWork: Transform
  canonicalToCompose: Transform
  canonicalToGlUv: Transform
  orbAnchorInViewport: Point
~~~

规则：

1. PhotoGeometrySnapshot 由 PhotoInput 的 Canonical / Display / Work 几何与当前 Compose/GL 视口共同生成。
2. geometryId 绑定 photoGenerationId、photoSha256、视口尺寸、DisplayRect、圆角和坐标版本。
3. 视口尺寸、照片 FitRect、圆角或 GL Texture Transform 变化时生成新 geometryId。
4. YOLOX ROI、Classifier Crop、SlimSAM Prompt、Mask、Contour、Compose 绘画、Orb 照片纹理和 Result 必须使用同一 PhotoGeometrySnapshot 或其明确的只读投影。
5. 不允许各 Renderer 自己计算另一套照片位置、UV、圆角或裁剪。
6. 明确区分 Canonical Pixel、Display Pixel、Work Pixel、SAM 1024 Input、Photo Normalized、Compose Viewport、GL UV、NDC；禁止跨坐标系直接传裸 Float。

### 5.2 RecognitionSession

RecognitionSession 是一次用户照片识别会话的唯一业务身份。它不等于模型内部 Task，也不等于单个 UI 页面。

~~~text
RecognitionSession
  sessionId: String
  photoGenerationId: String
  photoSha256: String
  photoGeometryId: String
  modelBundleId: String
  modelBundleSha256: String
  createdAtElapsedRealtimeNs: Long
  photoStableFrameElapsedRealtimeNs: Long
  deadlineElapsedRealtimeNs: Long
  activeAttemptId: String
  attemptSequence: Long
  eventSequence: Long
  state: RecognitionSessionState
  detectorResult: DetectionResult?
  classifierResult: ClassificationResult?
  segmentationResult: SegmentationResult?
  maskQualityResult: MaskQualityResult?
  contourResult: ContourResult?
  terminalStatus: RecognitionTerminalStatus?
~~~

身份规则：

- 新照片：创建新的 sessionId 和 photoGenerationId。
- 同一照片重试：保留 sessionId / photoGenerationId / photoSha256；创建新的 attemptId、energyId 和递增 attemptSequence。
- 更换照片：立即使旧 session 的所有回调、Mask、Contour、Texture 和 Result 失效。
- 所有异步事件必须携带 sessionId、attemptId、photoGenerationId、photoSha256、photoGeometryId、eventSequence 和 monotonic timestamp。
- 接收事件前必须逐项校验身份；旧 Attempt、旧 Generation、旧 Geometry 或乱序 Sequence 必须拒绝。
- eventSequence 在同一 Attempt 内单调递增；重复事件按 eventId / sequence 去重。
- Session 终态不可逆；重试创建新 Attempt，不允许把旧终态重新改写为进行中。

### 5.3 OrbEnergySnapshot

OrbEnergySnapshot 是 Orb、外围水光、内部探测、鱼体绘画、能量回收和 Glyph 的唯一共享视觉状态快照。

~~~text
OrbEnergySnapshot
  energyId: String
  sessionId: String
  attemptId: String
  photoGenerationId: String
  photoSha256: String
  photoGeometryId: String
  contourIdentity: String?
  eventSequence: Long
  timestampElapsedRealtimeNs: Long
  stage: OrbEnergyStage
  releaseProgress: Float
  perimeterProgress: Float
  probeProgress: Float
  contourProgress: Float
  returnProgress: Float
  dissolveProgress: Float
  glyphProgress: Float
  residueProgress: Float
  isPaused: Boolean
~~~

规则：

- 每个 Attempt 创建唯一 energyId。
- 所有 progress 均为有限值并限制在 0..1；不得出现 NaN / Infinity。
- 所有 Renderer 只读消费快照，不推进阶段、不启动独立 Timer、不生成新的 Energy Identity。
- OrbEnergyController 是唯一能量状态所有者；RecognitionExperienceOrchestrator 根据真实业务事件授权阶段迁移。
- AIOrbScene 的 onDrawFrame 不得再推进一套私有 TaskEnergyController。
- 现有 TaskEnergyController 的几何与 Renderer 数据可以复用；如需 TaskEnergySnapshot，只能从 OrbEnergySnapshot 派生只读渲染适配对象。
- L1–L4、Task Energy、FishContourGlowCanvas 必须消费同一 energyId / sessionId / attemptId / photoGeometryId。
- 轮廓稳定门通过后才允许 returnProgress 增长；returnProgress 达到 1 后才允许 dissolveProgress 增长；Glyph 只消费当前真实 ClassificationResult。

### 5.4 RecognitionResultSnapshot

RecognitionResultSnapshot 是 Orb Glyph 和 Result 页面共享的唯一不可变业务结果。创建后不允许再修改其身份或类别字段。

~~~text
RecognitionResultSnapshot
  resultId: String
  sessionId: String
  attemptId: String
  photoGenerationId: String
  photoSha256: String
  photoGeometryId: String
  modelBundleId: String
  modelBundleSha256: String
  detectionStatus: DetectionStatus
  detection: DetectionResult?
  classificationStatus: ClassificationStatus
  speciesKey: String?
  displayNameZh: String?
  topK: List<SpeciesCandidate>
  confidence: Float?
  maskStatus: MaskStatus
  maskIdentity: String?
  contourIdentity: String?
  contourClosed: Boolean
  contourStable: Boolean
  resultRoute: ResultRoute
  terminalStatus: RecognitionTerminalStatus
  createdAtElapsedRealtimeNs: Long
  resultSequence: Long
~~~

规则：

1. Snapshot 只由 RecognitionExperienceOrchestrator 在业务终态门控满足后创建。
2. Snapshot 不复制或持有第二份 Bitmap；照片由 PhotoInputRepository 按 photoGenerationId / photoSha256 提供。
3. Orb Glyph 和 Result 页面必须读取同一 speciesKey、displayNameZh、confidence、photoGenerationId 和 photoSha256。
4. Result 不重新运行分类器、不重新计算照片几何、不独立生成中文名称。
5. SUCCESS 才允许确定性鱼种名称；CONFIRM 只能进入候选/确认展示；UNKNOWN 不得显示确定鱼种名称。
6. ORB_ONLY 可以展示真实分类名称，但必须明确没有可信轮廓，不得补画假 Contour。
7. Result Consumer 必须验证 resultId、sessionId、attemptId、photoGenerationId、photoSha256 和 photoGeometryId。
8. Consumer ACK 必须回传 resultId、sessionId、attemptId、photoGenerationId 和 resultSequence。没有匹配 ACK，不得进入 RESULT_SCENE_STABLE。

### 5.5 Result Handoff

~~~text
RecognitionExperienceOrchestrator
  → Immutable RecognitionResultSnapshot
  → ResultScreen / ResultViewModel
  → Consumer Identity Validation
  → ResultHandoffAck
  → RESULT_SCENE_STABLE
~~~

仅调用 callback、导航到 Result 页面或发出 Flow Event 都不等于交接成功。ACK 缺失或身份不匹配时，保留 HANDOFF_PENDING / HANDOFF_FAILED，并记录证据；不得宣称 Result 已接管。

---

## 6. F1–F6 实施依赖、顺序与完成标准

### 6.1 总体依赖

~~~text
                  ┌── F2 Orb V3 + Photo Perimeter ──┐
F1 Input / Shell ─┤                                  ├── F4 Mask / Contour
                  └── F3 Three-Model Runtime ───────┘
                                                        │
                                                        ▼
                                               F5 Unified Experience
                                                        │
                                                        ▼
                                               F6 Full Acceptance
~~~

F2 和 F3 在架构上可独立；但 GitHub Main 写入必须串行。F4 必须同时依赖 F2 和 F3；F5 必须依赖 F2、F3、F4。不得跳过前置 Work 或一次性要求 Codex 执行全部阶段。

### 6.2 阶段合同

| 阶段 | 唯一目标 | 主要实现范围 | 完成标准 |
|---|---|---|---|
| F1 | 工程壳与统一图片输入 | 单 Activity、Compose、CameraX、Photo Picker、EXIF、PhotoInput、PhotoGeometry、Bitmap 所有权 | Host 单测/编译/Lint 通过；API36 实际 Picker/Camera/权限/EXIF/取消回归通过；照片身份和 SHA 可验证；不含 Orb/模型/Contour |
| F2 | Orb V3 与照片外围水光直接迁移 | AIOrbScene V3、单一 GLES Host、32 Z-slice、光学、Task Energy、L1–L4、真实用户 Bitmap Texture Bridge、GL 生命周期 | 目标工程构建；资源 SHA/Manifest 校验；Shader/FBO/GLES Smoke；真实照片上传/替换/旋转/暂停/恢复/Context 重建；证明复用源效果，不做视觉精修 |
| F3 | 三模型端侧 Runtime 直接迁移 | YOLOX、15 类 TFLite、SlimSAM Q8、ModelAssetAudit、NativeSessionGate、并行分类调度、全局 deadline | 真实模型 SHA/Tensor 校验；四图真实推理；UNKNOWN/NO_FISH/CONFIRM/ERROR；API36 必须覆盖 SlimSAM Encoder+Decoder；切图/取消/连续识别/Native Close；PSS/Native Heap 证据 |
| F4 | 真实 Mask 与鱼体轮廓融合 | MaskQualityGate、ContourGeometry、FishContourGlowCanvas、唯一 PhotoGeometry、OrbEnergySnapshot、1 秒稳定回执 | 真实 Mask 通过质量门；真实闭合 Contour；坐标跨 EXIF/Resize/Crop/SAM/Compose/GL 一致；Canvas Overlay 层级/透明度/PixelCopy 通过；稳定回执 1,000ms；不通过则 BLOCKED 并提交 GLES 迁移候选，不擅自重写 |
| F5 | 统一业务状态与完整揭晓闭环 | RecognitionExperienceOrchestrator、RecognitionSessionClock、OrbEnergyController、13 Stage、Return、Dissolve、Glyph、ResultSnapshot/ACK、失败路线 | 真实事件顺序；同一 Session/Attempt/Photo/Geometry/Energy 身份；Contour Stable 后回收；回收完成后解体；真实分类名称揭晓；Result ACK；慢/快模型和所有失败路径通过 |
| F6 | 全流程验收、视觉收敛和 APK 交付 | Exact-HEAD CI、API36 Emulator、目标真机、性能、26KF 视觉对照、Evidence、APK/Release | F1–F5 全部通过；先完成全流程功能 Gate，再进入 26KF 视觉精修；目标设备真实运行；连续识别/切图/取消/重试/错误路径通过；APK、SHA256、Commit 和 Evidence 对应一致 |

### 6.3 F1 当前基线状态

本合同创建时，目标 Main 为 e2461c8a3b3e0ee4ab0f9d2fa324c130b18544fe。F1 V1.2 已有代码提交，Host CI Run 46257773466 对该 Exact-HEAD 为 success；API36 真实系统 UI / Instrumentation Runtime 和 APK 生成本轮 NOT RUN，HUAWEI CMS-AL20 / Android 16 人工真机验收未完成。因此 F1 保持 IN_REVIEW，不得因为 Host CI 通过就标记 DONE。

### 6.4 每阶段统一交付模板

每个 Work 独立 Issue、独立 Task ID、独立验收。Codex 每轮只执行当前已授权的一个 Work。交付必须包含：

1. 当前 Main 完整 HEAD SHA、目标 Commit 和变更文件清单。
2. 源仓库锁定 Commit、源路径、目标路径和迁移映射。
3. 模型/资源文件大小、SHA-256、Manifest、Tensor 合同和许可状态。
4. 实际执行的命令、测试数量、PASS/FAIL/BLOCKED/NOT RUN。
5. 真实日志、关键帧、PixelCopy/GPU 证据、设备信息和性能数据。
6. 对未完成项、阻塞、风险和下一阶段前置条件的明确说明。
7. 未经执行的测试必须写 NOT RUN；环境阻塞写 BLOCKED；不得以源 Demo PASS 代替目标工程 PASS。

### 6.5 “先全流程，后视觉精修”强制顺序

- F2 只验证 Orb 源码迁移、真实照片纹理、L1–L4 和 GL 生命周期可运行，不在这一阶段重新调材质或做 26KF 像素级精修。
- F3 只完成真实模型 Runtime 和可靠结果，不以动画代替推理。
- F4 只完成真实 Mask、Contour、坐标和稳定回执；不得提前调造型。
- F5 完成真实模型、真实轮廓、能量回收、Orb 解体、真实鱼种揭晓和 Result ACK 的完整因果闭环。
- **F5 端到端功能 Gate 通过后，F6 才能开始集中视觉精修。**
- 视觉精修不得改变模型、Mask、Session、事件顺序或 Result 数据合同；任何架构变更必须先更新合同并获人工批准。

---

## 7. 全局禁止事项与变更控制

1. 不得引入 Yujian_App 的任何源码或资源。
2. 不得重新开发 YOLOX、TFLite、SlimSAM、Orb V3、FishContourGlowCanvas。
3. 不得复制两个源 Demo 的 MainActivity、完整 UI 或整个 Gradle 工程。
4. 不得迁移完整 WaterWorld 或建立第二套外围水光。
5. 不得让 AIOrbScene、FishContourGlowCanvas 或 Compose UI 各自维护业务时钟。
6. 不得让 Renderer 推进业务 Stage；Renderer 只能消费 OrbEnergySnapshot。
7. 不得在模型真实完成前显示成功、在 Mask 不可信时画出确定鱼体轮廓、在 UNKNOWN 时显示固定鱼种名称。
8. 不得让旧照片、旧 Attempt、旧 Geometry、旧 GL Texture 或迟到回调污染当前 Session。
9. 不得将 26KF 视觉参考帧当作模型输入、固定 BBox、固定中文或静态合成图。
10. 不得以源 Demo CI、Host 单测、模拟器或静态截图替代目标工程对应层级的真实验收。
11. 不得未经人工批准改变模型版本、阈值、Provider、线程策略、视觉效果、Renderer 方案、坐标合同和 F1–F6 顺序。
12. 本合同不修改 PROJECT_RULES 的 Git 工作流；任何专项分支例外必须是用户明确授权的任务级例外，不能从本合同推导出新的分支权限。

### 合同变更规则

任何字段、模块边界、模型、身份、时钟、阶段门控、结果路线或 F1–F6 依赖变更，都必须：

1. 建立或更新 GitHub Issue，说明变更原因、影响和兼容性。
2. 取得所需的人工产品/架构批准。
3. 先更新本合同版本与相关技术摘要，再实施代码。
4. 增加受影响的数据迁移、单元、模型、集成和设备回归。
5. 新旧合同与实现 Commit 必须可追溯；不得静默修改 V1.0 的语义。

---

## 8. V1.0 冻结结论

本合同冻结后，后续 Codex Work 不再重新讨论或自行发明：

- 目标工程唯一归属和最终 Package 分层；
- 两个源 Demo 的锁定版本、必须复用内容和禁止迁移内容；
- YOLOX → DetectionReady → TFLite/SlimSAM 双分支 → MaskQualityGate → Contour 的真实模型流程；
- RecognitionSession / OrbEnergySnapshot / RecognitionResultSnapshot 的唯一身份和消费关系；
- 单一 Session Clock、60 秒模型等待截止、真实 Contour 稳定门和 Result ACK；
- F1–F6 的依赖顺序、阶段边界和完成标准；
- 全流程功能通过前不进入视觉精修的实施顺序。

**合同冻结不代表 F1–F6 已实施或通过。** 目标工程的每一项 PASS 必须由其自己的 Exact-HEAD 源码、测试和设备证据证明。
