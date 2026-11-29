# P0-02A｜26KF 静态页面资源盘点审计报告 V1.0

## 结论

状态：**PASS_CANDIDATE**（仅表示 P0-02A 资源盘点门通过；等待独立审查后才可启动 P0-02B）。

基线母版 SHA256：55fae4da07a9d7880b535d470c71bc7f123e7a608810fe5dfe989055a3060e53  
输入提交：9619ea6e27dd48d625f8c126d75049d13c81667d  
目标分支：feature/26kf-assets-and-dual-source-migration

本轮实际 Main HEAD 在开始时为 4d3547edc89944b1b04b2a21d8933fc3fe1b1317，与合同记录的 d17c53dfcee7b09b6e2224fdb598d0faaa23c60f 不同。该差异只作记录；P0-02A 不合并 Main、不改 Main。提交后的 Main 状态由 GitHub Issue 交付记录核验。

## 1. 页面结构总览

独立检查了原始 2048×1327 母版、26 张 KF、26 张 Viewport、组件地图、图层地图、响应式约束图、SVG Region Map 和 R1 SVG coverage audit。来源截图显示的组件视觉状态与 JSON 映射交叉核对。

| 页面模板 | 关键帧 | 资源特点 |
|---|---|---|
| HOME | KF01 | 首页近期渔获卡、动态照片/资料和拍摄入口；底部水面与草为合成背景证据 |
| FISH_CAPTURE | KF02 | 相机实时画面槽、取景角标、缩放胶囊、底部相机控制托盘 |
| FISH_RECOGNITION | KF03–KF20 | 同一照片容器、阶段文字、Orb/Task Energy、水光和鱼体绘制阶段 |
| RESULT_HERO | KF21 | 结果大图、鱼种字形揭晓、水域页面环境 |
| RESULT_DETAIL | KF22–KF26 | 共享结果卡、照片缩略图、资料布局、底部保存/记录操作 |

26 帧是五种页面模板/识别状态，不是 26 套独立页面。KF21–KF26 在源图中使用 page_id=RECOGNITION_RESULT，本清单根据实际构图细分为 RESULT_HERO（KF21）和 RESULT_DETAIL（KF22–KF26），同时保留源 page_id 与 stage_id。

## 2. 资源分类统计

| 主分类 | Occurrence 数 |
|---|---:|
| STATIC_VECTOR | 26 |
| NATIVE_COMPOSE | 90 |
| RASTER_STATIC | 0 |
| DYNAMIC_SLOT | 34 |
| SOURCE_REUSE_RESERVED | 98 |
| GEOMETRY_ONLY | 26 |
| REFERENCE_ONLY | 0 |
| UNRESOLVED | 0 |
| **总计** | **274** |

分类以每个 Occurrence 的主责任为唯一分类。照片数据虽然动态，但照片容器/结果卡等结构仍归 Compose；其照片/字段值另以 dynamic_slot_contract 标记。来源双源中的鱼体区域描述真实用户照片，不是静态鱼图或模型 Mask。

## 3. 共享与变体

清单建立 26 个 Component 家族，包括零可见实例但明确保留的 CMP_FISH_MASK。其余 274 个 Occurrence 均按 Component ID 回连家族。

- 跨多帧复用家族：21。
- 单次观测家族：4。
- 观测到的家族/上下文 variant_id 数量合计：38；动态动画进度不当作独立图片。
- 识别照片框 KF03–KF16 的 BBox 为 184×245，KF17–KF20 为 182×245；保留一个容器家族和两个观测尺寸变体。
- HOME/CAPTURE camera tray 与 capture button 各使用一个共享家族、两个上下文变体。
- Header/标题按 home、capture/recognition、result 分三种路由视觉/文案变体；文字仍运行时渲染。
- 结果详情的五帧共享相同结果卡、缩略图容器、元数据区和操作按钮结构。

将 274 条 Occurrence 单独保留用于坐标追溯，但不生成按 KF 重复的 274 项独立资产。

## 4. 动态内容槽

识别到 34 个主分类为 DYNAMIC_SLOT 的 Occurrence。另有 Compose 结构（主页预览卡、识别照片容器、结果元数据等）通过 dynamic_slot_contract 标记动态子字段：

- CameraX 实时图像和用户照片。
- 首页渔获照片、鱼种和资料。
- 识别状态/阶段文字。
- speciesKey/displayName 和书法 Glyph 数据。
- Hero/缩略照片与渔获资料字段。

这些输入不导出 PNG/WebP。动态槽只生成几何、圆角、显示规则与字体/裁剪合同。模型结果不得在 P0-02A 固化成静态图。

## 5. 双源排除统计

SOURCE_REUSE_RESERVED 共 98 个可见 Occurrence，横跨 9 个定义；CMP_FISH_MASK 额外 0 个实例但作为已批准的运行时组件保留在 Definition 表。

