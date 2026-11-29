# 技术方案

> 本文件从属于 [项目总规范 V1.2](PROJECT_RULES.md)。所有技术任务必须遵守 GitHub Only / Main Only 规则。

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
| 轮廓绘画 | 复用真实 Mask / Contour；先验证 Compose Canvas Overlay，若失败提交 GLES 方案复审 |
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
- Result 使用同一不可变 RecognitionResultSnapshot（图片、模型、检测、Mask/Contour、类别和终态身份）。字段详细类型、视觉时长、等待上限、失败页面与性能阈值需在相应实现前冻结。

### 2.4 前置风险和实施门

AI Orb 源 Main 的资源任务 sha256() 失败及离线视觉 Gate 失败尚未解决；迁移需恢复可重复构建与真实 GPU 证据，不把旧 Demo 的 PASS 当目标 PASS。动态用户图片进入 AIOrbScene 的桥接必须实现。Fish 源 API36 验证主要是 YOLOX/TFLite，SlimSAM 四图真实回归在 CI 主机；目标项目须新增完整设备链路验收。资产许可未确认时不得迁移未经授权资产或对外发布。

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

## 8. 技术变更

改变模型、Runtime、输入输出格式、推理策略或模块边界时：
1. 建立或更新 GitHub Issue。
2. 涉及产品或架构方向时，先取得人工明确批准。
3. 更新本文件中受影响的技术合同。
4. 明确兼容性和回归测试范围。
5. 将技术合同和实现直接提交到 `main`，记录 Commit SHA；后续开发以 `main` 最新版本为准。
