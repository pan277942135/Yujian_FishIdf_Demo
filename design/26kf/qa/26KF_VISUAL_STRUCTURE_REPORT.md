# P0-01｜26KF 视觉结构提取 V1.1 审计报告

**判定：PASS_CANDIDATE**（待独立审视；Issue #14 保持 open / IN_REVIEW）  
Task ID: YUJIAN_26KF_VISUAL_STRUCTURE_EXTRACTION_P0_01_V1_1  
Repository: pan277942135/Yujian_FishIdf_Demo  
Branch: feature/26kf-assets-and-dual-source-migration  
Initial branch HEAD: e4704eef8db3e692d7d6afe8d493bbe532d8d743（执行前复核一致）  
Main at execution start: e2461c8a3b3e0ee4ab0f9d2fa324c130b18544fe（执行前复核一致）

## 1. 母版身份

design/references/26KF_HighRes_Overview.png：2048×1327 PNG，5,121,802 bytes；SHA-256 55fae4da07a9d7880b535d470c71bc7f123e7a608810fe5dfe989055a3060e53；Git Blob SHA 9f13dd41755b4d83b1c8a9c078063bb537756a30。均与锁定值一致。所有帧为原像素裁剪，无缩放/颜色变换。母版未改动且不重复提交。

## 2. 总览结构与编号

2048×1327 仅是 Atlas 尺寸，不是 APP 页面或 Android 画布。源图的 26 个面板标签为 KF00–KF25；canonical KF01–KF26 保留一位映射并同时记录 source_label。右下 P0-01 时长/说明面板（Atlas BBox [1827, 880, 221, 412]）为注释，不是第27帧。顶部标题带和底部脚注带也不属于 KF。

边界来自逐个可见卡片轮廓描迹；Frame 裁剪包含卡片内 KF 标题条，以保留源标签。未将 2048×1327 当作单个 APP 页面。

## 3. KF01–KF26 边界与视口

26 个面板均呈现完整 APP 页面。L2 显示视口从 Atlas KF 标题条下方开始；表中的视口像素是总览图显示尺寸，不等于原始 APP 分辨率。

