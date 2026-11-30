package com.yujian.fishidf.demo

import android.app.Activity
import android.content.ContentValues
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.net.Uri
import android.os.Environment
import android.os.SystemClock
import android.provider.MediaStore
import android.util.Log
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsEnabled
import androidx.compose.ui.test.assertTextContains
import androidx.compose.ui.test.assertTextEquals
import androidx.compose.ui.test.hasTestTag
import androidx.compose.ui.test.isEnabled
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.exifinterface.media.ExifInterface
import androidx.lifecycle.ViewModelProvider
import androidx.lifecycle.ViewModelStore
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.runner.lifecycle.ActivityLifecycleCallback
import androidx.test.runner.lifecycle.ActivityLifecycleMonitorRegistry
import androidx.test.runner.lifecycle.Stage
import androidx.test.uiautomator.By
import androidx.test.uiautomator.UiDevice
import androidx.test.uiautomator.Until
import com.yujian.fishidf.demo.input.CameraInputState
import com.yujian.fishidf.demo.input.InputState
import com.yujian.fishidf.demo.input.InputViewModel
import com.yujian.fishidf.demo.input.PhotoGeometry
import com.yujian.fishidf.demo.input.PhotoInput
import com.yujian.fishidf.demo.input.PhotoLoadOperation
import com.yujian.fishidf.demo.input.PhotoLoader
import kotlinx.coroutines.CompletableDeferred
import kotlinx.coroutines.delay
import kotlinx.coroutines.NonCancellable
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.AfterClass
import org.junit.BeforeClass
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.ByteArrayOutputStream
import java.io.DataOutputStream
import java.io.File
import java.io.FileOutputStream
import java.security.MessageDigest
import java.util.UUID
import java.util.regex.Pattern
import java.util.zip.CRC32
import java.util.zip.DeflaterOutputStream

@RunWith(AndroidJUnit4::class)
class InputInstrumentationTest {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()

    companion object {
        @BeforeClass
        @JvmStatic
        fun initializeEvidenceHarness() {
            InputTestEvidence.initialize(UiDevice.getInstance(InstrumentationRegistry.getInstrumentation()))
        }

        @AfterClass
        @JvmStatic
        fun finishEvidenceHarness() {
            InputTestEvidence.finish()
        }
    }

    private val cameraPermission = "android.permission.CAMERA"

    @Test fun homeAndPickerCancel() {
        rule.onNodeWithTag("galleryOpen").assertIsDisplayed().performClick()
        assertPickerIsVisible()
        saveEvidence("picker-cancel-screen")
        device().pressBack()
        rule.onNodeWithTag("galleryOpen").assertIsDisplayed().assertIsEnabled()
        rule.onNodeWithTag("photoReady").assertDoesNotExist()
        rule.onNodeWithTag("loading").assertDoesNotExist()
        rule.onNodeWithTag("inputError").assertDoesNotExist()
        assertEquals(InputState(), viewModel().state.value)
        saveEvidence("picker-cancel-returned-home")
    }

    @Test fun realCameraCaptureAndReset() {
        resetCameraPermission()
        rule.onNodeWithTag("cameraOpen").performClick()
        saveEvidence("camera-permission-allow")
        tapPermissionDecision(true)
        waitForCameraReady()
        saveEvidence("camera-preview")

        rule.onNodeWithTag("capture").performClick()
        rule.waitUntil(30_000) {
            rule.onAllNodesWithTag("photoReady").fetchSemanticsNodes().isNotEmpty()
        }
        rule.onNodeWithTag("photoPreview").assertIsDisplayed()
        val captured = viewModel().state.value.photo
        assertNotNull(captured)
        assertEquals(64, captured!!.sourceSha256.length)
        assertEquals(captured.generationId, captured.geometry.generationId)
        assertEquals(captured.sourceSha256, captured.geometry.sourceSha256)
        saveEvidence("camera-captured-preview")

        rule.onNodeWithTag("cameraOpen").performClick()
        waitForCameraReady()
        rule.onNodeWithTag("capture").performClick()
        rule.waitUntil(30_000) {
            rule.onAllNodesWithTag("photoReady").fetchSemanticsNodes().isNotEmpty() &&
                viewModel().state.value.photo?.generationId != captured.generationId
        }
        val secondCapture = viewModel().state.value.photo
        assertNotNull(secondCapture)
        assertNotEquals(captured.generationId, secondCapture?.generationId)
        assertEquals(secondCapture?.generationId, secondCapture?.geometry?.generationId)
        assertEquals(secondCapture?.sourceSha256, secondCapture?.geometry?.sourceSha256)
        saveEvidence("camera-second-capture-replaced-first")
        rule.onNodeWithTag("reset").performClick()
        rule.onNodeWithTag("photoReady").assertDoesNotExist()
        assertEquals(InputState(), viewModel().state.value)
        rule.waitUntil(10_000) { captureFiles().isEmpty() }
    }

