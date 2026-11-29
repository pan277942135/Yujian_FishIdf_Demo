# 双源 Demo 模型与资源清单

> 本清单绑定 AI-Orb-Demo Main 620d0e9acf8f9d85184294d15de1e9fb232e4419 和 Fish-Mask-Gold-Contour-Lab-Demo Main d838a8a716c221ca01a76fcd7d44d101c7d4b893。清单只用于审计和后续人工选材，不代表已复制到目标工程。

## 1. 总体资源规模

| 资源域 | AI Orb | Fish Mask |
|---|---:|---:|
| app/src/main/assets | 40 文件，约 3.33 MB | 18 文件，约 23.8 MB |
| app/src/main/res | 21 个，2,910,004 bytes | 22 个，934,773 bytes |
| 模型二进制 | 未发现 TFLite / ONNX 鱼类模型 | 4 个模型文件，23,784,881 bytes |
| 字体文件 | 未发现 app/src/main/res/font | 2 个字体，63,096 bytes（许可待核验） |
| 测试图片 | 主要是演示 / 视觉样本 | 多张真实鱼图 fixture，2,328,009 bytes |
| 大型归档 | WaterWorld、历史 APK、ZIP、证据包 | CI 生成的大型诊断 / 证据包 |

## 2. AI-Orb-Demo 资源

### 2.1 Orb V3 运行资产

路径：app/src/main/assets/orb_v3/

| 资源 | 数量 / 大小 | 用途 | 处理建议 |
|---|---:|---|---|
| volume/fluid_color_z00.webp … z31.webp | 32 张空间 Z-slice | GLES 3D Volume Texture | 核心候选，完整保留并校验 SHA |
| maps/emerald_distribution.webp | 157,210 bytes | 内部颜色分布 | 候选 |
| optics/caustics.webp | 129,344 bytes | 焦散光学 | 候选 |
| optics/glass_environment.webp | 16,686 bytes | 玻璃环境 | 候选 |
| manifest/ORB_V3_ASSET_MANIFEST.json | 8,810 bytes | 资源 Manifest | 必须保留 |
| manifest/MASTER_FIDELITY_V32.json | 30,712 bytes | 视觉 Fidelity 参数 | 必须保留为版本合同 |
| manifest/SHA256SUMS | 3,288 bytes | 资产校验 | 必须保留 |

Orb V3 的 32 张 WebP 是 256×256×32 空间体积切片，不得误当作 32 帧动画。上传后 3D RGBA 纹理的理论显存约 8 MB，另需考虑玻璃、焦散、Render Target 和其他 GPU 资源。

### 2.2 AI Orb 应用内其他资源

| 路径 | 大小 | 分类 | 建议 |
|---|---:|---|---|
| app/src/main/assets/tab2_background/tab2_underwater_bg.png | 1,557,320 bytes | Tab2 背景 | 由人工确认是否采用 |
| app/src/main/assets/task_demo/fishing_photo.webp | 689,142 bytes | 默认演示照片 | 只作为样本 / 演示图候选，不替代用户输入 |
| app/src/main/res/drawable/ic_orb_launcher_*.jpg | 596,217 bytes | Launcher 图标 | 可选 |
| app/src/main/res/drawable/ref_master_qa_only.png | 2,004,711 bytes | QA 对照图 | 禁止作为生产资源打包 |
| mipmap / colors / strings / themes | 常规资源 | Android App 壳 | 重新按目标 App 生成，不整套复制 |

### 2.3 Tab2 外围水光资源

| 路径 | 大小 | 用途 |
|---|---:|---|
| docs/tab2/assets/TAB2_PERIMETER_HIFI_REFERENCE_ASSETS_V2.zip | 5,597,265 bytes | L1–L4 外围水光高保真材质参考包 |
| docs/tab2/assets/TAB2_PERIMETER_EDITABLE_LAYER_PACK_V1_1.zip | 58,568 bytes | 可编辑图层资源 |
| docs/tab2/assets/TAB2_P0_HIGH_FIDELITY_MASTER_V1.png | 2,171,118 bytes | 视觉参考 Master |
| docs/tab2/assets/TAB2_PERIMETER_RESOURCE_MAP_V1_1.svg | 9,843 bytes | 资源结构图 |

