# 技术方案

> 本文件从属于 [项目总规范 V1.3](PROJECT_RULES.md)。所有技术任务必须遵守 GitHub Only / Main Only 规则。
>
> **详细实施架构合同：** [Yujian_FishIdf_Demo｜26KF 全流程识别架构与业务流程设计 V1.0](architecture/YUJIAN_26KF_RECOGNITION_ARCHITECTURE_V1_0.md)。目录、迁移映射、三模型流程、数据合同和 F1–F6 依赖以该合同为准；本文件保留高层技术摘要。
>
> **Hosted API36 环境合同：** [Hosted Android Environment Contract V1.0](HOSTED_ANDROID_ENVIRONMENT_CONTRACT_V1_0.md)。该合同冻结 Hosted Runner、F1 构建工具链、KVM 预检、API36 Emulator profile 与环境证据格式。
> **F1 V1.3 Instrumentation 合同：** [F1 API36 Test Harness Reliability Closure V1.3](F1_V1_3_TEST_HARNESS_CLOSURE.md)。该合同定义测试私有证据存储、业务断言与证据 Gate 解耦、真实 Recent Apps 恢复和测试结果分类。

## 1. 设计原则

本项目是小型 Demo，采用满足当前目标的最小架构：

- 优先保证核心流程真实可运行。
- 模块按职责划分，不为未来假设提前拆分复杂服务或工程模块。
- AI 推理、后处理、业务状态和 UI 之间保持清晰边界。
- 模型、输入输出和运行环境必须可追溯。
- 任何性能优化都必须有测量依据，不以猜测调整线程或模型参数。

## 2. 正式融合架构 V1

