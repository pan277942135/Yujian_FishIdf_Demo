# 项目定义与范围

> 本文件从属于 [项目总规范 V1.3](PROJECT_RULES.md)。

## 1. 项目基本信息

- 项目名称：Yujian Fish ID Demo
- 仓库：`pan277942135/Yujian_FishIdf_Demo`
- 项目类型：轻量级 AI 鱼类识别 Demo
- 当前状态：Main `fc31b380324422123c576ebb4071d272c7c38204` 的 Exact-HEAD Host CI #463297 已通过。API36 Run #463300 已启动 API 36 x86_64 Emulator，KVM/加速、SDK 和 AVD 预检通过；Instrumentation runner 在发现测试方法 `loadedPhotoSurvivesActivityRecreationAndBackgroundReturn()` 返回类型非 `void` 后停止，19 项业务测试均未执行，APK Delivery 未运行。Host ADB shell uid 2000 的 `/sdcard/Download/f1-evidence` 创建探测成功（退出码 0）；由于测试 runner 未初始化，Instrumentation 侧路径探测尚未执行，旧 `UiDevice.executeShellCommand()` 无输出的根因待第二次也是最后一次 API36 验收确认。已进行最小测试签名修复并更正测试启动失败分类；自动化仍为 BLOCKED、无最终 APK，Issue #4 保持 OPEN。证据见 [Run #463300](https://github.com/pan277942135/Yujian_FishIdf_Demo/actions/runs/46330018634) 与 [V1.3 测试合同](F1_V1_3_TEST_HARNESS_CLOSURE.md)。
- 客户端：Android 原生
- AI：端侧真实推理
- 项目治理：人工负责总方向、产品/架构决策和真机验收；ChatGPT 负责总体规划、方案设计、Codex 开发指令与结果审视；Codex 负责工程实施、基础/自动化测试、模拟器测试及 APK 交付
- 唯一事实来源：本 GitHub 仓库
- 开发方式：Main Only，所有变更直接提交 `main`

Hosted API36 Android 环境配置遵循 [Hosted Android Environment Contract V1.0](HOSTED_ANDROID_ENVIRONMENT_CONTRACT_V1_0.md)；runner 规格和 SDK revisions 必须以实际运行 manifest 记录为依据。

## 2. 项目目标

建立一个范围受控、可运行、可验证、可交付的 Android 原生鱼类识别 Demo。核心 AI 识别在 Android 设备本地执行，以最小工程复杂度验证完整用户流程和真实识别能力。

已冻结：Android 原生客户端、端侧 AI 推理、拍照 / 选择图片输入、鱼体边框绘画与 AI Orb 能量回收 / 解体 / 鱼种揭晓、独立项目仓库、人工负责总方向、产品/架构决策和真机验收；ChatGPT 负责总体规划、方案设计、Codex 开发指令与结果审视；Codex 负责工程实施、基础/自动化测试、模拟器测试及 APK 交付。

