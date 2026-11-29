# F1 工程与图片输入合同

状态：实施候选，未验收。Issue #4。仅工程验证版；不含 Orb、模型或鱼种结果。
- 唯一 Activity/单 app；原生 Compose、CameraX、Photo Picker。首页、相机、照片预览、取消、错误、返回首页。
- 统一 URI 解码到 EXIF 归一化 canonical image；原始字节 SHA256 与独立 generationId；显示图最长边 2048、工作图最长边 1024；坐标采用 canonical normalized XY，显示 ContentScale.Fit；GL/Mask 几何在 F2/F4 扩充同一合同。
- 64 MiB 输入文件、200 MP 原始像素上限为 F1 防御性实现默认值（不是最终产品限制）；不支持的输入明确失败。取消旧任务和 generation 检查；Bitmap 不提前 recycle，消费者释放引用后由 GC 管理；相机临时文件完成/取消清理。
- 依赖沿用锁定源版本；不复制旧 App 或 Firebase、密钥、签名文件。Gradle wrapper JAR/脚本来自锁定 Fish 源仓库；目标默认 debug 签名，不承诺跨 CI 安装覆盖。
- CI 必须验证 exact SHA、KVM、API36、构建、Lint、单测与实际 instrumentation。APK 只有必要门通过后才作为候选交付。相册实际选图和权限拒绝等尚需补齐自动化覆盖，不能用 picker cancel 代替真实选图验收。
- F1 UI 是功能验证壳，不是已冻结高保真，不使用假识别或假 Orb。
