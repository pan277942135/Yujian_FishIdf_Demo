package com.yujian.fishidf.demo.input

import org.junit.Assert.*
import org.junit.Test

class PhotoGeometryTest {
    @Test fun landscapeFit() {
        val r = PhotoGeometry.fit(400, 200, 300, 600)
        assertEquals(FitRect(0f, 225f, 300f, 150f), r)
        assertEquals(150f to 300f, r.map(.5f, .5f))
        assertPointEquals(0f to 225f, r.normalizedToScreen(0f, 0f))
        assertPointEquals(300f to 225f, r.normalizedToScreen(1f, 0f))
        assertPointEquals(0f to 375f, r.normalizedToScreen(0f, 1f))
        assertPointEquals(300f to 375f, r.normalizedToScreen(1f, 1f))
        assertPointEquals(.5f to .5f, r.screenToNormalized(150f, 300f))
        assertPointEquals(0f to 0f, r.screenToNormalized(0f, 225f))
        assertPointEquals(1f to 0f, r.screenToNormalized(300f, 225f))
        assertPointEquals(0f to 1f, r.screenToNormalized(0f, 375f))
        assertPointEquals(1f to 1f, r.screenToNormalized(300f, 375f))
        assertPointEquals(.5f to .5f, r.screenToNormalized(190f, 380f, 40f, 80f))
        assertPointEquals(.5f to -1.5f, r.screenToNormalized(150f, 0f))
    }

    @Test fun portraitFit() {
        val r = PhotoGeometry.fit(100, 200, 600, 200)
        assertEquals(FitRect(250f, 0f, 100f, 200f), r)
        assertPointEquals(250f to 0f, r.normalizedToScreen(0f, 0f))
        assertPointEquals(350f to 0f, r.normalizedToScreen(1f, 0f))
        assertPointEquals(250f to 200f, r.normalizedToScreen(0f, 1f))
        assertPointEquals(350f to 200f, r.normalizedToScreen(1f, 1f))
        assertPointEquals(.5f to .5f, r.screenToNormalized(300f, 100f))
    }

    @Test fun squareImageUsesTheSmallerViewportDimension() {
        assertEquals(FitRect(0f, 100f, 300f, 300f), PhotoGeometry.fit(400, 400, 300, 500))
    }

    @Test fun extremeAspectRatiosKeepLetterboxAndMapCorners() {
        val landscape = PhotoGeometry.fit(4096, 512, 1080, 2340)
        assertEquals(FitRect(0f, 1102.5f, 1080f, 135f), landscape)
        assertPointEquals(0f to 1102.5f, landscape.normalizedToScreen(0f, 0f))
        assertPointEquals(1080f to 1102.5f, landscape.normalizedToScreen(1f, 0f))
        assertPointEquals(0f to 1237.5f, landscape.normalizedToScreen(0f, 1f))
        assertPointEquals(1080f to 1237.5f, landscape.normalizedToScreen(1f, 1f))
        assertPointEquals(0f to 0f, landscape.screenToNormalized(0f, 1102.5f))
        assertPointEquals(1f to 0f, landscape.screenToNormalized(1080f, 1102.5f))
        assertPointEquals(0f to 1f, landscape.screenToNormalized(0f, 1237.5f))
        assertPointEquals(1f to 1f, landscape.screenToNormalized(1080f, 1237.5f))

        val portrait = PhotoGeometry.fit(512, 4096, 1080, 1920)
        assertEquals(FitRect(420f, 0f, 240f, 1920f), portrait)
        assertPointEquals(420f to 0f, portrait.normalizedToScreen(0f, 0f))
        assertPointEquals(660f to 0f, portrait.normalizedToScreen(1f, 0f))
        assertPointEquals(420f to 1920f, portrait.normalizedToScreen(0f, 1f))
        assertPointEquals(660f to 1920f, portrait.normalizedToScreen(1f, 1f))
    }

    @Test fun workDisplayAndCanonicalCoordinatesShareOneImageIdentity() {
        val geometry = PhotoGeometry.snapshot(
            generationId = "generation-a",
            sourceSha256 = "a".repeat(64),
            canonicalWidth = 4032,
            canonicalHeight = 3024,
            displayWidth = 2048,
            displayHeight = 1536,
            workWidth = 1024,
            workHeight = 768
        )

        assertPointEquals(1024f to 768f, PhotoGeometry.workToDisplay(512f, 384f, geometry))
        assertPointEquals(512f to 384f, PhotoGeometry.displayToWork(1024f, 768f, geometry))
        assertPointEquals(2016f to 1512f, PhotoGeometry.workToCanonical(512f, 384f, geometry))
        assertPointEquals(.5f to .5f, PhotoGeometry.canonicalToNormalized(2016f, 1512f, geometry))
        assertEquals(
            geometry,
            PhotoGeometry.snapshot(
                "generation-a", "a".repeat(64), 4032, 3024, 2048, 1536, 1024, 768
            )
        )
        assertNotEquals(
            geometry,
            PhotoGeometry.snapshot(
                "generation-b", "a".repeat(64), 4032, 3024, 2048, 1536, 1024, 768
            )
        )
    }

    @Test(expected = IllegalArgumentException::class)
    fun invalidGeometry() { PhotoGeometry.fit(0, 200, 300, 400) }

    private fun assertPointEquals(expected: Pair<Float, Float>, actual: Pair<Float, Float>) {
        assertEquals(expected.first, actual.first, 1e-5f)
        assertEquals(expected.second, actual.second, 1e-5f)
    }
}