外围资源必须先由 Gradle PrepareTab2PerimeterAssetsTask 解包 / 校验。当前 Main 该任务存在 sha256 方法运行时解析错误，因此不能把“资源包存在”当成“APK 已成功集成”。

### 2.4 Water World 资源与历史归档

| 资源 | 大小 | 分类 | 目标处理 |
|---|---:|---|---|
| releases/water-world-v2-v21/delivery/WATER_WORLD_V2_1_ASSETS.zip | 65,417,819 bytes | Water World V2.1 场景资产 | 默认不迁移 |
| releases/water-world-v2/WATER_WORLD_V2_ASSETS.zip | 11,678,323 bytes | Water World V2 旧资产 | 默认不迁移 |
| releases/water-world-v2-v21/ 整个子树 | 713 文件，约 982 MB | 场景资产、截图、证据和历史交付混合 | 禁止整目录复制 |
| 全仓库 APK / ZIP | 17 APK、14 ZIP | 历史构建和归档 | 不进入目标工程 |

WaterWorld AssetStaging 会把 65+ 场景纹理 / Mesh / Draw Bindings / Motion Profile 解包到应用 Cache。若目标 Demo 不保留完整生态球，不应携带该资源链路。

### 2.5 Orb / Photo 资源消费者映射

| 资源 | 代码消费者 / 当前路径 | 迁移注意 |
|---|---|---|
| `orb_v3/volume/fluid_color_z00…z31.webp` | Orb V3 WebP Asset Loader / 3D Volume Texture / AIOrbCore | 32 张空间 Z-slice；保持完整 SHA / Manifest |
| `orb_v3/maps/emerald_distribution.webp` | Orb V3 材质 / Volume 分布 | 与 MASTER_FIDELITY_V32 版本绑定 |
| `orb_v3/optics/caustics.webp`、`glass_environment.webp` | Orb 光学 / Shader 渲染 | 保留真实消费者关系和授权 |
| `tab2_background/tab2_underwater_bg.png` | Tab2 / WaterWorld 背景资源 | 是否进入目标产品由人工决定 |
| `task_demo/fishing_photo.webp` | PhotoTextureRenderer 的默认演示照片 | 仅演示 / 回归素材，不得替代用户图片 |
| `docs/tab2/assets/*` | 外围水光设计参考、图层包和结构图 | 属于设计 / 构建输入，不是全部直接打入 APK |
| `releases/water-world-v2-v21/*` | WaterWorldAssetStaging / Loader / RenderGraph | 默认不迁移完整子系统 |

**动态图片接入缺口：** `PhotoTextureRenderer.uploadCustomPhotoBitmap(bitmap)` 已存在，但锁定 Main 的 `AIOrbScene` Task 绘制路径仍调用内置 `fishing_photo.webp`；用户图片 URI 目前由 Main 的 `Tab2WaterWorldCanvas` 接收。两条路径没有形成统一动态照片桥接。

## 3. Fish-Mask-Gold-Contour-Lab-Demo 模型资产

### 3.1 模型二进制

