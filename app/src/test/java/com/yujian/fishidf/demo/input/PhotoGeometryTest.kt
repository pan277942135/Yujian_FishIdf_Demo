package com.yujian.fishidf.demo.input

import org.junit.Assert.*
import org.junit.Test

class PhotoGeometryTest {
    @Test fun landscapeFit() {
        val r = PhotoGeometry.fit(400, 200, 300, 600)
        assertEquals(FitRect(0f, 225f, 300f, 150f), r)
        assertEquals(150f to 300f, r.map(.5f, .5f))
    }
    @Test fun portraitFit() {
        assertEquals(FitRect(250f, 0f, 100f, 200f), PhotoGeometry.fit(100, 200, 600, 200))
    }
    @Test(expected = IllegalArgumentException::class)
    fun invalidGeometry() { PhotoGeometry.fit(0, 200, 300, 400) }
}