融合架构方向已获批准，见 [TECHNICAL.md](TECHNICAL.md) 与 [Issue #3](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/3)。唯一高保真视觉基准及既有 Orb/Contour 效果复用已于 2026-11-29 冻结，见 [DESIGN.md](DESIGN.md) 与 [Issue #12](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/12)。以下具体事项仍不得自行假设：
- 最低系统版本及目标设备
- 已批准 YOLOX + 15 类 TFLite + SlimSAM Q8；模型二进制一致性、来源和授权仍须核验
- 已批准沿用源 15 类分类器；用户可见候选项及扩展字段待确认
- 鱼种名称为必需揭晓内容；置信度、候选项和扩展结果字段待人工确认
- 已批准检测/分割/轮廓复用方向；详细接口、验收与参数变更需按技术合同确认
- 最终演示设备和发布形式

上述事项通过 GitHub Issue 讨论并决策，确认后回写本文件。

本项目融合以下两个来源 Demo 的有效能力：
- [AI-Orb-Demo](https://github.com/pan277942135/AI-Orb-Demo)
- [Fish-Mask-Gold-Contour-Lab-Demo](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo)

源仓库仅作只读参考，目标仓库是独立 Android 工程；不使用 Git Submodule 或跨仓库运行时依赖。正式融合后的代码、资源和验收基线只保存在本项目仓库。

## 2.1 唯一高保真视觉基准与复用决策

- 用户上传的 `26KF_HighRes_Overview.png` 是唯一高保真视觉基准；原始 PNG 目标归档路径为 `design/references/26KF_HighRes_Overview.png`，资产归档由 [Issue #12](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/12) 跟踪。
- AI Orb 复用 AI-Orb-Demo 锁定版本中 `AIOrbScene V3 / TASK_PERIMETER_DEMO` 已实现效果。
- 鱼体绘制复用 Fish-Mask-Gold-Contour-Lab-Demo 锁定版本中的真实 Mask、闭合 Contour 和 `FishContourGlowCanvas`。
- 首页、拍照/选图、业务流程、识别状态、结果页和统一集成在本项目独立仓库持续开发；不得复制整个源工程。
- F1 V1.1 不包含 Orb/Contour 迁移；其输入功能验证壳不要求提前达到最终高保真。
- Orb 能量回收、解体和鱼种揭晓是目标工程的集成闭环，不得假设源 Demo 已具备完整运行时实现。

## 3. 范围管理

### 本项目必须完成

1. 冻结一个明确、可演示的核心用户流程。
2. 接入并验证约定的 AI 识别能力。
3. 完成核心流程所需的最小产品界面。
4. 建立可重复执行的基础测试。
5. 形成可运行的 Demo 交付物和对应验证记录。

### 暂不默认纳入

- 与核心演示无关的账号、社交、社区和商业化功能
- 未经验证的云端依赖或持续计费服务
- 大规模后台管理系统
- 为未来扩展而提前建设的复杂多模块架构
- 未列入已批准 Issue 的功能

新增范围必须先建立 Issue，说明价值、成本和对交付时间的影响。产品和架构决策由人工确认；AI 不得自行批准范围或架构变更。

## 4. 核心阶段

| 阶段 | 目标 | 完成标志 |
| --- | --- | --- |
| S1 需求定义 Define | 明确目标、范围、用户流程、输入输出和验收标准 | 需求写入 GitHub 并可验证 |
| S2 产品与技术设计 Design | 冻结页面、交互、视觉、模型、技术方案和接口 | 设计与技术合同在 main 中可执行 |
| S3 开发实现 Develop | 完成两个源 Demo 的能力融合和核心流程 | 代码与文档直接提交 main，功能可运行 |
| S4 测试验收 Test | 完成构建、模型、集成和目标设备验证 | 每项验收有真实结果或明确阻塞 |
| S5 交付发布 Release | 发布可复现的演示版本 | Release、构建产物和验证记录齐全 |

允许阶段内迭代，但不得跳过必要验收或把未验证内容标记为完成。

## 5. 项目成功标准

项目最终至少满足：

- 核心用户流程可以从输入走到识别结果。
- 识别结果来自真实模型推理，而非硬编码或演示占位数据。
- 关键失败场景有明确处理，不出现静默假成功。
- 测试结果可重复，版本和模型资产可追溯。
- 交付版本、源码 Commit 和验证记录可以相互对应。

具体性能、准确率、设备兼容性和视觉指标，必须在取得基线数据后通过 Issue 冻结，不预先编造数值。

## 6. 里程碑状态

| 里程碑 | 状态 | 依据 |
| --- | --- | --- |
| M0 GitHub 项目框架初始化 | DONE | [初始化文档提交](https://github.com/pan277942135/Yujian_FishIdf_Demo/commits/main/) |
| M1 产品范围与用户流程冻结 | IN_PROGRESS | [Issue #1](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/1) |
| M1-A 双源代码与资源审计 | DONE | [Issue #2](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/2)；[审计索引](audit/README.md) |
| M2 技术方案与模型基线冻结 | IN_PROGRESS | [架构批准 #3](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/3)；视觉/效果复用决策 [#12](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/12)，资产归档与许可仍待完成 |
| F1 V1.3 API36 测试取证与生命周期闭环 | IN_PROGRESS | [Issue #4](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/4)；起始 Main `80cee39ac6966c57bea8e1621c2ab39202cb4865`；前次 Run #462951：Host PASS，API36 实际 9/19 PASS、10/19 FAIL；按 [V1.3 测试合同](F1_V1_3_TEST_HARNESS_CLOSURE.md) 重新执行，尚无最终 APK |
| M3 核心 Demo 实现 | TODO | 依赖 M1、M2 |
| M4 基础测试与交付 | TODO | 依赖 M3 |

每次里程碑状态变化，必须同步更新本表和相关 GitHub Issue。

## 7. 决策记录

2026-11-29：三方职责分工及五项交付审视门 V1.3 已获人工确认，见 [Issue #10](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/10)、[Issue #11](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/11) 与项目总规范。

新增决策按时间倒序记录：

| 日期 | 决策 | 依据 / Issue | 影响 |
| --- | --- | --- | --- |
| 2026-11-29 | GitHub 作为任务、设计、开发、测试和交付的唯一事实来源 | 项目初始化约定 | 禁止维护第二套权威记录 |
| 2026-11-29 | 项目采用轻量流程：定义 → 设计 → 实现 → 验证 → 交付 | 项目初始化约定 | 不建设大型项目管理体系 |
| 2026-11-29 | 冻结 Android 原生、端侧 AI、独立仓库 | 用户明确决策 | 不采用云端推理作为核心识别路径；源仓库只读参考 |
| 2026-11-29 | 人工负责产品和架构决策，AI 负责工程实施与自动验证 | 用户明确决策 | AI 提案不等于架构批准 |
| 2026-11-29 | 用户冻结唯一 26KF 高保真图；Orb 复用 AIOrbScene V3 / TASK_PERIMETER_DEMO；鱼体绘制复用 FishContourGlowCanvas 与真实 Mask/Contour | [Issue #12](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/12) | 视觉基准锁定；原图 GitHub 归档、许可证和源资产核验待完成 |
| 2026-11-29 | 双源代码、功能、模型资源、冲突和融合候选审计完成；暂不开始代码整合 | [Issue #2](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/2)；[FUSION_PROPOSAL.md](audit/FUSION_PROPOSAL.md) | 架构候选仍待人工批准；目标设备、模型范围、渲染路径和时间合同未冻结 |

后续决策必须附对应 GitHub Issue 和 main Commit 链接。

## 8. 实施任务

当前架构方向已批准，实施前置条件仍须满足。任务顺序：[#4 F1 工程壳](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/4) → [#5 F2 Orb](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/5) / [#6 F3 模型](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/6) → [#7 F4 轮廓](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/7) → [#8 F5 揭晓](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/8) → [#9 F6 验收](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/9)。所有 main 写入串行；具体状态以 Issue 为准。
