# F1 工程与图片输入合同

版本：V1.2。关联 Issue #4。此合同定义 F1 的输入边界。Main push 默认运行 Host 回归；API36 真实设备运行与 Tested-Binary APK 交付由手动 CI 输入控制，人工真机验收仍须单独记录。

## 1. 范围

- 单一 `:app`、单 Activity、Jetpack Compose；AndroidX Photo Picker、CameraX、ExifInterface。
- 只交付图片输入和预览验证壳。不含 Orb、AI 模型、Mask、轮廓和识别结果。
- 所有解码照片先按 EXIF 方向归一化，Canonical Image 是后续 Runtime 的唯一图像坐标基准。

## 2. 图片身份与尺寸

- 每次接受一次新的选图或拍摄结果，生成全新的 `generationId`。
- `sourceSha256` 是实际读取到的原始编码字节的 SHA256；URI 不作为内容身份。同一编码文件重复加载的 SHA256 相同，Generation ID 不同。
- `canonicalWidth` / `canonicalHeight` 是 EXIF 归一化后的原始尺寸。
- Display Bitmap 最长边不超过 2048 px；Work Bitmap 最长边不超过 1024 px。两者从同一张归一化图生成，保持比例，不裁切。
- 每张图的 `PhotoGeometrySnapshot` 绑定 Generation ID、SHA256、Canonical、Display 和 Work 尺寸。Work、Display、Canonical 使用比例映射；Compose `ContentScale.Fit` 的屏幕变换由 FitRect 映射并支持留白反变换。
- F1 当前输入防御上限为 64 MiB 和 200 MP；这些是工程限制，不是面向用户的最终产品规格。
- 无法读取、文件损坏、不支持格式、超过字节或像素上限时进入明确错误状态，不得保留旧图并显示 PhotoReady。

## 3. Photo Picker 与取消

- 使用系统 Photo Picker 返回的 URI 读取实际用户选择的图像；API36 自动测试将 JPEG 和 PNG 写入 MediaStore，再在系统 Picker 中实际点选并校验返回内容 SHA256 和 Canonical 尺寸。
- 首次取消不得产生 PhotoReady。已经显示照片后取消第二次选择，应保持原图身份和预览。
- 每次 Picker 选择均重新解码；新的加载开始时清除旧 PhotoReady，完成后仅接受当前请求的结果。

## 4. 相机权限与 CameraX

权限 / 相机状态为 `NOT_REQUESTED`、`REQUESTING`、`GRANTED`、`DENIED`、`DENIED_PERMANENTLY`、`CAMERA_READY`、`CAPTURING`、`CAPTURED`、`ERROR`。

- 首次使用相机才请求运行时权限。拒绝后相册仍可用；仍可申请时允许用户再次申请，不循环请求。
- 系统不再显示权限框时提示用户到应用系统设置手动授权；返回应用后重新检查权限并恢复 CameraX。
- 未授权不绑定相机。绑定或拍照异常返回明确错误，并可回到相册。
- 页面取消、页面离开或拍摄出错时解绑相机并清理未交付的 `capture-*` 临时文件；交付给图片加载任务的文件在任务结束后删除。

## 5. EXIF 与像素方向

每个八方向的 EXIF 文件必须通过 PhotoLoader 实际解码。测试分别断言 EXIF 元数据、Canonical 几何、归一化 Bitmap 四角像素和源文件 SHA256；像素样本为非正方形且四角颜色可区分。回归表：

| Orientation | 归一化四角（左上、右上、左下、右下） |
|---:|---|
| 1 | A B C D |
| 2 | B A D C |
| 3 | D C B A |
| 4 | C D A B |
| 5 | A C B D |
| 6 | C A D B |
| 7 | D B C A |
| 8 | B D A C |

编码字节的 SHA256 不因像素归一化而改变；相同文件重复加载必须得到相同归一化像素和 SHA256、不同 Generation ID。

## 6. 加载与 Bitmap 生命周期

- 文件读取按块执行大小限制并响应协程取消；临时输入文件使用 `finally` 清理。
- 新请求取消旧任务；旧任务成功或失败均不得覆盖新 Generation 的状态。
- ViewModel 持有当前 PhotoInput；Compose 仅在该状态使用 Bitmap。实现不得主动 recycle 仍可能被 UI 或后续消费者引用的 Bitmap；被替换后仅释放对象引用，由 GC 回收。
- Activity 重建与后台恢复保留 ViewModel 当前输入；页面返回首页重置状态并取消工作。相机输出文件的拥有者负责清理。

## 7. Exact-HEAD 自动验收与执行边界

- Main push 的默认 Job 只在 `ubuntu-24.04` / JDK 21 检查 Exact-HEAD 与 Configuration Cache，并运行 `:app:testDebugUnitTest`、`:app:lintDebug`、`:app:compileDebugKotlin`、`:app:compileDebugAndroidTestKotlin`。CI 保存 JUnit 与基础 Lint 报告，不生成或上传 APK。
- 手动 `workflow_dispatch` 输入 `run_api36` 与 `build_apk` 均默认为 `false`。开启后，API36 Job 在同一 Gradle 输出 APK 上执行完整 Instrumentation，导出设备已安装 APK 并比较 SHA256；通过后上传 `f1-api36-tested-output`。APK Job 只消费此 Artifact，不重新构建，并比较 Gradle 输出、已安装、传递和最终 APK 的 SHA256，验证签名后上传 `Yujian-F1-V1.2-debug`。
- API36 手动 Job 使用 `ubuntu-24.04`、JDK 21、API36 `google_apis` x86_64、KVM、4 CPU、4096 MB RAM、512 MB heap 和 emulated back camera；启动后实际检查 boot 状态、API、ADB 状态、设备型号和 Android 版本。报告逐项统计真实 Instrumentation XML，并归档系统 UI 截图、Window Hierarchy、设备信息、Gradle 日志和 logcat。
- 只有 Host、API36、测试报告完整性、被测/安装/交付 APK 二进制比对和签名验证全部通过，才能记录自动化验收 PASS。成功运行将 Issue #4 标记 `F1_V1_2_READY_FOR_HUMAN_QA`，并保持 OPEN / `IN_REVIEW`。
- Instrumentation 源码编译成功只证明测试可编译，不代表 Photo Picker、系统权限、CameraX 或其他 UI 行为已运行通过。本轮 Issue 状态与逐项实际结果以 Host CI 和测试报告为准。
- API36 自动通过不等于人工真机通过。Issue #4 在 HUAWEI CMS-AL20 / Android 16 实测之前保持 OPEN / `IN_REVIEW`；不得据模拟器结果关闭 Issue。
