#!/usr/bin/env bash
set -uo pipefail
mkdir -p delivery/api36/device delivery/api36/apk delivery/api36/instrumentation
adb wait-for-device || { echo 'adb wait-for-device failed'; exit 1; }
device_checks=0
adb get-state > delivery/api36/device/adb-state.txt 2>&1 || device_checks=1
adb shell getprop > delivery/api36/device/getprop.txt 2>&1 || device_checks=1
adb shell settings get global animator_duration_scale > delivery/api36/device/animation-scale.txt 2>&1 || true
adb shell getprop ro.build.version.sdk | tr -d '\r' > delivery/api36/device/api-level.txt || device_checks=1
adb shell getprop ro.build.version.release | tr -d '\r' > delivery/api36/device/android-release.txt || device_checks=1
adb shell getprop ro.product.cpu.abi | tr -d '\r' > delivery/api36/device/abi.txt || device_checks=1
adb shell getprop ro.product.model | tr -d '\r' > delivery/api36/device/model.txt || device_checks=1
adb shell getprop ro.build.fingerprint | tr -d '\r' > delivery/api36/device/build-fingerprint.txt || device_checks=1
adb shell getprop sys.boot_completed | tr -d '\r' > delivery/api36/device/boot-completed.txt || device_checks=1
adb devices -l > delivery/api36/device/adb-devices.txt || device_checks=1
test "$(cat delivery/api36/device/adb-state.txt 2>/dev/null | tr -d '\r')" = device || device_checks=1
test "$(cat delivery/api36/device/boot-completed.txt 2>/dev/null)" = 1 || device_checks=1
test "$(cat delivery/api36/device/api-level.txt 2>/dev/null)" = 36 || device_checks=1
test "$(cat delivery/api36/device/abi.txt 2>/dev/null)" = x86_64 || device_checks=1
grep -Eq '[[:space:]]device([[:space:]]|$)' delivery/api36/device/adb-devices.txt || device_checks=1
cat > delivery/api36/device/api36-environment.txt <<EOF
Runner: ubuntu-24.04
JDK: 21
Emulator: API 36, google_apis, x86_64
CPU cores: 4
RAM: 4096M
VM heap: 512M
Back camera: emulated
KVM: /dev/kvm checked readable and writable
Device model: $(cat delivery/api36/device/model.txt)
Android release: $(cat delivery/api36/device/android-release.txt)
API level: $(cat delivery/api36/device/api-level.txt)
ABI: $(cat delivery/api36/device/abi.txt)
Build fingerprint: $(cat delivery/api36/device/build-fingerprint.txt)
EOF
if [ "$device_checks" -ne 0 ]; then
  echo 'API36 device environment validation failed' > delivery/api36/device/device-validation-error.txt
  adb logcat -d -v threadtime > delivery/api36/device/logcat.txt 2>/dev/null || true
  exit 1
fi
bash scripts/ci/hosted-android-env.sh collect --phase post-boot --output-dir delivery/environment
if ! python3 - <<'PY'
import json, sys
from pathlib import Path
try:
    accel = json.loads(Path('delivery/environment/emulator-accel-check.json').read_text()).get('passed') is True
except (OSError, ValueError):
    accel = False
try:
    profile = json.loads(Path('delivery/environment/emulator-validation.json').read_text()).get('passed') is True
except (OSError, ValueError):
    profile = False
if not profile:
    print('EMULATOR_PROFILE_MISMATCH; instrumentation not started')
if not accel:
    print('EMULATOR_ACCEL_CHECK_FAILED; instrumentation not started')
sys.exit(0 if profile and accel else 1)
PY
then
  echo 'Emulator profile or acceleration gate failed; instrumentation not started' > delivery/api36/device/emulator-preflight-gate.txt
  adb logcat -d -v threadtime > delivery/api36/device/logcat.txt 2>/dev/null || true
  exit 1
fi

mkdir -p delivery/api36/instrumentation/storage-path-host
capture_host_command() {
  local name="$1"
  shift
  local base="delivery/api36/instrumentation/storage-path-host/$name"
  printf '%s\n' "$*" > "$base.command.txt"
  set +e
  "$@" > "$base.stdout.txt" 2> "$base.stderr.txt"
  local command_status=$?
  set -e
  printf '%s\n' "$command_status" > "$base.exit-code.txt"
  printf 'HOST_DIAGNOSTIC name=%s exit=%s stdout=%s stderr=%s\n' \
    "$name" "$command_status" "$base.stdout.txt" "$base.stderr.txt"
  return 0
}

capture_host_command id adb shell id
capture_host_command sdcard adb shell ls -ld /sdcard
capture_host_command download adb shell ls -ld /sdcard/Download
capture_host_command emulated-storage adb shell ls -ld /storage/emulated/0
capture_host_command emulated-download adb shell ls -ld /storage/emulated/0/Download
capture_host_command disk-free adb shell df -h /sdcard
capture_host_command storage-mounts adb shell mount
capture_host_command sdcard-readlink adb shell readlink -f /sdcard

set +e
./gradlew :app:assembleDebug :app:assembleDebugAndroidTest :app:connectedDebugAndroidTest \
  --configuration-cache --configuration-cache-problems=fail \
  -PgitSha="$GITHUB_SHA" 2>&1 | tee delivery/api36/gradle-api36.log
