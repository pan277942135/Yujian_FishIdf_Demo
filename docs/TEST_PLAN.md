# 测试与验收计划

> 本文件从属于 [项目总规范 V1.3](PROJECT_RULES.md)。所有测试结论必须对应 `main` 上的明确 Commit SHA。

## 1. 验收原则

- 测试结果必须对应明确的 Commit。
- 真实模型推理与硬编码演示数据必须区分。
- 未执行的测试标记为 NOT RUN，不得标记 PASS。
- 环境或设备阻塞标记为 BLOCKED，不等同于通过。
- 失败必须记录复现条件、日志和影响范围。

## 2. 最小测试层级

目标运行平台为 Android 原生应用。AI 模型测试必须在 Android 本地 Runtime 执行，不接受仅调用远程 API 的结果作为端侧 AI 验收证据。

| 层级 | 检查内容 | 通过依据 |
| --- | --- | --- |
| 构建检查 | 依赖解析、编译、打包 | CI 对当前 Commit 成功 |
| 单元测试 | 输入处理、输出解析、业务状态、错误处理 | 自动化测试通过 |
| AI 模型测试 | 固定样本集上的真实推理和结果核验 | 有样本、模型版本和结果记录 |
| 集成测试 | 输入到识别结果的完整核心链路 | 端到端流程通过 |
| 目标环境测试 | 在约定设备或运行环境验证 | 记录设备信息和实际结果 |
| 视觉验收 | 仅当视觉表现属于本 Demo 的验收目标时执行 | 对照冻结设计逐项检查 |

## 2.1 唯一高保真视觉验收基准

