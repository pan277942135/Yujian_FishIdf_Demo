# Work P0｜F1 API36 Test Harness Reliability Closure V1.3

Task ID: `YUJIAN_F1_API36_TEST_HARNESS_RELIABILITY_CLOSURE_V1_3`
Repository: `pan277942135/Yujian_FishIdf_Demo`
Branch: `main` only
Starting Main: `80cee39ac6966c57bea8e1621c2ab39202cb4865`
Issue: #4

本合同仅修复 F1 Instrumentation 的证据通道、owned capture 清理时序、真实后台恢复验证、报告分类和 Tested-Binary 交付。不得改变图片输入标准、冻结依赖、Hosted Runner/KVM/SDK/Emulator 规格，也不得扩大到 F2 或模型功能。

## 1. Evidence Channel

测试必须复现此前 `/sdcard/Download/f1-evidence` 探测失败，并分别保存 Host ADB 与 Instrumentation Shell 的原始诊断。每条命令记录命令文本、stdout、stderr、退出码；至少记录实际 UID、`/sdcard` 与 Download 目录状态、`/storage/emulated/0` 状态、`df -h /sdcard`、`readlink -f /sdcard` 和 `mkdir/test/ls` 写入探测。

测试侧不能把 `UiDevice.executeShellCommand()` 的空 stdout 当作权限错误。写入探测必须合并 stderr 或独立保留 stdout/stderr，记录结束标记和命令退出码；诊断记录写入 Artifact。

截图与 Window Hierarchy 采用已在 API36 验证可读写的证据位置。默认使用 AndroidTest APK 的私有缓存目录，由 Host 通过 Debug Test APK 的 `run-as` 导出。不得新增 `MANAGE_EXTERNAL_STORAGE` 或其他宽泛存储权限。

每个证据文件必须记录状态、相对路径、大小、SHA256、错误和退出码；PNG 校验签名及图像尺寸，XML 必须可解析。流水线必须逐步验证：

```text
Evidence Write → Device Read/Validation → ADB run-as Export → Host SHA256 → Artifact Upload
```

任一步失败时独立记录 Evidence Gate 失败，不得中断业务动作和断言。

## 2. Capture Manifest

Instrumentation 输出 `EvidenceCaptureResult`、`EvidenceCaptureManifest` 和 `EvidenceCaptureFailure`。每个采集点包含：

```json
{
  "checkpoint": "",
  "screenshot": {
    "status": "",
    "path": "",
    "size_bytes": 0,
    "sha256": ""
  },
  "hierarchy": {
    "status": "",
    "path": "",
    "size_bytes": 0,
    "sha256": ""
  },
  "error": "",
  "exit_code": null
}
```

至少覆盖系统 Photo Picker 打开、JPEG 选中、PNG 替换、Picker 取消、相机权限允许/拒绝、CameraX 预览、拍照、第二张照片、Settings 指引/页面/返回、EXIF 1–8 结果，以及 Activity 重建和 Recent Apps 恢复。不同检查点必须来自各自的实际 UI 采集，不得复制截图。

业务 Instrumentation 与 Evidence Gate 分开出具结果：业务测试只由真实业务断言判定；Evidence 故障不计作业务通过，也不提前中断后续断言；总体验收在 Evidence Gate 未通过时必须 `BLOCKED`。

## 3. Reset / Owned File

`resetDuringLoadCancelsWorkAndDeletesOwnedCaptureFile` 的时序必须先观察取消，再有界等待 owned 文件由 Job completion 回调删除，随后检查 Empty 状态、无晚到结果和无新增临时文件。禁止在断言前手工调用 `delete()`。只有在此测试证明等待后文件仍泄漏，才修复生产 `InputViewModel` 所有权代码。

检查范围包括新请求替换、Reset、正常完成、Load 异常和 Coroutine Cancellation。拥有 capture 文件的工作任务负责清理，不得删除用户媒体原件。

## 4. Activity Recreation 与真正后台返回

Activity Recreation 单独保留 `ActivityScenario.recreate()` 并检查 PhotoInput、generationId、sourceSha256、geometry 和 `photoReady`。

后台返回使用真实系统任务切换：

