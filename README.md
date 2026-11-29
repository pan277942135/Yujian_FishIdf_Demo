# Yujian Fish ID Demo

> 轻量级 AI 鱼类识别 Demo。GitHub Only · Main-first（Issue #13 仅有一条获准 26KF 专项分支例外）。所有任务必须遵守 [项目总规范 V1.4](docs/PROJECT_RULES.md)。

## 项目状态

- 当前阶段：双源审计已完成；融合架构方向已批准；F1 工程实施进入审视阶段；26KF 专项迁移分支已建立
- 已冻结：Android 原生、端侧 AI、独立仓库
- 职责：人工负责总方向、产品/架构决策和真机验收；ChatGPT 负责总体规划、方案设计、Codex 开发指令与结果审视；Codex 负责工程实施、基础/自动化测试、模拟器测试及 APK 交付
- 项目执行规范：[docs/PROJECT_RULES.md](docs/PROJECT_RULES.md)（最高优先级）
- 开发方式：常规任务只使用 `main`；仅 Issue #13 使用 `feature/26kf-assets-and-dual-source-migration`，全部完成后通过唯一最终 PR 合入 Main
- 当前基线：以 `main` 最新 Commit 为准
- 已完成审计：[Issue #2｜双源代码与资源完整审计](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/2)
- 现行架构：[技术合同 V1](docs/TECHNICAL.md)；[批准记录 #3](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/3)
- 唯一高保真视觉基准与效果复用决策：[Issue #12](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/12)（原图已归档并核验）
- 26KF 专项迁移总控：[Issue #13](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/13)；[总体执行路线 V1.1](docs/26KF_ASSET_AND_DUAL_SOURCE_MIGRATION_PLAN_V1_1.md)
- 首个实施任务：[F1 工程壳与图片输入 #4](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/4)（状态以 Issue 为准）
- 审计文档索引：[docs/audit/README.md](docs/audit/README.md)
- 产品功能范围：以 `docs/PROJECT.md` 为准
- 技术实现方案：以 `docs/TECHNICAL.md` 为准
- 测试与验收标准：以 `docs/TEST_PLAN.md` 为准

## 唯一事实来源

| 内容 | 唯一维护位置 |
| --- | --- |
| 项目目标、范围、里程碑 | [docs/PROJECT.md](docs/PROJECT.md) |
| 产品流程、交互与唯一高保真视觉基准 | [docs/DESIGN.md](docs/DESIGN.md) + [Issue #12](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/12) |
| 技术架构、模块边界与接口 | [docs/TECHNICAL.md](docs/TECHNICAL.md) |
| 测试策略与验收标准 | [docs/TEST_PLAN.md](docs/TEST_PLAN.md) |
| 项目最高执行规范 | [docs/PROJECT_RULES.md](docs/PROJECT_RULES.md) |
| 开发、任务和交付流程 | [docs/WORKFLOW.md](docs/WORKFLOW.md) |
| 待办、缺陷、决策与执行状态 | GitHub Issues / main Commit 历史 |
| 自动化验证 | GitHub Actions |
| 可交付版本与构建产物 | GitHub Releases |

不得在仓库外维护另一套权威任务表、设计文档或验收记录。外部工具如被临时用于制作素材，最终有效版本和必要说明必须回存本仓库。

## 核心研发流程

1. **定义**：在项目文档中明确目标、范围、用户流程和成功标准。
2. **设计**：在 GitHub 文档中冻结产品交互、视觉规范、技术架构和接口。
3. **拆任务**：每个可独立验收的工作项建立一个 GitHub Issue，明确范围和验收标准。
4. **实现与验证**：常规任务直接在 `main` 修改并提交；Issue #13 的 26KF 专项只在获准专项分支实施，逐 Work 验收。
5. **交付与更新**：常规任务提交 main 后即时更新 Issue；26KF 专项全部完成后通过唯一最终 PR 合入 Main。可安装版本通过 GitHub Releases 发布。

## 基本规则

- 一个任务对应一个 Issue；Issue 是任务状态的唯一记录。
- 常规功能或修复通过对应 Issue 跟踪，并直接提交到 `main`。
- 唯一例外是 Issue #13 的 26KF 专项：仅使用 `feature/26kf-assets-and-dual-source-migration`；8 个 Work 全部通过审视后才创建唯一最终 PR，禁止中途合并。
- 需求、设计、接口或验收标准发生变化时，必须先更新对应文档，再按更新后的标准实现。
- 代码、文档、测试和必要素材应在同一任务范围内保持一致；常规任务提交 `main`，26KF 专项内容仅提交专项分支。
- 未执行的测试不得标记为通过；环境阻塞必须标记为 BLOCKED。
- 只有直接提交到 `main` 且满足验收标准的内容，才视为项目有效基线。
- 每次任务完成后立即更新 Issue 状态、文档和变更记录，不积压到阶段末尾。
- 如常规任务因仓库规则阻止直接写入 Main，必须标记 BLOCKED；不得借用 26KF 专项例外绕过。

## 文档入口

- [项目总规范](docs/PROJECT_RULES.md)
- [项目定义与范围](docs/PROJECT.md)
- [产品与视觉设计](docs/DESIGN.md)
- [技术方案](docs/TECHNICAL.md)
- [测试与验收](docs/TEST_PLAN.md)
- [GitHub 工作流](docs/WORKFLOW.md)
- [26KF 专项迁移总体计划](docs/26KF_ASSET_AND_DUAL_SOURCE_MIGRATION_PLAN_V1_1.md)

## 状态定义

- `TODO`：尚未开始
- `IN_PROGRESS`：正在执行
- `BLOCKED`：存在明确阻塞，未完成验收
- `IN_REVIEW`：实现完成，等待审查或验证
- `DONE`：验收通过，交付记录已更新

`DONE` 必须有可检查的 main Commit、测试结果或交付证据支撑。
