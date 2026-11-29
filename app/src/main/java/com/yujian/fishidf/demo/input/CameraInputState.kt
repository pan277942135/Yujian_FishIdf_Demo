package com.yujian.fishidf.demo.input

enum class CameraInputState {
    NOT_REQUESTED,
    REQUESTING,
    GRANTED,
    DENIED,
    DENIED_PERMANENTLY,
    CAMERA_READY,
    CAPTURING,
    CAPTURED,
    ERROR
}

object CameraPermissionStateMachine {
    fun requestResult(
        granted: Boolean,
        wasRequestedBefore: Boolean,
        shouldShowRationale: Boolean
    ): CameraInputState = when {
        granted -> CameraInputState.GRANTED
        wasRequestedBefore && !shouldShowRationale -> CameraInputState.DENIED_PERMANENTLY
        else -> CameraInputState.DENIED
    }
}