- AI-Orb-Demo：5 个 Component Definition，82 个可见实例（Orb Scene 18、Core 15、Glass optics 15、Task Energy 18、Perimeter waterlight 16），锁定 commit 620d0e9acf8f9d85184294d15de1e9fb232e4419。
- Fish-Mask-Gold-Contour-Lab-Demo：4 个 Component Definition，16 个可见实例（Fish Body 6、Fish Mask 0、Gold Contour 5、Contour Glow 5），锁定 commit d838a8a716c221ca01a76fcd7d44d101c7d4b893。
- 未复制源代码、资产、截图，也未重做 Orb、WaterLight、Mask、Contour 或 Glow。
- 鱼体 BBox 仅描述用户照片中的主体范围，不可裁图形成生产资产。

## 6. 背景资源分析

单独记录 5 个可观察页面表面候选。每项都在独立 Viewport 上记录了 viewport-local sampling box、映射后的 frame/atlas 坐标、9 个真实像素采样点、颜色值、遮挡情况、纹理观察、可信度与后续路径。

| 候选 | 证据帧 | 证据判断 | 结果 |
|---|---|---|---|
| HOME 水面 | KF01 | 渔获卡/按钮附近局部取样，背景与前景草并存 | BACKGROUND_RECONSTRUCTION_REQUIRED |
| Capture 柔和水色背景 | KF02 | 取景框中部有无遮挡像素区 | BACKGROUND_RECONSTRUCTION_REQUIRED |
| Recognition 水色背景 | KF03 | 照片左侧窄边像素可见，水光尚未进入后续状态 | BACKGROUND_RECONSTRUCTION_REQUIRED |
| Result Hero 水面 | KF21 | Glyph 下方水面/焦散区域可见 | BACKGROUND_RECONSTRUCTION_REQUIRED |
| Result Detail 页面表面 | KF22 | 卡片边缘、水泡和底层表面合成，无法无损分离 | BACKGROUND_RECONSTRUCTION_REQUIRED |

这些采样是母版中真实可见像素的证据，不能当作已批准的精确颜色 token。当前没有任何背景允许按矩形直接裁出可生产图层；禁止采用 AI-Orb-Demo 的 tab2_underwater_bg.png 替换本母版背景。

## 7. 不可无损提取项目

1. 页面底色、水面、焦散、草和泡泡与透明 UI/光效混合，扁平 PNG 无法证明原始层边缘或 alpha。
2. Orb、Task Energy、外围 L1–L4 水光与鱼轮廓/发光在母版中只是视觉证据；具体运行时渲染分别属于锁定源仓库。
3. 母版中的用户照片、鱼体、结果照片和元数据均为动态内容；不成为 demo 资产。
4. 识别字形无法从低分辨率缩略图确认字体文件、完整文字和许可。
5. 源像素是 Atlas/Frame/Viewport px；母版没有设备密度，因此不直接换算成 dp。
6. 照片 EXIF、源宽高、裁剪策略和 PhotoGeometry 要在真实运行时输入中校验。

清单没有分配任何 RASTER_STATIC occurrence。不能据此认为生产页面不需要背景图层，而是当前没有经过证据验证的独立原位位图资源。

## 8. P0-02B 建议顺序

1. 先复核五个背景/水面候选的重建证据，形成受审的 Shape/Gradient/Texture 规范。
2. 建立共享返回箭头和相机取景角标 VectorDrawable。
3. 使用 Compose 建立三类 Header/Title、两类相机托盘与拍摄键、识别照片容器、结果卡/资料/操作布局。
4. 接通 CameraX、真实用户照片、RecognitionResultSnapshot、鱼种字符串和渔获元数据的动态槽。
5. Orb/Fish能力等待F2-02/F4-02按锁定源Commit直接迁移，不得以静态模拟代替。
6. 完成上述实施后由后续页面重组 Work 对 KF01–KF26 做独立视觉对照。

## 9. 未决事项

- 书法 Glyph 字体/资源来源和许可待核验。
- 其它中文文本字号/字体家族依据不足；不引入外部字体。
- 背景层级和独立资源导出边缘不可由扁平 PNG完全证明。
- Viewport px 到 dp 的密度关系待目标设备核验。
- 真实照片的 EXIF、UV、scale/crop 规则需PhotoGeometry实测。
- 源 Orb/Fish 资源的许可证和重分发状态沿用源仓库审计门，不在本 Work 中重新放行。

## 10. 文件与验证

JSON/CSV 共 274 条可追溯实例；完整 Definition 表 26 项。验证脚本会重新读取锁定母版、P0-01 maps/audit、清单和 CSV，逐项核对坐标、双源排除、动态槽、共享家族、背景证据和 SHA256SUMS。本轮没有执行 Compose 构建或 P0-02B 资源提取。
