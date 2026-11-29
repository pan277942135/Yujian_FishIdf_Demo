package com.yujian.fishidf.demo

import android.Manifest
import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.camera.core.Camera
import androidx.camera.core.CameraState
import androidx.camera.core.CameraSelector
import androidx.camera.core.ImageCapture
import androidx.camera.core.ImageCaptureException
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.Observer
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.yujian.fishidf.demo.input.CameraInputState
import com.yujian.fishidf.demo.input.CameraPermissionStateMachine
import com.yujian.fishidf.demo.input.InputViewModel
import java.io.File
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicReference

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme(colorScheme = darkColorScheme()) { InputScreen() } }
    }
}

@Composable
private fun InputScreen(vm: InputViewModel = viewModel()) {
    val state by vm.state.collectAsStateWithLifecycle()
    val context = LocalContext.current
    var camera by rememberSaveable { mutableStateOf(false) }
    var notice by rememberSaveable { mutableStateOf<String?>(null) }
    var cameraPermissionRequested by rememberSaveable { mutableStateOf(false) }
    var requestWasRepeat by rememberSaveable { mutableStateOf(false) }
    var returningFromSettings by rememberSaveable { mutableStateOf(false) }
    var showSettingsDialog by rememberSaveable { mutableStateOf(false) }
    var cameraState by rememberSaveable { mutableStateOf(CameraInputState.NOT_REQUESTED) }
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        uri?.let { notice = null; vm.accept(it) }
    }
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        val activity = context as Activity
        cameraState = CameraPermissionStateMachine.requestResult(
            granted,
            requestWasRepeat,
            ActivityCompat.shouldShowRequestPermissionRationale(activity, Manifest.permission.CAMERA)
        )
        if (granted) {
            camera = true
            notice = null
        } else if (cameraState == CameraInputState.DENIED_PERMANENTLY) {
            notice = "相机权限已关闭，请在系统设置中重新授权；也可以继续使用相册。"
            showSettingsDialog = true
        } else {
            notice = "相机权限被拒绝，可再次申请，也可以继续使用相册。"
        }
    }
    val lifecycleOwner = LocalLifecycleOwner.current
    DisposableEffect(lifecycleOwner, context) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME && returningFromSettings) {
                returningFromSettings = false
                val granted = ContextCompat.checkSelfPermission(
                    context,
                    Manifest.permission.CAMERA
                ) == PackageManager.PERMISSION_GRANTED
                cameraState = if (granted) CameraInputState.GRANTED else CameraInputState.DENIED_PERMANENTLY
                if (granted) {
                    camera = true
                    notice = null
                } else {
                    notice = "相机权限仍未开启，可使用相册。"
                }
            }
        }
        lifecycleOwner.lifecycle.addObserver(observer)
        onDispose { lifecycleOwner.lifecycle.removeObserver(observer) }
    }
    BackHandler(camera || state.photo != null || state.loading) {
        if (camera) camera = false else vm.reset()
    }
    Surface(Modifier.fillMaxSize()) {
        Column(Modifier.fillMaxSize().safeDrawingPadding().padding(16.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Text("渔获识别 · F1", style = MaterialTheme.typography.headlineSmall)
            if (camera) {
                CameraInput(
                    Modifier.weight(1f),
                    onReady = { cameraState = CameraInputState.CAMERA_READY },
                    onCaptureStarted = { cameraState = CameraInputState.CAPTURING },
                    onCaptureError = { message ->
                        cameraState = CameraInputState.ERROR
                        notice = message
                    },
                    onSessionError = { message ->
                        cameraState = CameraInputState.ERROR
                        notice = message
                        camera = false
                    },
                    onCancel = {
                        camera = false
                        cameraState = if (
                            ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) ==
                            PackageManager.PERMISSION_GRANTED
                        ) CameraInputState.GRANTED else CameraInputState.DENIED
                    },
                    onCaptured = { file ->
                        cameraState = CameraInputState.CAPTURED
                        camera = false
                        notice = null
                        vm.accept(Uri.fromFile(file), file)
                    }
                )
            } else {
                val photo = state.photo
                Box(
                    Modifier.weight(1f).fillMaxWidth().testTag("photoViewport"),
                    contentAlignment = Alignment.Center
                ) {
                    if (photo != null) Image(photo.display.asImageBitmap(), "已选择照片", Modifier.fillMaxSize().testTag("photoPreview"), contentScale = ContentScale.Fit)
                    else Text("拍照或选择鱼获照片")
                }
                if (state.loading) CircularProgressIndicator(Modifier.testTag("loading"))
                if (photo != null) {
                    Text("图片已就绪 · AI 尚未接入", Modifier.testTag("photoReady"))
                    Text(
                        "尺寸：" + photo.canonicalWidth + " × " + photo.canonicalHeight,
                        Modifier.testTag("photoDimensions")
                    )
                    Text(
                        "SHA256：" + photo.sourceSha256,
                        Modifier.testTag("photoSha256"),
                        style = MaterialTheme.typography.labelSmall
                    )
                }
                state.error?.let { Text(it, color = MaterialTheme.colorScheme.error, modifier = Modifier.testTag("inputError")) }
                notice?.let { Text(it, modifier = Modifier.testTag("cameraNotice")) }
                Text(
                    "Camera state: ${cameraState.name}",
                    modifier = Modifier.testTag("cameraState"),
                    style = MaterialTheme.typography.labelSmall
                )
                Button(onClick = {
                    if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) ==
                        PackageManager.PERMISSION_GRANTED
                    ) {
                        cameraState = CameraInputState.GRANTED
                        camera = true
                        notice = null
                    } else {
                        val activity = context as Activity
                        val showRationale = ActivityCompat.shouldShowRequestPermissionRationale(
                            activity,
                            Manifest.permission.CAMERA
                        )
                        if (cameraPermissionRequested && !showRationale) {
                            cameraState = CameraInputState.DENIED_PERMANENTLY
                            showSettingsDialog = true
                            notice = "相机权限已关闭，请在系统设置中重新授权；也可以继续使用相册。"
                        } else {
                            requestWasRepeat = cameraPermissionRequested
                            cameraPermissionRequested = true
                            cameraState = CameraInputState.REQUESTING
                            permission.launch(Manifest.permission.CAMERA)
                        }
                    }
                }, modifier = Modifier.fillMaxWidth().testTag("cameraOpen"), enabled = !state.loading) { Text("拍照") }
                OutlinedButton(onClick = { picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) },
                    modifier = Modifier.fillMaxWidth().testTag("galleryOpen"), enabled = !state.loading) { Text("选择图片") }
                if (photo != null || state.loading) TextButton(onClick = vm::reset, modifier = Modifier.testTag("reset")) { Text("返回首页") }
            }
            Text("工程验证版 · 未接入 AI / Orb", style = MaterialTheme.typography.labelSmall)
        }
    }
    if (showSettingsDialog) {
        AlertDialog(
            modifier = Modifier.testTag("cameraSettingsDialog"),
            onDismissRequest = { showSettingsDialog = false },
            title = { Text("需要相机权限") },
            text = { Text("请打开应用设置并允许相机权限。相册选择仍可继续使用。") },
            confirmButton = {
                TextButton(
                    modifier = Modifier.testTag("openCameraSettings"),
                    onClick = {
                        returningFromSettings = true
                        showSettingsDialog = false
                        val intent = Intent(
                            Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                            Uri.fromParts("package", context.packageName, null)
                        )
                        context.startActivity(intent)
                    }
                ) { Text("打开系统设置") }
            },
            dismissButton = {
                TextButton(onClick = { showSettingsDialog = false }) { Text("稍后") }
            }
        )
    }
}

