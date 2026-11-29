#!/usr/bin/env python3
"""Validate the P0-02A inventory against the frozen P0-01 source maps."""
from __future__ import annotations
import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
MASTER = ROOT / "design/references/26KF_HighRes_Overview.png"
KEYFRAME_INDEX = ROOT / "design/26kf/maps/26KF_KEYFRAME_INDEX.json"
COMPONENT_MAP = ROOT / "design/26kf/maps/26KF_COMPONENT_MAP.json"
LAYER_MAP = ROOT / "design/26kf/maps/26KF_LAYER_MAP.json"
RESPONSIVE_MAP = ROOT / "design/26kf/maps/26KF_RESPONSIVE_CONSTRAINT_MAP.json"
SVG = ROOT / "design/26kf/maps/26KF_REGION_MAP.svg"
R1_AUDIT = ROOT / "design/26kf/qa/26KF_SVG_COVERAGE_AUDIT_R1.json"
INVENTORY = OUT / "P0_02A_STATIC_ASSET_INVENTORY.json"
CSV_FILE = OUT / "P0_02A_STATIC_ASSET_INVENTORY.csv"
CHECKSUMS = OUT / "P0_02A_SHA256SUMS"
VALID_CLASSES = {
    "STATIC_VECTOR", "NATIVE_COMPOSE", "RASTER_STATIC", "DYNAMIC_SLOT",
    "SOURCE_REUSE_RESERVED", "GEOMETRY_ONLY", "REFERENCE_ONLY", "UNRESOLVED"
}
EXPECTED_SOURCE_SHA = "55fae4da07a9d7880b535d470c71bc7f123e7a608810fe5dfe989055a3060e53"
TASK_ID = "YUJIAN_26KF_STATIC_ASSET_BREAKDOWN_P0_02A_INVENTORY_V1"
errors: list[str] = []
gates: dict[str, bool] = {}

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def load_json(path: Path):
    if not path.is_file():
        errors.append(f"Missing required input: {path.relative_to(ROOT)}")
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"Invalid JSON {path}: {exc}")
        return {}

def fail(message: str) -> None:
    errors.append(message)

master_sha = sha256(MASTER) if MASTER.is_file() else None
ki = load_json(KEYFRAME_INDEX)
cm = load_json(COMPONENT_MAP)
layer = load_json(LAYER_MAP)
responsive = load_json(RESPONSIVE_MAP)
audit = load_json(R1_AUDIT)
inv = load_json(INVENTORY)
svg_root = None
if SVG.is_file():
    try:
        svg_root = ET.parse(SVG).getroot()
    except Exception as exc:
        errors.append(f"Invalid SVG XML {SVG}: {exc}")

# G01: exact source lock.
gates["G01_SOURCE_LOCK"] = master_sha == EXPECTED_SOURCE_SHA == inv.get("source_atlas_sha256")
if not gates["G01_SOURCE_LOCK"]:
    fail(f"G01 source hash mismatch: actual={master_sha}, expected={EXPECTED_SOURCE_SHA}, inventory={inv.get('source_atlas_sha256')}")

# G02: keyframes and their frame/viewport files exist and match the index.
keyframes = ki.get("keyframes", [])
expected_kf_ids = [f"KF{i:02d}" for i in range(1, 27)]
indexed_ids = [x.get("kf_id") for x in keyframes]
kf_files_ok = indexed_ids == expected_kf_ids
for k in keyframes:
    kfid = k.get("kf_id", "")
    kf_files_ok = kf_files_ok and (ROOT / f"design/26kf/keyframes/{kfid}.png").is_file()
    kf_files_ok = kf_files_ok and (ROOT / f"design/26kf/keyframes/viewports/{kfid}_VIEWPORT.png").is_file()
gates["G02_KEYFRAME_COVERAGE"] = kf_files_ok and len(keyframes) == inv.get("keyframe_count") == 26
if not gates["G02_KEYFRAME_COVERAGE"]:
    fail("G02 expected all 26 indexed Keyframes and Viewports in sequence.")

