package com.yujian.fishidf.demo

import android.graphics.BitmapFactory
import android.os.SystemClock
import android.util.Log
import android.util.Xml
import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.uiautomator.UiDevice
import com.yujian.fishidf.demo.input.PhotoInput
import org.json.JSONArray
import org.json.JSONObject
import org.xmlpull.v1.XmlPullParser
import java.io.File
import java.io.FileInputStream
import java.io.FileOutputStream
import java.security.MessageDigest
import java.util.UUID

internal data class EvidenceFileResult(
    val status: String,
    val path: String?,
    val sizeBytes: Long?,
    val sha256: String?
)

internal data class EvidenceCaptureFailure(
    val stage: String,
    val error: String,
    val exitCode: Int?
)

internal data class EvidenceCaptureResult(
    val checkpoint: String,
    val screenshot: EvidenceFileResult,
    val hierarchy: EvidenceFileResult,
    val error: String?,
    val exitCode: Int?,
    val failures: List<EvidenceCaptureFailure>
)

internal data class EvidenceShellCommand(
    val name: String,
    val command: String,
    val stdout: String,
    val stderr: String,
    val exitCode: Int?,
    val rawOutput: String?
)

internal data class EvidenceCaptureManifest(
    val schemaVersion: Int,
    val sourceSha: String?,
    val testPackage: String,
    val storagePathDiagnostics: List<EvidenceShellCommand>,
    val checkpoints: List<EvidenceCaptureResult>,
    val auxiliaryFiles: Map<String, EvidenceFileResult>,
    val failures: List<EvidenceCaptureFailure>
)

/** Test-only evidence writer. Evidence failures are recorded and never abort a business assertion. */
internal object InputTestEvidence {
    private const val TAG = "F1_EVIDENCE"
    private const val LEGACY_DIRECTORY = "/sdcard/Download/f1-evidence"
    private val lock = Any()
    private val pngSignature = byteArrayOf(
        0x89.toByte(), 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a
    )

    private var root: File? = null
    private var sourceSha: String? = null
    private var testPackage: String = "unknown"
    private val checkpoints = mutableListOf<EvidenceCaptureResult>()
    private val diagnostics = mutableListOf<EvidenceShellCommand>()
    private val auxiliaryFiles = linkedMapOf<String, EvidenceFileResult>()
    private val failures = mutableListOf<EvidenceCaptureFailure>()
    private val lifecycleEvents = mutableListOf<JSONObject>()
    private val lifecyclePhotoStates = mutableListOf<JSONObject>()
    private var captureSequence = 0

    fun initialize(device: UiDevice) {
        synchronized(lock) {
            val instrumentation = InstrumentationRegistry.getInstrumentation()
            val context = instrumentation.context
            root = File(context.cacheDir, "f1-evidence")
            sourceSha = InstrumentationRegistry.getArguments().getString("expectedGitSha")
            testPackage = context.packageName
            checkpoints.clear()
            diagnostics.clear()
            auxiliaryFiles.clear()
            failures.clear()
            lifecycleEvents.clear()
            lifecyclePhotoStates.clear()
            captureSequence = 0

            val directory = root
            try {
                if (directory == null) {
                    failures += EvidenceCaptureFailure("initialize", "test cache directory is unavailable", null)
                } else {
                    if (directory.exists() && !directory.deleteRecursively()) {
                        failures += EvidenceCaptureFailure("initialize", "could not clear stale evidence directory", null)
                    }
                    if (!directory.mkdirs() && !directory.isDirectory) {
                        failures += EvidenceCaptureFailure("initialize", "could not create ${directory.absolutePath}", null)
                    }
                    listOf("screenshots", "hierarchy").forEach { child ->
                        val path = File(directory, child)
                        if (!path.mkdirs() && !path.isDirectory) {
                            failures += EvidenceCaptureFailure("initialize", "could not create ${path.absolutePath}", null)
                        }
                    }
                }
            } catch (error: Exception) {
                failures += EvidenceCaptureFailure("initialize", error.stackTraceToString(), null)
            }
            persistManifestLocked()
        }

        captureLegacyStorageDiagnostics(device)
    }

