# GitHub 唯一工作流

> 本文件从属于 [项目总规范 V1.3](PROJECT_RULES.md)。如有冲突，以项目总规范为准。

## 1. GitHub Only

本项目所有有效记录均维护在 `pan277942135/Yujian_FishIdf_Demo`：

- GitHub Issues：任务、缺陷、需求变更、技术决策和状态
- Markdown 文档：当前有效的产品、设计、技术和测试合同
- `main` Commit 历史：源码、文档、资源和配置的唯一变更历史
- GitHub Actions：自动化构建和测试结果
- GitHub Releases：正式 Demo 版本与交付产物

聊天记录、口头约定、临时文件和外部工具页面均不构成项目权威基线。外部工具可以辅助制作或执行，但最终有效内容和证据必须回存本仓库。

## 2. Main Only：直接更新 main

- 所有修改直接提交到 `main`。
- 禁止创建功能分支、修复分支、临时分支或其他任何分支。
- 不使用 Pull Request 作为项目变更流程。
- 不进行分支合并、同步或 cherry-pick。
- 每次修改完成必要检查后，直接在 `main` 产生 Commit。
- 如果仓库保护规则或权限阻止直接写入 `main`，立即将任务标记为 `BLOCKED`，记录原因并等待用户处理；不得自行改用分支或 PR 绕过。

## 3. 任务管理

每项具有独立目标或验收结果的工作建立一个 GitHub Issue。Issue 至少包含：

- **目标**：本任务要解决什么问题
- **范围**：允许修改和明确不修改的内容
- **前置条件**：依赖的规范、文档、模型、素材或其他 Issue
- **执行要求**：必要实现步骤
- **验收标准**：可观察、可验证的完成条件
- **测试要求**：需要运行哪些测试
- **交付物**：代码、文档、素材、APK 或其他产物

任务状态统一写在 GitHub Issue 正文顶部的 `Status` 字段：

- `TODO`
- `IN_PROGRESS`
- `BLOCKED`
- `IN_REVIEW`
- `DONE`

Issue 的 Open / Closed 表示任务是否仍在处理中；`Status` 字段表示具体执行阶段。小型 Demo 默认只使用 GitHub Issues，不强制建立 Project 看板，也不在外部工具建立第二份任务表。

## 4. 单任务执行流程（三方协作）

1. 人工确定总体方向及需要批准的产品/架构决策。
2. ChatGPT 读取最新 Main、当前 Issue 和相关合同，进行方案设计、风险分析，生成可执行 Codex Work 指令并归档 Issue。
3. Codex 核对 Main 最新 HEAD 和工作区，更新任务状态，按批准范围实施、基础测试、自动回归、Hosted CI/API36 模拟器测试。
4. Codex 直接提交 Main，并提供实际 Commit、CI、APK 下载入口、大小、SHA256、证据及未完成项；更新 Issue 为 IN_REVIEW 或 BLOCKED。
5. ChatGPT 按总规范 §7.3 五项强制审视门（目标达成度、代码质量、测试质量、问题分析、下一轮决策）只读审视源码与证据，并即时归档结论，不代替 Codex 修改生产/测试/构建代码。
6. 人工下载经审视的 APK，执行约定真机验证，提供截图/视频/日志和体验反馈。
7. ChatGPT 归档验收结果；未达标则生成下一轮 Codex 修复指令；满足全部任务验收条件才更新 DONE 并关闭。
8. 文档和工程提交串行，不并行更新 Main；最新 HEAD 变化时重新读取，禁止强制覆盖。


## 5. 即时更新规则

**完成一项，立即更新 GitHub，不留待批量补录。**

- 需求或设计决策确定：立即更新对应文档和 Issue。
- 任务开始：Issue 更新为 `IN_PROGRESS`。
- 发现阻塞：立即更新为 `BLOCKED`，并记录原因、影响和解除条件。
- 实现完成：直接提交 `main`，记录 Commit SHA。
- 测试完成：立即记录真实测试结果和证据。
- 验收完成：Issue 更新为 `DONE`，同步项目状态和必要文档。
- 发布完成：创建 GitHub Release，记录 Commit、产物、校验值和已知限制。

同一任务涉及代码和文档时，应在同一任务执行过程中保持一致；可以分多个连续 Commit，但每次有效变更都必须立即进入 `main`。

## 9. Hosted Android Environment

F1 Hosted API36 Runner、JDK/Gradle/AGP/Kotlin/SDK 冻结值、KVM 权限初始化与逐项诊断、Emulator profile 和加速门、环境 manifest 与 30 天 artifact 以 [Hosted Android Environment Contract V1.0](HOSTED_ANDROID_ENVIRONMENT_CONTRACT_V1_0.md) 为准。`main` push 仅运行 Host CI；API36 仅由人工选择的 `workflow_dispatch` 输入启动。KVM 或加速预检失败时保留证据并停止有效测试和 Tested-Binary 交付。

## 6. Commit 约定

建议使用简洁前缀：

- `feat:` 新功能
- `fix:` 缺陷修复
- `docs:` 文档或设计合同
- `test:` 测试
- `build:` 构建与 CI
- `refactor:` 不改变外部行为的重构

Commit 信息应说明实际变更，不得把未完成工作写成完成。

## 7. 状态与证据纪律

- `PASS`：有实际测试结果支持。
- `FAIL`：测试已执行且未通过。
- `BLOCKED`：受环境、权限或依赖限制，无法完成验证。
- `NOT RUN`：尚未执行。
- `DONE`：验收标准全部满足，证据已记录。

编译通过不等于模型真实推理通过；单元测试通过不等于目标设备验收通过；Commit 成功不自动等于产品验收通过。

## 8. Release 规则

每个可交付版本使用 GitHub Release：

- 版本号和变更摘要
- 对应源码 Commit
- 构建产物下载
- SHA256（适用时）
- 测试结果和目标环境
- 已知限制与未完成项

不得只在聊天中发送文件而不在 GitHub 保存正式交付记录。