# G03/G04: source definitions and occurrence coverage.
defs = cm.get("components", [])
source_occ = cm.get("occurrences", [])
component_ids = [c.get("component_id") for c in defs]
def_ids_ok = len(defs) == 26 and len(set(component_ids)) == 26
gates["G03_COMPONENT_DEFINITION"] = def_ids_ok and len(inv.get("component_definitions", [])) == len(defs)
if not gates["G03_COMPONENT_DEFINITION"]:
    fail("G03 inventory must classify all unique source component definitions.")
source_keys = [(o.get("kf_id"), o.get("component_id")) for o in source_occ]
inventory_rows = inv.get("occurrence_classification", [])
inventory_keys = [(o.get("kf_id"), o.get("component_id")) for o in inventory_rows]
source_key_set = set(source_keys)
gates["G04_OCCURRENCE_COVERAGE"] = (
    len(source_occ) == 274 and len(source_keys) == len(source_key_set)
    and len(inventory_rows) == len(source_occ)
    and len(inventory_keys) == len(set(inventory_keys))
    and set(inventory_keys) == source_key_set
    and inv.get("component_occurrence_count") == len(source_occ)
)
if not gates["G04_OCCURRENCE_COVERAGE"]:
    fail(f"G04 source occurrences={len(source_occ)}, inventory={len(inventory_rows)}, unique source/inventory keys differ.")

# G05: every occurrence receives one scalar classification and valid family link.
family_by_component = {f.get("component_id"): f for f in inv.get("asset_families", [])}
classification_ok = True
for r in inventory_rows:
    cid = r.get("component_id")
    if r.get("classification") not in VALID_CLASSES:
        classification_ok = False
    if not isinstance(r.get("classification"), str):
        classification_ok = False
    if r.get("asset_family_id") != "FAM_" + str(cid).removeprefix("CMP_"):
        classification_ok = False
    if cid not in family_by_component:
        classification_ok = False
counts = {}
for r in inventory_rows:
    c = r.get("classification")
    counts[c] = counts.get(c, 0) + 1
declared_counts = inv.get("classification_counts", {})
classification_ok = classification_ok and all(declared_counts.get(c, 0) == counts.get(c, 0) for c in VALID_CLASSES)
classification_ok = classification_ok and sum(counts.values()) == len(source_occ)
gates["G05_CLASSIFICATION"] = classification_ok
if not gates["G05_CLASSIFICATION"]:
    fail("G05 each occurrence must have exactly one valid primary classification and matching totals.")

# G06: cross-check the complete three-level bbox and source labels against the frozen maps.
kf_by_id = {k.get("kf_id"): k for k in keyframes}
source_by_key = {(o.get("kf_id"), o.get("component_id")): o for o in source_occ}
traceability_ok = True
required_fields = (
    "kf_id", "source_label", "page_id", "stage_id", "component_id", "state",
    "source_bbox_atlas", "source_bbox_frame", "source_bbox_viewport",
    "evidence_level", "confidence", "classification", "extraction_method",
    "asset_family_id", "variant_id", "proposed_output_path", "runtime_consumer",
    "extraction_status", "reason"
)
for r in inventory_rows:
    k = kf_by_id.get(r.get("kf_id"), {})
    s = source_by_key.get((r.get("kf_id"), r.get("component_id")), {})
    if any(field not in r for field in required_fields):
        traceability_ok = False
    if r.get("source_label") != k.get("source_label") or r.get("page_id") != k.get("page_id") or r.get("stage_id") != k.get("stage_id"):
        traceability_ok = False
    if r.get("state") != s.get("state"):
        traceability_ok = False
    if r.get("source_bbox_atlas") != s.get("bbox_atlas"):
        traceability_ok = False
    if r.get("source_bbox_frame") != s.get("bbox_frame"):
        traceability_ok = False
    if r.get("source_bbox_viewport") != s.get("bbox_viewport"):
        traceability_ok = False
    if s.get("visibility") == "VISIBLE" and any(s.get(k) is None for k in ("bbox_atlas", "bbox_frame", "bbox_viewport")):
        traceability_ok = False
    if r.get("evidence_level") != s.get("evidence_level"):
        traceability_ok = False
