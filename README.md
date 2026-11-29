# Yujian Fish ID Demo

> 轻量级 AI 鱼类识别 Demo。GitHub 是项目任务、需求、设计、技术方案、测试和交付记录的唯一事实来源。

## 项目状态

- 当前阶段：项目框架已初始化，正在冻结产品范围
- 当前基线：GitHub 项目初始化提交
- 当前执行任务：[Issue #1｜冻结 Demo 产品目标、核心用户流程与范围](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/1)
- 产品功能范围：以 `docs/PROJECT.md` 为准
- 技术实现方案：以 `docs/TECHNICAL.md` 为准
- 测试与验收标准：以 `docs/TEST_PLAN.md` 为准

## 唯一事实来源

| 内容 | 唯一维护位置 |
| --- | --- |
| 项目目标、范围、里程碑 | [docs/PROJECT.md](docs/PROJECT.md) |
| 产品流程、交互与视觉设计 | [docs/DESIGN.md](docs/DESIGN.md) |
| 技术架构、模块边界与接口 | [docs/TECHNICAL.md](docs/TECHNICAL.md) |
| 测试策略与验收标准 | [docs/TEST_PLAN.md](docs/TEST_PLAN.md) |
| 开发、任务和交付流程 | [docs/WORKFLOW.md](docs/WORKFLOW.md) |
| 待办、缺陷、决策与执行状态 | GitHub Issues / Pull Requests |
| 自动化验证 | GitHub Actions |
| 可交付版本与构建产物 | GitHub Releases |

不得在仓库外维护另一套权威任务表、设计文档或验收记录。外部工具如被临时用于制作素材，最终有效版本和必要说明必须回存本仓库。

## 核心研发流程

1. **定义**：在项目文档中明确目标、范围、用户流程和成功标准。
2. **设计**：在 GitHub 文档中冻结产品交互、视觉规范、技术架构和接口。
3. **拆任务**：每个可独立交付的工作项建立一个 GitHub Issue，明确范围和验收标准。
4. **实现与验证**：通过分支和 Pull Request 完成代码、文档及测试；CI 结果作为自动化验证证据。
5. **交付与更新**：合并后即时更新 Issue、项目状态和变更记录；可安装版本通过 GitHub Releases 发布。

## 基本规则

- 一个任务对应一个 Issue；Issue 是任务状态的唯一记录。
- 一个功能或修复通过对应 Pull Request 交付，并关联 Issue。
- 需求、设计、接口或验收标准发生变化时，必须先更新对应文档，再按更新后的标准实现。
- 代码、文档、测试和必要素材应在同一个 PR 中保持一致。
- 未执行的测试不得标记为通过；环境阻塞必须标记为 BLOCKED。
- 只有合并到 `main` 且满足验收标准的内容，才视为项目有效基线。
- 每次任务完成后立即更新 Issue 状态、文档和变更记录，不积压到阶段末尾。

## 文档入口

- [项目定义与范围](docs/PROJECT.md)
- [产品与视觉设计](docs/DESIGN.md)
- [技术方案](docs/TECHNICAL.md)
- [测试与验收](docs/TEST_PLAN.md)
- [GitHub 工作流](docs/WORKFLOW.md)

## 状态定义

- `TODO`：尚未开始
- `IN_PROGRESS`：正在执行
- `BLOCKED`：存在明确阻塞，未完成验收
- `IN_REVIEW`：实现完成，等待审查或验证
- `DONE`：验收通过，交付记录已更新

`DONE` 必须有可检查的 PR、测试结果或交付证据支撑。