    @Test fun realDecodeAndExif() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val fixture = createExifJpeg(context.cacheDir, ExifInterface.ORIENTATION_ROTATE_90)
        try {
            val photo = PhotoLoader.load(context, Uri.fromFile(fixture))
            assertEquals(48, photo.canonicalWidth)
            assertEquals(96, photo.canonicalHeight)
            assertEquals(48, photo.display.width)
            assertEquals(96, photo.display.height)
            assertEquals(sha256(fixture.readBytes()), photo.sourceSha256)
            assertEquals(photo.generationId, photo.geometry.generationId)
            assertEquals(photo.sourceSha256, photo.geometry.sourceSha256)
        } finally {
            fixture.delete()
        }
    }

    @Test fun photoPickerSelectsRealJpegThenPngAndReplacesContentIdentity() {
        val resolver = rule.activity.contentResolver
        val jpeg = insertMedia("yujian-a-" + UUID.randomUUID() + ".jpg", "image/jpeg", Bitmap.CompressFormat.JPEG, 0)
        var png: MediaFixture? = null
        try {
            chooseLatestPickerPhoto(jpeg.sha256)
            assertCanonicalSize(96, 48)
            val first = viewModel().state.value.photo
            assertNotNull(first)
            assertEquals(jpeg.sha256, first?.sourceSha256)
            assertEquals(first?.generationId, first?.geometry?.generationId)
            assertEquals(first?.sourceSha256, first?.geometry?.sourceSha256)
            assertTrue(!first?.generationId.isNullOrBlank())
            val jpegGenerationId = first?.generationId
            saveEvidence("photo-picker-jpeg-loaded")

            png = insertMedia(
                "yujian-b-" + UUID.randomUUID() + ".png", "image/png", Bitmap.CompressFormat.PNG, 1,
                width = 80, height = 40
            )
            chooseLatestPickerPhoto(png.sha256)
            assertCanonicalSize(80, 40)
            val loaded = viewModel().state.value.photo
            assertNotNull(loaded)
            assertEquals(png.sha256, loaded?.sourceSha256)
            assertNotEquals(jpeg.sha256, loaded?.sourceSha256)
            assertNotEquals(jpegGenerationId, loaded?.generationId)
            assertEquals(loaded?.generationId, loaded?.geometry?.generationId)
            assertEquals(loaded?.sourceSha256, loaded?.geometry?.sourceSha256)
            saveEvidence("photo-picker-png-replaced-jpeg")
        } finally {
            resolver.delete(jpeg.uri, null, null)
            png?.let { resolver.delete(it.uri, null, null) }
        }
    }

    @Test fun cancellingSecondPickerKeepsThePreviouslyLoadedPhoto() {
        val resolver = rule.activity.contentResolver
        val fixture = insertMedia("yujian-cancel-" + UUID.randomUUID() + ".jpg", "image/jpeg", Bitmap.CompressFormat.JPEG, 2)
        try {
            chooseLatestPickerPhoto(fixture.sha256)
            val original = viewModel().state.value.photo
            assertNotNull(original)
            rule.onNodeWithTag("galleryOpen").performClick()
            assertPickerIsVisible()
            device().pressBack()
            rule.onNodeWithTag("photoReady").assertIsDisplayed()
            rule.onNodeWithTag("galleryOpen").assertIsDisplayed().assertIsEnabled()
            rule.onNodeWithTag("loading").assertDoesNotExist()
            rule.onNodeWithTag("inputError").assertDoesNotExist()
            assertSame(original, viewModel().state.value.photo)
            assertEquals(fixture.sha256, viewModel().state.value.photo?.sourceSha256)
            assertEquals(original?.generationId, viewModel().state.value.photo?.generationId)
            assertEquals(fixture.sha256, viewModel().state.value.photo?.geometry?.sourceSha256)
            saveEvidence("picker-cancel-kept-existing-photo")
        } finally {
            resolver.delete(fixture.uri, null, null)
        }
    }

    @Test fun allExifOrientationsNormalizeRealJpegPixelsAndRetainEncodedSha() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val cacheBefore = photoStagingFiles(context.cacheDir)
        val expectedCorners = listOf(
            listOf('A', 'B', 'C', 'D'), listOf('B', 'A', 'D', 'C'),
            listOf('D', 'C', 'B', 'A'), listOf('C', 'D', 'A', 'B'),
            listOf('A', 'C', 'B', 'D'), listOf('C', 'A', 'D', 'B'),
            listOf('D', 'B', 'C', 'A'), listOf('B', 'D', 'A', 'C')
        )
        for (orientation in 1..8) {
            val fixture = createExifJpeg(context.cacheDir, orientation)
            try {
                val expectedHash = sha256(fixture.readBytes())
                assertEquals(
                    orientation,
                    ExifInterface(fixture).getAttributeInt(
                        ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_UNDEFINED
                    )
                )
                val first = PhotoLoader.load(context, Uri.fromFile(fixture))
                val second = PhotoLoader.load(context, Uri.fromFile(fixture))
                val swapped = orientation in 5..8
                val width = if (swapped) 48 else 96
                val height = if (swapped) 96 else 48
                assertEquals("EXIF " + orientation + " canonical width", width, first.canonicalWidth)
                assertEquals("EXIF " + orientation + " canonical height", height, first.canonicalHeight)
                assertEquals(width, first.display.width)
                assertEquals(height, first.display.height)
                assertEquals(expectedHash, first.sourceSha256)
                assertEquals(expectedHash, second.sourceSha256)
                assertNotEquals(first.generationId, second.generationId)
                assertEquals(first.geometry, second.geometry.copy(generationId = first.generationId))
                assertTrue("repeat pixels for EXIF " + orientation, first.display.sameAs(second.display))
                assertEquals(expectedCorners[orientation - 1], cornerNames(first.display))
                assertEquals(cacheBefore, photoStagingFiles(context.cacheDir))
            } finally {
                fixture.delete()
            }
        }
        saveEvidence("exif-eight-orientation-pixel-report")
        Unit
    }

    @Test fun missingExifOrientationKeepsNormalPixelOrder() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val fixture = File.createTempFile("photo-no-orientation-", ".jpg", context.cacheDir)
        val bitmap = quadrantBitmap()
        try {
            fixture.outputStream().use { assertTrue(bitmap.compress(Bitmap.CompressFormat.JPEG, 100, it)) }
            val photo = PhotoLoader.load(context, Uri.fromFile(fixture))
            assertEquals(96, photo.canonicalWidth)
            assertEquals(48, photo.canonicalHeight)
            assertEquals(listOf('A', 'B', 'C', 'D'), cornerNames(photo.display))
        } finally {
            bitmap.recycle()
            fixture.delete()
        }
    }

    @Test fun displayAndWorkSizesPreserveAspectAndMapTheSameSourceCoordinates() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val bitmap = Bitmap.createBitmap(3000, 1500, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        canvas.drawColor(Color.DKGRAY)
        val paint = Paint(Paint.ANTI_ALIAS_FLAG)
        paint.color = Color.RED
        canvas.drawRect(0f, 0f, 700f, 400f, paint)
        paint.color = Color.GREEN
        canvas.drawRect(2300f, 0f, 3000f, 400f, paint)
        paint.color = Color.BLUE
        canvas.drawRect(0f, 1100f, 700f, 1500f, paint)
        paint.color = Color.YELLOW
        canvas.drawRect(2300f, 1100f, 3000f, 1500f, paint)
        val fixture = File.createTempFile("photo-large-", ".jpg", context.cacheDir)
        try {
            fixture.outputStream().use { assertTrue(bitmap.compress(Bitmap.CompressFormat.JPEG, 90, it)) }
            val photo = PhotoLoader.load(context, Uri.fromFile(fixture))
            assertEquals(3000, photo.canonicalWidth)
            assertEquals(1500, photo.canonicalHeight)
            assertEquals(2048, photo.display.width)
            assertEquals(1024, photo.display.height)
            assertEquals(1024, photo.work.width)
            assertEquals(512, photo.work.height)
            assertEquals(photo.generationId, photo.geometry.generationId)
            assertEquals(1024f to 512f, PhotoGeometry.workToDisplay(512f, 256f, photo.geometry))
            assertEquals(1500f to 750f, PhotoGeometry.workToCanonical(512f, 256f, photo.geometry))
            assertEquals(listOf('A', 'B', 'C', 'D'), cornerNames(photo.display))
            assertEquals(listOf('A', 'B', 'C', 'D'), cornerNames(photo.work))
        } finally {
            bitmap.recycle()
            fixture.delete()
        }
    }

    @Test fun unreadableUriShowsAnErrorAndAValidPhotoRecovers() {
        val vm = viewModel()
        val unreadableOwned = File.createTempFile("capture-error-owned-", ".jpg", rule.activity.cacheDir)
        unreadableOwned.writeBytes(byteArrayOf(1, 2, 3))
        vm.accept(Uri.parse("content://com.yujian.fishidf.demo.missing/photos/1"), unreadableOwned)
        rule.waitUntil(10_000) { rule.onAllNodesWithTag("inputError").fetchSemanticsNodes().isNotEmpty() }
        rule.onNodeWithTag("inputError").assertIsDisplayed()
        assertFalse(vm.state.value.loading)
        assertEquals(null, vm.state.value.photo)
        rule.waitUntil(10_000) { !unreadableOwned.exists() }
        assertFalse("owned file must be deleted after load error", unreadableOwned.exists())

        val fixture = File.createTempFile("photo-recovery-", ".jpg", rule.activity.cacheDir)
        val bitmap = quadrantBitmap()
        try {
            fixture.outputStream().use { assertTrue(bitmap.compress(Bitmap.CompressFormat.JPEG, 95, it)) }
            vm.accept(Uri.fromFile(fixture), fixture)
            rule.waitUntil(15_000) { vm.state.value.photo != null }
            rule.onNodeWithTag("photoReady").assertIsDisplayed()
            assertEquals(null, vm.state.value.error)
            rule.waitUntil(10_000) { !fixture.exists() }
            assertFalse("owned file must be deleted after successful load", fixture.exists())
        } finally {
            bitmap.recycle()
            unreadableOwned.delete()
            fixture.delete()
        }
    }

    @Test fun corruptUnsupportedAndOverLimitImagesFailAndCleanStagingFiles() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val before = photoStagingFiles(context.cacheDir)
        val corrupt = File.createTempFile("photo-corrupt-", ".jpg", context.cacheDir)
        val unsupported = File.createTempFile("photo-unsupported-", ".svg", context.cacheDir)
        val oversized = File.createTempFile("photo-oversized-", ".jpg", context.cacheDir)
        try {
            corrupt.writeBytes(byteArrayOf(0x13, 0x37, 0x00, 0x01, 0x02))
            unsupported.writeText("<svg xmlns=\"http://www.w3.org/2000/svg\"><rect/></svg>")
            FileOutputStream(oversized).use { stream ->
                val chunk = ByteArray(64 * 1024)
                repeat((64 * 1024 * 1024 / chunk.size) + 1) { stream.write(chunk) }
            }
            assertLoadFails(context, corrupt, "图片格式或尺寸无效")
            assertLoadFails(context, unsupported, "图片格式或尺寸无效")
            assertLoadFails(context, oversized, "图片文件过大")
            assertEquals(before, photoStagingFiles(context.cacheDir))
        } finally {
            corrupt.delete()
            unsupported.delete()
            oversized.delete()
        }
    }

    @Test fun excessivePixelBoundsFailBeforeDecodeAndCleanStagingFile() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val before = photoStagingFiles(context.cacheDir)
        val tooManyPixels = File.createTempFile("photo-pixel-limit-", ".png", context.cacheDir)
        try {
            writePng(tooManyPixels, 15_000, 15_000)
            val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
            BitmapFactory.decodeFile(tooManyPixels.path, bounds)
            assertEquals(15_000, bounds.outWidth)
            assertEquals(15_000, bounds.outHeight)
            assertLoadFails(context, tooManyPixels, "图片格式或尺寸无效")
            assertEquals(before, photoStagingFiles(context.cacheDir))
        } finally {
            tooManyPixels.delete()
        }
    }

    @Test fun newerPhotoWinsWhenOlderLoadReturnsAnErrorLate() = runBlocking {
        val photoB = fakePhoto("b", Color.BLUE)
        val aStarted = CompletableDeferred<Unit>()
        val releaseA = CompletableDeferred<Unit>()
        val aFinished = CompletableDeferred<Unit>()
        val bStarted = CompletableDeferred<Unit>()
        val uriA = Uri.parse("content://test/photo-a")
        val uriB = Uri.parse("content://test/photo-b")
        val capturesBefore = captureFiles().map { it.name }.toSet()
        val ownedA = File.createTempFile("capture-race-error-a-", ".jpg", rule.activity.cacheDir).apply { writeBytes(byteArrayOf(1, 2, 3)) }
        val ownedB = File.createTempFile("capture-race-error-b-", ".jpg", rule.activity.cacheDir).apply { writeBytes(byteArrayOf(4, 5, 6)) }
        val operation = PhotoLoadOperation { _, uri ->
            if (uri == uriA) {
                aStarted.complete(Unit)
                try {
                    withContext(NonCancellable) { releaseA.await() }
                    throw IllegalStateException("old A error")
                } finally {
                    aFinished.complete(Unit)
                }
            } else {
                bStarted.complete(Unit)
                photoB
            }
        }
        val store = ViewModelStore()
        val vm = InputViewModel(rule.activity.application, operation)
        store.put("input-race", vm)
        try {
            vm.accept(uriA, ownedA)
            withTimeout(10_000) { aStarted.await() }
            vm.accept(uriB, ownedB)
            withTimeout(10_000) { bStarted.await() }
            withTimeout(10_000) { vm.state.first { it.photo?.generationId == photoB.generationId } }
            withTimeout(10_000) { while (ownedB.exists()) delay(25) }
            releaseA.complete(Unit)
            withTimeout(10_000) { aFinished.await() }
            withTimeout(10_000) { while (ownedA.exists()) delay(25) }
            assertSame(photoB, vm.state.value.photo)
            assertFalse(vm.state.value.loading)
            assertEquals(null, vm.state.value.error)
            assertEquals(capturesBefore, captureFiles().map { it.name }.toSet())
        } finally {
            releaseA.complete(Unit)
            store.clear()
            ownedA.delete()
            ownedB.delete()
        }
    }

    @Test fun newerPhotoWinsWhenOlderSuccessfulResultReturnsLate() = runBlocking {
        val photoA = fakePhoto("late-a", Color.RED)
        val photoB = fakePhoto("current-b", Color.BLUE)
        val aStarted = CompletableDeferred<Unit>()
        val releaseA = CompletableDeferred<Unit>()
        val aFinished = CompletableDeferred<Unit>()
        val uriA = Uri.parse("content://test/late-photo-a")
        val uriB = Uri.parse("content://test/current-photo-b")
        val capturesBefore = captureFiles().map { it.name }.toSet()
        val ownedA = File.createTempFile("capture-race-success-a-", ".jpg", rule.activity.cacheDir).apply { writeBytes(byteArrayOf(1, 2, 3)) }
        val ownedB = File.createTempFile("capture-race-success-b-", ".jpg", rule.activity.cacheDir).apply { writeBytes(byteArrayOf(4, 5, 6)) }
        val operation = PhotoLoadOperation { _, uri ->
            if (uri == uriA) {
                aStarted.complete(Unit)
                try {
                    withContext(NonCancellable) {
                        releaseA.await()
                        photoA
                    }
                } finally {
                    aFinished.complete(Unit)
                }
            } else {
                photoB
            }
        }
        val store = ViewModelStore()
        val vm = InputViewModel(rule.activity.application, operation)
        store.put("input-success-race", vm)
        try {
            vm.accept(uriA, ownedA)
            withTimeout(10_000) { aStarted.await() }
            vm.accept(uriB, ownedB)
            withTimeout(10_000) { vm.state.first { it.photo?.generationId == photoB.generationId } }
            withTimeout(10_000) { while (ownedB.exists()) delay(25) }
            releaseA.complete(Unit)
            withTimeout(10_000) { aFinished.await() }
            withTimeout(10_000) { while (ownedA.exists()) delay(25) }
            assertSame(photoB, vm.state.value.photo)
            assertNotEquals(photoA.generationId, vm.state.value.photo?.generationId)
            assertFalse(vm.state.value.loading)
            assertEquals(capturesBefore, captureFiles().map { it.name }.toSet())
        } finally {
            releaseA.complete(Unit)
            store.clear()
            ownedA.delete()
            ownedB.delete()
        }
    }

    @Test fun resetDuringLoadCancelsWorkAndDeletesOwnedCaptureFile() = runBlocking {
        val started = CompletableDeferred<Unit>()
        val cancelled = CompletableDeferred<Unit>()
        val operation = PhotoLoadOperation { _, _ ->
            started.complete(Unit)
            try {
                CompletableDeferred<Unit>().await()
            } finally {
                cancelled.complete(Unit)
            }
            fakePhoto("unexpected", Color.RED)
        }
        val store = ViewModelStore()
        val vm = InputViewModel(rule.activity.application, operation)
        store.put("input-reset", vm)
        val capturesBefore = captureFiles().map { it.name }.toSet()
        val capture = File.createTempFile("capture-owned-", ".jpg", rule.activity.cacheDir)
        try {
            capture.writeBytes(byteArrayOf(1, 2, 3))
            assertTrue("owned input file must exist before accept", capture.exists())
            vm.accept(Uri.parse("content://test/capture"), capture)
            withTimeout(10_000) { started.await() }
            vm.reset()
            withTimeout(10_000) { cancelled.await() }
            withTimeout(10_000) {
                while (capture.exists()) delay(25)
            }
            assertEquals(InputState(), vm.state.value)
            assertFalse(capture.exists())
            assertEquals("reset must not publish a late photo or error", InputState(), vm.state.value)
            assertEquals(capturesBefore, captureFiles().map { it.name }.toSet())
        } finally {
            store.clear()
            capture.delete()
        }
    }

    @Test fun loadedPhotoSurvivesActivityRecreationAndBackgroundReturn() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val bitmap = quadrantBitmap()
        val fixture = File.createTempFile("photo-lifecycle-", ".jpg", context.cacheDir)
        val monitor = ActivityLifecycleMonitorRegistry.getInstance()
        val lifecycleCallback = object : ActivityLifecycleCallback {
            override fun onActivityLifecycleChanged(activity: Activity, stage: Stage) {
                if (activity is MainActivity) {
                    InputTestEvidence.recordLifecycleMarker("callback", activity, stage.toString())
                    Log.i(
                        "F1_LIFECYCLE",
                        "elapsed=${SystemClock.elapsedRealtime()} instance=${System.identityHashCode(activity)} stage=$stage"
                    )
                }
            }
        }
        monitor.addLifecycleCallback(lifecycleCallback)
        try {
            fixture.outputStream().use { assertTrue(bitmap.compress(Bitmap.CompressFormat.JPEG, 95, it)) }
            val originalVm = viewModel()
            originalVm.accept(Uri.fromFile(fixture))
            rule.waitUntil(15_000) { originalVm.state.value.photo != null }
            val original = originalVm.state.value.photo!!
            val generationId = original.generationId
            val sourceSha256 = original.sourceSha256
            val geometry = original.geometry
            val activityBeforeRecreation = rule.activity
            InputTestEvidence.recordLifecycleMarker("before-recreation", activityBeforeRecreation, "RESUMED")
            InputTestEvidence.recordPhotoState("before-recreation", activityBeforeRecreation, original)

            rule.activityRule.scenario.recreate()
            rule.waitForIdle()
            assertSame(original, viewModel().state.value.photo)
            rule.onNodeWithTag("photoReady").assertIsDisplayed()
            assertEquals(generationId, viewModel().state.value.photo?.generationId)
            assertEquals(sourceSha256, viewModel().state.value.photo?.sourceSha256)
            assertEquals(geometry, viewModel().state.value.photo?.geometry)
            InputTestEvidence.recordPhotoState("after-recreation", rule.activity, viewModel().state.value.photo)
            saveEvidence("activity-recreated-photo-ready")

            val device = device()
            val activityBeforeHome = rule.activity
            InputTestEvidence.recordLifecycleMarker("before-home", activityBeforeHome, "RESUMED")
            val homePressedAt = SystemClock.elapsedRealtime()
            device.pressHome()
            device.waitForIdle()
            awaitActivityStage(monitor, activityBeforeHome, Stage.STOPPED, "TEST_HARNESS_FAIL: MainActivity did not enter STOPPED after Home")
            val stoppedAt = SystemClock.elapsedRealtime()
            Log.i(
                "F1_LIFECYCLE",
                "home_pressed=$homePressedAt stopped=$stoppedAt instance=${System.identityHashCode(activityBeforeHome)}"
            )
            saveEvidence("home-screen-background")

            val recentAppsOpenedAt = SystemClock.elapsedRealtime()
            if (!device.pressRecentApps()) throw TestHarnessFailure("TEST_HARNESS_FAIL: UiDevice could not open Recent Apps")
            device.waitForIdle()
            saveEvidence("system-recent-apps")
            val appLabel = context.applicationInfo.loadLabel(context.packageManager).toString()
            device.findObjects(By.clickable(true)).forEachIndexed { index, item ->
                Log.i(
                    "F1_RECENTS_CANDIDATE",
                    "index=$index text=${item.text} description=${item.contentDescription} bounds=${item.visibleBounds}"
                )
            }
            val existingTask = device.wait(Until.findObject(By.descContains(appLabel)), 10_000)
                ?: device.wait(Until.findObject(By.textContains(appLabel)), 10_000)
            if (existingTask == null) {
                throw TestHarnessFailure("TEST_HARNESS_FAIL: Recent Apps did not expose the existing task '$appLabel'")
            }
            Log.i(
                "F1_LIFECYCLE",
                "recent_apps_opened=$recentAppsOpenedAt task_label=$appLabel task_bounds=${existingTask.visibleBounds}"
            )
            existingTask.click()
            val resumedAt = try {
                withTimeout(20_000) {
                    while (monitor.getActivitiesInStage(Stage.RESUMED).none { it === activityBeforeHome }) delay(50)
                    SystemClock.elapsedRealtime()
                }
            } catch (timeout: Exception) {
                throw TestHarnessFailure("TEST_HARNESS_FAIL: existing Recent Apps task did not resume MainActivity", timeout)
            }
            rule.waitForIdle()
            InputTestEvidence.recordPhotoState("after-background-resume", rule.activity, viewModel().state.value.photo)
            Log.i(
                "F1_LIFECYCLE",
                "resumed=$resumedAt home_to_resume_ms=${resumedAt - homePressedAt} instance=${System.identityHashCode(rule.activity)}"
            )
            saveEvidence("application-resumed-photo-ready")

            val resumedPhoto = viewModel().state.value.photo
            assertNotNull("PhotoInput must remain present after background return", resumedPhoto)
            assertSame(original, viewModel().state.value.photo)
            assertEquals(generationId, resumedPhoto?.generationId)
            assertEquals(sourceSha256, resumedPhoto?.sourceSha256)
            assertEquals(geometry, resumedPhoto?.geometry)
            rule.onNodeWithTag("photoReady").assertIsDisplayed()
        } finally {
            monitor.removeLifecycleCallback(lifecycleCallback)
            InputTestEvidence.finish()
            bitmap.recycle()
            fixture.delete()
        }
        Unit
    }

    @Test fun cameraPermissionDenialKeepsGalleryAvailableAndAllowsRetry() {
        resetCameraPermission()
        val initialCaptures = captureFiles().toSet()
        rule.onNodeWithTag("cameraOpen").performClick()
        saveEvidence("camera-permission-before-denial")
        tapPermissionDecision(false)
        rule.onNodeWithTag("cameraNotice").assertTextContains("被拒绝")
        rule.onNodeWithTag("galleryOpen").assertIsDisplayed().assertIsEnabled()
        rule.onNodeWithTag("cameraState").assertTextEquals("Camera state: DENIED")
        rule.onNodeWithTag("cameraPreview").assertDoesNotExist()
        rule.onNodeWithTag("capture").assertDoesNotExist()
        rule.onNodeWithTag("photoReady").assertDoesNotExist()
        rule.onNodeWithTag("loading").assertDoesNotExist()
        rule.onNodeWithTag("inputError").assertDoesNotExist()
        assertEquals(InputState(), viewModel().state.value)
        assertEquals(initialCaptures, captureFiles().toSet())
        saveEvidence("camera-permission-denied-gallery-available")

        rule.onNodeWithTag("galleryOpen").performClick()
        assertPickerIsVisible()
        device().pressBack()
        rule.onNodeWithTag("galleryOpen").assertIsDisplayed().assertIsEnabled()

        rule.onNodeWithTag("cameraOpen").performClick()
        tapPermissionDecision(true)
        waitForCameraReady()
        rule.onNodeWithTag("cameraCancel").performClick()
        rule.onNodeWithTag("galleryOpen").assertIsDisplayed().assertIsEnabled()
        rule.onNodeWithTag("cameraPreview").assertDoesNotExist()
        rule.onNodeWithTag("capture").assertDoesNotExist()
        rule.onNodeWithTag("photoReady").assertDoesNotExist()
        rule.onNodeWithTag("loading").assertDoesNotExist()
        assertEquals(InputState(), viewModel().state.value)
        rule.waitUntil(10_000) { captureFiles().isEmpty() }
    }

    @Test fun permanentlyDeniedCameraPermissionOpensSettingsAndReturnsReady() {
        resetCameraPermission()
        rule.onNodeWithTag("cameraOpen").performClick()
        tapPermissionDecision(false)
        rule.onNodeWithTag("cameraState").assertTextEquals("Camera state: DENIED")
        device().executeShellCommand(
            "pm set-permission-flags " + rule.activity.packageName + " " +
                cameraPermission + " user-set user-fixed"
        )
        rule.onNodeWithTag("cameraOpen").performClick()
        rule.onNodeWithTag("cameraSettingsDialog").assertIsDisplayed()
        rule.onNodeWithTag("cameraState").assertTextEquals("Camera state: DENIED_PERMANENTLY")
        saveEvidence("camera-permission-settings-guidance")
        rule.onNodeWithTag("openCameraSettings").performClick()

        val device = device()
        val permissions = device.wait(Until.findObject(By.text("Permissions")), 15_000)
        assertNotNull("app details must open in Android Settings", permissions)
        saveEvidence("camera-app-settings")
        permissions!!.click()
        val cameraRow = device.wait(Until.findObject(By.text("Camera")), 15_000)
        assertNotNull("camera permission in app settings", cameraRow)
        cameraRow!!.click()
        val allowWhileUsing = device.wait(
            Until.findObject(By.text(Pattern.compile("(?i)^(allow while using the app|allow only while using the app|while using the app)$"))),
            15_000
        )
        assertNotNull("permission must be restorable in Settings", allowWhileUsing)
        allowWhileUsing!!.click()
        device.pressBack()
        device.pressBack()
        waitForCameraReady()
        saveEvidence("camera-returned-from-settings-ready")
        rule.onNodeWithTag("cameraCancel").performClick()
    }

    @Test fun cameraStartupAppOpFailureReturnsToGalleryAndCanRecover() {
        resetCameraPermission()
        rule.onNodeWithTag("cameraOpen").performClick()
        tapPermissionDecision(true)
        waitForCameraReady()
        rule.onNodeWithTag("cameraCancel").performClick()

        val packageName = rule.activity.packageName
        val device = device()
        device.executeShellCommand("appops set " + packageName + " CAMERA ignore")
        try {
            rule.onNodeWithTag("cameraOpen").performClick()
            rule.waitUntil(20_000) {
                viewModel().state.value.photo == null &&
                    rule.onAllNodesWithTag("galleryOpen").fetchSemanticsNodes().isNotEmpty() &&
                    rule.onAllNodesWithTag("cameraState").fetchSemanticsNodes().isNotEmpty() &&
                    runCatching { rule.onNodeWithTag("cameraState").assertTextEquals("Camera state: ERROR") }.isSuccess
            }
            rule.onNodeWithTag("cameraNotice").assertIsDisplayed()
            rule.onNodeWithTag("galleryOpen").assertIsDisplayed()
            saveEvidence("camera-startup-failure-gallery-recovery")
        } finally {
            device.executeShellCommand("appops set " + packageName + " CAMERA allow")
        }

        rule.onNodeWithTag("cameraOpen").performClick()
        waitForCameraReady()
        rule.onNodeWithTag("cameraCancel").performClick()
        rule.onNodeWithTag("galleryOpen").assertIsDisplayed()
    }

    @Test fun instrumentationTargetContainsExactGradleSourceSha() {
        val expected = InstrumentationRegistry.getArguments().getString("expectedGitSha")
        assertNotNull("Gradle must pass the source SHA to instrumentation", expected)
        assertEquals(expected, BuildConfig.GIT_BUILD_SHA)
        Log.i("F1_EXACT_HEAD", "expected=" + expected + " target=" + BuildConfig.GIT_BUILD_SHA)
    }

    private fun chooseLatestPickerPhoto(expectedSha256: String) {
        rule.onNodeWithTag("galleryOpen").assertIsDisplayed().performClick()
        assertPickerIsVisible()
        saveEvidence("photo-picker-selection-screen")
        val candidates = device().findObjects(By.clickable(true))
        candidates.forEachIndexed { index, item ->
            Log.i(
                "F1_PICKER_TILE",
                "index=" + index + " class=" + item.className + " description=" +
                    item.contentDescription + " bounds=" + item.visibleBounds
            )
        }
        val imageSized = candidates.filter { item ->
            item.visibleBounds.width() >= 80 && item.visibleBounds.height() >= 80 &&
                item.visibleBounds.top > device().displayHeight * 0.12 &&
                item.visibleBounds.width() < device().displayWidth * 0.85 &&
                item.visibleBounds.height() < device().displayHeight * 0.8
        }
        val tile = imageSized.firstOrNull { item ->
            val description = item.contentDescription.orEmpty()
            item.className.contains("Image", ignoreCase = true) ||
                description.contains("photo", ignoreCase = true) ||
                description.contains("image", ignoreCase = true) ||
                description.contains("date", ignoreCase = true) ||
                description.isNotBlank()
        } ?: imageSized.minWithOrNull(compareBy({ it.visibleBounds.top }, { it.visibleBounds.left }))
        assertNotNull("system picker must expose an image tile", tile)
        tile!!.click()
        rule.waitUntil(30_000) {
            rule.onAllNodesWithTag("photoReady").fetchSemanticsNodes().isNotEmpty()
        }
        rule.onNodeWithTag("photoPreview").assertIsDisplayed()
        rule.onNodeWithTag("photoSha256").assertTextEquals("SHA256：" + expectedSha256)
        rule.onNodeWithTag("photoReady").assertIsDisplayed()
        rule.onNodeWithTag("loading").assertDoesNotExist()
        rule.onNodeWithTag("inputError").assertDoesNotExist()
        val photo = viewModel().state.value.photo
        assertNotNull(photo)
        assertEquals(expectedSha256, photo?.sourceSha256)
        assertEquals(photo?.generationId, photo?.geometry?.generationId)
        assertEquals(photo?.sourceSha256, photo?.geometry?.sourceSha256)
        assertTrue("PhotoInput generationId must be present", !photo?.generationId.isNullOrBlank())
        Log.i("F1_PICKER_SELECTION", "sha256=" + expectedSha256 + " generationId=" + photo?.generationId)
    }

    private fun assertPickerIsVisible() {
        val device = device()
        val pickerChrome = Pattern.compile("(?i)^(photos|albums|browse|recent|select a photo|照片|相册|浏览)$")
        val visible = device.wait(Until.hasObject(By.text(pickerChrome)), 8_000) ||
            device.wait(Until.hasObject(By.desc(pickerChrome)), 7_000)
        assertTrue("expected visible system Photo Picker navigation or accessibility label", visible)
        Log.i("F1_PICKER", "visibleSystemPickerAccessibilityChrome=true")
    }

    private fun insertMedia(
        name: String,
        mimeType: String,
        format: Bitmap.CompressFormat,
        palette: Int,
        width: Int = 96,
        height: Int = 48
    ): MediaFixture {
        val resolver = rule.activity.contentResolver
        val uri = resolver.insert(
            MediaStore.Images.Media.EXTERNAL_CONTENT_URI,
            ContentValues().apply {
                put(MediaStore.MediaColumns.DISPLAY_NAME, name)
                put(MediaStore.MediaColumns.MIME_TYPE, mimeType)
                put(
                    MediaStore.MediaColumns.RELATIVE_PATH,
                    Environment.DIRECTORY_PICTURES + "/YujianF1"
                )
                put(MediaStore.MediaColumns.IS_PENDING, 1)
            }
        ) ?: error("MediaStore did not create a synthetic image")
        try {
            val bitmap = quadrantBitmap(palette, width, height)
            val bytes = ByteArrayOutputStream().use { output ->
                assertTrue(bitmap.compress(format, 100, output))
                bitmap.recycle()
                output.toByteArray()
            }
            resolver.openOutputStream(uri, "w")!!.use { it.write(bytes) }
            resolver.update(
                uri,
                ContentValues().apply { put(MediaStore.MediaColumns.IS_PENDING, 0) },
                null,
                null
            )
            return MediaFixture(uri, sha256(bytes))
        } catch (e: Exception) {
            resolver.delete(uri, null, null)
            throw e
        }
    }

    private fun resetCameraPermission() {
        val packageName = rule.activity.packageName
        device().executeShellCommand("pm revoke " + packageName + " " + cameraPermission)
        device().executeShellCommand(
            "pm clear-permission-flags " + packageName + " " + cameraPermission + " user-set user-fixed"
        )
        rule.waitForIdle()
    }

    private fun tapPermissionDecision(allow: Boolean) {
        val expression = if (allow) {
            "(?i)^(allow|allow while using the app|allow only while using the app|while using the app|only this time)$"
        } else {
            "(?i)^(don['’]t allow|deny)$"
        }
        val button = device().wait(Until.findObject(By.text(Pattern.compile(expression))), 15_000)
        assertNotNull("system camera permission decision button", button)
        saveEvidence(if (allow) "system-camera-allow" else "system-camera-deny")
        button!!.click()
    }

    private fun waitForCameraReady() {
        rule.waitUntil(30_000) {
            rule.onAllNodes(hasTestTag("capture") and isEnabled()).fetchSemanticsNodes().isNotEmpty()
        }
        rule.onNodeWithTag("cameraState").assertTextEquals("Camera state: CAMERA_READY")
        rule.onNodeWithTag("cameraPreview").assertIsDisplayed()
    }

    private fun assertCanonicalSize(width: Int, height: Int) {
        rule.onNodeWithTag("photoDimensions").assertTextEquals("尺寸：" + width + " × " + height)
        assertEquals(width, viewModel().state.value.photo?.canonicalWidth)
        assertEquals(height, viewModel().state.value.photo?.canonicalHeight)
    }

    private fun viewModel(): InputViewModel = ViewModelProvider(rule.activity)[InputViewModel::class.java]

    private fun device(): UiDevice = UiDevice.getInstance(InstrumentationRegistry.getInstrumentation())

    private fun createExifJpeg(directory: File, orientation: Int): File {
        val file = File.createTempFile("photo-exif-" + orientation + "-", ".jpg", directory)
        val bitmap = quadrantBitmap()
        try {
            file.outputStream().use { assertTrue(bitmap.compress(Bitmap.CompressFormat.JPEG, 100, it)) }
        } finally {
            bitmap.recycle()
        }
        ExifInterface(file).apply {
            setAttribute(ExifInterface.TAG_ORIENTATION, orientation.toString())
            saveAttributes()
        }
        return file
    }

    private fun quadrantBitmap(palette: Int = 0, width: Int = 96, height: Int = 48): Bitmap {
        val bitmap = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888)
        val canvas = Canvas(bitmap)
        canvas.drawColor(Color.DKGRAY)
        val colors = if (palette % 2 == 0) {
            listOf(Color.RED, Color.GREEN, Color.BLUE, Color.YELLOW)
        } else {
            listOf(Color.MAGENTA, Color.CYAN, Color.WHITE, Color.BLACK)
        }
        val cornerWidth = width / 3f
        val cornerHeight = height / 3f
        val paint = Paint(Paint.ANTI_ALIAS_FLAG)
        paint.color = colors[0]
        canvas.drawRect(0f, 0f, cornerWidth, cornerHeight, paint)
        paint.color = colors[1]
        canvas.drawRect(width - cornerWidth, 0f, width.toFloat(), cornerHeight, paint)
        paint.color = colors[2]
        canvas.drawRect(0f, height - cornerHeight, cornerWidth, height.toFloat(), paint)
        paint.color = colors[3]
        canvas.drawRect(width - cornerWidth, height - cornerHeight, width.toFloat(), height.toFloat(), paint)
        return bitmap
    }

    private fun cornerNames(bitmap: Bitmap): List<Char> = listOf(
        cornerName(bitmap, 8, 8),
        cornerName(bitmap, bitmap.width - 9, 8),
        cornerName(bitmap, 8, bitmap.height - 9),
        cornerName(bitmap, bitmap.width - 9, bitmap.height - 9)
    )

    private fun cornerName(bitmap: Bitmap, x: Int, y: Int): Char {
        val pixel = bitmap.getPixel(x, y)
        val red = Color.red(pixel)
        val green = Color.green(pixel)
        val blue = Color.blue(pixel)
        return when {
            red > 145 && green < 125 && blue < 125 -> 'A'
            green > 145 && red < 125 && blue < 125 -> 'B'
            blue > 145 && red < 125 && green < 125 -> 'C'
            red > 145 && green > 145 && blue < 135 -> 'D'
            else -> error("unrecognized JPEG corner color #" + Integer.toHexString(pixel))
        }
    }

    private fun fakePhoto(label: String, color: Int): PhotoInput {
        val bitmap = Bitmap.createBitmap(8, 4, Bitmap.Config.ARGB_8888).apply { eraseColor(color) }
        val digest = sha256(label.toByteArray())
        val generation = UUID.randomUUID().toString()
        val geometry = PhotoGeometry.snapshot(generation, digest, 8, 4, 8, 4, 8, 4)
        return PhotoInput(generation, digest, 8, 4, bitmap, bitmap, geometry)
    }

    private suspend fun assertLoadFails(context: android.content.Context, file: File, message: String) {
        try {
            PhotoLoader.load(context, Uri.fromFile(file))
            fail("PhotoLoader should reject " + file.name)
        } catch (e: Exception) {
            assertTrue("actual error: " + e.message, e.message?.contains(message) == true)
        }
    }

    private fun writePng(file: File, width: Int, height: Int) {
        val compressedPixels = ByteArrayOutputStream()
        val grayscaleRow = ByteArray(width + 1)
        DeflaterOutputStream(compressedPixels).use { compressed ->
            repeat(height) { compressed.write(grayscaleRow) }
        }
        DataOutputStream(FileOutputStream(file)).use { output ->
            output.write(byteArrayOf(0x89.toByte(), 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a))
            val ihdr = ByteArrayOutputStream().use { bytes ->
                DataOutputStream(bytes).use { data ->
                    data.writeInt(width)
                    data.writeInt(height)
                    data.writeByte(8)
                    data.writeByte(0)
                    data.writeByte(0)
                    data.writeByte(0)
                    data.writeByte(0)
                }
                bytes.toByteArray()
            }
            writePngChunk(output, "IHDR", ihdr)
            writePngChunk(output, "IDAT", compressedPixels.toByteArray())
            writePngChunk(output, "IEND", byteArrayOf())
        }
    }

    private fun writePngChunk(output: DataOutputStream, type: String, data: ByteArray) {
        val typeBytes = type.toByteArray(Charsets.US_ASCII)
        val crc = CRC32().apply {
            update(typeBytes)
            update(data)
        }
        output.writeInt(data.size)
        output.write(typeBytes)
        output.write(data)
        output.writeInt(crc.value.toInt())
    }

    private fun photoStagingFiles(directory: File): Set<String> =
        directory.listFiles()
            ?.filter { it.name.startsWith("photo-") && it.name.endsWith(".input") }
            ?.map { it.name }
            ?.toSet()
            .orEmpty()

    private fun captureFiles(): List<File> =
        rule.activity.cacheDir.listFiles()?.filter { it.name.startsWith("capture-") }.orEmpty()

    private fun saveEvidence(name: String): EvidenceCaptureResult = InputTestEvidence.capture(name, device())

    private suspend fun awaitActivityStage(
        monitor: androidx.test.runner.lifecycle.ActivityLifecycleMonitor,
        activity: Activity,
        stage: Stage,
        timeoutMessage: String
    ) {
        try {
            withTimeout(15_000) {
                while (monitor.getActivitiesInStage(stage).none { it === activity }) delay(50)
            }
        } catch (timeout: Exception) {
            throw TestHarnessFailure(timeoutMessage, timeout)
        }
    }

    private fun sha256(bytes: ByteArray): String =
        MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it.toInt() and 0xff) }

    private data class MediaFixture(val uri: Uri, val sha256: String)

    private class TestHarnessFailure(message: String, cause: Throwable? = null) : AssertionError(message) {
        init {
            if (cause != null) initCause(cause)
        }
    }
}
