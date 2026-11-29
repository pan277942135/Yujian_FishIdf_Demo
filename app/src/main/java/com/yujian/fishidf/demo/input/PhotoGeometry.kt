package com.yujian.fishidf.demo.input

data class FitRect(val left: Float, val top: Float, val width: Float, val height: Float) {
    fun map(x: Float, y: Float): Pair<Float, Float> = (left + x * width) to (top + y * height)
}
object PhotoGeometry {
    fun fit(imageWidth: Int, imageHeight: Int, viewportWidth: Int, viewportHeight: Int): FitRect {
        require(imageWidth > 0 && imageHeight > 0 && viewportWidth > 0 && viewportHeight > 0)
        val scale = minOf(viewportWidth.toFloat() / imageWidth, viewportHeight.toFloat() / imageHeight)
        val w = imageWidth * scale
        val h = imageHeight * scale
        return FitRect((viewportWidth - w) / 2, (viewportHeight - h) / 2, w, h)
    }
}