gates["G06_COORDINATE_TRACEABILITY"] = traceability_ok
if not gates["G06_COORDINATE_TRACEABILITY"]:
    fail("G06 one or more labels/states/Atlas-Frame-Viewport coordinates differ from the source map.")

# G07: all source-reserved components map to the two locked sources with no extraction path.
orb_ids = {"CMP_AI_ORB_SCENE","CMP_ORB_CORE","CMP_ORB_GLASS_OPTICAL","CMP_ORB_TASK_ENERGY","CMP_PERIMETER_WATERLIGHT"}
fish_ids = {"CMP_FISH_BODY","CMP_FISH_MASK","CMP_GOLD_CONTOUR","CMP_CONTOUR_GLOW"}
reuse_ok = True
defs_by_id = {c.get("component_id"): c for c in defs}
for cid in orb_ids | fish_ids:
    comp = defs_by_id.get(cid, {})
    family = family_by_component.get(cid, {})
    if family.get("primary_classification") != "SOURCE_REUSE_RESERVED" or family.get("proposed_output_path") is not None:
        reuse_ok = False
    expected_repo = "pan277942135/AI-Orb-Demo" if cid in orb_ids else "18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo"
    expected_commit = "620d0e9acf8f9d85184294d15de1e9fb232e4419" if cid in orb_ids else "d838a8a716c221ca01a76fcd7d44d101c7d4b893"
    entries = [x for x in inv.get("source_reuse_reserved", []) if x.get("component_id") == cid]
    if len(entries) != 1 or entries[0].get("repository") != expected_repo or entries[0].get("commit") != expected_commit:
        reuse_ok = False
    if comp.get("reuse_source") != family.get("source_reuse_reference"):
        reuse_ok = False
for r in inventory_rows:
    if r.get("classification") == "SOURCE_REUSE_RESERVED" and r.get("proposed_output_path") is not None:
        reuse_ok = False
gates["G07_SOURCE_REUSE"] = reuse_ok
if not gates["G07_SOURCE_REUSE"]:
    fail("G07 Orb/Fish components must reference only the locked source commits and must not have extractable output paths.")

# G08: dynamic data is explicitly runtime-only and cannot be baked into image assets.
dynamic_ok = True
for r in inventory_rows:
    if r.get("classification") == "DYNAMIC_SLOT":
        path = str(r.get("proposed_output_path") or "").lower()
        dynamic_ok = dynamic_ok and r.get("static_bake_prohibited") is True
        dynamic_ok = dynamic_ok and r.get("dynamic_slot_contract") == "static_payload_prohibited"
        dynamic_ok = dynamic_ok and not path.endswith((".png",".webp",".jpg",".jpeg"))
for cid in ("CMP_HOME_CATCH_PREVIEW","CMP_PHOTO_CONTAINER","CMP_RESULT_HERO_PHOTO","CMP_RESULT_PHOTO_THUMBNAIL","CMP_RESULT_METADATA","CMP_FISH_BODY"):
    family = family_by_component.get(cid, {})
    related = [r for r in inventory_rows if r.get("component_id") == cid]
    if family and related:
        dynamic_ok = dynamic_ok and all(r.get("dynamic_slot_contract") == "static_payload_prohibited" for r in related)
        dynamic_ok = dynamic_ok and not str(family.get("proposed_output_path") or "").lower().endswith((".png", ".webp", ".jpg", ".jpeg"))
gates["G08_DYNAMIC_SLOT"] = dynamic_ok
if not gates["G08_DYNAMIC_SLOT"]:
    fail("G08 a dynamic photo/text/data payload is assigned to a static bitmap or lacks an explicit no-bake contract.")