**状态：ARCHITECTURE_DIRECTION_APPROVED。** 人工于 2026-11-29 确认双源审计推荐方向，决策记录见 [Issue #3](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/3)。本节是现行技术合同；历史 [融合提案](audit/FUSION_PROPOSAL.md) 仅保留审计依据。具体未决项不得推定为已批准。

| 项目 | 已批准方向 / 待冻结项 |
|---|---|
| 客户端与工程 | Android 原生，独立仓库，一个 App、一个 `:app` Gradle 模块 |
| UI | Jetpack Compose，唯一 MainActivity，CameraX + Photo Picker 输入候选复用 |
| Orb 主渲染 | AIOrbScene V3 + TASK_PERIMETER_DEMO，单一主 GLES 3.0 Host |
| WaterWorld | 不迁移完整生态子系统及其历史资产 |
| AI Runtime | 复用 Fish 的 ONNX Runtime 与 TFLite 本地推理 |
| 模型组合 | YOLOX + MODEL_CROP_M1_v0.2（15 类）+ SlimSAM-77 Uniform Q8 |
| 轮廓绘画 | 直接复用 FishContourGlowCanvas 与真实 Mask/闭合 Contour；仅适配统一坐标、照片身份和 Orb Energy 快照；改变 renderer 或视觉效果须先获人工批准 |
| 业务状态 | 唯一 RecognitionSession / Attempt / PhotoGeneration；不可变 RecognitionResultSnapshot |
| 坐标 | 唯一 EXIF 归一化图片身份与 PhotoGeometrySnapshot；显式原图、推理图、裁剪、屏幕、GL UV 变换 |
| 能量与时钟 | 唯一 Orb Energy Controller、同一能量身份、单调会话时钟；真实事件门控 |
| 构建版本 | 两源共同基线 Gradle 9.3.1 / AGP 9.1.1 / Kotlin 2.4.21；F1 冻结：JDK21、compileSdk 36.1、minSdk24、targetSdk36 |
| Namespace / applicationId | F1：`com.yujian.fishidf.demo`（两者相同） |
| 目标设备与性能 | F1：Hosted ubuntu-24.04 / API36 x86_64 KVM；人工目标真机 HUAWEI CMS-AL20 / Android 16；性能预算仍待后续冻结 |
| 网络 | 核心推理全离线；不引入云端识别替代方案 |

### 2.1 锁定只读来源

- AI-Orb-Demo: `620d0e9acf8f9d85184294d15de1e9fb232e4419`
- Fish-Mask-Gold-Contour-Lab-Demo: `d838a8a716c221ca01a76fcd7d44d101c7d4b893`
- [资源清单与模型 SHA256](audit/SOURCE_ASSET_INVENTORY.md)；迁移时按真实二进制重新校验 SHA、大小、Tensor 合同与来源。SlimSAM Manifest 大小差异不得通过直接重写预期 hash 掩盖。
- 不复制完整旧工程、旧 Activity、旧 ViewModel、测试归档、完整 WaterWorld、第二套外围水光或历史 APK。源仓库只读，不建跨仓库构建/运行依赖。

### 2.2 唯一运行时与数据边界

Input 负责图片解码、EXIF、显示/工作图和生命周期；Recognition Runtime 负责真实检测，DetectionReady 后异步编排分类和分割；Domain 负责 MaskQualityGate、真实闭合 Contour、身份校验和终态结果；Orb 渲染消费统一快照，不能自行决定业务成功；Compose 负责输入与展示。

每次任务绑定 sessionId / attemptId / photoGenerationId / photoSha256。几何快照具有版本与图片身份；旧回调、旧纹理或旧 Mask 不得进入当前任务。Bitmap、Texture、Native Session 采用明确所有权、取消及等待 native operation 完成后释放。模型独立就绪，分类不必等待 SlimSAM 完成；异步编排不等于无条件并行占用 CPU，线程和内存策略需实测后批准。

### 2.3 能量与结果合同

照片首次稳定呈现作为会话视觉起点；逻辑顺序：
`PHOTO_READY → ORB_RELEASE → PHOTO_PERIMETER → INTERNAL_RECOGNITION → CONTOUR_DRAWING → CONTOUR_STABLE → ENERGY_RETURN → ORB_DISSOLVE → SPECIES_REVEAL → RESULT`。

- 真实 PhotoGeometry 与 Orb Anchor 有效才开始依赖几何的光效，禁止循环等待导致首帧死锁。
- 外围 L1–L4、真实鱼体轮廓绘画、能量回流消费同一 session / energy / geometry 身份和快照；Resident 不等于 Task Energy。
- 仅绘制可信、闭合的真实 Mask 轮廓。源 Fish 连续稳定 1 秒门保留为迁移基线，必须使用实际绘制回执，不允许以定时器假造；最终时间表仍待冻结。
- 轮廓稳定后才能完成回收；回收结束才解体；揭晓必须消费当前会话真实分类终态，不提前显示固定标签。UNKNOWN / CONFIRM / NO_FISH / MASK_REJECTED / TIMEOUT / CANCELLED 等分支明确，不伪造成功。
- Result 使用同一不可变 RecognitionResultSnapshot；13 个顶层视觉 Stage 标称 6,000ms，照片稳定第一帧为唯一时钟起点，模型等待上限 60,000ms；字段、事件、结果路线和 Handoff ACK 详见 [V1.0 架构合同](architecture/YUJIAN_26KF_RECOGNITION_ARCHITECTURE_V1_0.md)。性能预算仍须通过目标设备实测后另行批准。

### 2.4 前置风险和实施门

AI Orb 源 Main 的资源任务 sha256() 失败及离线视觉 Gate 失败尚未解决；迁移需恢复可重复构建与真实 GPU 证据，不把旧 Demo 的 PASS 当目标 PASS。动态用户图片进入 AIOrbScene 的桥接必须实现。Fish 源 API36 验证主要是 YOLOX/TFLite，SlimSAM 四图真实回归在 CI 主机；目标项目须新增完整设备链路验收。资产许可未确认时不得迁移未经授权资产或对外发布。

## 2.5 已实现视觉效果复用合同（人工冻结 2026-11-29）

本项目不重新设计或从零重写 AI Orb 和鱼体金色轮廓绘制效果。以两个只读源仓库的已实现效果为唯一技术复用来源，并以 [唯一高保真视觉基准](DESIGN.md#21-唯一高保真视觉基准人工冻结-2026-11-29) 验收目标融合后的实际呈现。

| 能力 | 复用来源与锁定基线 | 必须复用的既有实现 | 目标工程适配边界 |
|---|---|---|---|
| AI Orb 与照片外围水光 | [AI-Orb-Demo](https://github.com/pan277942135/AI-Orb-Demo)，`620d0e9acf8f9d85184294d15de1e9fb232e4419` | `AIOrbScene V3 / TASK_PERIMETER_DEMO`、Orb V3 内核、既有光学/材质、Task Energy 与 L1–L4 照片外围水光 | 迁移并适配到目标工程单一 GLES Host；接入真实用户 Bitmap、PhotoGeometry、Orb Anchor 和统一 Session/Energy 状态。不得改用完整 WaterWorld Tab2 作为替代，不得再造第二套 Orb 或外围渲染器 |
| 鱼体 Mask 与金色轮廓绘制 | [Fish-Mask-Gold-Contour-Lab-Demo](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo)，`d838a8a716c221ca01a76fcd7d44d101c7d4b893` | 真实 Mask 后处理/质量门、闭合 Contour、`FishContourGlowCanvas` 及其实际金色绘制效果 | 适配目标工程统一照片坐标和 Orb Energy 快照；保留真实 Mask、闭合质量门、绘制回执与现有效果。不得用静态描边、固定框、伪造 Mask 或全新同类 renderer 替代 |

### 复用边界

1. “复用效果”指复用真实源码、算法、渲染组件、必要资源和可验证运行行为，不是复制截图、录屏、预渲染视频或静态合成图片。
2. 可以进行包名、接口、线程、生命周期、坐标和状态桥接所必需的适配；不得借适配名义改变 Orb 内核造型、光学表现、外围水光效果或鱼体金色绘制风格。
3. AI Orb 与鱼体绘制必须消费同一用户照片身份和统一几何快照；轮廓绘制必须来自真实 Mask/Contour。
4. Orb 能量回收、Orb 解体、鱼种名称揭晓的完整运行时闭环，在既有源代码审计中未被证明已经完整实现。目标工程需要新增统一状态/事件编排，但复用已有视觉效果；不得把新集成状态误称为源 Demo 已有功能。
5. 源仓库后续 Main 更新不会自动改变上述锁定基线。任何更新、替换 renderer 或视觉偏离必须先经人工批准。
6. 迁移前核验源码路径、资源 SHA、依赖、许可证/再分发权和构建兼容性。未确认许可的资产不得纳入对外发布 APK。


## 3. 决策与职责边界

- 人工批准产品、架构、模块边界、模型和 Runtime 选型。
- ChatGPT 负责总体规划、方案设计、只读代码审计、Codex Work 指令生成及测试结果审视。
- Codex 唯一负责工程实施、基础/自动化测试、模拟器测试、Main 代码提交、APK 构建与证据记录。
- 人工负责下载 APK、真机验证、反馈与最终验收。
- AI 可以提供架构候选方案及其代价，但未获人工批准前不得开始依赖该方案的整合实现。
- 目标工程必须独立维护于本仓库，不得在运行时依赖两个源仓库。

## 4. 最小逻辑分层

在具体平台确定后映射到实际代码结构：

1. **Input**：接收图片或其他识别输入，完成必要的格式和尺寸规范化。
2. **Inference**：加载模型并执行真实推理。
3. **Post-processing**：将原始模型输出转换为业务可用结果。
4. **Domain Result**：定义稳定、可序列化的识别结果和错误类型。
5. **Presentation**：展示输入状态、识别过程、结果和失败反馈。

不得让 UI 直接依赖模型内部张量、Runtime Session 或模型专有数据结构。

## 5. 最小数据合同

具体字段由模型和产品需求确定，以下仅定义边界：

### RecognitionInput

- 输入图片或可访问的图片句柄
- 图片宽高、格式和方向信息
- 本次识别请求的唯一标识

### RecognitionResult

- 请求标识
- 是否成功
- 识别类别及其置信度（若模型支持）
- 可选检测框、Mask 或轮廓（仅在项目范围包含时）
- 推理耗时
- 模型版本
- 可诊断的错误码与信息

实际字段、单位、坐标系和空值语义必须在实现前冻结，禁止各模块自行解释。

## 6. AI 模型与资产管理

每个接入模型至少记录：

- 模型名称、版本和来源
- 文件路径与 SHA256
- 输入尺寸、色彩通道、归一化和方向约定
- 输出张量形状、数据类型及解码方式
- Runtime 及版本
- 测试样本集版本
- 准确率或其他适用评估结果
- 目标设备推理耗时和内存数据

模型文件应纳入仓库或明确记录可复现的获取方式；不得只记录文件名而没有完整性校验。

## 7. 错误与资源管理

至少区分：
- 输入无效
- 模型加载失败
- 推理失败或超时
- 输出解析失败
- 结果不可信或无有效识别
- 资源不足或设备不兼容

模型资源应有明确的创建、复用和释放策略。不得通过吞掉异常或返回伪造成功结果掩盖问题。

## 7.1 F1 Instrumentation 证据和生命周期

- UI 截图与 Window Hierarchy 写入 AndroidTest APK 的私有缓存；Host 通过 `run-as com.yujian.fishidf.demo.test` 导出。不得依赖未验证的共享外部存储路径或增加宽泛存储权限。
- Evidence 写入、设备端读取校验、ADB 导出和 Host SHA256 校验分别记录。Evidence 失败不得中断 Photo Picker、CameraX、EXIF 或权限业务断言；最终验收由独立 Evidence Gate 决定。
- Activity 重建通过 ActivityScenario；后台恢复必须真实执行 Home → Recent Apps → 选择已有任务 → MainActivity RESUMED。禁止从后台进程直接 `startActivity` 伪造返回。
- Owned capture 临时文件由交付它的加载任务负责清理。取消通知和 Job 完成回调是不同时间点，测试必须等待有界时间确认文件消失，再判断生产生命周期实现是否有缺陷。
- API36 报告分别记录 `TEST_FAIL`、`TEST_HARNESS_FAIL`、`EVIDENCE_FAIL` 和 `DELIVERY_BLOCKED`；证据不全时总体不能 PASS。

## 8. 技术变更

改变模型、Runtime、输入输出格式、推理策略或模块边界时：
1. 建立或更新 GitHub Issue。
2. 涉及产品或架构方向时，先取得人工明确批准。
3. 更新本文件中受影响的技术合同。
4. 明确兼容性和回归测试范围。
5. 将技术合同和实现直接提交到 `main`，记录 Commit SHA；后续开发以 `main` 最新版本为准。