    fun capture(checkpoint: String, device: UiDevice): EvidenceCaptureResult {
        val (localRoot, fileStem) = synchronized(lock) {
            captureSequence += 1
            root to "%02d_%s".format(captureSequence, checkpoint.replace(Regex("[^A-Za-z0-9_.-]"), "_"))
        }
        val errors = mutableListOf<EvidenceCaptureFailure>()
        val screenshot = captureFile("screenshot", localRoot, "screenshots/$fileStem.png", errors) {
            if (!device.takeScreenshot(it)) throw IllegalStateException("UiDevice.takeScreenshot returned false")
        }
        val hierarchy = captureFile("hierarchy", localRoot, "hierarchy/$fileStem.xml", errors) {
            device.dumpWindowHierarchy(it)
        }
        val result = EvidenceCaptureResult(
            checkpoint = checkpoint,
            screenshot = screenshot,
            hierarchy = hierarchy,
            error = errors.takeIf { it.isNotEmpty() }?.joinToString("; ") { "${it.stage}: ${it.error}" },
            exitCode = null,
            failures = errors
        )
        synchronized(lock) {
            checkpoints += result
            failures += errors
            persistManifestLocked()
        }
        Log.i(TAG, "checkpoint=$checkpoint screenshot=${screenshot.status}:${screenshot.sha256} hierarchy=${hierarchy.status}:${hierarchy.sha256}")
        return result
    }

    fun recordLifecycleEvent(activityName: String, instanceId: Int, stage: String) {
        synchronized(lock) {
            lifecycleEvents += JSONObject()
                .put("elapsed_realtime_ms", SystemClock.elapsedRealtime())
                .put("activity", activityName)
                .put("instance_id", instanceId)
                .put("stage", stage)
            writeAuxiliaryLocked("lifecycle-events.json", JSONArray(lifecycleEvents).toString(2).toByteArray())
            persistManifestLocked()
        }
    }

    fun recordLifecycleMarker(name: String, activity: MainActivity, stage: String) {
        recordLifecycleEvent("${activity.javaClass.name}:$name", System.identityHashCode(activity), stage)
    }

    fun recordPhotoState(name: String, activity: MainActivity, photo: PhotoInput?) {
        synchronized(lock) {
            val geometry = photo?.geometry
            lifecyclePhotoStates += JSONObject()
                .put("elapsed_realtime_ms", SystemClock.elapsedRealtime())
                .put("checkpoint", name)
                .put("activity_instance_id", System.identityHashCode(activity))
                .put("generation_id", photo?.generationId ?: JSONObject.NULL)
                .put("source_sha256", photo?.sourceSha256 ?: JSONObject.NULL)
                .put("canonical_width", geometry?.canonicalWidth ?: JSONObject.NULL)
                .put("canonical_height", geometry?.canonicalHeight ?: JSONObject.NULL)
                .put("display_width", geometry?.displayWidth ?: JSONObject.NULL)
                .put("display_height", geometry?.displayHeight ?: JSONObject.NULL)
                .put("work_width", geometry?.workWidth ?: JSONObject.NULL)
                .put("work_height", geometry?.workHeight ?: JSONObject.NULL)
            writeAuxiliaryLocked("lifecycle-photo-state.json", JSONArray(lifecyclePhotoStates).toString(2).toByteArray())
            persistManifestLocked()
        }
    }

    fun recordShellDiagnostics(name: String, command: String, device: UiDevice) {
        val result = executeShellDiagnostic(name, command, device)
        synchronized(lock) {
            diagnostics += result
            writeAuxiliaryLocked("storage-path-diagnostics.json", shellDiagnosticsJson().toString(2).toByteArray())
            persistManifestLocked()
        }
    }

    fun finish() {
        synchronized(lock) { persistManifestLocked() }
    }

    private fun captureLegacyStorageDiagnostics(device: UiDevice) {
        val commands = listOf(
            "id" to "id",
            "sdcard" to "ls -ld /sdcard",
            "download" to "ls -ld /sdcard/Download",
            "emulated-storage" to "ls -ld /storage/emulated/0",
            "emulated-download" to "ls -ld /storage/emulated/0/Download",
            "disk-free" to "df -h /sdcard",
            "storage-mounts" to "mount | grep -E '/storage/emulated|/sdcard'",
            "sdcard-readlink" to "readlink -f /sdcard",
            "legacy-create-probe" to """mkdir -pv $LEGACY_DIRECTORY
                mkdir_rc=${'$'}?
                test -d $LEGACY_DIRECTORY
                test_rc=${'$'}?
                ls -ld $LEGACY_DIRECTORY
                printf 'MKDIR_EXIT=%s TEST_EXIT=%s\n' "${'$'}mkdir_rc" "${'$'}test_rc"
                exit "${'$'}mkdir_rc${'"'}""".trimIndent()
        )
        commands.forEach { (name, command) -> recordShellDiagnostics(name, command, device) }
    }