```text
MainActivity RESUMED → Home → MainActivity STOPPED → Recent Apps
→ 选择现有应用任务 → MainActivity RESUMED → 校验 PhotoInput 和 photoReady
```

不得从后台 Activity 再调用 `startActivity()` 模拟用户返回，不得用 `moveToState()` 替代 Recent Apps。记录 MainActivity 实例标识、生命周期阶段、单调时钟时间、generationId、SHA256、geometry 和恢复 UI 状态。必须等待目标 MainActivity 真正进入 RESUMED 后再执行 Compose 断言。若系统任务切换未成功，按 `TEST_HARNESS_FAIL` 记录，不能误报照片状态丢失。

## 5. API36 Report 与验收

保留全部 19 项 Instrumentation，不删减断言、不以 Mock 代替系统 UI、不将未执行项写为 PASS。成功门槛：19 PASS、0 FAIL、0 ERROR、0 SKIPPED、0 NOT RUN；Evidence Write、Device Read、ADB Export、Host Integrity 均 PASS；Reset、Activity Recreation、Home → Recent Apps → Resume 均 PASS。

报告分类为：

| 分类 | 定义 |
|---|---|
| `INFRA_BLOCKED` | Runner、KVM、Emulator 或设备环境未就绪 |
| `BUILD_FAIL` | Gradle 或 Kotlin 构建失败 |
| `TEST_FAIL` | 真实业务断言失败 |
| `TEST_HARNESS_FAIL` | 测试启动、系统任务切换或自动化框架失败 |
| `EVIDENCE_FAIL` | Evidence 写入、读取、导出或完整性失败 |
| `DELIVERY_BLOCKED` | APK 安装、签名、SHA256 或 Artifact 失败 |

可同时记录多个来源，但必须生成一个 Overall Classification。Host/API36 SDK revision 只比较两边共同安装的组件；API36-only Emulator/System Image 作为专用组件列出，不视为 revision drift。

## 6. Hosted CI / Retry Limit

复用 `.github/workflows/f1-android.yml`。Hosted 环境保持 ubuntu-24.04、JDK 21、API36 Google APIs x86_64、KVM、4 CPU、4096M RAM、512M heap。不得调整 KVM 规则、Runner、SDK 基线、Emulator build 或 Gradle/AGP/Kotlin。

最多两次完整 API36 验证：第一次执行完整诊断与回归；只有在首次根因被明确定位时，才允许针对性最小修复后进行第二次。第二次仍失败即保存证据并停止。

### Run 1 诊断记录

