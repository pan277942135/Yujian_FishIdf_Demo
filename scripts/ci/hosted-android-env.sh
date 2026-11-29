#!/usr/bin/env bash
set -uo pipefail

python3 - "$@" <<'PY'
import argparse
import datetime as dt
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


def parse_args():
    parser = argparse.ArgumentParser(description="Capture and validate the hosted Android runner environment.")
    sub = parser.add_subparsers(dest="command", required=True)
    collect = sub.add_parser("collect", help="Capture runner, toolchain, SDK, KVM and emulator manifests.")
    collect.add_argument("--phase", required=True)
    collect.add_argument("--output-dir")
    kvm = sub.add_parser("diagnose-kvm", help="Collect KVM diagnostics without changing host settings.")
    kvm.add_argument("--phase", default="diagnostic")
    kvm.add_argument("--output-dir")
    init = sub.add_parser("initialize-kvm", help="Apply the hosted-runner udev rule and recheck KVM.")
    init.add_argument("--output-dir")
    accel = sub.add_parser("accel-check", help="Run and retain emulator -accel-check output.")
    accel.add_argument("--output-dir")
    pre = sub.add_parser("pre-emulator", help="Capture the prepared AVD and run the acceleration gate.")
    pre.add_argument("--output-dir")
    select = sub.add_parser("select-profile", help="Choose the first available frozen Pixel profile.")
    select.add_argument("--output-dir")
    select.add_argument("--github-output", default=os.environ.get("GITHUB_OUTPUT"))
    install = sub.add_parser("install-sdk", help="Install only the frozen F1 SDK packages from stable.")
    install.add_argument("--output-dir")
    return parser.parse_args()


args = parse_args()
workspace = Path(os.environ.get("GITHUB_WORKSPACE", Path.cwd())).resolve()
output_dir = Path(getattr(args, "output_dir", None) or workspace / "delivery/environment").resolve()
output_dir.mkdir(parents=True, exist_ok=True)


