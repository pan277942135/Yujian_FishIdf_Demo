package com.yujian.fishidf.demo.input

import android.app.Application
import android.content.Context
import android.net.Uri
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import java.io.File

data class InputState(val photo: PhotoInput? = null, val loading: Boolean = false, val error: String? = null)

fun interface PhotoLoadOperation {
    suspend fun load(context: Context, uri: Uri): PhotoInput
}

class InputViewModel internal constructor(
    app: Application,
    private val loadPhoto: PhotoLoadOperation
) : AndroidViewModel(app) {
    constructor(app: Application) : this(app, PhotoLoadOperation(PhotoLoader::load))

    private val mutable = MutableStateFlow(InputState())
    val state = mutable.asStateFlow()
    private var job: Job? = null
    private var generation = 0L

    fun accept(uri: Uri, ownedFile: File? = null) {
        val request = ++generation
        job?.cancel()
        mutable.value = InputState(loading = true)
        val requestJob = viewModelScope.launch {
            try {
                val photo = loadPhoto.load(getApplication(), uri)
                if (request == generation) mutable.value = InputState(photo = photo)
            } catch (e: CancellationException) {
                throw e
            } catch (e: Exception) {
                if (request == generation) {
                    mutable.value = InputState(error = e.message ?: "图片读取失败")
                }
            }
        }
        job = requestJob
        requestJob.invokeOnCompletion { ownedFile?.delete() }
    }
    fun reset() {
        generation++
        job?.cancel()
        job = null
        mutable.value = InputState()
    }
    // Bitmaps are immutable by contract and owned by the state/consumers;
    // never recycle while Compose or a future GL upload can still reference them.
}
