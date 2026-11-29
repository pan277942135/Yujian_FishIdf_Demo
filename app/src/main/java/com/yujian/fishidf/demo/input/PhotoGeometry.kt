package com.yujian.fishidf.demo.input

data class FitRect(val left: Float, val top: Float, val width: Float, val height: Float) {
    fun map(x: Float, y: Float): Pair<Float, Float> = normalizedToScreen(x, y)

    fun normalizedToScreen(
        x: Float,
        y: Float,
        viewportOriginX: Float = 0f,
        viewportOriginY: Float = 0f
    ): Pair<Float, Float> =
        (viewportOriginX + left + x * width) to (viewportOriginY + top + y * height)

    fun screenToNormalized(
        x: Float,
        y: Float,
        viewportOriginX: Float = 0f,
        viewportOriginY: Float = 0f
    ): Pair<Float, Float> =
        ((x - viewportOriginX - left) / width) to ((y - viewportOriginY - top) / height)
}

data class PhotoGeometrySnapshot(
    val generationId: String,
    val sourceSha256: String,
    val canonicalWidth: Int,
    val canonicalHeight: Int,
    val displayWidth: Int,
    val displayHeight: Int,
    val workWidth: Int,
    val workHeight: Int
) {
    init {
        require(generationId.isNotBlank())
        require(sourceSha256.matches(Regex("[0-9a-f]{64}")))
        require(canonicalWidth > 0 && canonicalHeight > 0)
        require(displayWidth > 0 && displayHeight > 0)
        require(workWidth > 0 && workHeight > 0)
        require(maxOf(displayWidth, displayHeight) <= 2048)
        require(maxOf(workWidth, workHeight) <= 1024)
    }
}

object PhotoGeometry {
    fun snapshot(
        generationId: String,
        sourceSha256: String,
        canonicalWidth: Int,
        canonicalHeight: Int,
        displayWidth: Int,
        displayHeight: Int,
        workWidth: Int,
        workHeight: Int
    ) = PhotoGeometrySnapshot(
        generationId,
        sourceSha256,
        canonicalWidth,
        canonicalHeight,
        displayWidth,
        displayHeight,
        workWidth,
        workHeight
    )

    fun fit(imageWidth: Int, imageHeight: Int, viewportWidth: Int, viewportHeight: Int): FitRect {
        require(imageWidth > 0 && imageHeight > 0 && viewportWidth > 0 && viewportHeight > 0)
        val scale = minOf(viewportWidth.toFloat() / imageWidth, viewportHeight.toFloat() / imageHeight)
        val w = imageWidth * scale
        val h = imageHeight * scale
        return FitRect((viewportWidth - w) / 2, (viewportHeight - h) / 2, w, h)
    }

    fun workToDisplay(x: Float, y: Float, geometry: PhotoGeometrySnapshot) =
        (x * geometry.displayWidth / geometry.workWidth) to
            (y * geometry.displayHeight / geometry.workHeight)

    fun displayToWork(x: Float, y: Float, geometry: PhotoGeometrySnapshot) =
        (x * geometry.workWidth / geometry.displayWidth) to
            (y * geometry.workHeight / geometry.displayHeight)

    fun workToCanonical(x: Float, y: Float, geometry: PhotoGeometrySnapshot) =
        (x * geometry.canonicalWidth / geometry.workWidth) to
            (y * geometry.canonicalHeight / geometry.workHeight)

    fun canonicalToNormalized(x: Float, y: Float, geometry: PhotoGeometrySnapshot) =
        (x / geometry.canonicalWidth) to (y / geometry.canonicalHeight)
}