gradle_status=${PIPESTATUS[0]}
set -e
cp app/build/outputs/apk/debug/app-debug.apk delivery/api36/apk/gradle-output.apk 2>/dev/null || true
if [ -f delivery/api36/apk/gradle-output.apk ]; then
  sha256sum delivery/api36/apk/gradle-output.apk > delivery/api36/apk/gradle-output.sha256
  set +e
  adb install -r delivery/api36/apk/gradle-output.apk > delivery/api36/apk/install-tested-output.log 2>&1
  install_status=$?
  launch_status=1
  if [ "$install_status" -eq 0 ]; then
    adb shell monkey -p com.yujian.fishidf.demo 1 > delivery/api36/apk/launch-tested-output.log 2>&1
    monkey_status=$?
    if [ "$monkey_status" -eq 0 ]; then
      for attempt in {1..20}; do
        adb shell dumpsys activity activities > delivery/api36/apk/launch-activity-state.txt 2>&1
        if grep -E 'mResumedActivity|topResumedActivity' delivery/api36/apk/launch-activity-state.txt | grep -Fq 'com.yujian.fishidf.demo/.MainActivity'; then
          launch_status=0
          break
        fi
        sleep 1
      done
    fi
  fi
  set -e
  printf '%s\n' "$install_status" > delivery/api36/apk/install-exit-code.txt
  printf '%s\n' "$launch_status" > delivery/api36/apk/launch-exit-code.txt
fi
adb shell pm path com.yujian.fishidf.demo | tr -d '\r' > delivery/api36/apk/installed-paths.txt || true
index=0
while IFS= read -r installed_line; do
  installed_path=${installed_line#package:}
  [ -n "$installed_path" ] || continue
  installed_name=$(basename "$installed_path")
  if [ "$installed_name" = base.apk ]; then installed_dest=delivery/api36/apk/installed-base.apk
  else installed_dest="delivery/api36/apk/installed-split-${index}.apk"; fi
  adb pull "$installed_path" "$installed_dest" || true
  index=$((index + 1))
done < delivery/api36/apk/installed-paths.txt
find delivery/api36/apk -maxdepth 1 -name 'installed-*.apk' -type f -print0 | sort -z | xargs -0 -r sha256sum > delivery/api36/apk/installed-apks.sha256
adb shell pm list instrumentation | tr -d '\r' > delivery/api36/instrumentation/installed-instrumentations.txt || true

legacy_create_probe=$(cat <<'EOF'
mkdir -pv /sdcard/Download/f1-evidence 2>&1
mkdir_rc=$?
test -d /sdcard/Download/f1-evidence
test_rc=$?
ls -ld /sdcard/Download/f1-evidence 2>&1
printf "MKDIR_EXIT=%s TEST_EXIT=%s\n" "$mkdir_rc" "$test_rc"
exit "$mkdir_rc"
EOF
)
capture_host_command legacy-create-probe adb shell "$legacy_create_probe"
find delivery/api36/instrumentation/storage-path-host -type f ! -name SHA256SUMS -print0 \
  | sort -z | xargs -0 -r sha256sum \
  > delivery/api36/instrumentation/storage-path-host/SHA256SUMS

test_package=com.yujian.fishidf.demo.test
export_root=delivery/api36/instrumentation/evidence-export
mkdir -p "$export_root"
printf '%s\n' "$test_package" > delivery/api36/instrumentation/evidence-test-package.txt
set +e
adb shell run-as "$test_package" ls -la cache/f1-evidence \
  > delivery/api36/instrumentation/evidence-run-as-list.stdout.txt \
  2> delivery/api36/instrumentation/evidence-run-as-list.stderr.txt
run_as_list_status=$?
printf '%s\n' "$run_as_list_status" > delivery/api36/instrumentation/evidence-run-as-list.exit-code.txt
adb exec-out run-as "$test_package" tar -C cache/f1-evidence -cf - . \
  > delivery/api36/instrumentation/instrumentation-ui.tar \
  2> delivery/api36/instrumentation/evidence-export.stderr.txt
export_status=$?
printf '%s\n' "$export_status" > delivery/api36/instrumentation/evidence-export.exit-code.txt
if [ "$export_status" -eq 0 ] && tar -tf delivery/api36/instrumentation/instrumentation-ui.tar \
    > delivery/api36/instrumentation/evidence-export-tar-list.txt 2> delivery/api36/instrumentation/evidence-export-tar.stderr.txt; then
  tar -xf delivery/api36/instrumentation/instrumentation-ui.tar -C "$export_root" \
    > delivery/api36/instrumentation/evidence-extract.stdout.txt \
    2> delivery/api36/instrumentation/evidence-extract.stderr.txt
  extract_status=$?
else
  extract_status=1
fi
printf '%s\n' "$extract_status" > delivery/api36/instrumentation/evidence-extract.exit-code.txt
set -e

set +e
python3 scripts/ci/verify-f1-evidence.py \
  --root "$export_root" \
  --archive delivery/api36/instrumentation/instrumentation-ui.tar \
  --export-exit-code delivery/api36/instrumentation/evidence-export.exit-code.txt \
  --list-exit-code delivery/api36/instrumentation/evidence-run-as-list.exit-code.txt \
  --extract-exit-code delivery/api36/instrumentation/evidence-extract.exit-code.txt \
  --source-sha "$GITHUB_SHA" \
  --output delivery/api36/instrumentation/evidence-integrity.json \
  --summary delivery/api36/instrumentation/evidence-integrity.md
evidence_status=$?
set -e
printf '%s\n' "$evidence_status" > delivery/api36/instrumentation/evidence-integrity.exit-code.txt

adb logcat -d -v threadtime > delivery/api36/device/logcat.txt || true
if [ -d app/build/outputs/androidTest-results ]; then cp -R app/build/outputs/androidTest-results delivery/api36/instrumentation/; fi
if [ -d app/build/reports/androidTests ]; then cp -R app/build/reports/androidTests delivery/api36/instrumentation/; fi
printf '%s\n' "$gradle_status" > delivery/api36/gradle-exit-code.txt
find delivery/api36 -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 -r sha256sum > delivery/api36/SHA256SUMS
exit "$gradle_status"