Exact-HEAD Run [46330018634](https://github.com/pan277942135/Yujian_FishIdf_Demo/actions/runs/46330018634) 的 Host CI、KVM、API36 Emulator、SDK 和 AVD 预检均通过。Instrumentation JUnit XML 仅有 1 个 `initializationError`，19 项业务用例均未执行。AndroidJUnitRunner 给出的根因是 `loadedPhotoSurvivesActivityRecreationAndBackgroundReturn()` 的 JVM 返回类型不是 `void`；JUnit 因而拒绝实例化整个测试类。run-as 的 `unknown package` 和无证据目录是 runner 启动失败的后果。

旧共享路径的 Host ADB 原始探测以 `uid=2000(shell)` 执行并成功创建目录：`mkdir_rc=0`、`test_rc=0`，stdout/stderr 与退出码随 Run Artifact 保存。Instrumentation Shell 的同类探测因测试类未初始化而未运行，所以旧 `UiDevice.executeShellCommand()` 空输出的底层原因尚未确认。Run 1 报告将 `initializationError` 错分为 `TEST_FAIL`；第二次尝试前已将 runner 初始化错误归类为 `TEST_HARNESS_FAIL`。最小代码修复是在该测试方法尾部明确返回 `Unit`，让 JUnit 看到 `void` 方法签名。

### Run 2（本轮最后一次 API36 验证）

- 测试实现 SHA：`c08dbe2b8e8825050b6aea847336b05e82662eae`。
- Exact-HEAD Host CI：[Run #463309](https://github.com/pan277942135/Yujian_FishIdf_Demo/actions/runs/46330903806)，成功；Unit Tests 10/10、Lint、主 Kotlin 编译、Instrumentation Kotlin 编译均 PASS。
- API36：[Run #463310](https://github.com/pan277942135/Yujian_FishIdf_Demo/actions/runs/46331073175)，失败；设备为 Android 16 / API 36 / x86_64 `sdk_gphone64_x86_64`，KVM、SDK 安装、AVD profile 和 Emulator acceleration 预检通过。
- 生成的报告分类：`overall=TEST_FAIL`，`failure_categories=[TEST_HARNESS_FAIL, TEST_FAIL, EVIDENCE_FAIL]`。Report Builder 的步骤以 exit 1 结束是其按验收门拒绝非 PASS 结果；它已写出 JSON/Markdown，不是 Python 构建器异常。

真实 JUnit XML 记录 12 项实际执行、7 PASS、5 FAIL、0 ERROR、0 SKIPPED；另有 7 项 NOT RUN，之后 instrumentation process 崩溃。19 项结果：

| Instrumentation 方法 | Run #463310 结果 |
|---|---|
| `allExifOrientationsNormalizeRealJpegPixelsAndRetainEncodedSha` | NOT RUN |
| `cameraPermissionDenialKeepsGalleryAvailableAndAllowsRetry` | NOT RUN |
| `cameraStartupAppOpFailureReturnsToGalleryAndCanRecover` | NOT RUN |
| `cancellingSecondPickerKeepsThePreviouslyLoadedPhoto` | FAIL：选图返回后 Compose hierarchy 不存在 |
| `corruptUnsupportedAndOverLimitImagesFailAndCleanStagingFiles` | PASS |
| `displayAndWorkSizesPreserveAspectAndMapTheSameSourceCoordinates` | PASS |
| `excessivePixelBoundsFailBeforeDecodeAndCleanStagingFile` | NOT RUN |
| `homeAndPickerCancel` | PASS |
| `instrumentationTargetContainsExactGradleSourceSha` | NOT RUN |
| `loadedPhotoSurvivesActivityRecreationAndBackgroundReturn` | FAIL / `TEST_HARNESS_FAIL`：Lifecycle monitor 被从非主线程查询；后台恢复未获证明 |
| `missingExifOrientationKeepsNormalPixelOrder` | PASS |
| `newerPhotoWinsWhenOlderLoadReturnsAnErrorLate` | NOT RUN |
| `newerPhotoWinsWhenOlderSuccessfulResultReturnsLate` | PASS |
| `permanentlyDeniedCameraPermissionOpensSettingsAndReturnsReady` | FAIL：JUnit failure 无错误文本，根因未定 |
| `photoPickerSelectsRealJpegThenPngAndReplacesContentIdentity` | FAIL：选图返回后 Compose hierarchy 不存在 |
| `realCameraCaptureAndReset` | FAIL：找不到 `cameraState=CAMERA_READY` 节点 |
| `realDecodeAndExif` | NOT RUN |
| `resetDuringLoadCancelsWorkAndDeletesOwnedCaptureFile` | PASS |
| `unreadableUriShowsAnErrorAndAValidPhotoRecovers` | PASS |

#### Evidence 根因与原始诊断

Host ADB 诊断记录 UID `2000(shell)`、`/sdcard -> /storage/emulated/0`，挂载为 `/dev/fuse`，空间约 5.8 GB、可用 4.9 GB。Host Shell 创建 `/sdcard/Download/f1-evidence` 成功，`mkdir_rc=0`、`test_rc=0`。所以 Run #463310 没有 Host Shell 对该路径的权限拒绝证据。

当前私有 Evidence 写入位置由 `InstrumentationRegistry.getInstrumentation().context.cacheDir` 决定，属于 `com.yujian.fishidf.demo.test`。CI 在 `:app:connectedDebugAndroidTest` 返回后才调用 `run-as` 导出。Logcat 于 `00:53:14.165` 记录目标 app 正在 instrumentation 时失败；随后 PackageManager 于 `00:53:25.045` 以 `deletePackageX` 停止并删除测试包。导出时 `run-as` stderr 为 `unknown package: com.yujian.fishidf.demo.test`，目录查询 exit 1；`adb exec-out` 虽回报 exit 0，输出实际只有 54 bytes 错误文本，无法解析为 tar，Host 解包 exit 1。该错误文件 SHA256：`acda0d2b80c77a203cae70e923df7f105837ac32365ccfac85e46bbba96a29d3`。

因此，**本轮 run-as Evidence 导出根因已确认是导出时机晚于测试包清理**。不过 Evidence Manifest 未能导出，所以 instrumentation 内部实际截图/Hierarchy 写入状态与 Instrumentation Shell 的旧 `/sdcard/Download` 探测结果仍未知；旧 `UiDevice.executeShellCommand()` 的原始失败根因只得到部分确认。Overall 状态应视为 `ROOT_CAUSE_PARTIALLY_CONFIRMED`。Evidence Gate 报告为 Write / Device Read / Export / Integrity 全部 FAIL，23 个检查点均未导出，截图 0、Window Hierarchy XML 0；不能据此断言设备端写入本身失败。

GitHub Artifact [f1-api36-tested-output](https://github.com/pan277942135/Yujian_FishIdf_Demo/actions/runs/46331073175/artifacts/15338650084) 报告大小 22,598,214 bytes，包含 122 个文件；`SHA256SUMS` 中 119 个条目已全部通过校验。它包含真实 JUnit XML、Logcat、设备/工具链信息、Host 存储探测和导出错误原文，但不含成功导出的截图、Hierarchy 或 Evidence Manifest。

#### APK、Lifecycle 与遗留报告缺陷

Run #463310 的 Gradle 输出 APK 与模拟器安装的 base APK 均为 11,065,361 bytes，SHA256 相同：`c4bbf81497f9dca02e53b6df629c0006103b22af62b4b1af22575b4d967edfed`；安装和启动 exit code 均为 0。由于 19/19 与 Evidence 门未通过，Delivery Job 按门禁跳过，没有四方 SHA256、最终签名验证或最终 APK 下载入口。Artifact 内的 APK 仅为诊断产物，不是交付 APK。

Reset owned capture 文件清理有直接 JUnit PASS。Activity recreation 与真正后台恢复所在测试在 Home 后查询状态时抛出 `IllegalStateException: Querying activity state off main thread is not allowed`；该失败是测试 Harness 缺陷，不能解释为照片丢失，且 recreation 的独立检查结果未保存。Photo Picker 与 CameraX 相关的失败仅证明对应 UI 断言未满足，尚不足以单独定性为生产代码缺陷。

此外，报告把 Host revision 为 null 的 `emulator` 和 `google_apis_api_36_x86_64` 组件计入 common package 比较，并输出 `api36_only_packages=[]`。原始 manifest 显示这些仅在 API36 环境安装；SDK 比较器结果不符合本合同的 API36-only 规则，需作为后续报告修复项审视。本轮不再修改代码或派发第三次 API36 验证。

最小后续修复建议（未实施，等待独立审视）：把 Evidence 写到仍保留安装的目标 Debug APK 私有目录并通过目标包 `run-as` 导出，或在测试 APK 被卸载之前完成导出；同时显式保留远程 `run-as` 退出码并校验 tar 格式。后台 stage 查询需切回主线程或改用生命周期回调。先修订测试/报告实现并重新审查后，再另行决定是否启动新的 API36 工作。

## 7. Tested-Binary 与 Issue

仅当 Host CI、19/19 Instrumentation、Evidence、Lifecycle 全部通过时，APK Delivery Job 才能运行。Delivery 不得重新构建 APK。Gradle 输出、模拟器安装 APK、API36 Artifact APK、最终 APK 四方 SHA256 必须相同；`apksigner verify --verbose --print-certs` 必须通过。最终 Artifact 名称为 `Yujian-F1-V1.2-debug`，文件名为 `Yujian-F1-V1.2-debug.apk`。

失败时 Issue #4 保持 OPEN、正文状态更新为 `BLOCKED`，不得添加 QA READY 标签。完整通过后保持 OPEN / `IN_REVIEW`，标记 `F1_V1_3_READY_FOR_HUMAN_QA`，等待 HUAWEI CMS-AL20 / Android 16 人工验收。自动化通过不等于真机通过，不得关闭 Issue 或启动 F2。
