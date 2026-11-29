package com.yujian.fishidf.demo

import android.Manifest
import android.graphics.Bitmap
import android.net.Uri
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.yujian.fishidf.demo.input.PhotoLoader
import kotlinx.coroutines.runBlocking
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class InputInstrumentationTest {
    @get:Rule val rule = createAndroidComposeRule<MainActivity>()
    @Test fun homeAndPickerCancel() {
        rule.onNodeWithTag("galleryOpen").assertIsDisplayed().performClick()
        val device = androidx.test.uiautomator.UiDevice.getInstance(InstrumentationRegistry.getInstrumentation())
        device.waitForIdle()
        assertNotEquals("com.yujian.fishidf.demo", device.currentPackageName)
        device.pressBack()
        rule.onNodeWithTag("galleryOpen").assertIsDisplayed()
        rule.onNodeWithTag("photoReady").assertDoesNotExist()
    }
    @Test fun realCameraCaptureAndReset() {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        instrumentation.uiAutomation.grantRuntimePermission(rule.activity.packageName, Manifest.permission.CAMERA)
        rule.onNodeWithTag("cameraOpen").performClick()
        rule.waitUntil(30_000) { rule.onAllNodes(hasTestTag("capture") and isEnabled()).fetchSemanticsNodes().isNotEmpty() }
        rule.onNodeWithTag("capture").performClick()
        rule.waitUntil(30_000) { rule.onAllNodesWithTag("photoReady").fetchSemanticsNodes().isNotEmpty() }
        rule.onNodeWithTag("photoPreview").assertIsDisplayed()
        rule.onNodeWithTag("reset").performClick()
        rule.onNodeWithTag("photoReady").assertDoesNotExist()
    }
    @Test fun realDecodeAndExif() = runBlocking {
        val c = InstrumentationRegistry.getInstrumentation().targetContext
        val f = File.createTempFile("exif-test", ".jpg", c.cacheDir)
        try {
            val bitmap = Bitmap.createBitmap(80, 40, Bitmap.Config.ARGB_8888)
            f.outputStream().use { bitmap.compress(Bitmap.CompressFormat.JPEG, 90, it) }
            val exif = androidx.exifinterface.media.ExifInterface(f)
            exif.setAttribute(androidx.exifinterface.media.ExifInterface.TAG_ORIENTATION, "6")
            exif.saveAttributes()
            val photo = PhotoLoader.load(c, Uri.fromFile(f))
            assertEquals(40, photo.canonicalWidth)
            assertEquals(80, photo.canonicalHeight)
            assertEquals(40, photo.display.width)
            assertEquals(80, photo.display.height)
            assertEquals(64, photo.sourceSha256.length)
        } finally { f.delete() }
    }
}
