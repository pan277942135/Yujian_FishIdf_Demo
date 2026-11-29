package com.yujian.fishidf.demo.input

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import android.net.Uri
import androidx.exifinterface.media.ExifInterface
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.currentCoroutineContext
import kotlinx.coroutines.ensureActive
import kotlinx.coroutines.withContext
import java.io.File
import java.security.MessageDigest
import java.util.UUID

data class PhotoInput(
    val generationId: String,
    val sourceSha256: String,
    val canonicalWidth: Int,
    val canonicalHeight: Int,
    val display: Bitmap,
    val work: Bitmap,
    val geometry: PhotoGeometrySnapshot
)

object PhotoLoader {
    private const val MAX_BYTES = 64L * 1024 * 1024
    private const val MAX_PIXELS = 200_000_000L

    suspend fun load(context: Context, uri: Uri): PhotoInput = withContext(Dispatchers.IO) {
        val temp = File.createTempFile("photo-", ".input", context.cacheDir)
        try {
            val coroutineContext = currentCoroutineContext()
            val digest = MessageDigest.getInstance("SHA-256")
            context.contentResolver.openInputStream(uri)?.use { input ->
                temp.outputStream().use { output ->
                    val buffer = ByteArray(64 * 1024)
                    var total = 0L
                    while (true) {
                        coroutineContext.ensureActive()
                        val n = input.read(buffer)
                        if (n < 0) break
                        total += n
                        require(total <= MAX_BYTES) { "图片文件过大" }
                        digest.update(buffer, 0, n)
                        output.write(buffer, 0, n)
                    }
                }
            } ?: error("无法读取图片")
            val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true }
            BitmapFactory.decodeFile(temp.path, bounds)
            require(bounds.outWidth > 0 && bounds.outHeight > 0 &&
                bounds.outWidth.toLong() * bounds.outHeight <= MAX_PIXELS) { "图片格式或尺寸无效" }
            val orientation = ExifInterface(temp).getAttributeInt(ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_NORMAL)
            val swap = orientation in 5..8
            val sample = generateSequence(1) { it * 2 }.first {
                maxOf(bounds.outWidth, bounds.outHeight) / it <= 4096
            }
            coroutineContext.ensureActive()
            val raw = BitmapFactory.decodeFile(temp.path, BitmapFactory.Options().apply {
                inSampleSize = sample
                inPreferredConfig = Bitmap.Config.ARGB_8888
            }) ?: error("图片解码失败")
            val oriented = orient(raw, orientation)
            coroutineContext.ensureActive()
            val display = resize(oriented, 2048)
            val work = resize(display, 1024)
            val generationId = UUID.randomUUID().toString()
            val sourceSha256 = digest.digest().joinToString("") { "%02x".format(it.toInt() and 255) }
            val canonicalWidth = if (swap) bounds.outHeight else bounds.outWidth
            val canonicalHeight = if (swap) bounds.outWidth else bounds.outHeight
            val geometry = PhotoGeometry.snapshot(
                generationId,
                sourceSha256,
                canonicalWidth,
                canonicalHeight,
                display.width,
                display.height,
                work.width,
                work.height
            )
            coroutineContext.ensureActive()
            PhotoInput(
                generationId,
                sourceSha256,
                canonicalWidth,
                canonicalHeight,
                display,
                work,
                geometry
            )
        } finally {
            temp.delete()
        }
    }

    internal fun orient(bitmap: Bitmap, orientation: Int): Bitmap {
        val m = Matrix()
        when (orientation) {
            2 -> m.setScale(-1f, 1f)
            3 -> m.setRotate(180f)
            4 -> m.setScale(1f, -1f)
            5 -> { m.setRotate(90f); m.postScale(-1f, 1f) }
            6 -> m.setRotate(90f)
            7 -> { m.setRotate(-90f); m.postScale(-1f, 1f) }
            8 -> m.setRotate(-90f)
            else -> return bitmap
        }
        return Bitmap.createBitmap(bitmap, 0, 0, bitmap.width, bitmap.height, m, true)
    }
    private fun resize(b: Bitmap, max: Int): Bitmap {
        if (maxOf(b.width, b.height) <= max) return b
        val scale = max.toFloat() / maxOf(b.width, b.height)
        return Bitmap.createScaledBitmap(b, (b.width * scale).toInt().coerceAtLeast(1),
            (b.height * scale).toInt().coerceAtLeast(1), true)
    }
}
