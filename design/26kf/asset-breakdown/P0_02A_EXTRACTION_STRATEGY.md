# P0-02A｜26KF 静态资源提取方案 V1.0

## 范围和冻结边界

本文件是后续 P0-02B 的提取执行映射。本轮只建立分类与路径计划，不生成生产图片、Vector、Compose 文件或资源 ZIP。唯一母版 SHA256 为 55fae4da07a9d7880b535d470c71bc7f123e7a608810fe5dfe989055a3060e53。26 张 Keyframe 和 26 张 Viewport 只作参照和 QA，不进入生产页面。

26 帧对应五种模板：HOME（KF01）、FISH_CAPTURE（KF02）、FISH_RECOGNITION（KF03–KF20）、RESULT_HERO（KF21）、RESULT_DETAIL（KF22–KF26）。原始 page_id 为 RECOGNITION_RESULT 的 KF21 在本清单中细分为 RESULT_HERO；KF22–KF26 细分为 RESULT_DETAIL。原始标注 KF00–KF25 与规范 KF01–KF26 的映射保持不变。

## 后续目标目录

P0-02B 使用以下目录职责：

- assets/static/backgrounds：仅放经独立审查允许使用的真实静态背景；当前五项背景候选均标记 BACKGROUND_RECONSTRUCTION_REQUIRED，不能从截图直接裁剪。
- assets/static/icons、buttons、cards、containers：只用于确有像素级静态位图且通过边缘/背景污染检查的资源；当前没有已确认 RasterStatic 候选。
- assets/static/vectors：返回箭头、取景框角标，以及经过独立审查的简单图标。
- assets/static/typography：仅在字体来源、许可和字重可核验后使用；普通 UI 文本使用 Android Text。
- assets/static/raster：仅在真正不可由 Vector/Compose 重建且原始透明像素可信时使用。当前清单计数为 0。
- assets/specs/colors、typography、geometry、components：P0-02B 可实现的 Compose/Shape/Gradient 参数、文本槽和坐标规范。
- assets/manifests：后续资源文件 Manifest、来源、SHA256、许可和消费者映射。
- assets/previews/home、capture、recognition、result：仅供重组 QA 预览，不可作为生产背景或页面替代物。

## 分类到实现方式

### STATIC_VECTOR

1. CMP_BACK_BUTTON：一个共享箭头资源，目标 design/26kf/assets/static/vectors/ic_back_arrow.xml。25 次出现只引用同一个矢量；其位置由页头布局决定。
2. CMP_CAMERA_VIEWFINDER：一份角括号矢量，目标 design/26kf/assets/static/vectors/camera_viewfinder_corner_marks.xml。不得从截图抠出低分辨率位图。
3. CMP_CAPTURE_BUTTON 内的相机图形可在实现时采用一个简单 VectorDrawable 子资源，但该组件本身仍作为 Compose 交互按钮处理。

### NATIVE_COMPOSE

- Header、标题、缩放胶囊、相机托盘、拍摄按钮、识别照片容器、结果卡片、资料布局和结果操作均由 Compose 实现。
- 颜色、透明度、圆角、描边、阴影、渐变和对齐记录在 specs/components 与 specs/colors；页面标题和状态文字记录在 specs/typography。
- 主页预览卡的壳体可由 Compose 建立，但照片和渔获数据必须绑定运行时记录。
- 页面标题至少使用 home、capture/recognition、result 三个 route variant；同一标题文本不按 KF 复制图片。
- 相机托盘/拍摄键使用 home-camera-entry 与 capture-controls 两种上下文变体。识别照片容器的几何只允许按映射中观察到的宽度差异设置 base 与 narrow-hold 变体，不得按帧生成 18 套资源。
- Android 文本字号、行高应由后续真机密度核验；本轮 Atlas/ViewPort 像素不是 dp。

### DYNAMIC_SLOT

保留外壳、几何、裁剪和文本样式规范；运行时载荷不进入 PNG/WebP/SVG：

- 首页渔获照片与渔获资料。
- CameraX 实时预览帧及缩放值。
- 识别阶段状态文字。
- 分类器给出的 speciesKey/displayName 和 Glyph 显示。
- RecognitionResultSnapshot 中的 Hero/缩略照片。
- 识别与渔获记录的长度、重量、地点、时间、置信度等字段。

未知的书法字形字体标记 FONT_FAMILY_UNRESOLVED。不得把母版中的照片、文字或鱼种书法裁成素材。

### SOURCE_REUSE_RESERVED