# G09: family deduplication and variant mapping are traceable.
dedupe_ok = len(family_by_component) == len(defs) and len(inv.get("asset_families", [])) == len(defs)
for c in defs:
    cid = c.get("component_id")
    f = family_by_component.get(cid, {})
    expected_refs = [r["kf_id"] + ":" + cid for r in inventory_rows if r.get("component_id") == cid]
    if f.get("occurrence_refs") != expected_refs or f.get("occurrence_count") != len(expected_refs):
        dedupe_ok = False
    variants = sorted({r.get("variant_id") for r in inventory_rows if r.get("component_id") == cid})
    if sorted(f.get("variant_ids", [])) != variants or f.get("variant_count") != len(variants):
        dedupe_ok = False
    p = f.get("proposed_output_path")
    if p and re.search(r"KF\d{2}", p):
        dedupe_ok = False
for cid in ("CMP_PAGE_HEADER","CMP_PAGE_TITLE","CMP_PHOTO_CONTAINER","CMP_RESULT_CARD","CMP_CAMERA_TRAY","CMP_CAPTURE_BUTTON"):
    f = family_by_component.get(cid, {})
    if f.get("occurrence_count", 0) > 1 and f.get("shared_or_unique") != "SHARED":
        dedupe_ok = False
gates["G09_SHARED_ASSET"] = dedupe_ok
if not gates["G09_SHARED_ASSET"]:
    fail("G09 repeated components must resolve through one family with explicit variants and no per-KF output copies.")

# G10: background observations have real source regions, pixel samples, and conservative extraction status.
bg_ok = len(inv.get("background_candidates", [])) >= 1
for b in inv.get("background_candidates", []):
    kfid = b.get("source_kf")
    image_path = ROOT / "design/26kf/keyframes/viewports" / f"{kfid}_VIEWPORT.png"
    box = b.get("source_bbox_viewport")
    good_box = isinstance(box, list) and len(box) == 4 and all(isinstance(v, int) for v in box)
    pts = b.get("sample_points", [])
    colors = b.get("sampled_colors", [])
    bg_ok = bg_ok and image_path.is_file() and good_box and len(pts) >= 4 and len(colors) == len(pts)
    bg_ok = bg_ok and bool(b.get("evidence_region")) and bool(b.get("texture_observed"))
    bg_ok = bg_ok and b.get("confidence") is not None and b.get("extraction_status") == "BACKGROUND_RECONSTRUCTION_REQUIRED"
    bg_ok = bg_ok and b.get("direct_extraction_allowed") is False
    if good_box and image_path.is_file():
        # PNG IHDR provides dimensions without third-party libraries.
        with image_path.open("rb") as im:
            im.seek(16)
            dims = im.read(8)
        width = int.from_bytes(dims[:4], "big")
        height = int.from_bytes(dims[4:], "big")
        x,y,w,h = box
        bg_ok = bg_ok and x >= 0 and y >= 0 and w > 0 and h > 0 and x+w <= width and y+h <= height
        bg_ok = bg_ok and all(x <= p.get("x_viewport", -1) < x+w and y <= p.get("y_viewport", -1) < y+h for p in pts)
        k = kf_by_id.get(kfid,{})
        vfa = k.get("viewport_bbox_frame")
        vpa = k.get("viewport_bbox_atlas")
        expected_frame = [vfa[0]+x,vfa[1]+y,w,h] if vfa else None
        expected_atlas = [vpa[0]+x,vpa[1]+y,w,h] if vpa else None
        bg_ok = bg_ok and b.get("source_bbox_frame") == expected_frame and b.get("source_bbox_atlas") == expected_atlas
    for p in pts:
        hexv = p.get("hex","")
        bg_ok = bg_ok and bool(re.fullmatch(r"#[0-9A-Fa-f]{6}",hexv))
    bg_ok = bg_ok and "tab2_underwater_bg.png" not in str(b.get("source_file",""))