| KF | source_label | Atlas BBox | Frame Size | Viewport Type | Viewport Size | 状态 |
|---|---|---|---|---|---|---|
| KF01 | KF00 | [0, 44, 222, 412] | 222×412 | APP_VIEWPORT | 222×395 | IDENTIFIED |
| KF02 | KF01 | [229, 44, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF03 | KF02 | [458, 44, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF04 | KF03 | [686, 44, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF05 | KF04 | [914, 44, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF06 | KF05 | [1142, 44, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF07 | KF06 | [1370, 44, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF08 | KF07 | [1598, 44, 222, 412] | 222×412 | APP_VIEWPORT | 222×395 | IDENTIFIED |
| KF09 | KF08 | [1827, 44, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF10 | KF09 | [0, 462, 222, 412] | 222×412 | APP_VIEWPORT | 222×395 | IDENTIFIED |
| KF11 | KF10 | [229, 462, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF12 | KF11 | [458, 462, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF13 | KF12 | [686, 462, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF14 | KF13 | [914, 462, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF15 | KF14 | [1142, 462, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF16 | KF15 | [1370, 462, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF17 | KF16 | [1598, 462, 222, 412] | 222×412 | APP_VIEWPORT | 222×395 | IDENTIFIED |
| KF18 | KF17 | [1827, 462, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF19 | KF18 | [0, 880, 222, 412] | 222×412 | APP_VIEWPORT | 222×395 | IDENTIFIED |
| KF20 | KF19 | [229, 880, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF21 | KF20 | [458, 880, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF22 | KF21 | [686, 880, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF23 | KF22 | [914, 880, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF24 | KF23 | [1142, 880, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF25 | KF24 | [1370, 880, 221, 412] | 221×412 | APP_VIEWPORT | 221×395 | IDENTIFIED |
| KF26 | KF25 | [1598, 880, 222, 412] | 222×412 | APP_VIEWPORT | 222×395 | IDENTIFIED |

原生 APP 分辨率、device density、dp、安全区未知，均未从 Atlas 推算。

## 4. 页面/阶段/状态

KF01 首页；KF02 空相机取景；KF03–KF09 选图后 Orb 扫描；KF10 PATH_TO_FISH；KF11–KF15 金色鱼体轮廓绘制/稳定；KF16–KF17 Orb 能量回流与横向流动；KF18–KF20 鱼种字形形成并保持；KF21 结果英雄展示；KF22–KF26 结果详情页。

相邻帧的位置/尺寸变化被记录为状态变化，未当作响应式屏幕差异。小号阶段说明、结果字段和鱼种字形未强行 OCR 转录。

## 5. 组件、层级、复用

组件定义 26 个，可观察定义 25，静态定义 10，动态定义 15，共享定义 25，未确定/不可见定义 1。Orb 视觉复用标记实例 82 个；Fish Contour 视觉复用标记实例 16 个。统计直接按 JSON 记录计算。

AI Orb 视觉标记 REUSE_AI_ORB_SOURCE 指向 pan277942135/AI-Orb-Demo@620d0e9acf8f9d85184294d15de1e9fb232e4419，覆盖可见 Core、Glass/Optical、Task Energy 和照片外围整体水光。图像不支持把外围水光拆分成运行时 L1–L4，也不证明源代码符号/实现层级；确切源码映射留给 F2-01。

Fish Contour 视觉标记 REUSE_FISH_CONTOUR_SOURCE 指向 18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo@d838a8a716c221ca01a76fcd7d44d101c7d4b893。图中可见鱼主体、金色轮廓和扩散 Glow；没有将合成照片反推成 Mask。源码/运行时对应关系留给 F4-01。

Layer Map 的 observed_visual_order 和 observed overlap 只描述静态图像；Compose/Canvas/GL 的真实绘制顺序和输入层级保持 unresolved。

## 6. 响应式证据

- 从单一显示视口可计算图上位置和宽高比；少数组件的居中/边缘关系记为 DERIVED 或 INFERRED 候选。
- 候选对齐不是已确认的 Android 布局约束；width/height/scale/safe-area/overflow 多数为 UNKNOWN。
- 只有一套显示视口：breakpoints = NOT_OBSERVED；density = UNKNOWN；dp_conversion = NOT_AVAILABLE；min/max = null。
- 不同 KF 之间的变化可能来自动画/阶段切换，不是响应式证据。

## 7. 自动验证

| 检查 | 结果 | 证据 |
|---|---|---|
| 母版尺寸/字节数/SHA-256/Git blob | PASS | 全部与锁定值逐项一致 |
| 26个KF身份 | PASS | source KF00–KF25 与 canonical KF01–KF26 一一对应 |
| 精确裁剪 | PASS | 每张 PNG 尺寸等于 BBox；逐像素比对源图同一区域 |
| Viewport PNG | PASS | 26 张存在并均能解码；所有 BBox 在 Frame 内 |
| Atlas/Frame/Viewport/Parent/Normalized 坐标 | PASS | 对全部 frame/component 实例执行数值断言 |
| JSON | PASS | 4个 JSON 文件均由 parser 解析 |
| SVG | PASS | XML parser 通过；Inkscape 成功渲染为 2048×1327 PNG |
| Contact Sheet | PASS | 26帧，5列×6行，原始裁剪无缩放 |
| Overlay | PASS | 与母版同尺寸；KF框、视口框和标记层坐标一致 |
| SHA256SUMS | PASS | 所有交付文件均有哈希；manifest自哈希不纳入 |
| 生产范围 / Main | PASS | 只在专项分支增加设计资料；未改生产代码或 Main |

自动检查证明文件/坐标内部一致；组件视觉框由人工迹线建立。柔光和模糊边缘使用近似视觉边界，并以实例 confidence 表示较低确定度。

## 8. 未解决项

1. 原始 APP 分辨率、设备、density、dp、安全区、系统栏和断点未提供。
2. 小号状态文案、结果元数据无法在 Atlas 分辨率下可靠逐字确认。
3. Fish Mask 无法从合成图片独立观察，故不伪造 mask bbox。
4. Glow/水光外缘为近似视觉框，不等于 shader geometry。
5. 真实 Android/GL 绘制与输入层级不能从静态图判断。
6. L1–L4 外围水光子层无法由扁平帧图拆分。
7. 结果字形中文字需由高分辨率原始素材或产品结果数据核验。

## 9. P0-02 输入

可直接使用独立帧、Atlas/Frame/Viewport 坐标、组件唯一 ID、状态变化、可见遮挡、响应式证据级别及双源视觉锚点。实现布局前需另行确认真实设备尺寸/density、系统栏/安全区、横竖屏与窗口范围，并确认源 KF 标签到实现状态的映射；不得从此 Atlas 推导 dp 或断点。

## 10. 文件清单

| 路径 | 大小 bytes | SHA-256 | 用途 |
|---|---:|---|---|
| 26kf/README.md | 2035 | af791b29106ce106bf5e745e665dd082504bec754c380d9589d6bdf8459a3038 | Package navigation |
| 26kf/keyframes/KF01.png | 155205 | 851bc5fdbc0f8c7784decb76181f41dfdcde1df00f7cd6c1a4880eab966a43e4 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF02.png | 109662 | fbe94676c7e66fb4738b7a7b950e59a9c9e7a3c5805e057c84dc79ec102bd6e8 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF03.png | 162846 | fc4be20f5d9844f3f12f93a92386685a592ba44adfe5daaa8e3a6a9b0141a20d | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF04.png | 166587 | fcceb930d4f80602a8833d8037a2f1c79493fc179c19c062aa2bfe3a79e088dd | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF05.png | 168183 | b15464a4674e5d57a0a5cc1b3ee0188ce16f8c2f1a8b93a57845c72931cbb16b | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF06.png | 162341 | b7ed5ea33821ac20886d68cad85cc36e31ada29ba088a54f429fb432b0f32098 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF07.png | 161775 | 41b835dbdbb8e503ec625028d2e547ed101673db90a9096d16a4a82bad19b48d | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF08.png | 165066 | 83b03c33d3c41da893d480761a7ebbe2a04509d555e09bd75890d66a0ca89710 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF09.png | 157610 | 455f8ba3187a46041293a7bac7bed110d1058d1f0b9f20e9eec88e3996f7e5ef | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF10.png | 160353 | 77cac651750c2a77d9d79d852f6302694227a1d1e0f16fbaf7f5c3a0d988716d | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF11.png | 170638 | 6705cafddb4a9b99d7b228c0979a3baf5c13f760d4922c5ec0520d7271192641 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF12.png | 173648 | eca9b96224bcbd65b6eaca824e265711ba95a62b170251d2e47226bc93fe9f21 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF13.png | 168138 | 5955da88e2b88d48fa14f43afbdb6e0716021348d7331b7a56732c9ed45e947d | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF14.png | 172461 | c401636b497b3bc1f097493346e18935c08fb98ed3da81da844bb0170acdd3e3 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF15.png | 176061 | 56d7aff93c9f0eec105600d311b691087ddd73de34a66f73b65a44257e9a28e2 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF16.png | 166920 | 73183866a753db048c738961f16a710a1bf2062fc92560a7b5f514a2886d184b | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF17.png | 172806 | 9b337ba48726209159fbbff457229d9480401e4383af05ef6f29610c90991a28 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF18.png | 167459 | e6bc064ab8bf9413ff34d17ccc071c1fb87b50d16d1e46f010bb3b46331052ad | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF19.png | 169322 | 46f3bd88fdebf2395071a324518e904132187c20b2e5e89e86fc7c1646fec02d | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF20.png | 173727 | bd0c5b5ecdae79e5eda469e2ecfbe36927e6a7199bcd259a775fc1a097b5d313 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF21.png | 151636 | e5d5a672a29e3a5dc5d77b5be16c4278ca5eeb6b12b97a8630f207c64d87929e | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF22.png | 114392 | d02159b281a273b932dc4a188b6d7a38131811202442d9047feb565bf287ebb7 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF23.png | 118096 | 67fb347fcd2382d10546e246e952472c0bf95d46d51b0b49986fa69651125d82 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF24.png | 118932 | fad5ed194861e032daa828462023df620fc27d94cb5926368b89f7a2a3b98e2a | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF25.png | 120110 | 95f3c683be85717e1dedfc23c851b08c1c58fc42e97777b6af374e0650d75724 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF26.png | 121678 | e17afb29d735f187d16851a3fe07c8818a11b3b8f665610d444c5cdac87a6c3b | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/KF_CONTACT_SHEET.png | 3609056 | 9d2cbf24a18196c58ca96fd0f2e13d2f46eff0766f163819299bd01d9368f0ff | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF01_VIEWPORT.png | 153617 | 30ab7dc50e47d063404596f443a0e7983ddf51c4a557506e6457850437678f93 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF02_VIEWPORT.png | 107805 | f9a72c16a7bad58c47d5c2de3ad076945bbb122dad2ca5a1e18ea62d12b11ce6 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF03_VIEWPORT.png | 160530 | 65faff155a134b514c87466f5246f9f7c6a749235087c9160aa6a6029696c847 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF04_VIEWPORT.png | 164576 | 81fea0ad5b11d5bdf1f9e4b8bb8ad933394b4555d10cf4ee15bc139c33a589c4 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF05_VIEWPORT.png | 165726 | 8cd5bf6008cf9108642f9164a4b9585c30dc62889701062d581d38ca569835ec | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF06_VIEWPORT.png | 160238 | 653e60a9cf4e789758518c5ada32237d12ccb6a376560f60952a6cdb1e5cd3ef | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF07_VIEWPORT.png | 159946 | 456d4706df8fbdbbeeba857b8fc02876b8bc7f04727bdbd09a62a84651165370 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF08_VIEWPORT.png | 162896 | cb71bc08e35f0d72aa62d3276ea4956a8f7cb132e86b2ac8864b76e9012cd389 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF09_VIEWPORT.png | 155652 | 3c58f0e24bad03f95d1b4365103f9c689250b0e424b25d739ef04cb6b1bfc870 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF10_VIEWPORT.png | 158242 | bd911d8a9513d87a3779ad854e607aefcaab2fe884ded3516ae0ad95ef18488c | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF11_VIEWPORT.png | 168349 | 984e5f2bda16bd6b90dcbd98ed9a35d6528e7aa3c92d4640c14fda90c104dd5c | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF12_VIEWPORT.png | 171338 | 40565c66b42480b701b9be366c49b5f843142b60a5ddb9a5c90d4e8e13ebe612 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF13_VIEWPORT.png | 165800 | 418e400c8c667c467ee26d0cc1fa7bcb8a3b8f30557975e7c2378564c29ec465 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF14_VIEWPORT.png | 170196 | 4c5884c41e4e273863a88b8df127e09545c51e3a71568c5c777f7b64c30717a9 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF15_VIEWPORT.png | 173676 | dd81a2d813988ee64f7ca8b3055893424bc06739468c1300ebd6feb53cc68f70 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF16_VIEWPORT.png | 165140 | 3549785445ba265bf05ec8c63fc2efc178cda3857df069ae0e3485e3a8f7abdb | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF17_VIEWPORT.png | 170939 | 30bdac5bb0cb8b1876e71778ddff96e65d6eae56dac9b0535e8b82caf721ef9c | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF18_VIEWPORT.png | 165505 | 9e7c0db253a1889fa797255df11e2e5b41d5f2b84be52385dee8786ac5138938 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF19_VIEWPORT.png | 167395 | 501ec7e703587e3436b8438e2eab9607e313e502b736c1eafd135e28153c2274 | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF20_VIEWPORT.png | 171683 | 1bc0c631b5e182709244b72e8daa9cac32e9a0d400227c15e2a37254f46d7eda | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF21_VIEWPORT.png | 149819 | 6ea95a5e8b4c4119523fd0dad23d592739d1e03ab01a3af3d9b3b33912eca0dd | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF22_VIEWPORT.png | 112565 | afca569b92f5b3ad730c2cf3e69c7263288d87d5853052e5c4d37790b3276fff | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF23_VIEWPORT.png | 116238 | 18663d11bda6e063b85b1f5b68498524f555db23bc14ac062457628dcc2e860e | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF24_VIEWPORT.png | 117104 | 3b0f8e9222bc3f6eb03d4d46e501986dce8eb2bf864843e2e6c5ce0b48484a2e | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF25_VIEWPORT.png | 118301 | 4d16ca940c813993ed5c965a86d72dc2924a2ec5dfb710f5549a7770a705332d | Frame crop or viewport/contact-sheet reference |
| 26kf/keyframes/viewports/KF26_VIEWPORT.png | 119871 | a3e0613850d7478c55a7476052180d2f5158665dacb4427b2b3c621f3757a152 | Frame crop or viewport/contact-sheet reference |
| 26kf/maps/26KF_COMPONENT_MAP.json | 432618 | eb7fe2dbb86c44b067ae7438c0622ed522486c3a55774f8e06c9eb8304861c48 | Coordinate map and machine-readable design data |
| 26kf/maps/26KF_KEYFRAME_INDEX.json | 80799 | d1d720f39e689f5a6bb1aa5db396f49620f88fbf1a3c46265293bea29490e761 | Coordinate map and machine-readable design data |
| 26kf/maps/26KF_LAYER_MAP.json | 95171 | 7f15217cea9b460747ed54e57d5e08e826791aa468692192458920af6aa88706 | Coordinate map and machine-readable design data |
| 26kf/maps/26KF_REGION_MAP.svg | 29771 | 9211e3f4dbdf37796994f96fb69a71aee59eb95b98e0be3dffd2800c5865e6a4 | Coordinate map and machine-readable design data |
| 26kf/maps/26KF_RESPONSIVE_CONSTRAINT_MAP.json | 302818 | 7c3647245a5770860195baef13a827e6aadb57c1ee733b0064ffcac3474ad704 | Coordinate map and machine-readable design data |
| 26kf/qa/26KF_REGION_OVERLAY.png | 4054860 | f945cfc40c5ba13304a5687e49ece4d9aaed243d68a8d407b3bb1fa741aefa23 | Source-aligned overlay |

本报告自身的哈希列于 SHA256SUMS_P0_01；manifest 本身不含自身哈希。SVG 以相对路径 ../../references/26KF_HighRes_Overview.png 引用原图。

## 11. 下一步

本轮只交付 PASS_CANDIDATE。Issue #14 保持 open / IN_REVIEW，等待独立检查帧裁剪、视口、组件框和坐标映射后再关闭。没有执行 P0-02、生产代码开发、迁移、APK 构建。

## P0-01 R1｜SVG Component Coverage Closure

### Scope and source lock

R1 closes the JSON-to-SVG component occurrence coverage gap. It does not repeat visual extraction, recrop frames, edit the source atlas or revise any of the four V1.1 JSON maps. The frozen source atlas SHA-256 remains `55fae4da07a9d7880b535d470c71bc7f123e7a608810fe5dfe989055a3060e53`.

### SVG occurrence mapping

Each occurrence is represented by one stable `occ-{KF_ID}-{COMPONENT_ID}` group. The group carries the JSON-derived KF/component identity, component type, evidence level, confidence, state, source atlas bbox and parent component ID where applicable. Its one bounds rectangle uses the occurrence's `bbox_atlas` without coordinate conversion.

The 146 existing marker geometries and 26 existing `VP_KFxx` rectangle IDs/bounds are retained. R1 adds the 102 previously absent UI component bounds and nests each viewport rectangle under the matching `CMP_PAGE_VIEWPORT` occurrence. The three added UI layers are Page Shell UI, Camera UI and Recognition UI; the existing semantic layers remain. SVG group order is explicitly marked as audit organization only and is not runtime Z-order evidence.

`CMP_FISH_MASK` has zero occurrences and remains unrendered as a component. The bottom-right timing panel remains a non-frame annotation; the keyframe index still contains exactly KF01–KF26. No dp, density, safe-area or breakpoint values were inferred.

### Automated verification

The standard-library verifier is `qa/verify_26kf_svg_coverage.py`. It writes the machine-generated gate results to `qa/26KF_SVG_COVERAGE_AUDIT_R1.json`, checks the complete manifest, and performs an Inkscape headless PNG export plus rendered-element query. The audit JSON is the source of the measured counts, tool version and commit evidence for this R1 run.

### Status

`PASS_CANDIDATE` is the highest status permitted by this work item. Independent visual review remains outstanding; technical mapping does not establish production runtime layout or Z-order.

### R1 measured results (before GitHub delivery)

| Check | Measured result |
|---|---:|
| JSON occurrences / SVG groups | 274 / 274 |
| Original marker pairs and source bboxes retained | 146 / 146 |
| Newly mapped UI component bounds | 102 |
| Viewport groups tied to the original `VP_KF01`–`VP_KF26` rects | 26 / 26 |
| Unique SVG IDs / duplicate IDs | 586 / 0 |
| JSON/SVG missing or extra pairs | 0 / 0 |
| Coordinate mismatches | 0 |
| Parent relations and layer assignments | all valid |
| CMP_FISH_MASK occurrences | 0 |
| Frame/source-label and frame-bbox checks | 26 / 26 |
| Inkscape headless render and rendered component rectangles | 2048×1327; 274 / 274 |
| SHA256 manifest | 63 entries expected |

The two unchanged large baseline PNGs (`keyframes/KF_CONTACT_SHEET.png` and `qa/26KF_REGION_OVERLAY.png`) exceed this execution connector's inline binary transfer limit. Their Git blob SHAs were re-read from the exact baseline branch tree and match the frozen V1.1 blobs; their original SHA-256 manifest rows are retained. The other 61 manifest entries are hashed from their local bytes. A full repository checkout can run the verifier without the two remote-baseline flags and rehashes every file directly.

The task contract recorded Main at `e2461c8a3b3e0ee4ab0f9d2fa324c130b18544fe`; before R1 began, GitHub reported Main at `d17c53dfcee7b09b6e2224fdb598d0faaa23c60f`. R1 does not modify Main. The pre-existing SHA discrepancy is recorded as context, not as an R1 change.

### GitHub delivery evidence

The R1 payload commit was pushed to `feature/26kf-assets-and-dual-source-migration` with parent `ef771da183aa28968985ca18d010cc904ad41dd9`; the remote branch ref and all six changed-file blobs were re-read and matched. Commit: `66c47dcfb937927b0dba8fae96cac5aa5b119267`. The complete branch tree contains all 62 V1.1 files, the two R1 additions, and no unexpected changes under `design/26kf/`; every unmodified baseline Git blob is unchanged. Main was `d17c53dfcee7b09b6e2224fdb598d0faaa23c60f` before and after the push. The contract's recorded Main SHA (`e2461c8a3b3e0ee4ab0f9d2fa324c130b18544fe`) was already stale before R1 started. The final audit/manifest metadata revision and final branch tip are recorded in Issue #14.