    private fun executeShellDiagnostic(name: String, command: String, device: UiDevice): EvidenceShellCommand {
        val nonce = UUID.randomUUID().toString().replace("-", "")
        val stdoutPath = "/data/local/tmp/f1-shell-$nonce.stdout"
        val stderrPath = "/data/local/tmp/f1-shell-$nonce.stderr"
        val script = """
            (
            $command
            ) > '$stdoutPath' 2> '$stderrPath'
            command_rc=${'$'}?
            printf '__COMMAND_EXIT=%s\n' "${'$'}command_rc"
            printf '__STDOUT_BEGIN__\n'
            cat '$stdoutPath'
            printf '\n__STDERR_BEGIN__\n'
            cat '$stderrPath'
            rm -f '$stdoutPath' '$stderrPath'
            printf '\n__DIAGNOSTIC_END__\n'
        """.trimIndent()
        return try {
            val raw = device.executeShellCommand("sh -c ${shellQuote(script)}")
            val exit = Regex("__COMMAND_EXIT=(\\d+)").find(raw)?.groupValues?.getOrNull(1)?.toIntOrNull()
            val stdout = raw.substringAfter("__STDOUT_BEGIN__", "").substringBefore("__STDERR_BEGIN__", "").trim()
            val stderr = raw.substringAfter("__STDERR_BEGIN__", "").substringBefore("__DIAGNOSTIC_END__", "").trim()
            EvidenceShellCommand(name, command, stdout, stderr, exit, raw.takeIf { exit == null })
        } catch (error: Exception) {
            EvidenceShellCommand(name, command, "", error.stackTraceToString(), null, null)
        }
    }

    private fun shellQuote(value: String): String = "'${value.replace("'", "'\\''")}'"

    private inline fun captureFile(
        stage: String,
        localRoot: File?,
        relativePath: String,
        errors: MutableList<EvidenceCaptureFailure>,
        write: (File) -> Unit
    ): EvidenceFileResult {
        if (localRoot == null) {
            val message = "evidence directory is unavailable"
            errors += EvidenceCaptureFailure(stage, message, null)
            return EvidenceFileResult("FAIL", null, null, null)
        }
        val file = File(localRoot, relativePath)
        return try {
            if (!file.parentFile?.let { it.mkdirs() || it.isDirectory }!!) {
                throw IllegalStateException("could not create ${file.parentFile?.absolutePath}")
            }
            write(file)
            if (!file.isFile || file.length() == 0L) throw IllegalStateException("file missing or empty: ${file.absolutePath}")
            if (stage == "screenshot" && !validPng(file)) throw IllegalStateException("invalid PNG signature or image data")
            if (stage == "hierarchy" && !validXml(file)) throw IllegalStateException("invalid Window Hierarchy XML")
            EvidenceFileResult("PASS", relativePath, file.length(), sha256(file))
        } catch (error: Exception) {
            errors += EvidenceCaptureFailure(stage, error.stackTraceToString(), null)
            EvidenceFileResult("FAIL", relativePath, file.takeIf { it.isFile }?.length(), file.takeIf { it.isFile }?.let(::sha256))
        }
    }

    private fun validPng(file: File): Boolean {
        if (file.length() <= pngSignature.size) return false
        val header = ByteArray(pngSignature.size)
        FileInputStream(file).use { input -> if (input.read(header) != header.size) return false }
        if (!header.contentEquals(pngSignature)) return false
        val options = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeFile(file.absolutePath, options)
        return options.outWidth > 0 && options.outHeight > 0
    }

    private fun validXml(file: File): Boolean = try {
        val parser = Xml.newPullParser()
        FileInputStream(file).use { input ->
            parser.setInput(input, "UTF-8")
            while (parser.next() != XmlPullParser.END_DOCUMENT) {}
        }
        true
    } catch (_: Exception) {
        false
    }