gates["G10_BACKGROUND_AUDIT"] = bg_ok
if not gates["G10_BACKGROUND_AUDIT"]:
    fail("G10 background candidate is missing source coordinates, pixel evidence, confidence, or conservative status.")

# G11: schema / CSV parity / required source maps are valid.
json_ok = (inv.get("task_id") == TASK_ID and len(inv.get("component_definitions", [])) == 26
    and layer.get("schema_version") is not None and responsive.get("schema_version") is not None
    and responsive.get("constraints") and svg_root is not None
    and audit.get("overall_status") == "PASS_CANDIDATE"
    and audit.get("counts", {}).get("json_occurrences") == len(source_occ))
for required in (MASTER,KEYFRAME_INDEX,COMPONENT_MAP,LAYER_MAP,RESPONSIVE_MAP,SVG,R1_AUDIT):
    json_ok = json_ok and required.is_file()
csv_rows = []
try:
    with CSV_FILE.open(encoding="utf-8-sig",newline="") as f:
        csv_rows = list(csv.DictReader(f))
except Exception as exc:
    fail(f"G11 CSV read failure: {exc}")
    json_ok = False
csv_ok = len(csv_rows) == len(inventory_rows)
if csv_ok:
    for j,c in zip(inventory_rows,csv_rows):
        if c.get("kf_id") != j.get("kf_id") or c.get("component_id") != j.get("component_id") or c.get("classification") != j.get("classification"):
            csv_ok = False
            break
gates["G11_MANIFEST_SCHEMA"] = json_ok and csv_ok
if not gates["G11_MANIFEST_SCHEMA"]:
    fail("G11 JSON/CSV schema or row parity failure.")

# G12: check all declared artifact hashes; the checksum file is intentionally detached.
integrity_ok = CHECKSUMS.is_file()
expected_files = {
 "P0_02A_STATIC_ASSET_INVENTORY.json","P0_02A_STATIC_ASSET_INVENTORY.csv",
 "P0_02A_EXTRACTION_STRATEGY.md","P0_02A_SOURCE_REUSE_EXCLUSION_MATRIX.md",
 "P0_02A_ASSET_INVENTORY_REPORT.md","verify_p0_02a_inventory.py"
}
entries = {}
if integrity_ok:
    for line in CHECKSUMS.read_text(encoding="utf-8").splitlines():
        m = re.fullmatch(r"([0-9a-f]{64})  (.+)",line)
        if not m or m.group(2) in entries:
            integrity_ok = False
            continue
        entries[m.group(2)] = m.group(1)
    integrity_ok = integrity_ok and set(entries) == expected_files
    for name,digest in entries.items():
        p=OUT/name
        integrity_ok = integrity_ok and p.is_file() and sha256(p)==digest
gates["G12_FILE_INTEGRITY"] = integrity_ok
if not gates["G12_FILE_INTEGRITY"]:
    fail("G12 P0_02A_SHA256SUMS is absent, incomplete, duplicated, or has a mismatched file hash.")

# Print actual counts read from source and inventory; never synthesize PASS from expected constants alone.
actual_counts = {}
for r in inventory_rows:
    actual_counts[r.get("classification")] = actual_counts.get(r.get("classification"),0)+1
for name, passed in gates.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")
print(f"SOURCE_COUNTS: keyframes={len(keyframes)} definitions={len(defs)} occurrences={len(source_occ)}")
print(f"INVENTORY_COUNTS: rows={len(inventory_rows)} families={len(inv.get('asset_families', []))} backgrounds={len(inv.get('background_candidates', []))} classifications={json.dumps(actual_counts,sort_keys=True)}")
if errors:
    for e in errors:
        print("ERROR: " + e)
    print("RESULT: BLOCKED")
    sys.exit(1)
print("RESULT: PASS_CANDIDATE")