def write_json(name, value):
    path = output_dir / name
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def run(argv, *, name=None, cwd=None, timeout=60, input_text=None, env=None):
    executable = shutil.which(argv[0]) if argv else None
    try:
        result = subprocess.run(
            argv,
            cwd=cwd or workspace,
            env=env,
            input=input_text,
            text=True,
            capture_output=True,
            timeout=timeout,
            check=False,
        )
        record = {
            "name": name or " ".join(argv),
            "command": argv,
            "executable_found": executable is not None or Path(argv[0]).is_file(),
            "exit_code": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        record = {
            "name": name or " ".join(argv),
            "command": argv,
            "executable_found": executable is not None,
            "exit_code": None,
            "stdout": exc.stdout.decode(errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or ""),
            "stderr": exc.stderr.decode(errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or ""),
            "timed_out": True,
        }
    except OSError as exc:
        record = {
            "name": name or " ".join(argv),
            "command": argv,
            "executable_found": executable is not None,
            "exit_code": None,
            "stdout": "",
            "stderr": str(exc),
            "timed_out": False,
        }
    return record


def run_shell(command, *, name=None, input_text=None, timeout=30):
    return run(["bash", "-o", "pipefail", "-c", command], name=name or command,
               input_text=input_text, timeout=timeout)


def sdk_root():
    for value in (os.environ.get("ANDROID_HOME"), os.environ.get("ANDROID_SDK_ROOT")):
        if value:
            return Path(value).expanduser()
    return None


def sdk_tool(name):
    root = sdk_root()
    if root:
        candidates = [
            root / "cmdline-tools/latest/bin" / name,
            root / "tools/bin" / name,
            root / "platform-tools" / name,
            root / "emulator" / name,
        ]
        for candidate in candidates:
            if candidate.is_file():
                return str(candidate)
    return shutil.which(name)


def properties(path):
    output = {}
    for line in read_text(path).splitlines():
        if "=" in line and not line.lstrip().startswith("#"):
            key, value = line.split("=", 1)
            output[key.strip()] = value.strip()
    return output


def runner_manifest(phase):
    os_release = properties("/etc/os-release")
    cpu_info = read_text("/proc/cpuinfo")
    cpu_model = next((m.group(1).strip() for m in re.finditer(r"^model name\s*:\s*(.+)$", cpu_info, re.M)), None)
    if cpu_model is None:
        cpu_model = next((m.group(1).strip() for m in re.finditer(r"^Hardware\s*:\s*(.+)$", cpu_info, re.M)), None)
    mem_match = re.search(r"^MemTotal:\s+(\d+)\s+kB", read_text("/proc/meminfo"), re.M)
    memory_mib = int(mem_match.group(1)) // 1024 if mem_match else None
    disk_path = Path(os.environ.get("GITHUB_WORKSPACE", workspace))
    try:
        disk = shutil.disk_usage(disk_path)
        disk_info = {"total_bytes": disk.total, "used_bytes": disk.used, "free_bytes": disk.free}
    except OSError as exc:
        disk_info = {"error": str(exc)}
    distribution = os_release.get("PRETTY_NAME", "").strip('"') or None
    return {
        "phase": phase,
        "captured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_sha": os.environ.get("GITHUB_SHA"),
        "runner_os": os.environ.get("RUNNER_OS"),
        "runner_arch": os.environ.get("RUNNER_ARCH"),
        "image_os": os.environ.get("ImageOS"),
        "image_version": os.environ.get("ImageVersion"),
        "ubuntu_version": distribution,
        "kernel": platform.release(),
        "cpu_count": os.cpu_count(),
        "memory_total": f"{memory_mib} MiB" if memory_mib is not None else None,
        "disk_available": disk_info.get("free_bytes"),
        "runner": {
            "name": os.environ.get("RUNNER_NAME"),
            "os": os.environ.get("RUNNER_OS"),
            "architecture": os.environ.get("RUNNER_ARCH"),
            "image_os": os.environ.get("ImageOS"),
            "image_version": os.environ.get("ImageVersion"),
        },
        "actual": {
            "distribution": distribution,
            "distribution_id": os_release.get("ID"),
            "distribution_version": os_release.get("VERSION_ID"),
            "kernel": platform.release(),
            "machine": platform.machine(),
            "cpu_model": cpu_model,
            "logical_cpu_count": os.cpu_count(),
            "memory_mib": memory_mib,
            "workspace_disk": disk_info,
            "nproc": run(["nproc"], name="nproc"),
            "free_h": run(["free", "-h"], name="free -h"),
            "df_h": run(["df", "-h", str(disk_path)], name="df -h workspace"),
            "workspace_filesystem": run(["df", "-T", str(disk_path)], name="df -T workspace"),
            "visible_block_devices": run(["lsblk", "-d", "-o", "NAME,ROTA,TYPE,SIZE"], name="lsblk disk type and rotational flag"),
            "identity": run(["id"], name="id"),
            "groups": run(["groups"], name="groups"),
        },
        "expected": {
            "runner": "ubuntu-24.04",
            "architecture": "x86_64",
            "logical_cpu_count": 4,
            "memory_mib": 16384,
            "workspace_disk_capacity_mib": 14336,
        },
    }


def source_versions():
    build = read_text(workspace / "build.gradle.kts")
    app = read_text(workspace / "app/build.gradle.kts")
    wrapper = read_text(workspace / "gradle/wrapper/gradle-wrapper.properties")
    gradle_url = re.search(r"distributionUrl=.*gradle-([^/-]+)-bin\.zip", wrapper)
    agp = re.search(r'com\.android\.application"\) version "([^"]+)', build)
    kotlin = re.search(r'org\.jetbrains\.kotlin\.plugin\.compose"\) version "([^"]+)', build)
    compile_sdk = re.search(r"release\((\d+)\)\s*\{\s*minorApiLevel\s*=\s*(\d+)", app)
    return {
        "gradle": gradle_url.group(1) if gradle_url else None,
        "agp": agp.group(1) if agp else None,
        "kotlin_compose_plugin": kotlin.group(1) if kotlin else None,
        "compile_sdk": f"{compile_sdk.group(1)}.{compile_sdk.group(2)}" if compile_sdk else None,
        "target_sdk": int(m.group(1)) if (m := re.search(r"targetSdk\s*=\s*(\d+)", app)) else None,
        "min_sdk": int(m.group(1)) if (m := re.search(r"minSdk\s*=\s*(\d+)", app)) else None,
    }


def toolchain_manifest(phase):
    java_home = os.environ.get("JAVA_HOME")
    java_cmd = str(Path(java_home) / "bin/java") if java_home else (shutil.which("java") or "java")
    javac_cmd = str(Path(java_home) / "bin/javac") if java_home else (shutil.which("javac") or "javac")
    gradlew = workspace / "gradlew"
    gradle_result = run([str(gradlew), "--version"], name="Gradle Wrapper --version", timeout=300) if gradlew.is_file() else None
    java_result = run([java_cmd, "-version"], name="java -version")
    java_properties = run([java_cmd, "-XshowSettings:properties", "-version"],
                          name="java properties -version", timeout=30)
    javac_result = run([javac_cmd, "-version"], name="javac -version")
    java_text = java_result.get("stderr", "") + java_result.get("stdout", "")
    java_version = re.search(r'(?:openjdk|java) version "([^"]+)"', java_text, re.I)
    java_property_text = java_properties.get("stderr", "") + java_properties.get("stdout", "")
    java_vendor = re.search(r"^\s*java.vendor\s*=\s*(.+)$", java_property_text, re.M)
    java_property_version = re.search(r"^\s*java.version\s*=\s*(.+)$", java_property_text, re.M)
    gradle_text = (gradle_result or {}).get("stdout", "")
    gradle_actual = re.search(r"^Gradle ([^\s]+)", gradle_text, re.M)
    return {
        "phase": phase,
        "captured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "source_sha": os.environ.get("GITHUB_SHA"),
        "expected": {"jdk": "21", **source_versions()},
        "java_home": java_home,
        "java_vendor": java_vendor.group(1).strip() if java_vendor else None,
        "java_version": java_property_version.group(1).strip() if java_property_version else (java_version.group(1) if java_version else None),
        "java": java_result,
        "java_properties": java_properties,
        "javac": javac_result,
        "gradle_actual_version": gradle_actual.group(1) if gradle_actual else None,
        "gradle_wrapper": gradle_result,
    }


def sdk_manifest(phase):
    root = sdk_root()
    packages = {
        "platform_api_36": "platforms/android-36/source.properties",
        "compile_platform_api_36_1": "platforms/android-36.1/source.properties",
        "build_tools_36_0_0": "build-tools/36.0.0/source.properties",
        "platform_tools": "platform-tools/source.properties",
        "emulator": "emulator/source.properties",
        "google_apis_api_36_x86_64": "system-images/android-36/google_apis/x86_64/source.properties",
        "command_line_tools_latest": "cmdline-tools/latest/source.properties",
    }
    installed = {}
    if root:
        for key, relative in packages.items():
            path = root / relative
            installed[key] = {"path": str(path), "properties": properties(path) if path.is_file() else None,
                              "exists": path.is_file()}
    manager = sdk_tool("sdkmanager")
    sdk_env = os.environ.copy()
    sdk_env.setdefault("ANDROID_USER_HOME", str(Path(os.environ.get("HOME", workspace)) / ".android"))
    list_result = run([manager, "--sdk_root=" + str(root), "--list_installed"], name="sdkmanager --list_installed",
                      timeout=180, env=sdk_env) if manager and root else None
    manager_version = run([manager, "--version"], name="sdkmanager --version", timeout=60,
                          env=sdk_env) if manager else None
    adb = sdk_tool("adb")
    adb_version = run([adb, "version"], name="adb version", timeout=30) if adb else None
    emulator_binary = root / "emulator/emulator" if root else None
    emulator_binary_sha256 = None
    if emulator_binary and emulator_binary.is_file():
        hasher = hashlib.sha256()
        with emulator_binary.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                hasher.update(block)
        emulator_binary_sha256 = hasher.hexdigest()
    if list_result:
        raw = list_result.get("stdout", "") + list_result.get("stderr", "")
        (output_dir / "sdkmanager-list-installed.txt").write_text(raw, encoding="utf-8")
    previous_path = output_dir / "sdk-manifest.json"
    previous = {}
    if previous_path.is_file():
        try:
            previous = json.loads(previous_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            previous = {}
    def revision_signature(key, props):
        fields = ["Pkg.Revision"]
        if key in ("platform_api_36", "compile_platform_api_36_1"):
            fields.extend(["AndroidVersion.ApiLevel", "AndroidVersion.ExtensionLevel"])
        elif key == "emulator":
            fields.append("Pkg.BuildId")
        signature = {field: props[field] for field in fields if field in props}
        return signature or None
    revision_changes = []
    baseline_packages = previous.get("packages", {})
    for key, current in installed.items():
        old_properties = (baseline_packages.get(key, {}).get("properties") or {})
        new_properties = current.get("properties") or {}
        old_revision = revision_signature(key, old_properties)
        new_revision = revision_signature(key, new_properties)
        if old_revision != new_revision:
            revision_changes.append({"package": key, "properties": sorted(set(old_revision or {}) | set(new_revision or {})),
                                     "change": "ADDED" if old_revision is None else ("REMOVED" if new_revision is None else "REVISION_CHANGED"),
                                     "previous_phase": previous.get("phase"),
                                     "previous_revision": old_revision, "actual_revision": new_revision})
    drift_check = {
        "baseline_phase": previous.get("phase"),
        "status": ("NO_PRIOR_CAPTURE" if not previous else
                   "PACKAGE_SET_OR_REVISION_CHANGED" if revision_changes else "UNCHANGED_FROM_PRIOR_CAPTURE"),
        "changes": revision_changes,
        "scope": "compares package revisions to the previous SDK manifest in this job; rolling revisions are also recorded for cross-run review",
    }
    def actual_revision(key):
        props = installed.get(key, {}).get("properties") or {}
        return revision_signature(key, props)
    return {
        "phase": phase,
        "captured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "sdk_root": str(root) if root else None,
        "channel": "stable (channel 0)",
        "sdkmanager": manager,
        "sdkmanager_version": manager_version,
        "sdkmanager_list_installed": list_result,
        "adb": adb,
        "adb_version": adb_version,
        "emulator_binary_sha256": emulator_binary_sha256,
        "packages": installed,
        "actual_revisions": {key: actual_revision(key) for key in installed},
        "revision_drift_check": drift_check,
        "installation_policy": "Install explicit package IDs only; do not run sdkmanager --update.",
        "pinned": {
            "platforms/android-36": "API 36",
            "platforms/android-36.1": "API 36 extension 1 for compileSdk",
            "build-tools/36.0.0": "36.0.0",
            "system-images/android-36;google_apis;x86_64": "package ID frozen; installed revision recorded above",
            "platform-tools": "package ID frozen; installed revision recorded above",
            "emulator": "build 16970787 (37.3.10), installed by pinned emulator action",
            "cmdline-tools/latest": "stable latest channel; actual revision recorded above",
        },
    }


def avd_manifest(phase):
    root = sdk_root()
    emulator = str(root / "emulator/emulator") if root else (shutil.which("emulator") or "emulator")
    avd_home = Path(os.environ.get("ANDROID_AVD_HOME", Path(os.environ.get("HOME", workspace)) / ".android/avd"))
    avd_name = os.environ.get("F1_AVD_NAME", "f1-api36")
    config_path = avd_home / (avd_name + ".avd/config.ini")
    config = properties(config_path) if config_path.is_file() else {}
    avdmanager = sdk_tool("avdmanager")
    devices = run([avdmanager, "list", "device", "--compact"], name="avdmanager list device --compact", timeout=60) if avdmanager else None
    adb = sdk_tool("adb")
    adb_devices = run([adb, "devices", "-l"], name="adb devices -l", timeout=20) if adb else None
    emulator_processes = run_shell("ps -eo pid=,comm=,args= | awk '$2 == \"emulator\" || $2 ~ /^qemu-system/ { print }'",
                                   name="emulator process arguments")
    device = {}
    if adb:
        for key, prop in {
            "api_level": "ro.build.version.sdk",
            "abi": "ro.product.cpu.abi",
            "model": "ro.product.model",
            "android_release": "ro.build.version.release",
            "build_fingerprint": "ro.build.fingerprint",
            "boot_completed": "sys.boot_completed",
        }.items():
            device[key] = run([adb, "shell", "getprop", prop], name="adb getprop " + prop, timeout=20)
    emu_version = run([emulator, "-version"], name="emulator -version", timeout=30) if Path(emulator).is_file() else None
    return {
        "phase": phase,
        "captured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "action_release": "reactivecircus/android-emulator-runner v2.37.0",
        "action_commit": "e89f39f1abbbd05b1113a29cf4db69e7540cae5a",
        "requested": {
            "api": 36,
            "target": "google_apis",
            "abi": "x86_64",
            "system_image": "system-images;android-36;google_apis;x86_64",
            "profile_id": os.environ.get("F1_AVD_PROFILE"),
            "avd_name": avd_name,
            "cores": 4,
            "ram": "4096M",
            "heap": "512M",
            "back_camera": "emulated",
            "emulator_build": "16970787",
            "gpu": "swiftshader_indirect (GPU rendering mode; KVM remains enabled)",
            "emulator_options": os.environ.get("F1_EMULATOR_OPTIONS",
                "-no-window -gpu swiftshader_indirect -no-snapshot -noaudio -no-boot-anim -camera-back emulated"),
        },
        "actual": {
            "avd_home": str(avd_home),
            "avd_config_path": str(config_path),
            "avd_config_exists": config_path.is_file(),
            "avd_config": config,
            "avdmanager_devices": devices,
            "emulator_version": emu_version,
            "emulator_processes": emulator_processes,
            "adb_devices": adb_devices,
            "device_properties": device if phase in ("post-boot", "api36-final") else {},
        },
    }


def command_check(key, command):
    return run_shell(command, name=key)


def kvm_probe():
    checks = {
        "identity": run(["id"], name="id"),
        "groups": run(["groups"], name="groups"),
        "kvm_group": run(["getent", "group", "kvm"], name="getent group kvm"),
        "device_ls": run(["ls", "-l", "/dev/kvm"], name="ls -l /dev/kvm"),
        "device_stat": run(["stat", "/dev/kvm"], name="stat /dev/kvm"),
        "exists": command_check("test -e /dev/kvm", "test -e /dev/kvm"),
        "is_character_device": command_check("test -c /dev/kvm", "test -c /dev/kvm"),
        "readable": command_check("test -r /dev/kvm", "test -r /dev/kvm"),
        "writable": command_check("test -w /dev/kvm", "test -w /dev/kvm"),
        "cpu_virtualization_flags": command_check("grep -m 1 -E '(^| )(vmx|svm)( |$)' /proc/cpuinfo", "CPU virtualization flags"),
        "loaded_kvm_modules": command_check("lsmod | grep -E '^kvm(_intel|_amd)?[[:space:]]'", "loaded KVM modules"),
        "kernel": run(["uname", "-a"], name="uname -a"),
    }
    required = ("exists", "is_character_device", "readable", "writable")
    if any(not checks[name].get("executable_found") for name in required):
        classification = "KVM_DIAGNOSTIC_INCOMPLETE"
    elif checks["exists"]["exit_code"] != 0:
        classification = "KVM_DEVICE_MISSING"
    elif checks["is_character_device"]["exit_code"] != 0:
        classification = "KVM_NOT_CHARACTER_DEVICE"
    elif checks["readable"]["exit_code"] != 0 or checks["writable"]["exit_code"] != 0:
        classification = "KVM_PERMISSION_DENIED"
    else:
        classification = "KVM_DEVICE_ACCESSIBLE"
    return {"classification": classification, "access_pass": classification == "KVM_DEVICE_ACCESSIBLE", "checks": checks}


def write_kvm(document):
    write_json("kvm-diagnostic.json", document)
    lines = ["# KVM Diagnostics", "", f"- Classification: `{document.get('classification')}`",
             f"- Environment classification: `{document.get('environment_classification', 'NOT RUN')}`",
             f"- Access gate: `{document.get('access_pass')}`", ""]
    for phase in ("before", "after"):
        if phase not in document:
            continue
        lines.extend([f"## {phase}", ""])
        for name, value in document[phase].get("checks", {}).items():
            lines.append(f"- {name}: exit `{value.get('exit_code')}`, executable `{value.get('executable_found')}`")
        lines.append("")
    for item in document.get("initialization_commands", []):
        lines.extend([f"## Initialization: {item['name']}", "", f"- Exit: `{item.get('exit_code')}`", "```text", item.get("stdout", ""), item.get("stderr", ""), "```", ""])
    accel = document.get("emulator_accel_check")
    if accel:
        lines.extend(["## Emulator acceleration", "", f"- Classification: `{accel.get('classification')}`",
                      f"- Exit: `{accel.get('exit_code')}`", "```text",
                      accel.get("stdout", ""), accel.get("stderr", ""), "```", ""])
    (output_dir / "kvm-diagnostic.md").write_text("\n".join(lines), encoding="utf-8")


def update_sums():
    evidence_root = output_dir.parent if output_dir.name == "environment" and output_dir.parent.name == "delivery" else output_dir
    lines = []
    for path in sorted(evidence_root.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS":
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            lines.append(f"{digest}  {path.relative_to(evidence_root).as_posix()}")
    (output_dir / "SHA256SUMS").write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def summary():
    runner = json.loads((output_dir / "runner-manifest.json").read_text()) if (output_dir / "runner-manifest.json").exists() else {}
    toolchain = json.loads((output_dir / "toolchain-manifest.json").read_text()) if (output_dir / "toolchain-manifest.json").exists() else {}
    sdk = json.loads((output_dir / "sdk-manifest.json").read_text()) if (output_dir / "sdk-manifest.json").exists() else {}
    kvm = json.loads((output_dir / "kvm-diagnostic.json").read_text()) if (output_dir / "kvm-diagnostic.json").exists() else {}
    emulator = json.loads((output_dir / "emulator-manifest.json").read_text()) if (output_dir / "emulator-manifest.json").exists() else {}
    accel = json.loads((output_dir / "emulator-accel-check.json").read_text()) if (output_dir / "emulator-accel-check.json").exists() else {}
    emulator_validation = json.loads((output_dir / "emulator-validation.json").read_text()) if (output_dir / "emulator-validation.json").exists() else {}
    actual = runner.get("actual", {})
    expected = runner.get("expected", {})
    tool_versions = toolchain.get("expected", {})
    revisions = sdk.get("actual_revisions", {})
    revision_check = sdk.get("revision_drift_check", {})
    device_properties = emulator.get("actual", {}).get("device_properties", {})
    def device_value(key):
        result = device_properties.get(key, {})
        return result.get("stdout", "").strip() if result.get("exit_code") == 0 else "NOT RUN"
    lines = [
        "# Hosted Android Environment Summary", "",
        f"- Source SHA: `{os.environ.get('GITHUB_SHA', 'local-unverified')}`",
        f"- Runner: `{runner.get('runner', {}).get('os')}` / `{actual.get('distribution')}` ({actual.get('distribution_version')})",
        f"- Architecture / CPU / RAM: `{actual.get('machine')}` / {actual.get('logical_cpu_count')} logical cores / {actual.get('memory_mib')} MiB",
        f"- Runner architecture env / nproc / free -h: `{runner.get('runner_arch')}` / `{actual.get('nproc', {}).get('stdout', 'NOT RUN').strip()}` / `{actual.get('free_h', {}).get('exit_code', 'NOT RUN')}`",
        f"- Workspace disk: `{actual.get('workspace_disk')}`",
        f"- Expected runner profile: `{expected.get('runner')}`, {expected.get('logical_cpu_count')} cores, {expected.get('memory_mib')} MiB RAM, {expected.get('workspace_disk_capacity_mib')} MiB disk reference",
        f"- Toolchain contract: JDK 21 (actual `{toolchain.get('java_vendor')}` `{toolchain.get('java_version')}`), Gradle expected `{tool_versions.get('gradle')}` / actual `{toolchain.get('gradle_actual_version')}`, AGP {tool_versions.get('agp')}, Kotlin Compose {tool_versions.get('kotlin_compose_plugin')}, compile SDK {tool_versions.get('compile_sdk')}",
        f"- SDK channel: `{sdk.get('channel')}`; actual package revisions `{json.dumps(revisions, sort_keys=True)}`",
        f"- SDK revision delta from prior capture: `{revision_check.get('status', 'NOT RUN')}`; changes `{json.dumps(revision_check.get('changes', []), sort_keys=True)}`",
        f"- KVM: `{kvm.get('classification', 'NOT RUN')}`",
        f"- Emulator accel-check: `{accel.get('classification', 'NOT RUN')}` (exit `{accel.get('exit_code', 'NOT RUN')}`)",
        f"- Emulator profile validation: `{emulator_validation.get('classification', 'NOT RUN')}`",
        f"- Requested emulator API / image / ABI: `36` / `google_apis` / `x86_64`; profile `{emulator.get('requested', {}).get('profile_id', 'NOT SELECTED')}`",
        f"- Actual device API / ABI / model: `{device_value('api_level')}` / `{device_value('abi')}` / `{device_value('model')}`",
        f"- Instrumentation: see `delivery/api36/api36-test-report.md` when the API36 job ran.",
        "",
        "Every captured command retains its individual exit code in the JSON manifests. `NOT RUN` is not a passing result.",
        "",
    ]
    (output_dir / "environment-summary.md").write_text("\n".join(lines), encoding="utf-8")


def emulator_validation():
    sdk = json.loads((output_dir / "sdk-manifest.json").read_text()) if (output_dir / "sdk-manifest.json").exists() else {}
    emulator = json.loads((output_dir / "emulator-manifest.json").read_text()) if (output_dir / "emulator-manifest.json").exists() else {}
    selection = json.loads((output_dir / "emulator-profile-selection.json").read_text()) if (output_dir / "emulator-profile-selection.json").exists() else {}
    packages = sdk.get("packages", {})
    emulator_properties = (packages.get("emulator", {}).get("properties") or {})
    config = emulator.get("actual", {}).get("avd_config", {})
    requested = emulator.get("requested", {})
    expected_profile = selection.get("selected_profile_id")
    actual_profile = requested.get("profile_id")
    image = config.get("image.sysdir.1", "")
    checks = {
        "emulator_build": {"expected": "16970787", "actual": emulator_properties.get("Pkg.BuildId"), "pass": emulator_properties.get("Pkg.BuildId") == "16970787"},
        "profile_id": {"expected": expected_profile, "actual": actual_profile, "pass": bool(expected_profile) and actual_profile == expected_profile},
        "cpu_cores": {"expected": "4", "actual": config.get("hw.cpu.ncore"), "pass": config.get("hw.cpu.ncore") == "4"},
        "ram_size": {"expected": "4096M", "actual": config.get("hw.ramSize"), "pass": config.get("hw.ramSize") == "4096M"},
        "heap_size": {"expected": "512M", "actual": config.get("hw.heapSize"), "pass": config.get("hw.heapSize") == "512M"},
        "system_image": {"expected": "android-36/google_apis/x86_64", "actual": image, "pass": "android-36/google_apis/x86_64" in image},
        "emulated_back_camera": {"expected": "-camera-back emulated", "actual": requested.get("back_camera"), "pass": requested.get("back_camera") == "emulated"},
    }
    passed = all(value["pass"] for value in checks.values())
    return {
        "classification": "EMULATOR_PROFILE_VALIDATED" if passed else "EMULATOR_PROFILE_MISMATCH",
        "passed": passed,
        "checks": checks,
        "avd_config_path": emulator.get("actual", {}).get("avd_config_path"),
        "expected_api_level": 36,
        "expected_abi": "x86_64",
    }


def collect(phase):
    write_json("runner-manifest.json", runner_manifest(phase))
    write_json("toolchain-manifest.json", toolchain_manifest(phase))
    write_json("sdk-manifest.json", sdk_manifest(phase))
    emulator_snapshot = avd_manifest(phase)
    if phase == "api36-final" and (output_dir / "emulator-manifest.json").is_file():
        write_json("emulator-final-manifest.json", emulator_snapshot)
    else:
        write_json("emulator-manifest.json", emulator_snapshot)
    if phase in ("post-avd-pre-emulator", "post-boot", "api36-final"):
        write_json("emulator-validation.json", emulator_validation())
    summary()
    update_sums()


def install_sdk():
    root = sdk_root()
    manager = sdk_tool("sdkmanager")
    if not root or not manager:
        write_json("sdk-install.json", {"classification": "SDK_MANAGER_UNAVAILABLE", "sdk_root": str(root) if root else None, "sdkmanager": manager})
        print("sdkmanager or ANDROID_HOME is unavailable", file=sys.stderr)
        return 1
    env = os.environ.copy()
    env.setdefault("ANDROID_USER_HOME", str(Path(os.environ.get("HOME", workspace)) / ".android"))
    license_result = run([manager, "--sdk_root=" + str(root), "--licenses"], name="sdkmanager --licenses",
                         timeout=180, input_text="y\n" * 100, env=env)
    packages = [
        "platforms;android-36",
        "platforms;android-36.1",
        "build-tools;36.0.0",
        "platform-tools",
        "cmdline-tools;latest",
        "system-images;android-36;google_apis;x86_64",
    ]
    install_result = run([manager, "--sdk_root=" + str(root), "--channel=0", "--install", *packages],
                         name="sdkmanager stable pinned F1 package install", timeout=900, env=env)
    document = {
        "channel": "stable (channel 0)",
        "packages_requested": packages,
        "sdkmanager_update_used": False,
        "licenses": license_result,
        "install": install_result,
        "classification": "SDK_INSTALL_PASS" if license_result.get("exit_code") == 0 and install_result.get("exit_code") == 0 else "SDK_INSTALL_FAILED",
    }
    write_json("sdk-install.json", document)
    (output_dir / "sdk-install.log").write_text(
        "=== sdkmanager --licenses ===\n" + license_result.get("stdout", "") + license_result.get("stderr", "") +
        "\n=== sdkmanager stable F1 packages ===\n" + install_result.get("stdout", "") + install_result.get("stderr", ""),
        encoding="utf-8")
    if document["classification"] != "SDK_INSTALL_PASS":
        return 1
    collect("post-sdk-install")
    return 0


def select_profile(output_file):
    tool = sdk_tool("avdmanager")
    if not tool:
        print("avdmanager is unavailable", file=sys.stderr)
        return 1
    result = run([tool, "list", "device", "--compact"], name="avdmanager list device --compact", timeout=90)
    available = [line.strip() for line in result.get("stdout", "").splitlines() if line.strip()]
    if result.get("exit_code") != 0:
        write_json("emulator-profile-selection.json", {"classification": "PROFILE_LIST_FAILED", "command": result})
        return 1
    profile = "pixel_7" if "pixel_7" in available else ("pixel_7_pro" if "pixel_7_pro" in available else None)
    document = {
        "selection_order": ["pixel_7", "pixel_7_pro"],
        "available_device_ids": available,
        "selected_profile_id": profile,
        "command_exit_code": result.get("exit_code"),
        "classification": "PROFILE_SELECTED" if profile else "FROZEN_PROFILE_UNAVAILABLE",
    }
    write_json("emulator-profile-selection.json", document)
    if not profile:
        print("Neither pixel_7 nor pixel_7_pro is present in avdmanager output", file=sys.stderr)
        return 1
    if output_file:
        with open(output_file, "a", encoding="utf-8") as stream:
            stream.write(f"profile={profile}\n")
    print(f"selected AVD profile: {profile}")
    return 0


def accel_check():
    root = sdk_root()
    emulator = str(root / "emulator/emulator") if root else (shutil.which("emulator") or "emulator")
    if not Path(emulator).is_file() and not shutil.which(emulator):
        result = {"name": "emulator -accel-check", "command": [emulator, "-accel-check"], "executable_found": False,
                  "exit_code": 127, "stdout": "", "stderr": "emulator binary is unavailable", "timed_out": False}
    else:
        result = run([emulator, "-accel-check"], name="emulator -accel-check", timeout=60)
    passed = result.get("exit_code") == 0
    document = {
        "command": result["command"],
        "emulator_build_expected": "16970787",
        "exit_code": result.get("exit_code"),
        "passed": passed,
        "classification": "EMULATOR_ACCEL_CHECK_PASSED" if passed else "EMULATOR_ACCEL_CHECK_FAILED",
        "stdout": result.get("stdout", ""),
        "stderr": result.get("stderr", ""),
    }
    write_json("emulator-accel-check.json", document)
    (output_dir / "emulator-accel-check.log").write_text(result.get("stdout", "") + result.get("stderr", ""), encoding="utf-8")
    kvm_path = output_dir / "kvm-diagnostic.json"
    if kvm_path.is_file():
        try:
            kvm_document = json.loads(kvm_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            kvm_document = {}
        kvm_document["emulator_accel_check"] = document
        if not kvm_document.get("access_pass"):
            kvm_document["environment_classification"] = "INFRA_BLOCKED"
        elif passed:
            kvm_document["environment_classification"] = "HOSTED_ANDROID_ACCEL_READY"
        else:
            kvm_document["environment_classification"] = "EMULATOR_ACCEL_CHECK_FAILED"
        write_kvm(kvm_document)
    if not passed:
        summary()
        update_sums()
        print("EMULATOR_ACCEL_CHECK_FAILED; instrumentation must not start", file=sys.stderr)
        return 1
    return 0


def initialize_kvm():
    before = kvm_probe()
    rule = 'KERNEL=="kvm", GROUP="kvm", MODE="0666", OPTIONS+="static_node=kvm"\n'
    commands = [
        run(["sudo", "tee", "/etc/udev/rules.d/99-kvm4all.rules"], name="install hosted KVM udev rule", input_text=rule),
        run(["sudo", "udevadm", "control", "--reload-rules"], name="sudo udevadm control --reload-rules"),
        run(["sudo", "udevadm", "trigger", "--name-match=kvm"], name="sudo udevadm trigger --name-match=kvm"),
    ]
    after = kvm_probe()
    document = {
        "rule": rule.rstrip("\n"),
        "permission_change": "udev rule only; chmod is not used",
        "before": before,
        "initialization_commands": commands,
        "after": after,
        "classification": after["classification"],
        "access_pass": after["access_pass"],
        "environment_classification": "KVM_ACCESSIBLE_ACCEL_CHECK_PENDING" if after["access_pass"] else "INFRA_BLOCKED",
        "required_gate": "device exists, is a character device, is readable and is writable",
    }
    write_kvm(document)
    summary()
    update_sums()
    if not document["access_pass"]:
        print(document["classification"], file=sys.stderr)
        return 1
    return 0


def main():
    if args.command == "collect":
        collect(args.phase)
        return 0
    if args.command == "diagnose-kvm":
        probe = kvm_probe()
        document = {"phase": args.phase, **probe, "before": probe,
                    "environment_classification": "KVM_ACCESSIBLE_ACCEL_CHECK_PENDING" if probe["access_pass"] else "INFRA_BLOCKED",
                    "required_gate": "exists + character device + readable + writable"}
        write_kvm(document)
        summary()
        update_sums()
        print(document["classification"])
        return 0 if document["access_pass"] else 1
    if args.command == "initialize-kvm":
        return initialize_kvm()
    if args.command == "install-sdk":
        return install_sdk()
    if args.command == "select-profile":
        return select_profile(args.github_output)
    if args.command == "accel-check":
        return accel_check()
    if args.command == "pre-emulator":
        collect("post-avd-pre-emulator")
        acceleration_status = accel_check()
        validation = emulator_validation()
        write_json("emulator-validation.json", validation)
        summary()
        update_sums()
        if not validation["passed"]:
            print("EMULATOR_PROFILE_MISMATCH; instrumentation must not start", file=sys.stderr)
            return 1
        return acceleration_status
    return 2


sys.exit(main())
PY
