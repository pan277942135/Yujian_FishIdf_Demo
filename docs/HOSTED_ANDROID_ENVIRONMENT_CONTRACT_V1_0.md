# Hosted Android Environment Contract V1.0

> This contract standardizes the hosted API36 test environment for F1. It does not change Android application behavior, dependencies, models, or the approved AI architecture.

## 1. Runner and frozen application toolchain

The Host, API36, APK, and Issue update jobs use GitHub Hosted `ubuntu-24.04`, Linux x86_64, and record `RUNNER_OS`, `RUNNER_ARCH`, `ImageOS`, `ImageVersion`, `/etc/os-release`, kernel, `nproc`, `free -h`, `df -h`, `df -T`, `lsblk`, `id`, and groups on every run. The reference baseline is 4 logical CPUs, 16 GiB RAM, and a 14 GiB SSD. The actual workspace disk capacity/free space, filesystem, visible block-device type/rotational flag, and runner image are retained; runner drift is reported rather than inferred from the label.

| Component | Frozen value |
|---|---|
| JDK | Temurin 21 |
| Gradle | 9.3.1 |
| Android Gradle Plugin | 9.1.1 |
| Kotlin Compose plugin | 2.4.21 |
| Compile SDK | 36.1 (API 36, extension 1) |
| Target / minimum SDK | 36 / 24 |
| Android Build Tools | 36.0.0 |
| Application ID / namespace | `com.yujian.fishidf.demo` |

No SDK-wide update is run. SDK installation requests only the explicit package IDs below on the stable channel. Exact package revisions are read from `source.properties` and `sdkmanager --list_installed`; `sdkmanager --version`, `adb version`, and `emulator -version` are retained. Rolling `platform-tools`, command-line tools, and system-image revisions are recorded for every Host/API36 job, compared against the runner pre-install inventory and the paired Host job inventory, and listed explicitly whenever a revision differs. Exact revisions for rolling packages cannot be requested through these package IDs, so a changed revision is visible in the run report and requires review; it is not silently represented as the frozen project/toolchain version.

| SDK package | Required value |
|---|---|
| `platforms;android-36` | API 36 platform used by the emulator action |
| `platforms;android-36.1` | Compile SDK extension 1 |
| `build-tools;36.0.0` | Exact revision 36.0.0 |
| `platform-tools` | Explicit package ID; actual revision recorded |
| `emulator` | Build ID 16970787, version 37.3.10 |
| `system-images;android-36;google_apis;x86_64` | Exact image package ID; actual revision recorded |
| `cmdline-tools;latest` | Stable channel; actual revision recorded |

## 2. KVM preflight and diagnostics

The API36 job records each diagnostic command and its exit code before and after the permission initialization. It records identity/groups, `getent group kvm`, `/dev/kvm` listing and `stat`, existence, character-device type, read/write access, CPU virtualization flags, loaded KVM modules, and kernel information. A failed check does not stop collection of later evidence.

On the ephemeral GitHub Hosted runner only, initialization uses the official KVM udev rule:

```bash
echo 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"' | sudo tee /etc/udev/rules.d/99-kvm4all.rules
sudo udevadm control --reload-rules
sudo udevadm trigger --name-match=kvm
```

The workflow does not use `chmod 777`. It proceeds to SDK/AVD setup only if `/dev/kvm` exists, is a character device, and is readable and writable.

| Classification | Meaning |
|---|---|
| `KVM_DEVICE_MISSING` | `/dev/kvm` does not exist |
| `KVM_NOT_CHARACTER_DEVICE` | The path exists but is not a character device |
| `KVM_PERMISSION_DENIED` | Device read or write access failed |
| `KVM_DEVICE_ACCESSIBLE` | All four KVM gates passed |
| `KVM_DIAGNOSTIC_INCOMPLETE` | A required diagnostic executable could not run |

The workflow retains command output and individual exit codes even when the gate fails. A failed KVM gate is `INFRA_BLOCKED`; emulator, instrumentation, and APK delivery are not reported as passed.

## 3. Emulator profile and acceleration

