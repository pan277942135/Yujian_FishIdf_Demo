# GitHub 唯一工作流

## 1. GitHub 是唯一事实来源

本项目所有有效记录均维护在本仓库：

- GitHub Issues：任务、缺陷、需求变更、技术决策和状态
- Markdown 文档：当前有效的产品、设计、技术和测试合同
- Git Branch / Commit：源码与变更历史
- Pull Requests：代码、文档、测试的审查与合并记录
- GitHub Actions：自动化构建和测试结果
- GitHub Releases：正式 Demo 版本与交付产物

聊天记录、口头约定、临时文件和外部工具页面均不构成项目的权威基线。有效结论必须回写 GitHub。

## 2. 任务管理

每项可独立验收的工作建立一个 GitHub Issue。Issue 至少包含：

- **目标**：本任务要解决什么问题
- **范围**：允许修改和明确不修改的内容
- **前置条件**：依赖的文档、模型、素材或其他 Issue
- **执行要求**：必要实现步骤
- **验收标准**：可观察、可验证的完成条件
- **测试要求**：需要运行哪些测试
- **交付物**：代码、文档、素材、APK 或其他产物

任务状态统一写在 GitHub Issue 正文顶部的 `Status` 字段：
- TODO
- IN_PROGRESS
- BLOCKED
- IN_REVIEW
- DONE

Issue 的 Open / Closed 表示任务是否仍在处理中；`Status` 字段表示具体执行阶段。小型 Demo 默认只使用 GitHub Issues，不强制建立 Project 看板，也不依赖额外标签体系。

## 3. 分支与 Pull Request

分支命名：
- `feat/<issue-number>-<short-name>`
- `fix/<issue-number>-<short-name>`
- `docs/<issue-number>-<short-name>`

每个 PR 必须：
- 关联对应 Issue（使用 `Closes #编号` 或 `Fixes #编号`）。
- 说明改动内容和影响范围。
- 列出执行过的测试及真实结果。
- 更新受影响的项目文档。
- 说明未执行或 BLOCKED 的验证。
- 不夹带无关重构和未批准功能。

合并前检查：
- 变更范围符合 Issue。
- 文档与实现一致。
- 必要 CI 检查通过。
- 没有未解释的测试失败。
- PR 描述和验收证据完整。

## 4. 即时更新规则

**完成一项，立即更新 GitHub，不留待批量补录。**

- 需求或设计决策确定：立即更新对应文档和 Issue。
- 任务开始：Issue 更新为 IN_PROGRESS。
- 发现阻塞：立即更新为 BLOCKED，并记录原因、影响和解除条件。
- 实现完成：创建或更新 PR，记录测试结果。
- PR 合并：Issue 更新为 DONE；同步项目状态、里程碑和必要变更记录。
- 发布完成：创建 GitHub Release，记录 Commit、产物、校验值和已知限制。

同一项变更涉及代码和文档时，尽量在同一个 PR 中完成，避免版本不一致。

## 5. Commit 约定

建议使用简洁前缀：
- `feat:` 新功能
- `fix:` 缺陷修复
- `docs:` 文档或设计合同
- `test:` 测试
- `build:` 构建与 CI
- `refactor:` 不改变外部行为的重构

Commit 信息应说明实际变更，不得把未完成工作写成完成。

## 6. 状态与证据纪律

- PASS：有实际测试结果支持。
- FAIL：测试已执行且未通过。
- BLOCKED：受环境、权限或依赖限制，无法完成验证。
- NOT RUN：尚未执行。
- DONE：验收标准全部满足，证据已记录。

编译通过不等于模型真实推理通过；单元测试通过不等于目标设备验收通过；PR 合并不自动等于产品验收通过。

## 7. Release 规则

每个可交付版本使用 GitHub Release：
- 版本号和变更摘要
- 对应源码 Commit
- 构建产物下载
- SHA256（适用时）
- 测试结果和目标环境
- 已知限制与未完成项

不得只在聊天中发送文件而不在 GitHub 保存正式交付记录。
