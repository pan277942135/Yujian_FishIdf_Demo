# 双源 Demo 代码与架构走查报告

> 审计性质：只读代码审计与融合可行性分析。未修改两个源仓库，未向目标仓库迁移生产代码，未开始工程整合。

## 1. 审计结论

**结论：两个源 Demo 在能力上互补，具备整合基础；但当前不能直接复制或直接合并。必须先由人工确认目标渲染架构、全局状态机、时间合同和资源范围。**

- AI-Orb-Demo 提供高复杂度的 Android OpenGL ES 3.0 Orb / 水光渲染、外围能量、材质和视觉资产；它不提供真实鱼类 AI 推理。
- Fish-Mask-Gold-Contour-Lab-Demo 提供 Android 原生图片采集、端侧 YOLOX + SlimSAM + TFLite、Mask 质量门、闭合轮廓、金色绘画和鱼种揭晓；它不提供 AI Orb 能量系统。
- 两者都有独立的 MainActivity、Compose 页面、Android 应用配置和图片处理路径；直接复制会造成入口、命名空间、资源、状态和渲染冲突。
- AI Orb 当前 Main 的 Tab 2 实际运行路径与仓库中另一条共享 V3 Orb 的 TASK_PERIMETER_DEMO 路径不一致；必须先选定要复用的渲染路径。
- AI Orb 源代码存在 P2 回收 / 解体 / 鱼种揭晓设计合同，但当前运行时没有完整对应状态闭环。
- Fish 的真实模型链路和轮廓绘画已有较多可复用实现，但当前 API36 Instrumentation 只验证部分模型链路；完整融合后仍需新增端到端验收。

## 2. 审计基线与范围

