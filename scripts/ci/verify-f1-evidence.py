#!/usr/bin/env python3
"""Validate test APK private-cache evidence after run-as export."""

import argparse
import hashlib
import json
import struct
import tarfile
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath


EXPECTED_CHECKPOINTS = {
    "picker-cancel-screen",
    "picker-cancel-returned-home",
    "picker-cancel-kept-existing-photo",
    "photo-picker-selection-screen",
    "photo-picker-jpeg-loaded",
    "photo-picker-png-replaced-jpeg",
    "camera-permission-allow",
    "system-camera-allow",
    "camera-permission-before-denial",
    "system-camera-deny",
    "camera-permission-denied-gallery-available",
    "camera-preview",
    "camera-captured-preview",
    "camera-second-capture-replaced-first",
    "camera-permission-settings-guidance",
    "camera-app-settings",
    "camera-returned-from-settings-ready",
    "camera-startup-failure-gallery-recovery",
    "exif-eight-orientation-pixel-report",
    "activity-recreated-photo-ready",
    "home-screen-background",
    "system-recent-apps",
    "application-resumed-photo-ready",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def safe_path(root: Path, relative: str) -> Path:
    candidate = PurePosixPath(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        raise ValueError(f"unsafe evidence path: {relative}")
    path = root.joinpath(*candidate.parts)
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f"evidence path escapes export root: {relative}")
    return path


def validate_metadata(root: Path, metadata: dict, kind: str) -> tuple[bool, dict]:
    if not isinstance(metadata, dict):
        metadata = {}
    relative = metadata.get("path")
    result = {
        "kind": kind,
        "path": relative,
        "device_status": metadata.get("status"),
        "device_size_bytes": metadata.get("size_bytes"),
        "device_sha256": metadata.get("sha256"),
        "host_size_bytes": None,
        "host_sha256": None,
        "valid": False,
        "error": None,
    }
    try:
        if metadata.get("status") != "PASS":
            raise ValueError("device did not record PASS")
        if not isinstance(relative, str) or not relative:
            raise ValueError("manifest path is missing")
        path = safe_path(root, relative)
        if not path.is_file() or path.stat().st_size <= 0:
            raise ValueError("exported file is missing or empty")
        result["host_size_bytes"] = path.stat().st_size
        result["host_sha256"] = sha256(path)
        if result["host_size_bytes"] != metadata.get("size_bytes"):
            raise ValueError("host/device byte size mismatch")
        if result["host_sha256"] != metadata.get("sha256"):
            raise ValueError("host/device SHA256 mismatch")
        if kind == "screenshot":
            data = path.read_bytes()
            if data[:8] != bytes((137, 80, 78, 71, 13, 10, 26, 10)):
                raise ValueError("invalid PNG signature")
            if data[12:16] != b"IHDR" or len(data) < 24:
                raise ValueError("PNG IHDR is missing")
            width, height = struct.unpack(">II", data[16:24])
            if width <= 0 or height <= 0:
                raise ValueError("PNG dimensions are invalid")
            result["width"] = width
            result["height"] = height
        elif kind == "hierarchy":
            ET.parse(path)
        result["valid"] = True
    except (OSError, ValueError, ET.ParseError) as error:
        result["error"] = str(error)
    return result["valid"], result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--summary", required=True, type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--export-exit-code", type=Path)
    parser.add_argument("--list-exit-code", type=Path)
    parser.add_argument("--extract-exit-code", type=Path)
    parser.add_argument("--source-sha", default=None)
    args = parser.parse_args()

    root = args.root
    failures: list[str] = []
    evidence_files: list[dict] = []
    checkpoints: list[dict] = []
    missing_checkpoints = sorted(EXPECTED_CHECKPOINTS)
    manifest_checkpoints = []
    manifest_auxiliary = {}
    manifest_failures = []
    duplicates = []
    duplicate_paths = []
    manifest_path = root / "evidence-manifest.json"
    manifest = {}
    if not manifest_path.is_file():
        failures.append("instrumentation evidence-manifest.json was not exported")
    else:
        try:
            manifest = json.loads(manifest_path.read_text())
        except (OSError, json.JSONDecodeError) as error:
            failures.append(f"evidence manifest is invalid: {error}")
    if manifest and not isinstance(manifest, dict):
        failures.append("evidence manifest root must be an object")
        manifest = {}

    if manifest:
        if manifest.get("schema_version") != 1:
            failures.append("unsupported evidence manifest schema")
        if args.source_sha and manifest.get("source_sha") != args.source_sha:
            failures.append("evidence manifest source SHA does not match workflow SHA")
        manifest_checkpoints = manifest.get("checkpoints", [])
        if not isinstance(manifest_checkpoints, list):
            failures.append("evidence manifest checkpoints must be an array")
            manifest_checkpoints = []
        found_names = {item.get("checkpoint") for item in manifest_checkpoints
                       if isinstance(item, dict) and isinstance(item.get("checkpoint"), str)}
        missing_checkpoints = sorted(EXPECTED_CHECKPOINTS - found_names)
        if missing_checkpoints:
            failures.append("missing evidence checkpoints: " + ", ".join(missing_checkpoints))
        seen_checkpoint_names = []
        seen_checkpoint_paths = []
        for item in manifest_checkpoints:
            if not isinstance(item, dict):
                continue
            name = item.get("checkpoint")
            if isinstance(name, str) and name in EXPECTED_CHECKPOINTS:
                seen_checkpoint_names.append(name)
                for kind in ("screenshot", "hierarchy"):
                    path = item.get(kind, {}).get("path") if isinstance(item.get(kind), dict) else None
                    if path:
                        seen_checkpoint_paths.append(path)
        duplicates = sorted({name for name in seen_checkpoint_names if seen_checkpoint_names.count(name) > 1})
        if duplicates:
            failures.append("duplicate evidence checkpoint records: " + ", ".join(duplicates))
        duplicate_paths = sorted({path for path in seen_checkpoint_paths if seen_checkpoint_paths.count(path) > 1})
        if duplicate_paths:
            failures.append("evidence checkpoint files were reused across captures: " + ", ".join(duplicate_paths))

        for item in manifest_checkpoints:
            if not isinstance(item, dict):
                failures.append("evidence manifest contains a malformed checkpoint record")
                continue
            checkpoint = item.get("checkpoint", "<unnamed>")
            for key in ("screenshot", "hierarchy"):
                valid, record = validate_metadata(root, item.get(key, {}), key)
                record["checkpoint"] = checkpoint
                evidence_files.append(record)
                if not valid:
                    failures.append(f"{checkpoint} {key}: {record['error']}")
            checkpoints.append({
                "checkpoint": checkpoint,
                "screenshot_status": item.get("screenshot", {}).get("status"),
                "hierarchy_status": item.get("hierarchy", {}).get("status"),
                "error": item.get("error"),
            })

        manifest_auxiliary = manifest.get("auxiliary_files", {})
        if not isinstance(manifest_auxiliary, dict):
            failures.append("evidence manifest auxiliary_files must be an object")
            manifest_auxiliary = {}
        for relative, metadata in manifest_auxiliary.items():
            valid, record = validate_metadata(root, {**metadata, "path": relative}, "auxiliary")
            evidence_files.append(record)
            if not valid:
                failures.append(f"auxiliary {relative}: {record['error']}")

        manifest_failures = manifest.get("failures", [])
        if not isinstance(manifest_failures, list):
            failures.append("evidence manifest failures must be an array")
            manifest_failures = []
        for failure in manifest_failures:
            if isinstance(failure, dict):
                failures.append(f"device evidence failure {failure.get('stage')}: {failure.get('error')}")
            else:
                failures.append(f"malformed device evidence failure record: {failure!r}")

    archive_sha = None
    archive_bytes = None
    archive_valid = False
    if args.archive and args.archive.is_file():
        archive_bytes = args.archive.stat().st_size
        archive_sha = sha256(args.archive)
        try:
            with tarfile.open(args.archive, "r:") as archive:
                for member in archive.getmembers():
                    path = PurePosixPath(member.name)
                    if path.is_absolute() or ".." in path.parts:
                        raise ValueError(f"unsafe tar member: {member.name}")
            archive_valid = archive_bytes > 0
        except (OSError, tarfile.TarError, ValueError) as error:
            failures.append(f"evidence export archive is invalid: {error}")
    else:
        failures.append("evidence export archive is missing")

    export_exit = None
    if args.export_exit_code and args.export_exit_code.is_file():
        export_exit = args.export_exit_code.read_text().strip()
    if export_exit != "0":
        failures.append(f"run-as ADB evidence export exit code is {export_exit or 'NOT RECORDED'}")
    list_exit = args.list_exit_code.read_text().strip() if args.list_exit_code and args.list_exit_code.is_file() else None
    if list_exit != "0":
        failures.append(f"run-as evidence directory listing exit code is {list_exit or 'NOT RECORDED'}")
    extract_exit = args.extract_exit_code.read_text().strip() if args.extract_exit_code and args.extract_exit_code.is_file() else None
    if extract_exit != "0":
        failures.append(f"Host archive extraction exit code is {extract_exit or 'NOT RECORDED'}")

    tree_files = sorted(path for path in root.rglob("*") if path.is_file()) if root.exists() else []
    tree_hashes = [
        {"path": path.relative_to(root).as_posix(), "size_bytes": path.stat().st_size, "sha256": sha256(path)}
        for path in tree_files
    ]
    def written_record(metadata) -> bool:
        return (isinstance(metadata, dict) and metadata.get("status") == "PASS" and
                isinstance(metadata.get("size_bytes"), int) and metadata.get("size_bytes", 0) > 0 and
                isinstance(metadata.get("sha256"), str) and bool(metadata.get("sha256")))

    all_device_written = (bool(checkpoints) and
        all(isinstance(item, dict) and all(written_record(item.get(key)) for key in ("screenshot", "hierarchy"))
            for item in manifest_checkpoints) and
        all(written_record(item) for item in manifest_auxiliary.values()) and
        not manifest_failures and not missing_checkpoints and not duplicates and not duplicate_paths)
    device_read_valid = all_device_written and all(item["valid"] for item in evidence_files)
    all_valid = not failures and archive_valid and bool(checkpoints) and all_device_written and device_read_valid
    report = {
        "evidence_write": "PASS" if all_device_written else "FAIL",
        "evidence_device_read": "PASS" if device_read_valid else "FAIL",
        "evidence_export": "PASS" if archive_valid and export_exit == "0" else "FAIL",
        "evidence_integrity": "PASS" if all_valid else "FAIL",
        "source_sha": manifest.get("source_sha"),
        "test_package": manifest.get("test_package"),
        "checkpoint_count": len(checkpoints),
        "expected_checkpoint_count": len(EXPECTED_CHECKPOINTS),
        "missing_checkpoints": missing_checkpoints,
        "screenshot_count": sum(item["kind"] == "screenshot" and item["valid"] for item in evidence_files),
        "hierarchy_count": sum(item["kind"] == "hierarchy" and item["valid"] for item in evidence_files),
        "exported_file_count": len(tree_hashes),
        "exported_total_bytes": sum(item["size_bytes"] for item in tree_hashes),
        "archive_size_bytes": archive_bytes,
        "archive_sha256": archive_sha,
        "export_exit_code": export_exit,
        "run_as_list_exit_code": list_exit,
        "host_extract_exit_code": extract_exit,
        "files": evidence_files,
        "exported_tree": tree_hashes,
        "checkpoints": checkpoints,
        "storage_path_diagnostics": manifest.get("storage_path_diagnostics", []),
        "failures": failures,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n")
    lines = [
        "# F1 API36 Evidence Integrity",
        "",
        f"- Evidence Write: **{report['evidence_write']}**",
        f"- Device Read / validation: **{report['evidence_device_read']}**",
        f"- ADB run-as export: **{report['evidence_export']}** (exit {export_exit})",
        f"- run-as listing / Host extraction exit: {list_exit} / {extract_exit}",
        f"- Host integrity: **{report['evidence_integrity']}**",
        f"- Checkpoints: {len(checkpoints)}/{len(EXPECTED_CHECKPOINTS)} expected names observed",
        f"- Screenshots: {report['screenshot_count']}; Window Hierarchy XML: {report['hierarchy_count']}",
        f"- Exported files: {len(tree_hashes)}, {report['exported_total_bytes']} bytes",
        f"- Evidence archive: {archive_bytes} bytes, SHA256 `{archive_sha}`",
        "",
        "## Checkpoint results",
        "",
        "| Checkpoint | Screenshot | Hierarchy | Error |",
        "|---|---|---|---|",
    ]
    lines += [
        f"| `{item['checkpoint']}` | {item['screenshot_status']} | {item['hierarchy_status']} | {item['error'] or ''} |"
        for item in checkpoints
    ]
    lines += ["", "## Failures", ""]
    lines += [f"- {failure}" for failure in failures] or ["- None"]
    args.summary.parent.mkdir(parents=True, exist_ok=True)
    args.summary.write_text("\n".join(lines) + "\n")
    return 0 if all_valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