The workflow uses official `reactivecircus/android-emulator-runner` release **v2.37.0**, pinned to immutable commit `e89f39f1abbbd05b1113a29cf4db69e7540cae5a`. This release retains Build Tools 36.0.0 and supports `emulator-build`, `pre-emulator-launch-script`, and explicit Linux hardware acceleration. The newer v2.38.0 installer selects Build Tools 37.0.0 and is not used because that conflicts with the frozen project toolchain.

The action is configured for API 36, `google_apis`, x86_64, four CPU cores, 4096 MiB RAM, 512 MiB heap, 1200-second boot timeout, disabled animations, and an emulated back camera. The profile resolver chooses the actual available `pixel_7` ID; it falls back to `pixel_7_pro` only when `pixel_7` is absent, and records the selected ID and available profile list. GPU rendering uses `swiftshader_indirect`; this does not disable or replace KVM CPU acceleration.

After SDK and AVD creation and before emulator launch, the workflow runs `emulator -accel-check`, preserves raw output and exit code, and requires a zero exit code before instrumentation can start. The action input `disable-linux-hw-accel` is explicitly `false`. A failed check is recorded as `EMULATOR_ACCEL_CHECK_FAILED` and the instrumentation script exits before starting Gradle tests.

## 4. Workflow boundaries

- Push to `main` runs only Exact-HEAD Host checks: Gradle Configuration Cache, unit tests, Lint, main Kotlin compile, and Instrumentation Kotlin compile.
- Manual `workflow_dispatch` with `run_api36=true` runs the real API36 job after Host success. `build_apk=true` delivers only the binary captured from that same tested API36 job.
- Host, API36, APK, and Issue update jobs use `ubuntu-24.04`. The APK delivery job does not rebuild.
- Environment evidence uploads with `if: always()` as `f1-hosted-android-environment` for 30 days. The separate Tested-Binary artifact remains the APK job's input.
- No hosted API36 result is inferred from this cloud container. The local cloud runtime does not expose `/dev/kvm`.

## 5. Environment evidence

`scripts/ci/hosted-android-env.sh` writes the following actual-run evidence under `delivery/environment/`:

- `runner-manifest.json`: runner image, OS/kernel, `RUNNER_ARCH`, CPU, `nproc`, RAM, `free -h`, workspace disk, filesystem, identity and groups.
- `toolchain-manifest.json`: Java vendor/version, JDK/Javac output, wrapper Gradle actual/expected versions, source-derived AGP/Kotlin/SDK pins, and Git SHA.
- `sdk-manifest.json` and `sdkmanager-list-installed.txt`: SDK package IDs, actual revisions, tool version outputs, and a revision delta against the previous inventory.
- `kvm-diagnostic.json` / `.md`: pre/post checks, initialization command results, classification.
- `emulator-manifest.json`, `emulator-final-manifest.json`, and `emulator-validation.json`: selected profile, AVD settings, requested and observed process launch arguments, Emulator version/build ID, ADB and actual device API/ABI/model/boot properties, and checks against the frozen CPU/RAM/heap/image values. The post-boot snapshot is retained after the runner stops the emulator.
- `emulator-accel-check.json` / `.log`: raw acceleration output and exit status.
- `environment-summary.md` and `SHA256SUMS`: concise status and hashes of captured evidence.

Each command outcome is kept separately. A missing report or an unrun check remains `NOT RUN`; it is never converted to `PASS`.

## 6. Instrumentation evidence and Tested-Binary capture

Instrumentation writes system UI hierarchy XML and screenshots to the emulator's shared `/sdcard/Download/f1-evidence` directory using `uiautomator dump` and `screencap`. The API36 script pulls this directory before the emulator action shuts the device down, archives it with the JUnit XML and Logcat, and includes the raw files in `f1-api36-tested-output`. This keeps evidence available even when the Gradle connected-test task removes the instrumentation package and its private cache.

After `connectedDebugAndroidTest`, the script installs the exact `app-debug.apk` copied from that same Gradle output, launches `com.yujian.fishidf.demo`, records both exit codes and the resumed activity state, then pulls the installed base APK. The evidence report requires successful install and launch and an identical SHA256 for the Gradle output and emulator-installed APK. The APK delivery job consumes that API36 artifact without rebuilding.
