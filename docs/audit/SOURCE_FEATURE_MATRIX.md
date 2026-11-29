# 双源 Demo 功能能力矩阵

> 依据：AI-Orb-Demo Main 620d0e9acf8f9d85184294d15de1e9fb232e4419；Fish-Mask-Gold-Contour-Lab-Demo Main d838a8a716c221ca01a76fcd7d44d101c7d4b893。此表是审计建议，不等于人工批准的架构决策。

## 1. 功能总矩阵

| 功能域 | AI-Orb-Demo | Fish-Mask Demo | 目标融合处理建议 |
|---|---|---|---|
| Android 原生应用入口 | 有，多个 Tab | 有，单 Activity | 目标工程建立唯一入口，不复制两个 MainActivity |
| 首页 / Demo 导航 | Orb / Task / WaterWorld 多入口 | 单一鱼体识别页面 | 按用户冻结的单一识别流程重新组织 |
| 相册选图 | 有，Photo Picker | 有，Photo Picker | 统一输入接口，保留系统 Photo Picker |
| 相机拍照 | 未发现完整 CameraX 实现 | 有，CameraX | 以 Fish 的 CameraX 为候选，接入统一图片输入 |
| EXIF / 图片方向 | 有基础图片解码处理 | 有专门 ExifPhotoLoader | 以 Fish 的 EXIF 归一化为候选基线 |
| 图片显示与 UV | PhotoFrameGeometry / PhotoUvTransform / GLES 纹理 | Compose Image + ImageCoordinateMapper | 统一唯一图片几何和坐标合同 |
| 用户动态照片进入完整 Orb Task Scene | PhotoTextureRenderer 有 uploadCustomPhotoBitmap helper，但 AIOrbScene 未接入 Main 的用户图片 URI | Fish Main 的 PhotoPicker / CameraX URI 进入 ExifPhotoLoader / ViewModel | 新增受控 GL Thread 上传桥接，绑定 photoGenerationId；不能继续使用内置 demo photo 作为用户结果 |
| AI Orb 3D 内核 | 有，V3 32 Z-slice WebP / GLES 3.0 | 无 | 复用候选，需人工确认完整 Orb 视觉路径 |
| Orb 玻璃 / 光学 | 有，Crystal Lens / Refraction / Bloom 等 | 无 | 复用候选；不复制 WaterWorld 的第二套球体 |
| Orb Resident / 内部光丝 | 有多套 Orb / WaterWorld Resident 实现 | 无 | 人工决定采用哪套，不默认叠加两套 Resident |
| 图片外围水光 L1–L4 | 有，GLES 3.0 材质 / 光带 / 粒子 | 有 AGSL WaterOverlayShader | 优先评估 AI Orb L1–L4；Fish AGSL 不可独立作为第二个能量源 |
| Orb → 图片能量发射 | 有 6KF Task Energy | 无 | 复用发射几何与渲染候选，统一到全局状态机 |
| 鱼类检测 | 无 | 有，YOLOX-Nano ONNX | 复用 Fish 真实端侧模型 |
| 鱼体分割 | 无 | 有，SlimSAM-77 Uniform Q8 ONNX | 复用 Fish 分割链路 |
| 鱼种分类 | 无 | 有，15 类 TFLite | 复用 Fish 分类器，类别范围 / 准确率由人工确认 |
| 检测 ROI / 分类裁剪 | 无 | 有，检测框扩展和 224×224 分类预处理 | 复用并纳入统一 RecognitionInput / Snapshot |
| Mask 后处理 | 无 | 有，三候选、上采样、裁剪、LCC、质量评分 | 复用 Fish 算法和测试 |
| Mask 可信门 | 无 | 有，IoU / Coverage / Span / 闭合门 | 复用，阈值纳入产品验收合同 |
| 鱼体闭合轮廓 | 无 | 有，LCC + Moore tracing + 闭合校验 | 复用 |
| 金色鱼体描边 | 无 | 有，FishContourGlowCanvas | 复用绘制算法，改由 Orb 能量状态驱动 |
| 鱼体轮廓光效回流 | 无 | 无 | 新增，必须与 Orb 共享能量预算 / 时间轴 |
| Orb 能量回收 | 只有设计合同，当前运行时无完整闭环 | 无 | 新增 P2 运行时状态 |
| Orb 解体 / 释放 | 只有设计合同 / 视觉方向，未发现完整运行时状态 | 无 | 新增，等待人工冻结视觉表现 |
| 鱼种名称揭晓 | 无真实识别结果 | 有，等待轮廓稳定和分类结果 | 复用 Fish 结果，接入 Orb 解体完成门 |
| 结果页 / Result Handoff | 有设计合同，无完整运行时交接 | 结果在当前识别页面展示 | 由人工决定是否独立 Result Scene；建立不可变结果快照 |
| 失败 / 未知类别 | 有视觉流程状态但无真实模型 | 有 UNKNOWN / CONFIRM / ERROR 等分类状态 | 统一错误与结果状态 |
| 性能 / 内存记录 | Orb / WaterWorld 渲染性能、GPU 证据 | 模型、PSS、Native Heap、GC、阶段耗时 | 保留必要指标，避免复制完整巨型诊断系统 |
| Evidence / ZIP | GPU / 渲染证据 | 诊断 ZIP / Mask parity ZIP | 只保留核心可复现证据，限制体积 |
| 自动化测试 | 多组 GLES / 视觉 Gate，当前 Main 有失败 | 39/39 JUnit + API36 2/2 | 复用 Fish 模型测试和 Orb 视觉 Gate，补完整集成测试 |

