# 双源 Demo 融合方案与人工架构评审提案

> 归档说明（2026-11-29）：用户已确认推荐融合方向。以下保留原始评审提案及当时待批准状态，不再作为现行审批状态；以 [正式技术合同 V1](../TECHNICAL.md) 和 [Issue #3](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/3) 为准。

> **状态：PROPOSAL_ONLY / NOT_APPROVED**
>
> 本文件给出基于已锁定源代码的推荐融合方向、架构候选、实施顺序和验收门。它不是架构批准书；任何目标 Namespace、渲染宿主、模型范围、时钟合同和模块边界，均须由人工确认后才可转为实施合同。
>
> 审计基线：
> - AI-Orb-Demo Main：`620d0e9acf8f9d85184294d15de1e9fb232e4419`
> - Fish-Mask-Gold-Contour-Lab-Demo Main：`d838a8a716c221ca01a76fcd7d44d101c7d4b893`

## 1. 执行结论

**推荐采用“单 Android App + Compose 产品壳 + 一个 AI Orb GLES 主渲染场景 + Fish 端侧识别 Runtime + 统一 Recognition Session / Photo Geometry / Orb Energy 状态”的融合方向。**

不是把两个工程的 MainActivity、页面、ViewModel 和渲染器并排复制。应从两个源工程中选取经过验证的能力，在目标仓库建立一个唯一运行时：

- AI Orb V3 / L1–L4 Perimeter：唯一能量源和主视觉渲染。
- CameraX + Photo Picker + EXIF：唯一图片输入与归一化路径。
- YOLOX + TFLite + SlimSAM：真实端侧检测、分类、分割。
- MaskQualityGate + ContourGeometry：真实 Mask 质量门和闭合鱼体轮廓。
- FishContourGlowCanvas：作为轮廓绘制算法 / 视觉实现候选，动画进度改由统一 Orb Energy 状态驱动。
- 新增统一识别会话、照片几何快照、结果快照、能量回收 / Orb 解体 / 鱼种揭晓闭环。

**默认建议不迁移 Water World 完整生态子系统。** 它不是本次核心用户流程的必要能力，且历史子树约 982 MB；当前 Main 的 Task Tab 使用它而非完整 AI Orb V3 Task Perimeter 路径。若人工决定保留，必须作为独立产品范围变更评审。

## 2. 用户冻结的产品流程与因果合同

### 2.1 主流程

**首页 → 拍照 / 选择图片 → 识别 → 绘画鱼体边框 → AI Orb 能量回收 → AI Orb 解体 → 鱼种名称揭晓 → 结果展示。**

### 2.2 能量因果关系

AI Orb 是识别能量的唯一来源：

1. Orb 向照片释放能量。
2. 照片四周的外围水光由同一 Orb 能量发出。
3. 能量进入照片并参与真实鱼体识别。
4. 鱼体轮廓绘画光效仍属于同一 Orb 能量，不允许另建独立光源或无关联动画。
5. 鱼体绘画完成并通过真实稳定门后，能量从轮廓 / 照片回收到 Orb。
6. 能量回收完成后才允许 Orb 解体。
7. Orb 解体后揭晓同一 Recognition Session 的真实鱼种结果。

这条因果链必须由一个可测试的状态 / 事件合同驱动。不能仅用几个互不关联的动画计时器拼接出“看起来像”的流程。

## 3. 推荐目标架构（候选）

### 3.1 工程形态

| 层 | 推荐职责 | 来源能力 |
|---|---|---|
| Android App Shell | 唯一 MainActivity、Compose 页面、权限、导航、相机 / 相册入口 | 以 Fish 的 CameraX / Photo Picker 为候选 |
| Photo Input | EXIF 归一化、显示图 / 推理图、图片身份、Bitmap 生命周期 | Fish ExifPhotoLoader |
| Recognition Runtime | 检测、分类、分割、Mask 后处理、模型状态、资源关闭 | Fish RecognitionPipelineCoordinator 及 Runtime |
| Domain / Geometry | RecognitionSession、PhotoGeometry、Detection、Mask、Contour、ResultSnapshot | 两边能力重组为目标工程合同 |
| Orb Render Host | 唯一 GLES 3.0 Surface / EGL Context / AI Orb V3 | AIOrbCanvas + AIOrbScene |
| Orb Energy Controller | 统一发射、外围传播、鱼体描边、回收、解体和揭晓事件 | 复用 TaskEnergyController 的单调时钟 / 几何事件思想，补齐新阶段 |
| Result UI | 展示已确认的真实结果、未知 / 失败状态和重新识别入口 | Fish 结果策略 + 新结果交接合同 |
| Evidence / Tests | 模型校验、阶段记录、GPU / UI 截图、端到端测试 | 两个工程的必要诊断能力精简合并 |

**小 Demo 阶段建议只保留一个 Gradle `:app` 模块。** 先通过 Kotlin package / 层级划分职责，不为尚未出现的规模需求提前拆多个 Gradle Module。

### 3.2 唯一渲染路径

推荐评估并优先采用 AI Orb 的：

- `AIOrbCanvas`
- `AIOrbScene`
- `OrbSceneMode.TASK_PERIMETER_DEMO`
- `PhotoTextureRenderer`
- `TaskEnergyRibbonRenderer`
- `PerimeterWaterLightRenderer`

该路径在同一个 AIOrbScene 中复用 V3 Orb Core、Glass、Residents、Particles、Task Energy 和 L1–L4 Perimeter。

**不要把当前 MainActivity 的 `Tab2WaterWorldCanvas` 当作完整 Orb 路径。** 当前 Task Tab 实际挂载的是独立 WaterWorld Renderer / EGL Context；它不是 AIOrbScene 的完整 V3 Orb + Task Perimeter 场景。

#### 动态照片接入缺口

`PhotoTextureRenderer.uploadCustomPhotoBitmap(bitmap)` 已存在，但当前 AIOrbScene 的 Task 渲染调用仍使用内置 `fishing_photo.webp` 的 `drawPhoto(..., assetManager)` 路径；本次走查未发现从 CameraX / Photo Picker 将归一化用户图片贯通到 AIOrbScene 的完整入口。

因此迁移时必须新增受控的 GL Thread 图片上传 / 替换接口，并处理：
- EXIF 归一化后的 Bitmap / Texture 尺寸。
- 图片切换时旧纹理释放与新纹理上传。
- Session / photoGenerationId 与纹理身份绑定。
- 旋转、暂停、恢复和 GL Context 重建。
- 图片加载失败时的明确 UI 状态，不能静默回退到演示照片。

### 3.3 轮廓渲染候选

Fish 的 `MaskQualityGate`、`ContourGeometry`、`ContourStabilityTracker` 和 `FishContourGlowCanvas` 是可复用基础。

推荐先评估两种实现：

| 方案 | 做法 | 优点 | 风险 / 验证门 |
|---|---|---|---|
| A｜Compose Canvas 叠加（低迁移量候选） | 保留 FishContourGlowCanvas，移除其独立动画时钟，改为消费统一 OrbEnergyFrame；使用同一 PhotoGeometrySnapshot | 保留已验证 Path / PathMeasure / 绘制逻辑，改造量较小 | 必须先验证 GLSurfaceView 与 Compose Overlay 的层级、透明度、坐标和 PixelCopy；不能出现轮廓错位或被 GL Surface 遮挡 |
| B｜迁入 Orb GLES（统一渲染候选） | 保留 Fish 的 Mask / Contour 算法，将闭合轮廓采样点和 reveal progress 传给 Orb GLES Renderer | 同一 GL Scene、同一时钟、同一照片坐标，GPU 视觉统一 | 需要迁移轮廓 Mesh / Shader 和真实像素验收，改造量更大 |

**建议先以 A 进行最小可行集成验证；若 Overlay 的层级 / 坐标 / GPU 取证无法稳定通过，再由人工批准切换 B。** 不允许 A、B 两套描边同时播放。

## 4. 识别 Runtime 与结果合同

### 4.1 推荐模型链路

| 顺序 / 分支 | 模型 / 算法 | 输出 | 处理 |
|---|---|---|---|
| 1 | YOLOX-Nano ONNX | 鱼体检测框 / 置信度 | 作为 ROI 和后续分割 / 分类的输入 |
| 2A | TFLite 15 类分类器 | speciesKey、中文名、Top-K、置信度 / 状态 | DetectionReady 后独立异步启动 |
| 2B | SlimSAM-77 Q8 ONNX | 候选 Mask / IoU | 使用检测结果生成 Prompt，完成 Mask 后处理 |
| 3 | MaskQualityGate | 接受 / 拒绝候选 Mask | 检查覆盖率、跨度、像素、IoU、闭合等质量条件 |
| 4 | ContourGeometry | 闭合轮廓、路径点、几何身份 | 映射到统一照片坐标 |
| 5 | ContourStabilityTracker | 真实连续绘制稳定回执 | 当前源实现要求连续稳定 1 秒；必须纳入新时钟合同 |

分类与分割可以采用独立异步分支，但结果必须绑定同一 Session / Attempt / Photo Generation。API36 现有测试证明分类可以在 SlimSAM 预处理之前启动；这并不证明 CPU 内核在所有设备上同时并行运行，真实资源竞争必须在目标设备测量。

### 4.2 RecognitionSession（建议字段）

```text
RecognitionSession
  sessionId
  attemptId
  photoGenerationId
  photoSha256
  photoGeometryId
  modelBundleId
  modelBundleSha256
  startedAtElapsedRealtimeNanos
  detectorResult
  classifierResult
  segmentationResult
  maskQualityResult
  contourResult
  terminalStatus
```

字段名称为候选数据合同；最终结构须在人工批准后冻结。任何模型回调都必须先校验 sessionId / attemptId / photoGenerationId，旧图片或旧 Attempt 的回调不得更新当前 UI 或动画。

### 4.3 RecognitionResultSnapshot（不可变交接）

Orb / Glyph / Result UI 只能消费同一份不可变结果快照。建议至少包含：

- Session / Attempt / Photo Generation 身份。
- 原图 SHA、模型 ID / 版本 / SHA。
- 检测框、Mask Identity、Contour Identity。
- speciesKey、中文显示名、Top-K、置信度。
- SUCCESS / UNKNOWN / NO_FISH / MASK_REJECTED / MODEL_ERROR / TIMEOUT 等终态。
- 结果产生时间与消费确认。

不得把 UI 文案或模型 Top-1 原始输出直接当作最终已确认鱼种。分类策略必须尊重置信度、Top-1 / Top-2 Margin 和 UNKNOWN / CONFIRM 规则。

## 5. Orb Energy 状态与事件合同（候选）

### 5.1 建议阶段

```text
IDLE
  → PHOTO_READY
  → ORB_RELEASE
  → PHOTO_PERIMETER_PROPAGATION
  → RECOGNITION_RUNNING
  → CONTOUR_DRAWING
  → CONTOUR_STABLE
  → ENERGY_RETURN
  → ORB_DISSOLVE
  → SPECIES_REVEAL
  → RESULT_SETTLE
```

失败路径至少包含：

```text
NO_FISH / DETECTION_FAILED / MASK_REJECTED /
CLASSIFIER_UNKNOWN / MODEL_ERROR / TIMEOUT / CANCELLED
```

以上是目标状态候选，不是现有源码已实现的状态机。

### 5.2 能量身份

建议所有发射、外围水光、鱼体描边和回收事件携带同一个：

- `energyId`
- `sessionId`
- `photoGenerationId`
- `contourIdentity`（轮廓阶段之后）
- `progress`
- `sourceAnchor` / `targetAnchor`

外围 L1–L4 和鱼体描边必须消费同一 OrbEnergyFrame / 进度源。不能由两个 renderer 各自启动独立动画。

### 5.3 关键门控

1. Photo Ready：图片已稳定呈现、身份和几何快照已冻结。
2. Recognition Ready：模型会话已就绪；未就绪不能伪造推理完成。
3. Contour Draw：仅对 MaskQualityGate 接受的真实闭合轮廓绘画。
4. Contour Stable：必须收到真实绘制回执，连续稳定达到合同要求。
5. Energy Return：只允许回收本 Session 已发出的能量；轮廓未稳定不得回收完成。
6. Orb Dissolve：必须在 Energy Return Complete 后触发。
7. Species Reveal：必须消费本 Session 的终态 RecognitionResultSnapshot；不能依赖固定中文、随机标签或演示数据。
8. Result Settle：确认结果页消费同一 Snapshot，避免动画和结果页身份不一致。

若分类为 UNKNOWN 或 Mask 不可信，必须走明确的未知 / 失败结果，不得为了完成视觉流程而伪造鱼体边框或鱼种名称。

## 6. 时间与性能合同冲突

源代码目前有三套独立时间依据：

| 来源 | 当前值 | 含义 |
|---|---:|---|
| AI Orb 视觉总合同 | 13 stages / 6,000 ms | 视觉流程设计时间 |
| AI Orb 模型等待上限 | 60,000 ms | 异步识别最大等待合同 |
| AI Orb TaskEnergyController | KF06 检查点 7,200 ms | 当前 6KF 实现检查点 |
| Fish AnimationTimelineState | 2,600 ms | 轮廓 / 初始视觉动画窗口 |
| Fish ContourStabilityTracker | 1,000 ms | 真实绘制回执的连续稳定门 |

这些值不能直接相加，也不能通过缩短稳定门或提前揭晓来强行对齐。

**建议时间原则：**
- 只使用一个 Monotonic RecognitionSession Clock，视觉起点绑定照片稳定呈现事件。
- 模型等待上限独立于视觉目标时长；视觉动画到达等待态时只能继续呈现真实处理中状态。
- Mask / Contour / Classifier 由真实完成事件驱动，不由固定延时推断完成。
- Orb Return / Dissolve / Reveal 由数据和能量事件门控。
- 6,000 ms、7,200 ms、2,600 ms 和 1,000 ms 的最终取舍必须由人工冻结，不在本提案中擅自改写。

## 7. 模型、资源与运行时预算

### 7.1 Fish 模型包

| 资源 | 文件大小（Git Tree） | Runtime |
|---|---:|---|
| YOLOX-Nano ONNX | 3,753,998 bytes | ONNX Runtime，CPU 默认 |
| Fish Classifier v0.2 TFLite | 6,244,908 bytes | TensorFlow Lite，CPU 1 thread |
| SlimSAM Vision Encoder Q8 | 8,882,165 bytes | ONNX Runtime CPU |
| SlimSAM Prompt / Mask Decoder Q8 | 4,903,810 bytes | ONNX Runtime CPU |
| **合计** | **23,784,881 bytes** | 端侧本地推理 |

SlimSAM Encoder 两路 `[1,256,64,64]` FP32 Embedding 各约 4 MiB，合计约 8 MiB；这还未包含输入 Bitmap、ONNX Session、临时 Tensor 和后处理缓存。

SlimSAM Manifest 中两个 ONNX 的 `size_bytes` 与当前 Git Tree 实际文件大小合计相差 2,399 bytes；代码与 CI 有 SHA-256 校验，但迁移前必须统一 Manifest 的 size 元数据，不能只复制旧 Manifest。

### 7.2 AI Orb 核心资源

- Orb V3：32 张 256×256 WebP 空间 Z-slice；不是 32 帧动画。
- 以 RGBA8 估算，完整 256×256×32 3D Texture 理论显存约 8 MiB，尚未包含玻璃、Refraction、Bloom、FBO 和其他 GPU 资源。
- AI Orb Main Assets：40 个文件，3,326,618 bytes。
- AI Orb Main Resources：21 个文件，2,910,004 bytes。
- Fish Main Assets：18 个文件，23,817,929 bytes。
- Fish Main Resources：22 个文件，934,773 bytes，其中包含 Cinzel / Plus Jakarta Sans 两个字体文件。

WaterWorld V2.1 子树约 982 MB、资产 ZIP 约 65.4 MB；Fish CI Diagnostics / Evidence ZIP 各约 1.48 GB。它们均不应进入目标 APK。

### 7.3 分类模型精度边界

Fish Classifier v0.2 的离线测试集为 794 张：
- Top-1 Accuracy：81.2343%
- Top-3 Accuracy：94.5844%
- Macro-F1：81.2986%

这些是随仓库模型 Metrics 文件记录的离线测试集指标，不等于真实钓鱼场景的实际准确率。

当前 API36 四图分类测试中，4 张图均完成 YOLOX 检测和 TFLite 推理，但终态为 3 张 SUCCESS、1 张 UNKNOWN。该证据说明未知结果分支必须保留，不能承诺每张图片都会揭晓具体鱼种。

### 7.4 许可证与来源门

- SlimSAM 清单声明 Apache-2.0。
- YOLOX 模型、TFLite 分类模型、Orb 材质 / 背景以及两个字体的再分发许可仍需补齐来源证据。
- 未确认许可的资产可以保留在审计清单，但不得进入对外正式 Release。

## 8. Android 构建基线与兼容性

两个源工程的基础构建版本接近：

| 项目 | 两个源工程 |
|---|---|
| Android Gradle Plugin | 9.1.1 |
| Gradle Wrapper | 9.3.1 |
| Kotlin | 2.4.21 |
| compileSdk | Android 36 minor API 1 |
| minSdk | 24 |
| targetSdk | 36 |
| Java source / target compatibility | 11 |
| CI JDK | 21 |

主要依赖差异：
- Fish：CameraX 1.5.0、ONNX Runtime Android 1.31.1、TensorFlow Lite 2.16.1、ExifInterface 1.4.0。
- AI Orb：Compose / GLES 渲染依赖；CameraX 依赖在当前 app Gradle 中未启用。
- 两者都使用 `namespace = com.example`，但 applicationId 不同。目标工程必须确定唯一的新 Namespace / applicationId，不能直接复制两个 MainActivity。

版本接近只能降低构建迁移风险，不能代替目标仓库的依赖解析、JNI / ABI、资源打包和 APK 构建验证。AI Orb 当前 Main 的自定义 `prepareTab2PerimeterAssets` 任务仍有 sha256() 方法解析失败，必须在选用该资源链之前修复并通过 Exact-HEAD CI。

## 9. 推荐融合实施顺序

| 阶段 | 目标 | 主要交付 | 完成门 |
|---|---|---|---|
| F0 人工架构批准 | 冻结 Namespace、渲染路径、UI / GL 边界、模型范围、时钟和目标设备 | 更新 PROJECT / DESIGN / TECHNICAL / TEST_PLAN | 所有 P0 决策有明确批准 |
| F1 工程壳 | 建立唯一 App / Manifest / Compose Shell / CameraX / Photo Picker / CI | 可安装空壳 APK | 构建、启动、拍照 / 选图通过 |
| F2 Orb 渲染 | 迁移 Orb V3、唯一 GL Host、照片纹理、L1–L4 | 动态照片 + Orb + 外围水光 | GLES Shader / 纹理 / GPU 关键帧通过 |
| F3 AI Runtime | 迁移并校验 YOLOX、TFLite、SlimSAM | 本地真实推理与模型 SHA 清单 | 四图回归、API36 模型测试通过 |
| F4 Mask / Contour | 迁移 Mask Quality / Geometry / 闭合 / 稳定回执 | 真实鱼体边框绘画 | 坐标一致、闭合、1 秒稳定门通过 |
| F5 Energy / Reveal | 统一 Orb Energy 状态机、回收、解体、Glyph、Result Snapshot | 完整用户流程 | 事件顺序 / 身份 / 视觉验收通过 |
| F6 最终验收 | 目标 API36 与真实设备全流程、性能、APK | Release APK、SHA256、Evidence | 所有必需验收项有 PASS 或明确 BLOCKED |

不建议把 F2 / F3 / F4 一次性大规模复制进仓库。每阶段只迁移已批准的能力，先构建和测试，再继续下一阶段。

## 10. 最低验收清单

### 产品与输入
- [ ] 首页、拍照、选择图片可用。
- [ ] EXIF 方向、旋转、缩放、裁剪和图片身份正确。
- [ ] 图片切换时取消旧任务、释放旧 Bitmap / Texture。

### 端侧 AI
- [ ] YOLOX、TFLite、SlimSAM 模型 SHA 和 Tensor Contract 校验通过。
- [ ] 真实图片完成检测、分类和分割；UNKNOWN / NO_FISH / ERROR 分支正确。
- [ ] 旧 Session / Attempt 的回调不能覆盖当前图片结果。
- [ ] Native Session 关闭与正在执行的推理无竞争。

### Mask / Contour
- [ ] Mask Quality Gate 拒绝碎片、低覆盖率和不闭合轮廓。
- [ ] 轮廓坐标与 EXIF 归一化图片、照片显示框、GL UV 一致。
- [ ] 绘画进度来自 Orb Energy Snapshot。
- [ ] 稳定门基于真实绘制回执，而不是定时器猜测。

### Orb / Energy
- [ ] Orb V3 为唯一能量源。
- [ ] 外围水光与鱼体轮廓绘画使用同一 Energy ID / Session ID。
- [ ] Energy Return 必须发生在 Contour Stable 之后。
- [ ] Orb Dissolve 必须发生在 Energy Return Complete 之后。
- [ ] Species Reveal 必须绑定真实 RecognitionResultSnapshot。
- [ ] 全流程只有一个单调时钟；暂停、恢复、切图、重试行为可验证。

### 交付
- [ ] Exact-HEAD CI PASS。
- [ ] API36 Instrumentation PASS。
- [ ] 目标真机全流程验收。
- [ ] APK、Commit SHA、文件大小、SHA256、测试结果和关键证据齐全。
- [ ] 所有生产模型和素材许可可追溯。

## 11. 需要人工明确批准的决策

| ID | 决策问题 | 推荐候选 | 状态 |
|---|---|---|---|
| D01 | 新 Namespace / applicationId | 采用目标仓库专属的新包名 | 待批准 |
| D02 | 主 Orb 渲染路径 | AIOrbScene V3 + TASK_PERIMETER_DEMO | 推荐，待批准 |
| D03 | 是否迁移 WaterWorld | 默认不迁移完整生态子系统 | 推荐，待批准 |
| D04 | UI / Renderer 边界 | Compose Shell + 单一 GLES 主场景 | 推荐，待批准 |
| D05 | 鱼体轮廓渲染 | 先验证 Compose Canvas Overlay；失败再评估 GLES | 推荐，待批准 |
| D06 | AI 模型组合 | YOLOX + TFLite 15 类 + SlimSAM Q8 | 推荐，待批准 |
| D07 | 鱼种范围 | 15 类 + UNKNOWN / NO_FISH | 待批准 |
| D08 | 时间合同 | 单调时钟 + 真实事件门控；明确 6s / 7.2s / 2.6s / 1s 的最终取舍 | 待批准 |
| D09 | 目标设备 | API36 Emulator + 指定真实 Android 设备 | 待确认 |
| D10 | 模型 / 视觉资产许可 | 补齐可再分发来源证据 | 发布前必须完成 |

## 12. 架构批准前禁止开始的工作

- 不复制两个完整工程。
- 不创建多个并行 MainActivity / GL Renderer。
- 不迁移完整 WaterWorld 资产包。
- 不把 Fish 独立 AGSL WaterOverlay 当作第二个能量源。
- 不让轮廓、外围水光、Orb Return 各自运行独立计时器。
- 不更改模型结构、阈值、线程或推理 Provider 来掩盖性能问题。
- 不用固定鱼种名、静态 Mask、假轮廓或延时动画冒充真实推理。
- 不把未解决许可的模型 / 字体 / 视觉资源纳入正式发布。

**结论：审计已经足以进入人工架构评审，但还没有获得开始代码整合的授权。请先批准或调整第 11 节的决策项，再将本提案转成目标工程实施合同。**