@Composable
private fun CameraInput(
    modifier: Modifier,
    onReady: () -> Unit,
    onCaptureStarted: () -> Unit,
    onCaptureError: (String) -> Unit,
    onSessionError: (String) -> Unit,
    onCancel: () -> Unit,
    onCaptured: (File) -> Unit
) {
    val context = LocalContext.current
    val owner = LocalLifecycleOwner.current
    val executor = remember(context) { ContextCompat.getMainExecutor(context) }
    val previewView = remember(context) { PreviewView(context).apply { implementationMode = PreviewView.ImplementationMode.COMPATIBLE } }
    val capture = remember { ImageCapture.Builder().setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY).build() }
    var ready by remember { mutableStateOf(false) }
    var busy by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    val active = remember { AtomicBoolean(true) }
    val pendingCapture = remember { AtomicReference<File?>(null) }
    val sessionError by rememberUpdatedState(onSessionError)
    val captureError by rememberUpdatedState(onCaptureError)
    val readyCallback by rememberUpdatedState(onReady)
    val captureStarted by rememberUpdatedState(onCaptureStarted)
    val deliver by rememberUpdatedState(onCaptured)
    DisposableEffect(owner, previewView) {
        active.set(true)
        val future = ProcessCameraProvider.getInstance(context)
        var provider: ProcessCameraProvider? = null
        var boundCamera: Camera? = null
        val preview = Preview.Builder().build()
        val cameraStateObserver = Observer<CameraState> { state ->
            if (active.get()) {
                if (state.type == CameraState.Type.OPEN) {
                    ready = true
                    readyCallback()
                } else if (state.error != null) {
                    ready = false
                    sessionError(state.error?.cause?.message ?: "相机启动失败，可继续使用相册")
                }
            }
        }
        future.addListener({
            if (active.get()) {
                try {
                    provider = future.get()
                    preview.surfaceProvider = previewView.surfaceProvider
                    val camera = provider!!.bindToLifecycle(owner, CameraSelector.DEFAULT_BACK_CAMERA, preview, capture)
                    boundCamera = camera
                    camera.cameraInfo.cameraState.observe(owner, cameraStateObserver)
                } catch (e: Exception) {
                    sessionError(e.message ?: "相机启动失败，可继续使用相册")
                }
            }
        }, executor)
        onDispose {
            active.set(false)
            boundCamera?.cameraInfo?.cameraState?.removeObserver(cameraStateObserver)
            provider?.unbind(preview, capture)
            pendingCapture.getAndSet(null)?.delete()
        }
    }
    Column(modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
        AndroidView(factory = { previewView }, modifier = Modifier.weight(1f).fillMaxWidth().testTag("cameraPreview"))
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        Button(enabled = ready && !busy, modifier = Modifier.testTag("capture"), onClick = {
            busy = true
            captureStarted()
            val file = try {
                File.createTempFile("capture-", ".jpg", context.cacheDir)
            } catch (e: Exception) {
                busy = false
                error = e.message ?: "无法创建拍摄文件"
                captureError(error ?: "拍摄失败，可重试")
                return@Button
            }
            pendingCapture.set(file)
            try {
                capture.targetRotation = previewView.display?.rotation ?: android.view.Surface.ROTATION_0
                capture.takePicture(ImageCapture.OutputFileOptions.Builder(file).build(), executor,
                    object : ImageCapture.OnImageSavedCallback {
                        override fun onImageSaved(output: ImageCapture.OutputFileResults) {
                            if (pendingCapture.compareAndSet(file, null) && active.get()) {
                                deliver(file)
                            } else {
                                file.delete()
                            }
                        }

                        override fun onError(exception: ImageCaptureException) {
                            pendingCapture.compareAndSet(file, null)
                            file.delete()
                            if (active.get()) {
                                busy = false
                                error = exception.message ?: "拍摄失败，可重试"
                                captureError(error ?: "拍摄失败，可重试")
                            }
                        }
                    })
            } catch (e: Exception) {
                pendingCapture.compareAndSet(file, null)
                file.delete()
                busy = false
                error = e.message ?: "拍摄失败，可重试"
                captureError(error ?: "拍摄失败，可重试")
            }
        }) { Text("拍摄") }
        TextButton(onClick = onCancel, modifier = Modifier.testTag("cameraCancel")) { Text("取消") }
    }
}
