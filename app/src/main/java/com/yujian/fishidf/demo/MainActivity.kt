package com.yujian.fishidf.demo

import android.Manifest
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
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
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewmodel.compose.viewModel
import com.yujian.fishidf.demo.input.InputViewModel
import java.io.File
import java.util.concurrent.atomic.AtomicBoolean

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
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickVisualMedia()) { uri ->
        uri?.let { notice = null; vm.accept(it) }
    }
    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        camera = granted
        notice = if (granted) null else "相机权限未授予，可使用相册"
    }
    BackHandler(camera || state.photo != null || state.loading) {
        if (camera) camera = false else vm.reset()
    }
    Surface(Modifier.fillMaxSize()) {
        Column(Modifier.fillMaxSize().safeDrawingPadding().padding(16.dp), horizontalAlignment = Alignment.CenterHorizontally) {
            Text("渔获识别 · F1", style = MaterialTheme.typography.headlineSmall)
            if (camera) {
                CameraInput(Modifier.weight(1f), onCancel = { camera = false },
                    onCaptured = { file -> camera = false; vm.accept(Uri.fromFile(file), file) })
            } else {
                val photo = state.photo
                Box(Modifier.weight(1f).fillMaxWidth(), contentAlignment = Alignment.Center) {
                    if (photo != null) Image(photo.display.asImageBitmap(), "已选择照片", Modifier.fillMaxSize().testTag("photoPreview"), contentScale = ContentScale.Fit)
                    else Text("拍照或选择鱼获照片")
                }
                if (state.loading) CircularProgressIndicator(Modifier.testTag("loading"))
                if (photo != null) {
                    Text("图片已就绪 · AI 尚未接入", Modifier.testTag("photoReady"))
                    Text("尺寸：" + photo.canonicalWidth + " × " + photo.canonicalHeight)
                }
                state.error?.let { Text(it, color = MaterialTheme.colorScheme.error, modifier = Modifier.testTag("inputError")) }
                notice?.let { Text(it) }
                Button(onClick = {
                    if (ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) camera = true
                    else permission.launch(Manifest.permission.CAMERA)
                }, modifier = Modifier.fillMaxWidth().testTag("cameraOpen"), enabled = !state.loading) { Text("拍照") }
                OutlinedButton(onClick = { picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly)) },
                    modifier = Modifier.fillMaxWidth().testTag("galleryOpen"), enabled = !state.loading) { Text("选择图片") }
                if (photo != null || state.loading) TextButton(onClick = vm::reset, modifier = Modifier.testTag("reset")) { Text("返回首页") }
            }
            Text("工程验证版 · 未接入 AI / Orb", style = MaterialTheme.typography.labelSmall)
        }
    }
}

@Composable
private fun CameraInput(modifier: Modifier, onCancel: () -> Unit, onCaptured: (File) -> Unit) {
    val context = LocalContext.current
    val owner = LocalLifecycleOwner.current
    val executor = remember(context) { ContextCompat.getMainExecutor(context) }
    val previewView = remember(context) { PreviewView(context).apply { implementationMode = PreviewView.ImplementationMode.COMPATIBLE } }
    val capture = remember { ImageCapture.Builder().setCaptureMode(ImageCapture.CAPTURE_MODE_MINIMIZE_LATENCY).build() }
    var ready by remember { mutableStateOf(false) }
    var busy by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf<String?>(null) }
    val active = remember { AtomicBoolean(true) }
    val deliver by rememberUpdatedState(onCaptured)
    DisposableEffect(owner, previewView) {
        active.set(true)
        val future = ProcessCameraProvider.getInstance(context)
        var provider: ProcessCameraProvider? = null
        val preview = Preview.Builder().build()
        future.addListener({
            if (active.get()) {
                try {
                    provider = future.get()
                    preview.surfaceProvider = previewView.surfaceProvider
                    provider!!.bindToLifecycle(owner, CameraSelector.DEFAULT_BACK_CAMERA, preview, capture)
                    ready = true
                } catch (e: Exception) { error = e.message ?: "相机不可用" }
            }
        }, executor)
        onDispose {
            active.set(false)
            provider?.unbind(preview, capture)
        }
    }
    Column(modifier.fillMaxWidth(), horizontalAlignment = Alignment.CenterHorizontally) {
        AndroidView(factory = { previewView }, modifier = Modifier.weight(1f).fillMaxWidth().testTag("cameraPreview"))
        error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        Button(enabled = ready && !busy, modifier = Modifier.testTag("capture"), onClick = {
            busy = true
            val file = File.createTempFile("capture-", ".jpg", context.cacheDir)
            capture.targetRotation = previewView.display?.rotation ?: android.view.Surface.ROTATION_0
            capture.takePicture(ImageCapture.OutputFileOptions.Builder(file).build(), executor,
                object : ImageCapture.OnImageSavedCallback {
                    override fun onImageSaved(output: ImageCapture.OutputFileResults) {
                        if (active.get()) deliver(file) else file.delete()
                    }
                    override fun onError(exception: ImageCaptureException) {
                        file.delete()
                        if (active.get()) { busy = false; error = exception.message ?: "拍摄失败" }
                    }
                })
        }) { Text("拍摄") }
        TextButton(onClick = onCancel, modifier = Modifier.testTag("cameraCancel")) { Text("取消") }
    }
}