| 模型 | 路径 | 大小 | SHA-256 | 运行方式 |
|---|---|---:|---|---|
| YOLOX-Nano Fish Detector | models/fish_detector_yolox_nano_v0_1.onnx | 3,753,998 bytes | 98257b953b0e9f8aa673572fe4a9749a730ed8a2c014a42b7c492a0e3592c9a1 | ONNX Runtime，CPU 默认 |
| Fish Classifier v0.2 | models/fish_classifier_v0_2.tflite | 6,244,908 bytes | 29c2f2fd1608178f023b8e35edf632c0dd685df4a7ae1c3562220a7352ccce18 | TensorFlow Lite，CPU 1 thread |
| SlimSAM-77 Q8 Vision Encoder | models/slimsam/onnx/vision_encoder_quantized.onnx | 8,882,165 bytes | cce23c7b2e5d4f330932738fb67ba518e04b0d99ccdd1cccd22a7da4e01f2971 | ONNX Runtime CPU |
| SlimSAM-77 Q8 Prompt / Mask Decoder | models/slimsam/onnx/prompt_encoder_mask_decoder_quantized.onnx | 4,903,810 bytes | cb90b279f549d2cab7fd6e20c38522438c65d84bdcca3d2a764cff7d857fdce2 | ONNX Runtime CPU |
| **模型二进制合计** | 4 个文件 | **23,784,881 bytes** | 各模型分别校验 | 端侧本地推理 |

模型文件在 APK assets 内，运行时通过 SHA-256 校验；SlimSAM ONNX 文件会安装到应用 Cache 并再次校验。当前模型链路不要求云端推理。

**Manifest 大小差异：** `slimsam_model_manifest.json` 中 Vision Encoder / Decoder 的 `size_bytes` 分别为 8,880,692 / 4,902,884 bytes；锁定 Git Tree 中实际文件分别为 8,882,165 / 4,903,810 bytes，合计相差 2,399 bytes。当前代码 / CI 有 SHA-256 校验，但 Manifest 的大小元数据需要在迁移前按实际文件重新生成。

### 3.2 模型合同与配置

| 资源 | 用途 |
|---|---|
| models/class_map.json | 15 类鱼种映射和中文显示名 |
| models/tensor_contract.json | TFLite 输入输出 Tensor 合同 |
| models/fish_classifier_v0_2.metadata.json | 分类模型元数据 |
| models/model_release_contract.json | 模型发布快照 |
| models/metrics.json | 训练 / 验证 / 测试指标 |
| models/parity_report.json | 模型导出 / 推理一致性报告 |
| models/preprocess_comparison.json | 预处理对比 |
| models/recognition_pipeline_v1.json | YOLOX / SlimSAM Pipeline 配置 |
| models/slimsam/slimsam_model_manifest.json | SlimSAM 版本、SHA、Tensor 合同和许可 |
| models/slimsam/preprocessor_config.json | 1024 输入、RGB、归一化、padding 合同 |
| models/slimsam/config.json | 模型配置 |
| models/slimsam/quantize_config.json | Q8 量化配置 |
| models/slimsam/README.md | 模型卡 |

### 3.3 模型精度与许可

- Fish Classifier：15 类；测试集 794 个样本，Top-1 Accuracy 81.23%，Top-3 Accuracy 94.58%，Macro-F1 81.30%。这是模型离线测试集指标，不等于目标设备真实钓鱼场景准确率。
- 分类器输出 [1, 15] float32；输入 [1, 3, 224, 224] float32；当前 UI 策略 Top-1 >= 0.45 且与 Top-2 margin >= 0.12 才作为强结果，否则进入 CONFIRM / UNKNOWN。
- YOLOX 输入 416×416，输出合同 [1, 3549, 6]；模型使用单类鱼检测输出。NMS IoU 为 0.45。
- SlimSAM 模型来源为 Xenova/slimsam-77-uniform，Revision 5850ab45f587c112167512ffef949107115e26a0，清单声明 Apache-2.0；Q8 ONNX，CPU Execution Provider。
- YOLOX 和 TFLite 分类器的来源 / 再分发许可在当前模型清单中不够完整，复制前必须补齐授权确认。
- 分类器 metadata 记录了 GCS 训练资产来源 URI；这属于训练 / 模型溯源信息，不代表 Android 运行时调用 GCS。

### 3.4 SlimSAM Tensor 与内存要点