唯一视觉基准为用户冻结的 26KF 总览图，归档任务见 [Issue #12](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/12)。视觉测试按实际阶段实施：
- F2：AIOrbScene V3 / TASK_PERIMETER_DEMO 的 Orb 内核、外围水光、照片相对布局，与基准图逐帧对比。
- F4：真实 Mask/闭合 Contour 驱动 FishContourGlowCanvas，验证鱼体金色绘制效果与照片坐标一致。
- F5：验证能量发射、轮廓绘制、能量回收、Orb 解体和真实鱼种揭晓的顺序与视觉交接。
- 每个视觉 Gate 必须保存目标工程真实运行截图/录屏和对应 Commit SHA；禁止用基准图本身、静态拼图或预渲染视频作为运行通过证据。
- 在原始 PNG 归档完成前，视觉合同内容已冻结，但自动化视觉验收资产引用仍为 BLOCKED。

## 3. AI 测试基线

在模型接入前冻结：
- 测试样本及其版本
- 每个样本的预期标签或标注
- 类别映射规则
- 置信度阈值（如适用）
- 指标计算方式
- 可接受的准确率、延迟和内存目标

不得在看到测试结果后，未经决策就修改样本、阈值或通过标准。

## 4. 核心流程验收

最终验收至少覆盖：
1. 合法输入可以进入 Android 原生识别流程。
2. 使用指定模型在设备本地执行真实推理。
3. 输出被正确解析并展示。
4. 无效输入有明确提示。
5. 模型加载或推理失败不会伪装成识别成功。
6. 重试或再次输入不会导致状态残留或崩溃。

实际测试步骤和预期结果随产品流程冻结后补全。

## 5. 结果记录格式

每次关键验证在对应 GitHub Issue 中记录：

| 字段 | 内容 |
| --- | --- |
| Commit SHA | 被测源码提交 |
| 构建结果 | PASS / FAIL / BLOCKED / NOT RUN |
| 单元测试 | 通过数 / 失败数 / 未运行数 |
| 模型测试 | 样本集、模型版本、结果 |
| 集成测试 | PASS / FAIL / BLOCKED / NOT RUN |
| 目标设备 | 型号、系统版本或运行环境 |
| 关键日志 | GitHub Actions 或仓库内证据链接 |
| 结论 | 明确说明已验证和未验证的范围 |

## 6. 发布门槛

发布 Demo 前必须：
- 当前 Release 对应的源码 Commit 已确定。
- 构建成功。
- 核心自动化测试通过。
- 真实模型推理已按项目范围验证。
- 目标设备测试已完成；如明确不要求设备测试，必须记录原因。
- 已知缺陷和未验证项已披露。
- Release 附带构建产物、版本说明和必要校验信息。

任何 P0 核心流程缺陷未解决，不得宣称最终验收通过。

## 7. 融合架构验收补充（方向已批准）

- F1–F6 验收范围以 [项目任务索引](PROJECT.md) 和各 Issue 为准；源仓库测试不是目标工程通过证据。
- 实测用户照片纹理身份、EXIF / UV / Mask / Contour 坐标一致、真实绘制稳定回执、能量回收和解体顺序、同一结果快照交接。
- 模型验收必须覆盖 YOLOX + TFLite + SlimSAM Encoder/Decoder 真实运行、连续识别、切图取消、UNKNOWN / NO_FISH / 错误路径及 native 生命周期。
- 目标 API36 环境、真机型号、时间合同和性能预算按对应 Issue 冻结；唯一 26KF 视觉参考已由人工冻结（[Issue #12](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/12)），但原始 PNG 的 GitHub 归档仍待完成，具体像素数值门不得从总览图自行臆造。
- AI Orb 源构建错误和视觉 Gate 失败须在目标迁移中恢复验证，不得降低阈值掩盖失败。

## 三方验收职责（V1.3）

Codex 执行基础测试、模拟器测试、生成 APK 并提交证据；ChatGPT 审视真实测试结果、版本一致性与验收缺口；人工负责下载 APK、真机验证、反馈和最终确认。不得以模拟器结果替代真机结果；各任务以其冻结验收范围为准。

交付审视按 [项目总规范 §7.3](PROJECT_RULES.md#73-chatgpt-五项交付审视门强制) 执行，并在对应 Issue 保留可检查的结论与证据。

## 8. F1 V1.3 图片输入、Instrumentation 证据和执行边界

当前图片输入行为见 [F1 输入合同](F1_INPUT_CONTRACT.md)，Instrumentation 可靠性与本轮验收门见 [F1 V1.3 Test Harness Closure](F1_V1_3_TEST_HARNESS_CLOSURE.md)。Main push 的默认 CI 在 Exact-HEAD、JDK 21 和严格 Configuration Cache 下执行 Unit Tests、Lint、主源码 Kotlin 编译和 Instrumentation Kotlin 源码编译。它上传必要的 JUnit 与 Lint 报告，不运行 Emulator、不生成 APK。

19 项 Instrumentation 必须保留并真实执行。Evidence Capture 写入测试 APK 私有缓存，逐项生成带状态、相对路径、大小、SHA256 和错误的 Manifest；业务断言不得因采集失败中断。Evidence Gate 独立检查截图 PNG、Window Hierarchy XML、设备端读回、`run-as` ADB 导出和 Host SHA256。Photo Picker JPEG/PNG 选择、权限弹窗、CameraX 预览/拍摄、Settings 和 EXIF 1–8 回归均需有对应系统 UI 证据。测试方法不得用 `currentPackageName` 或固定 Picker 包名判定 Picker 成功。源码编译不能替代这些系统 UI 测试的运行证据。

API36 Instrumentation 与 APK 只保留在手动 `workflow_dispatch`，输入 `run_api36=false`、`build_apk=false` 为默认值。API36 Job 必须在 Emulator 启动后验证 boot、API、ADB 状态和系统信息；构建并执行同一 Debug APK，导出已安装 APK、JUnit XML、截图、Window Hierarchy、Evidence Manifest、Logcat、存储路径 stdout/stderr/退出码和设备信息。APK Job 不允许重新构建，只从 API36 Artifact 取出被测 APK，核对 Gradle 输出、已安装 APK、Artifact 传递 APK和最终 APK 的 SHA256，并验证签名。报告必须从真实 XML 计算用例总数、PASS、FAIL、ERROR、SKIPPED，并展示全部 19 个方法的真实结果。报告分类为 `INFRA_BLOCKED`、`BUILD_FAIL`、`TEST_FAIL`、`TEST_HARNESS_FAIL`、`EVIDENCE_FAIL`、`DELIVERY_BLOCKED`，可并列记录多种来源并提供一个 Overall Classification。SDK revision 只比较 Host/API36 两边共同安装的组件；API36-only Emulator/System Image 单独列明。未触发对应 Job 时必须记为 `NOT RUN`。

Activity recreation 与真正后台恢复分别验收。后台恢复要求 Home → Recent Apps → 选择已有应用任务 → 等待同一 MainActivity RESUMED，再检查照片状态和 `photoReady`。Reset 文件清理用有界等待检查 Job completion 后的最终状态；不得在断言前手工删除。每轮 Work 最多执行两次完整 API36 验证，第二次仅允许修复第一次明确定位的根因。验收全部通过后 Issue #4 保持 OPEN / `IN_REVIEW` 并加 `F1_V1_3_READY_FOR_HUMAN_QA`，等待 HUAWEI CMS-AL20 / Android 16 人工验收。

## 9. Hosted Android Environment V1.0

API36 Hosted Runner、冻结工具链、SDK package IDs、KVM udev 初始化与独立诊断、Emulator profile / acceleration gate、环境 artifact 的完整合同见 [Hosted Android Environment Contract V1.0](HOSTED_ANDROID_ENVIRONMENT_CONTRACT_V1_0.md)。

每次 API36 run 都必须上传 runner、toolchain、SDK、KVM、Emulator 和命令退出码证据；KVM 不可访问时归类 `INFRA_BLOCKED` 并保留诊断，不得进入 Instrumentation 或 APK 交付。Emulator acceleration 检查必须位于 AVD 创建之后和设备启动之前；失败时 Instrumentation 不得开始。
