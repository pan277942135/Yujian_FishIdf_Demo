package com.yujian.fishidf.demo.input

import org.junit.Assert.assertEquals
import org.junit.Test

class CameraPermissionStateTest {
    @Test fun firstDenialRemainsRequestableWhenSystemHidesRationale() {
        assertEquals(
            CameraInputState.DENIED,
            CameraPermissionStateMachine.requestResult(
                granted = false,
                wasRequestedBefore = false,
                shouldShowRationale = false
            )
        )
    }

    @Test fun repeatedDenialWithRationaleRemainsRequestable() {
        assertEquals(
            CameraInputState.DENIED,
            CameraPermissionStateMachine.requestResult(
                granted = false,
                wasRequestedBefore = true,
                shouldShowRationale = true
            )
        )
    }

    @Test fun repeatedDenialWithoutRationaleRequiresSettings() {
        assertEquals(
            CameraInputState.DENIED_PERMANENTLY,
            CameraPermissionStateMachine.requestResult(
                granted = false,
                wasRequestedBefore = true,
                shouldShowRationale = false
            )
        )
    }

    @Test fun grantingPermissionOpensCameraFlow() {
        assertEquals(
            CameraInputState.GRANTED,
            CameraPermissionStateMachine.requestResult(
                granted = true,
                wasRequestedBefore = true,
                shouldShowRationale = false
            )
        )
    }
}