- Encoder 输入：FLOAT32 [1, 3, 1024, 1024]。
- Encoder 两路输出：FLOAT32 [1, 256, 64, 64]。
- Decoder 输出：3 个 256×256 Mask logits 和 3 个 IoU scores。
- 两个 256×64×64 FP32 Embedding 各约 4 MiB，尚未计入输入 Bitmap、ONNX Session、临时 Tensor 和后处理缓存。
- 当前 Session 并行初始化有 1.5 GiB 可用内存门；Encoder Warmup 有 512 MiB 可用内存门。
- YOLOX 可选 NNAPI，但默认配置为 CPU；SlimSAM manifest 明确 CPU；TFLite classifier 使用 CPU 1 thread。

### 3.5 Fish 模型 / 资源消费者映射

| 资源 | 代码消费者 | 迁移注意 |
|---|---|---|
| YOLOX ONNX | ModelAssetAudit / YoloxFishDetector | SHA、输入输出 Tensor、NMS 参数一起迁移 |
| TFLite classifier | FishClassifierAssetAudit / FishSpeciesClassifier / FishClassifierPreprocessor | class_map、tensor_contract、metadata、metrics 和 release contract 必须成套 |
| SlimSAM Encoder / Decoder ONNX | ModelAssetAudit / SlimSamSegmenter / ONNX Runtime Session | 两个 ONNX 与预处理配置、Tensor Contract、Embedding 生命周期一起迁移 |
| class_map.json | FishClassifierAssetAudit / 分类结果中文映射 | class order 必须与 TFLite 输出索引一致 |
| metrics.json | 模型质量审计 | 是离线数据集指标，不是实际场景承诺 |
| test fixtures | SlimSamOnnxRuntimeTest / FishClassifierFourPhotoInstrumentationTest | 仅测试资源，不进入生产 APK |
| font/*.ttf | 当前 `res/font` 中有 Cinzel / Plus Jakarta Sans 两个文件 | 本次静态代码搜索未确认实际引用；迁移前确认是否使用及许可 |

## 4. Fish Mask 测试资源与证据

### 4.1 测试样本

app/src/test/resources 包含：
- fish-fixtures-manifest.json
- fish_crop.jpg
- preset_catfish.jpg
- preset_fish.jpg
- preset_snakehead.jpg

CI 的 SlimSamOnnxRuntimeTest 通过生产 EXIF Loader、Coordinator、SlimSAM Q8 和 tap refocus 处理 4 张内置鱼图。

### 4.2 CI 生成物（非生产资产）

Exact-HEAD CI 46167979537：
- Debug APK ZIP：101,238,352 bytes。
- Diagnostics ZIP：约 1.49 GB。
- Evidence ZIP：约 1.48 GB。
- JUnit ZIP：18,469 bytes。
- API36 classifier evidence ZIP：11,739 bytes。
- API36 Instrumentation：2/2 tests PASS；四张 fixture 全部完成 YOLOX + TFLite 推理，3 张 SUCCESS、1 张 UNKNOWN。
- API36 测试记录中的 YOLOX 单图耗时约 58–122 ms，分类器约 8–9 ms；这是 CI Emulator 的单次观测，不作为目标真机性能承诺。

Diagnostics / Evidence 是 CI 运行生成物，禁止进入目标 APK。目标工程只应保留精简的模型校验、关键阶段日志、必要 Mask / PixelCopy / 关键帧证据和 SHA 清单。

## 5. 资产迁移规则

1. 只迁移经人工批准的生产运行资源和必要模型。
2. 资源迁移必须保留源仓库、Commit SHA、源路径、大小、SHA-256、许可证 / 来源和目标消费者。
3. QA Master、参考截图、历史 APK、ZIP、测试输出、临时视频不进入生产 Assets。
4. 每个模型必须有机器可读 Manifest 和运行时 SHA 校验。
5. 任何缺失许可证、来源或校验值的资源先标记 BLOCKED，不得直接纳入正式交付。
6. 资源包解压、生成和拷贝必须可重复；不允许构建时依赖外部源仓库在线下载。