| 项目 | 仓库 | 锁定 Main HEAD |
| --- | --- | --- |
| AI Orb | [pan277942135/AI-Orb-Demo](https://github.com/pan277942135/AI-Orb-Demo) | 620d0e9acf8f9d85184294d15de1e9fb232e4419 |
| Fish Mask | [18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo) | d838a8a716c221ca01a76fcd7d44d101c7d4b893 |
| 目标工程 | [pan277942135/Yujian_FishIdf_Demo](https://github.com/pan277942135/Yujian_FishIdf_Demo) | 本报告提交前的 main 文档基线 |

审计依据：
- GitHub Main 分支、递归文件树、Gradle 配置、Manifest、Kotlin 源码、模型清单和资源 Manifest。
- 两个源仓库当前 Main 对应的 GitHub Actions 运行记录。
- Fish Mask 当前 Exact-HEAD JUnit XML 和 API36 Instrumentation 日志。
- AI Orb 当前 V3.2 离线视觉 Gate 和 Gradle 构建失败日志。

**边界说明：** 结论只对上述两个锁定 SHA 成立。源仓库后续更新不得自动替换本次审计基线。历史归档、ZIP、APK 和 QA 图片不视为生产运行代码或生产资源。

## 3. 工程规模与结构

| 项目 | AI Orb | Fish Mask |
| --- | ---: | ---: |
| Git Tree 条目 | 1,261 | 169 |
| 文件 Blob | 1,093 | 117 |
| Android 生产 Kotlin 文件 | 86 | 33 |
| Kotlin 测试文件 | 37 | 17 |
| Python 工具脚本 | 69 | 未发现同规模工具集 |
| Android 主 Assets | 40 个，约 3.33 MB | 18 个，约 23.8 MB |
| Android 主 Resources | 21 个，2,910,004 bytes（约 2.91 MB） | 22 个，934,773 bytes（约 0.93 MB） |
| APK / ZIP 历史归档 | 17 APK、14 ZIP | 未发现同类归档堆积 |

AI Orb 的 1,261 项文件树中包含大量历史发布、视觉证据、测试截图、APK 和 ZIP；其中 Water World V2.1 子树有 713 个文件、约 982 MB。不能把整个仓库或 releases 目录复制到目标工程。

Fish Mask 的代码规模更小，模型和测试资源相对集中；其 Android Resources 共 22 个文件、934,773 bytes，其中包括 `cinzel.ttf` 与 `plus_jakarta_sans.ttf` 两个字体。字体许可也必须在对外发布前确认。其诊断系统和 CI 证据归档仍然较大，不能把生成的诊断 ZIP 当作应用运行资源。

### 3.1 构建基线

| 配置 | AI Orb | Fish Mask |
|---|---|---|
| Gradle Wrapper | 9.3.1 | 9.3.1 |
| Android Gradle Plugin | 9.1.1 | 9.1.1 |
| Kotlin | 2.4.21 | 2.4.21 |
| compileSdk | Android 36 minor API 1 | Android 36 minor API 1 |
| minSdk / targetSdk | 24 / 36 | 24 / 36 |
| Java source / target | 11 / 11 | 11 / 11 |
| CI JDK | 21 | 21 |
| namespace | `com.example` | `com.example` |
| applicationId | `com.aistudio.aiorbdemo.vxkrmq` | `com.yujian.fishmasklab` |

两者只有一个 `:app` Gradle Module。Fish 额外启用 CameraX 1.5.0、ONNX Runtime Android 1.31.1、TensorFlow Lite 2.16.1、ExifInterface 1.4.0；AI Orb 的 CameraX 依赖在当前 app Gradle 文件中未启用。

## 4. AI-Orb-Demo 代码走查

### 4.1 当前页面入口与实际运行路径

关键源码：
- [MainActivity](https://github.com/pan277942135/AI-Orb-Demo/blob/620d0e9acf8f9d85184294d15de1e9fb232e4419/app/src/main/java/com/example/MainActivity.kt)
- [AIOrbCanvas](https://github.com/pan277942135/AI-Orb-Demo/blob/620d0e9acf8f9d85184294d15de1e9fb232e4419/app/src/main/java/com/example/orb/ui/AIOrbCanvas.kt)
- [Tab2WaterWorldCanvas](https://github.com/pan277942135/AI-Orb-Demo/blob/620d0e9acf8f9d85184294d15de1e9fb232e4419/app/src/main/java/com/example/orb/ui/Tab2WaterWorldCanvas.kt)
- [TaskRecognitionDemoScreen](https://github.com/pan277942135/AI-Orb-Demo/blob/620d0e9acf8f9d85184294d15de1e9fb232e4419/app/src/main/java/com/example/orb/ui/TaskRecognitionDemoScreen.kt)

当前 MainActivity 使用多个 Tab：
- Orb Tab：AIOrbCanvas / AIOrbScene，负责完整 V3 Orb。
- Task / Photo Tab：Tab2WaterWorldCanvas / Tab2WaterWorldSceneRenderer，负责照片、外围水光和 Water World 球体。
- Water World Preview：独立预览入口。

Task 页面支持系统 Photo Picker / 图片 URI 选择；没有发现 CameraX 拍照链路或相机权限。TaskRecognitionDemoScreen 中的“正在识别鱼种”等文案属于演示界面状态，不代表已经执行真实分类、检测或分割。

`PhotoTextureRenderer.uploadCustomPhotoBitmap(bitmap)` 已有自定义 Bitmap 上传方法，但当前 `AIOrbScene` Task 渲染路径仍调用基于内置 `fishing_photo.webp` 的 `drawPhoto(..., assetManager)`；没有发现从当前 MainActivity 的 Photo Picker / CameraX 贯通到 AIOrbScene 的完整图片上传桥接。此处是融合时的实际集成缺口。

### 4.2 Orb 与渲染系统

主要代码：
- AIOrbScene
- AIOrbMotionController
- AIOrbCore / OrbFluidVolumeRenderer
- OrbVolumeTexture3D / OrbWebpAssetLoader
- AIOrbEnergyHighlights / AIOrbOrbitRibbons / AIOrbParticles
- CrystalLensGeometry / ReferenceMeniscusProfile
- CoreFluidShaders / RibbonOpticsShaders

Orb V3 的核心资产是 32 张 256×256 WebP 空间 Z-slice，上传为 GLES 3.0 三维纹理；它们是空间切片，不是 32 帧动画。Orb 的玻璃、折射、内部流体、能量高光、Resident 和粒子由独立渲染模块构成。

仓库存在一条共享 AIOrbScene 的 TASK_PERIMETER_DEMO 路径，可以在同一场景内绘制完整 Orb、照片、Task Energy 和外围水光。但当前 MainActivity 的 Task Tab 实际进入 Tab2WaterWorldCanvas，而不是持续显示该共享 Orb 场景。这是必须人工选择的路径冲突。

### 4.3 图片外围水光与 Task Energy

关键代码：
- [TaskEnergyController](https://github.com/pan277942135/AI-Orb-Demo/blob/620d0e9acf8f9d85184294d15de1e9fb232e4419/app/src/main/java/com/example/orb/task/TaskEnergyController.kt)
- [TaskEnergyRibbonRenderer](https://github.com/pan277942135/AI-Orb-Demo/blob/620d0e9acf8f9d85184294d15de1e9fb232e4419/app/src/main/java/com/example/orb/task/TaskEnergyRibbonRenderer.kt)
- [PerimeterWaterLightRenderer](https://github.com/pan277942135/AI-Orb-Demo/blob/620d0e9acf8f9d85184294d15de1e9fb232e4419/app/src/main/java/com/example/orb/task/PerimeterWaterLightRenderer.kt)
- [Tab2WaterWorldSceneRenderer](https://github.com/pan277942135/AI-Orb-Demo/blob/620d0e9acf8f9d85184294d15de1e9fb232e4419/app/src/main/java/com/example/orb/task/Tab2WaterWorldSceneRenderer.kt)

TaskEnergyController 的状态包含：
1. ORB_RELEASE
2. BOTTOM_CONTACT
3. BOTTOM_SPLIT
4. SIDE_ASCEND
5. TOP_JOIN
6. PERIMETER_LOOP

该控制器具备能量从 Orb 锚点到图片边缘的发射路径，以及外围循环；没有完整的能量回收、Orb 解体、鱼种揭晓状态。KF06 的代码检查点为 7,200 ms，与同仓库视觉总合同的 6,000 ms 不一致。

外围水光采用 GLES 3.0，包含 L1–L4 材质 / 光带 / 粒子资源。照片几何、UV 映射、外围路径、GPU 纹理和 Task Energy 各自有独立类。后续必须共用一个照片几何和状态源，不能再引入第二套不一致的坐标计算。

### 4.4 Water World 子系统

主要代码：
- WaterWorldAssetStaging
- WaterWorldAssetLoader
- WaterWorldMotionRuntime
- WaterWorldRenderGraph
- WaterWorldStaticRenderer
- WaterWorldResidentOrbitalMath
- WaterWorldMotionContract

Water World 是独立的 11-pass GLES 渲染子系统，包含 47 个运动元素、28 条依赖边、5 个光学节点及独立的场景资源包。Tab 2 当前路径会加载 Water World 场景，并将 Orb 流体体积作为内部子层渲染；这不等于完整的 AI Orb 玻璃球。

该子系统不是用户当前核心流程的必需条件。是否保留完整 Water World、5 条 Resident、鱼 / 植物 / 岩石生态对象，必须由人工产品决策；默认不纳入最小融合范围。

### 4.5 AI Orb 已有设计合同与代码缺口

参考合同：
[TAB2 AI Orb Photo Recognition Visual Motion Contract](https://github.com/pan277942135/AI-Orb-Demo/blob/620d0e9acf8f9d85184294d15de1e9fb232e4419/docs/tab2/TAB2_AI_ORB_PHOTO_RECOGNITION_VISUAL_MOTION_CONTRACT_V1.md)

该合同已定义 P0 / P1 / P2、13 个阶段、6,000 ms 视觉总时间、模型等待上限 60,000 ms，以及 P2 的：
- ORB_RETURN：350 ms
- ORB_TO_NAME：850 ms
- SPECIES_REVEAL：800 ms
- RESIDUE_SETTLE：450 ms

但当前可核验的生产 TaskEnergy 状态机仍停留在 6KF 发射 / 外围循环。当前代码树和活动 Task 页面未形成 P2 完整运行闭环。该合同可作为设计参考，不得误判为功能已实现。

## 5. Fish-Mask-Gold-Contour-Lab-Demo 代码走查

### 5.1 页面与输入

关键源码：
- [MainActivity](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d4b893/app/src/main/java/com/example/MainActivity.kt)
- [FishMaskHomeScreen](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d4b893/app/src/main/java/com/yujian/fishmasklab/app/FishMaskHomeScreen.kt)
- [CameraCaptureScreen](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d4b893/app/src/main/java/com/yujian/fishmasklab/app/CameraCaptureScreen.kt)
- [ExifPhotoLoader](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d44d101c7d4b893/app/src/main/java/com/yujian/fishmasklab/app/ExifPhotoLoader.kt)

该应用是单 Activity + Compose 页面，支持 CameraX 拍照、系统图片选择、EXIF 方向修正、显示图和推理工作图分离。EXIF 修正后，显示图最长边和推理工作图最长边分别采用不同尺寸上限；推理坐标通过 ImageCoordinateMapper 映射回原图和屏幕显示区域。

### 5.2 端侧 AI 模型链路

关键源码：
- [RecognitionPipelineCoordinator](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d4b893/app/src/main/java/com/yujian/fishmasklab/runtime/RecognitionPipelineCoordinator.kt)
- [YoloxFishDetector](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d4b893/app/src/main/java/com/yujian/fishmasklab/runtime/YoloxFishDetector.kt)
- [SlimSamSegmenter](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d44d101c7b893/app/src/main/java/com/yujian/fishmasklab/runtime/SlimSamSegmenter.kt)
- [FishSpeciesClassifier](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d44d101c7b893/app/src/main/java/com/yujian/fishmasklab/runtime/FishSpeciesClassifier.kt)

链路由三类模型组成：
1. YOLOX-Nano ONNX：检测鱼体 ROI。
2. SlimSAM-77 Uniform Q8 ONNX：Vision Encoder、Prompt / Mask Decoder，生成候选 Mask。
3. 15 类 TFLite 分类器：在检测 ROI 上独立分类，和分割链路异步编排。

分类器由 DetectionReady 事件触发，采用独立 TFLite Runtime；SlimSAM 采用 ONNX Runtime CPU Session。API36 Instrumentation 的时间戳证明分类器在 SlimSAM 预处理之前启动，但该测试不能证明所有设备上 CPU 内核会同时并行执行。YOLOX 可选 NNAPI，但默认配置不是强制 NNAPI。SlimSAM 初始化有内存门控、Session 生命周期保护和 Embedding 缓存。当前验证基线主要是端侧 CPU 推理，不应描述为 GPU AI 推理。

### 5.3 Mask 与轮廓

关键源码：
- [MaskQualityGate](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d4b893/app/src/main/java/com/yujian/fishmasklab/domain/MaskQualityGate.kt)
- [ContourGeometry](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d4b893/app/src/main/java/com/yujian/fishmasklab/domain/ContourGeometry.kt)
- [SlimSamMaskPostProcessor](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d44d101c7d44d101c7b893/app/src/main/java/com/yujian/fishmasklab/runtime/SlimSamMaskPostProcessor.kt)
- [FishContourGlowCanvas](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/blob/d838a8a716c221ca01a76fcd7d44d101c7d44d101c7b893/app/src/main/java/com/yujian/fishmasklab/renderer/FishContourGlowCanvas.kt)

后处理执行候选 Mask 上采样、padding 裁剪、映射回原图、二值化、扩展检测框裁剪、最大连通域提取和质量评分。质量门不只看 IoU，也检查覆盖率、主体跨度、像素数量、闭合轮廓和轮廓点数量。轮廓追踪要求真实闭合；未闭合结果不能被当作可信鱼体轮廓。

FishContourGlowCanvas 通过 Android / Compose Canvas 的 Path、PathMeasure、Paint 和多层描边绘制轮廓；它不是 AI Orb 的 GLES 外围水光渲染器。当前鱼体光效由自己的动画时间驱动，没有和 AI Orb 能量发射 / 回收状态关联。

### 5.4 分类结果揭晓

FishSpeciesRevealPolicy 要求真实轮廓稳定后才允许进入鱼种揭晓状态；分类器处于 WAITING_MODEL / CLASSIFYING 时可显示识别中状态，分类完成后才显示名称、疑似或未知结果。轮廓稳定由实际绘制回执判定，要求连续稳定 1 秒，并检测绘制间隔和几何变化。

当前结果显示仍属于 FishMaskHomeScreen 的识别页面底部区域，没有和 AI Orb 解体 / Glyph / 独立 Result Scene 交接。

## 6. 测试与 CI 证据

### 6.1 Fish Mask

[Exact-HEAD CI Run 46167979537](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo/actions/runs/46167979537)

- JUnit XML：39 tests，0 failures，0 errors，0 skipped。
- 包含 SlimSamOnnxRuntimeTest：4 张内置鱼图通过生产 EXIF Loader、Coordinator、SlimSAM Q8 和 refocus 流程。
- 包含 RecognitionLifecycleTest：验证完整 pipeline 到 PLAYING、tap refocus、切图取消和无鱼场景。
- API36 Emulator Instrumentation：2/2 tests PASS；4 张固定图片均完成真实 YOLOX 检测和 TFLite 推理，结果为 3 张 SUCCESS、1 张 UNKNOWN。YOLOX 单图记录约 58–122 ms，TFLite 分类约 8–9 ms，分类端到端记录约 30–40 ms；这些仅是该 CI API36 Emulator 的观测值，不代表目标真机性能。
- API36 Instrumentation 覆盖的是 YOLOX + TFLite 分类分支，不是 SlimSAM / Mask / Contour / Orb 的完整设备验收。
- 另有 JUnit 的 `SlimSamOnnxRuntimeTest` 在 CI 主机测试环境中使用真实 SlimSAM Q8 ONNX，对 4 张固定图片执行生产 EXIF Loader / Coordinator / refocus 流程；不能将其表述为 API36 真机 / 模拟器验收。
- 4 张 API36 图片中 `preset_fish` 的分类结果为 UNKNOWN，其余三张为 SUCCESS，说明 UNKNOWN 路径必须保留。

CI Artifacts：
- Debug APK workflow artifact ZIP：101,238,352 bytes（这是包含构建产物的 ZIP，不是 APK 裸文件大小）。
- Diagnostics ZIP：1,487,583,566 bytes。
- Evidence ZIP：1,482,992,726 bytes。
- JUnit ZIP：18,469 bytes。
- API36 classifier evidence ZIP：11,739 bytes。

大型 Diagnostics / Evidence ZIP 是测试输出，不是运行资源，不得复制进目标 APK。

### 6.2 AI Orb

当前 Main 的最近可核验工作流：
- [V3.2 CI Run 46166672907](https://github.com/pan277942135/AI-Orb-Demo/actions/runs/46166672907)：FAIL。
- [Tab2 API36 Acceptance Run 46166672967](https://github.com/pan277942135/AI-Orb-Demo/actions/runs/46166672967)：FAIL。
- [Water World Work 3 Run 46166672954](https://github.com/pan277942135/AI-Orb-Demo/actions/runs/46166672954)：FAIL。

失败包含相互独立的视觉 Gate 与构建阻塞：
1. V3.2 离线视觉 Fidelity Gate 有 5 项未通过：Emerald centroid、Sapphire area / centroid、Aqua area / centroid；Decoded-WebP 360° continuity 也未通过（maxStepAlphaJump=0.28765）。
2. Exact-HEAD V3.2 Job 的 Kotlin / JVM / Robolectric / APK assemble 步骤本身完成，但最终打包 / 校验流程再次触发 `:app:prepareTab2PerimeterAssets` 并失败。
3. API36 Main build 在 `:app:prepareTab2PerimeterAssets` 处失败，错误为 `Could not find method sha256() for arguments [[B@...]`；API36 Emulator acceptance job 因前置构建失败而 skipped。
4. Work 3.2 的 APK 审计阶段同样因该资源准备任务失败，最终没有通过 Exact-HEAD 交付闭环。

因此，AI Orb 当前 Main 不能标记为 Exact-HEAD CI PASS，API36 也不能标记为通过。

## 7. 当前主要风险与未决项

1. AI Orb 的活动 Task Tab 使用独立 `Tab2WaterWorldCanvas` / EGL Context；`AIOrbScene` 虽有共享完整 V3 Orb + Task Perimeter 路径，但不是当前 Main Task Tab 的实际渲染入口。
2. `PhotoTextureRenderer` 有自定义 Bitmap 上传函数，但用户图片没有贯通到 AIOrbScene 的完整调用链。
3. Fish Main Assets 的 SlimSAM Manifest 两个 ONNX 文件 size_bytes 与 Git Tree 实际文件大小合计相差 2,399 bytes；SHA 校验存在，但元数据需修正。
4. AI Orb P2 能量回收 / 解体 / 揭晓只有设计合同，尚无完整运行时闭环。
5. AI Orb 6KF KF06 检查点 7,200 ms，与同仓库 6,000 ms 总视觉合同冲突。
6. Fish 动画窗口 2,600 ms + 轮廓稳定 1,000 ms，与 Orb 时钟是独立时间系统。
7. Fish 的 AGSL WaterOverlayShader 与 AI Orb L1–L4 是两套独立外围光效；不能同时独立驱动，否则破坏“所有光效均由 Orb 发出”的产品因果关系。
8. Fish 模型全部本地运行，但当前主要执行 Provider 为 CPU；分类与分割异步编排仍会竞争 CPU / 内存，需要目标设备实测。
9. Fish 分类器 15 类测试集 Top-1 Accuracy 约 81.23%、Top-3 约 94.58%、Macro-F1 约 81.30%；这是模型离线测试集指标，不等同于真实钓鱼场景准确率。
10. YOLOX、TFLite 分类器、Orb 视觉资源和 Fish 字体的来源 / 再分发许可信息仍需补齐；SlimSAM 清单声明 Apache-2.0。
11. 两个源工程的 namespace 都是 `com.example`，且都包含 `com.example.MainActivity`；applicationId 不同，但直接复制仍会造成代码 / R / BuildConfig / Manifest 冲突。
12. 两个工程 Gradle / Kotlin 基线一致，但 AI Orb 当前 Main 的资源准备任务和视觉 Gate 失败，不能以版本相同推断整合后能直接构建。
13. Water World V2.1 的大体积场景资产和 Fish 的巨型诊断归档均不应默认纳入目标 APK。

## 8. 最终审计判断

- **可以进入人工架构评审：是。**
- **可以直接复制两个工程：否。**
- **可以开始生产代码整合：暂不允许。**
- **下一步：人工确认目标渲染路径、是否保留 Water World、全局时钟、模型组合和目标设备；确认后再建立独立实现任务。**

本报告只提供审计事实和候选建议，不替代人工产品与架构决策。