    private fun shellDiagnosticsJson(): JSONObject = JSONObject().put(
        "commands",
        JSONArray().apply {
            diagnostics.forEach { item ->
                put(JSONObject()
                    .put("name", item.name)
                    .put("command", item.command)
                    .put("stdout", item.stdout)
                    .put("stderr", item.stderr)
                    .put("exit_code", item.exitCode ?: JSONObject.NULL)
                    .put("raw_output", item.rawOutput ?: JSONObject.NULL))
            }
        }
    )

    private fun persistManifestLocked() {
        val manifest = EvidenceCaptureManifest(
            schemaVersion = 1,
            sourceSha = sourceSha,
            testPackage = testPackage,
            storagePathDiagnostics = diagnostics.toList(),
            checkpoints = checkpoints.toList(),
            auxiliaryFiles = auxiliaryFiles.toMap(),
            failures = failures.toList()
        )
        val file = root?.let { File(it, "evidence-manifest.json") }
        try {
            if (file == null) throw IllegalStateException("manifest directory is unavailable")
            file.parentFile?.let { if (!it.mkdirs() && !it.isDirectory) throw IllegalStateException("cannot create ${it.absolutePath}") }
            FileOutputStream(file, false).use { it.write(manifestJson(manifest).toString(2).toByteArray()) }
        } catch (error: Exception) {
            Log.e(TAG, "could not persist evidence manifest", error)
            if (failures.none { it.stage == "manifest" && it.error == error.message }) {
                failures += EvidenceCaptureFailure("manifest", error.stackTraceToString(), null)
            }
        }
    }

    private fun manifestJson(manifest: EvidenceCaptureManifest): JSONObject = JSONObject()
        .put("schema_version", manifest.schemaVersion)
        .put("source_sha", manifest.sourceSha ?: JSONObject.NULL)
        .put("test_package", manifest.testPackage)
        .put("device_root", root?.absolutePath ?: JSONObject.NULL)
        .put("storage_path_diagnostics", shellDiagnosticsJson().getJSONArray("commands"))
        .put("checkpoints", JSONArray().apply { manifest.checkpoints.forEach { put(captureJson(it)) } })
        .put("auxiliary_files", JSONObject().apply {
            manifest.auxiliaryFiles.forEach { (path, metadata) -> put(path, fileJson(metadata)) }
        })
        .put("failures", JSONArray().apply {
            manifest.failures.forEach { put(failureJson(it)) }
        })

    private fun captureJson(result: EvidenceCaptureResult): JSONObject = JSONObject()
        .put("checkpoint", result.checkpoint)
        .put("screenshot", fileJson(result.screenshot))
        .put("hierarchy", fileJson(result.hierarchy))
        .put("error", result.error ?: JSONObject.NULL)
        .put("exit_code", result.exitCode ?: JSONObject.NULL)
        .put("failures", JSONArray().apply { result.failures.forEach { put(failureJson(it)) } })

    private fun fileJson(result: EvidenceFileResult): JSONObject = JSONObject()
        .put("status", result.status)
        .put("path", result.path ?: JSONObject.NULL)
        .put("size_bytes", result.sizeBytes ?: JSONObject.NULL)
        .put("sha256", result.sha256 ?: JSONObject.NULL)

    private fun failureJson(failure: EvidenceCaptureFailure): JSONObject = JSONObject()
        .put("stage", failure.stage)
        .put("error", failure.error)
        .put("exit_code", failure.exitCode ?: JSONObject.NULL)

    private fun writeAuxiliaryLocked(relativePath: String, bytes: ByteArray) {
        val localRoot = root ?: run {
            failures += EvidenceCaptureFailure("auxiliary:$relativePath", "evidence directory is unavailable", null)
            return
        }
        try {
            val file = File(localRoot, relativePath)
            if (!file.parentFile?.let { it.mkdirs() || it.isDirectory }!!) throw IllegalStateException("could not create ${file.parent}")
            file.writeBytes(bytes)
            auxiliaryFiles[relativePath] = EvidenceFileResult("PASS", relativePath, file.length(), sha256(file))
        } catch (error: Exception) {
            failures += EvidenceCaptureFailure("auxiliary:$relativePath", error.stackTraceToString(), null)
        }
    }

    private fun sha256(file: File): String {
        val digest = MessageDigest.getInstance("SHA-256")
        FileInputStream(file).use { input ->
            val buffer = ByteArray(64 * 1024)
            while (true) {
                val count = input.read(buffer)
                if (count < 0) break
                digest.update(buffer, 0, count)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it.toInt() and 0xff) }
    }
}