## 2. 复用分类

### A. 可直接复用为候选（需包名、接口和资源适配）

| 来源 | 能力 | 复用前置条件 |
|---|---|---|
| Fish | YOLOX-Nano Runtime | 模型 SHA / License / 输入输出合同确认 |
| Fish | SlimSAM-77 Q8 Runtime | 保留预处理、Embedding、Decoder、资源生命周期和 SHA 校验 |
| Fish | TFLite 15 类分类器 | 人工确认类别范围、模型许可和准确率验收 |
| Fish | MaskQualityGate / ContourGeometry | 保留闭合质量门和测试夹具 |
| Fish | ImageCoordinateMapper | 与目标统一照片几何合同对齐 |
| AI Orb | Orb V3 32-slice 体积资产 / 核心渲染 | 确定使用完整 AIOrbScene 路径，而不是当前 WaterWorld Tab2 的替代球体 |
| AI Orb | L1–L4 Perimeter WaterLight | 修复当前构建阻塞，统一照片几何、时钟和能量状态 |

### B. 需要适配后复用

| 来源 | 能力 | 必要适配 |
|---|---|---|
| Fish | CameraX / ExifPhotoLoader | 统一原图、显示图、推理图和会话身份 |
| Fish | FishMaskViewModel | 不整体照搬 1,000+ 行 ViewModel；拆出会话编排和 UI 状态 |
| Fish | FishContourGlowCanvas | 将动画进度改为由 Orb 能量事件驱动 |
| Fish | WaterOverlayShader | 若保留，必须作为 Orb 能量渲染的一部分，不能独立播放 |
| AI Orb | TaskEnergyController | 补齐鱼体描边能量、回收、Orb 解体和结果揭晓状态 |
| AI Orb | PhotoTextureRenderer / PhotoFrameGeometry | 与 Fish 的 EXIF 和坐标映射统一，避免两次解码和坐标漂移 |
| AI Orb | GPU Evidence Capture | 精简为关键帧、资源校验和必要 GPU 证据 |

### C. 重写或建立统一层

| 内容 | 原因 |
|---|---|
| 唯一 MainActivity / App Navigation | 两个源工程均有 MainActivity，不能并存 |
| RecognitionSession / Unified State Machine | 两边的 UI 状态、任务 ID 和动画时钟彼此独立 |
| RecognitionResultSnapshot | 需要绑定 photo、attempt、model、species、mask、contour 和时间戳身份 |
| Orb Energy Event Bridge | 让外围水光和鱼体描边确实由 Orb 发出并最终回收 |
| Global Animation Clock | 统一 6KF、13-stage、鱼体绘画、稳定门和 P2 揭晓 |
| Photo Geometry Contract | 统一 EXIF 原图、推理 ROI、Mask、Contour 和显示区域坐标 |
| Error / Fallback Policy | 统一 FULL_REVEAL、ORB_ONLY、STATIC_RESULT、UNKNOWN、FAILURE 等路径 |

### D. 默认不纳入目标 APK

- AI Orb 历史 APK、旧 ZIP、视觉对比截图和已归档测试视频。
- Water World V2 / V2.1 完整生态包及 982 MB 历史发布子树，除非人工确认产品确实需要。
- 仅用于调试的 Tab 切换、GPU 模式切换、Shader 参数控制面板。
- Fish 的大体积诊断 / Evidence ZIP 原始输出。
- QA-only Master Reference 图片和未采用的设计探索稿。
- 未确认许可和来源的模型 / 图片 / 字体 / 材质资源。

## 3. 目标核心能力组合建议

**候选组合，不是最终架构批准：**
1. AI Orb V3：唯一能量源和视觉主体。
2. AI Orb L1–L4：照片外围能量传播。
3. Fish YOLOX + SlimSAM + TFLite：真实端侧检测、分割和分类。
4. Fish MaskQualityGate + ContourGeometry：可信鱼体轮廓。
5. FishContourGlowCanvas 或其适配版本：鱼体金色描边。
6. 新增 Unified Recognition Session / Global Clock / Orb Return / Orb Dissolve / Species Reveal。
7. 仅在人工决定保留 Water World 时，才迁移其生态场景和大体积资产。
