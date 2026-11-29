# 双源 Demo 融合审计索引

**审计状态：COMPLETE — 融合架构方向已于 2026-11-29 获人工批准。**  
**代码整合状态：NOT STARTED。**  
**源仓库均保持只读，本轮未迁移生产代码。**

## 锁定审计基线

| 来源 | Main HEAD |
|---|---|
| [AI-Orb-Demo](https://github.com/pan277942135/AI-Orb-Demo) | `620d0e9acf8f9d85184294d15de1e9fb232e4419` |
| [Fish-Mask-Gold-Contour-Lab-Demo](https://github.com/18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo) | `d838a8a716c221ca01a76fcd7d44d101c7d4b893` |

## 审计报告

| 文档 | 内容 | 用途 |
|---|---|---|
| [SOURCE_AUDIT_REPORT.md](SOURCE_AUDIT_REPORT.md) | 双源工程结构、源码、运行路径、CI / 测试证据、风险结论 | 审计事实主报告 |
| [SOURCE_FEATURE_MATRIX.md](SOURCE_FEATURE_MATRIX.md) | 两个 Demo 的功能覆盖、复用分类、重写 / 不迁移范围 | 功能融合映射 |
| [SOURCE_ASSET_INVENTORY.md](SOURCE_ASSET_INVENTORY.md) | 模型、WebP、背景、Shader 参考、字体、测试夹具、体积和消费者映射 | 资源迁移依据 |
| [SOURCE_CONFLICT_MATRIX.md](SOURCE_CONFLICT_MATRIX.md) | App / Namespace、渲染、照片输入、时钟、坐标、模型、资源和测试冲突 | P0 / P1 风险清单 |
| [FUSION_PROPOSAL.md](FUSION_PROPOSAL.md) | 推荐架构候选、状态 / 能量合同、融合顺序、验收门和人工决策项 | 历史架构评审输入；批准边界以 TECHNICAL.md 为准 |

## 最终结论

1. 两个源 Demo 能力互补，具备融合基础。
2. Fish Mask 的端侧模型、Mask / Contour 能力有较强测试证据；AI Orb V3 / L1–L4 是目标视觉能力来源，但当前 Main 的离线视觉 Gate 和资源准备任务未通过。
3. 当前 AI Orb Main Task Tab 实际使用 WaterWorld 渲染路径，不是完整 AIOrbScene V3 Task Perimeter 路径。
4. 动态用户照片进入完整 AI Orb GLES 场景的桥接尚未闭环。
5. Fish 的模型链路、Mask 质量门和轮廓绘画可复用，但必须与 Orb 共用照片几何、Session 身份、能量进度和时钟。
6. 两边存在 P0 级入口 / 渲染 / 动态照片 / 状态 / 时间 / 坐标冲突；不得整体复制工程。
7. 目标工程已完成方向评审；具体合同和各实施任务的前置条件未满足前不得开始对应生产代码。

## 人工评审入口

已批准方向见 [正式技术合同](../TECHNICAL.md) 与 [Issue #3](https://github.com/pan277942135/Yujian_FishIdf_Demo/issues/3)。历史提案保持原审计语境；未决具体事项以现行合同为准。