AI Orb 和 Fish Contour 的 9 个 Component Definition、98 个可见 Occurrence 在本轮全部排除独立提取。清单只记录锁定源 Commit、发生帧、消费者与目标资源归属。不得复制源代码或二进制，不得从 26KF 截取 Orb/水光/鱼/轮廓/光晕作为替代品；实际源迁移分别等待 F2-02 与 F4-02 的独立 Work。

### GEOMETRY_ONLY / REFERENCE_ONLY

CMP_PAGE_VIEWPORT 只保存坐标合同，不生成图片。所有 Atlas、Keyframe、Viewport、SVG Overlay 与 Contact Sheet 继续作为分析/QA 参照，不作为生产界面。Atlas、Frame、Viewport 三套坐标必须保留；任何到 Android dp 的换算在设备 density 未核验前均禁止。

## 共享矩阵和变体规则

资产家族以 Component ID 为主键，每个家族只定义一份基础资源或实现契约。共享出现不代表要复制多个文件。已识别的视觉/上下文变体由 variant_id 列出：

- Header / Page title：home、capture_recognition、result。
- Camera tray / Capture button：home_camera_entry、capture_controls。
- Recognition photo container：recognition_photo_base、recognition_photo_narrow_hold（KF17–KF20 的框宽观测差异）；同一个容器家族。
- Perimeter waterlight：recognition_photo_perimeter 与 result_page_environment 只作源实现状态标注，不在本轮复制。
- Species glyph：forming_in_energy、recognition_hold、result_hero、result_detail；字形本身是动态运行内容。
- Orb/Task Energy 的 active/energy_transition，以及 Fish contour 的 progressive_runtime_state 是动画/业务状态，不是可独立导出的静态资源。
- KF01–KF26 的其它重复结构只因布局/内容状态变化，不创建以 KF 编号为名的副本。

CSV 与 JSON 保留每个 Occurrence 的 Atlas/Frame/Viewport BBox。P0-02B 必须用这些坐标回看原 PNG，再用每个家族的同源变体预览证明没有错位和裁切。

## 坐标、裁剪与资源质量

- 坐标当前单位均是源 PNG 像素，不是 Android dp 或最终设备分辨率。
- 只在来源边界清晰时进行可逆裁剪；扁平化透明层、阴影、背景污染不能通过简单裁剪解决。
- 实际拍摄照片由用户输入；遵循 PhotoGeometry/EXIF/图片身份合同，由运行时 Image/Renderer 裁剪，不能复用母版照片。
- Vector 使用独立 XML/SVG 源并在目标分辨率渲染检查；Compose 组件用布局截图和 26KF 对照检查；位图如后续出现必须验证 Alpha 边缘、背景污染、尺寸、色差和 SHA。
- 单一家族的所有 occurrence 要做去重；真正尺寸/颜色/结构变化用显式 variant，不以 KF ID 自动拆分。
- 对背景候选采用 Shape / Gradient / texture specification 的重建流程。清单中真实采样值只作为像素证据，不是未经批准的最终颜色 token。禁止 AI 补图和将 AI-Orb-Demo 背景替代母版。

## 建议的 P0-02B 实施顺序

1. 先完成背景像素层可分离性复核、颜色 token / 渐变/纹理规范和人工确认。
2. 提取两个低风险矢量：返回箭头、Camera viewfinder corner marks；检查透明、尺寸和 Android VectorDrawable 渲染。
3. 用 Compose 建立共享 header/title、camera tray/button、photo container 和结果卡片/metadata/actions。
4. 接入真实相机、用户照片、识别状态和识别结果动态槽；拿掉所有假照片/固定鱼种文字。
5. 由 F2-02/F4-02 工作流直接集成 AI Orb 和真实 Mask/Contour 实现，不能借由本清单自行实现。
6. 建立全家族预览，对 KF01–KF26 做尺寸、状态和缺失项对照；该步骤属于 P0-02C/QA，不在本轮执行。

## 未决和禁止推断

所有五类背景均因与其他层合成而标记 BACKGROUND_RECONSTRUCTION_REQUIRED；实际像素采样及采样框详见 JSON。普通中文 UI 文本可用系统/项目现有 Android Text 栈，但准确字体家族尚未由源文件确认；书法鱼种字形来源和再分发许可未确认。ViewPort px 到 dp 的换算未确定。结果照片和用户照片的完整裁剪行为需用真实照片几何核验。以上未决项必须保留，不得为了完成清单而假定答案。
