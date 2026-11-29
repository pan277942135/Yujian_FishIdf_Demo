#!/usr/bin/env python3
"""Source-driven P0-02A R1 gates G01-G20. No gate status is read from input files."""
from __future__ import annotations
import csv, hashlib, json, re, sys
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[3]
OUT=Path(__file__).resolve().parent
V1=OUT/"P0_02A_STATIC_ASSET_INVENTORY.json"
R1=OUT/"P0_02A_STATIC_ASSET_INVENTORY_R1.json"
R1CSV=OUT/"P0_02A_STATIC_ASSET_INVENTORY_R1.csv"
BG=OUT/"P0_02A_BACKGROUND_LAYER_INVENTORY_R1.json"
BGCSV=OUT/"P0_02A_BACKGROUND_LAYER_INVENTORY_R1.csv"
REL=OUT/"P0_02A_BACKGROUND_RELATIONSHIP_MATRIX_R1.json"
OWN=OUT/"P0_02A_OWNERSHIP_CORRECTIONS_R1.json"
PIX=OUT/"pixel_evidence/P0_02A_PIXEL_EVIDENCE_R1.json"
SUM=OUT/"P0_02A_R1_SHA256SUMS"
INDEX=ROOT/"design/26kf/maps/26KF_KEYFRAME_INDEX.json"
CMAP=ROOT/"design/26kf/maps/26KF_COMPONENT_MAP.json"
LAYERMAP=ROOT/"design/26kf/maps/26KF_LAYER_MAP.json"
RESP=ROOT/"design/26kf/maps/26KF_RESPONSIVE_CONSTRAINT_MAP.json"
SVG=ROOT/"design/26kf/maps/26KF_REGION_MAP.svg"
AUDIT=ROOT/"design/26kf/qa/26KF_SVG_COVERAGE_AUDIT_R1.json"
MASTER=ROOT/"design/references/26KF_HighRes_Overview.png"
TASK="YUJIAN_26KF_P0_02A_R1_BACKGROUND_OWNERSHIP_PIXEL_PARITY_CLOSURE"
EXPECTED_ATLAS_SHA="55fae4da07a9d7880b535d470c71bc7f123e7a608810fe5dfe989055a3060e53"
VALID_CLASSES={"STATIC_VECTOR","NATIVE_COMPOSE","RASTER_STATIC","DYNAMIC_SLOT","SOURCE_REUSE_RESERVED","GEOMETRY_ONLY","REFERENCE_ONLY","UNRESOLVED"}
TEMPLATES={"HOME","FISH_CAPTURE","FISH_RECOGNITION","RESULT_HERO","RESULT_DETAIL"}
DYNAMIC_IDS={"CMP_HOME_CATCH_PREVIEW","CMP_PHOTO_CONTAINER","CMP_RESULT_HERO_PHOTO","CMP_RESULT_PHOTO_THUMBNAIL","CMP_RESULT_METADATA","CMP_FISH_BODY","CMP_SPECIES_GLYPH"}
ORB_IDS={"CMP_AI_ORB_SCENE","CMP_ORB_CORE","CMP_ORB_GLASS_OPTICAL","CMP_ORB_TASK_ENERGY","CMP_PERIMETER_WATERLIGHT"}
FISH_IDS={"CMP_FISH_BODY","CMP_FISH_MASK","CMP_GOLD_CONTOUR","CMP_CONTOUR_GLOW"}
EXPECTED_V1_HASHES={
 "P0_02A_STATIC_ASSET_INVENTORY.json":"9533b903646966e537f831bd36d63fba05edc75884dfbdb4828e544f964742ac",
 "P0_02A_STATIC_ASSET_INVENTORY.csv":"dc7beb61365ddfca414be9292dcee1fddcda6782348caff5dc2bba0dde9626b3",
 "P0_02A_EXTRACTION_STRATEGY.md":"4957a74330aea2d09de7f42644184423d7b5f5093b66b17e85ee25fbb5ac1a1d",
 "P0_02A_SOURCE_REUSE_EXCLUSION_MATRIX.md":"3eaadd9e83a99571a458647421bee0ce28d3e169f7f5ebb1f2b1ea3e7deca16d",
 "P0_02A_ASSET_INVENTORY_REPORT.md":"6df97a858c4e182a3ec555954f2d7d5b5374b9055b27ce159fb1e2c62b06cdef",
 "verify_p0_02a_inventory.py":"1e870bc734e1ba92f210bfadb77252cdce52dfdbe37b8eafe75af1fa1f0b895c",
 "P0_02A_SHA256SUMS":"cf5f178be666643dc3367ac5cc1d7145a69689815d1c89c31a96cc2d10f44216"}
def sha256(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def load(path):
 return json.loads(path.read_text(encoding="utf-8"))
def j_equal(a,b):
 if type(a) is not type(b): return False
 if isinstance(a,dict): return set(a)==set(b) and all(j_equal(a[k],b[k]) for k in a)
 if isinstance(a,list): return len(a)==len(b) and all(j_equal(x,y) for x,y in zip(a,b))
 return a==b
def bbox_valid(box,w,h):
 return isinstance(box,list) and len(box)==4 and all(type(x) is int for x in box) and box[0]>=0 and box[1]>=0 and box[2]>0 and box[3]>0 and box[0]+box[2]<=w and box[1]+box[3]<=h
def typed_csv_roundtrip(path,rows,keyfields):
 errors=[]; compared=0
 if not rows:return {"ok":False,"rows":0,"fields":0,"compared":0,"errors":["empty JSON rows"]}
 with path.open("r",encoding="utf-8",newline="") as f:
  reader=csv.reader(f); allrows=list(reader)
 if not allrows:return {"ok":False,"rows":0,"fields":0,"compared":0,"errors":["empty CSV"]}
 header=allrows[0]
 if len(set(header))!=len(header):errors.append("duplicate CSV headers")
 expected=list(rows[0].keys())
 if set(header)!=set(expected):errors.append(f"header field set mismatch: missing={sorted(set(expected)-set(header))}; extra={sorted(set(header)-set(expected))}")
 if len(allrows)-1!=len(rows):errors.append(f"row count mismatch JSON={len(rows)} CSV={len(allrows)-1}")
 index={}
 for r in rows:
  key=tuple(r.get(k) for k in keyfields)
  if key in index:errors.append(f"duplicate JSON key {key}")
  index[key]=r
 seen=set()
 for ri,cells in enumerate(allrows[1:],start=2):
  if len(cells)!=len(header):errors.append(f"CSV row {ri} column count {len(cells)} != {len(header)}");continue
  parsed={}
  parse_ok=True
  for k,v in zip(header,cells):
   try:parsed[k]=json.loads(v)
   except Exception as e:errors.append(f"CSV row {ri} field {k} not canonical JSON: {e}");parse_ok=False;break
  if not parse_ok:continue
  key=tuple(parsed.get(k) for k in keyfields)
  if key in seen:errors.append(f"duplicate CSV key {key}")
  seen.add(key); original=index.get(key)
  if original is None:errors.append(f"extra CSV row {key}");continue
  for field in set(expected)|set(parsed):
   compared+=1
   if field not in parsed or field not in original or not j_equal(original.get(field),parsed.get(field)):
    errors.append(f"key={key} field={field} JSON={original.get(field)!r} CSV={parsed.get(field)!r}")
 if set(index)!=seen:
  for k in set(index)-seen:errors.append(f"missing CSV row {k}")
 return {"ok":not errors,"rows":len(allrows)-1,"fields":len(header),"compared":compared,"errors":errors}
def state_result(name,count,failures,reason):
 return {"gate_id":name,"status":"PASS" if not failures else "FAIL","actual_count":count,
  "failed_count":len(failures),"failed_records":failures[:30],"reason":reason}
def main():
 v1=load(V1); r1=load(R1); bg=load(BG); rel=load(REL); own=load(OWN)
 ki=load(INDEX); cm=load(CMAP); layer_map=load(LAYERMAP); responsive=load(RESP); audit=load(AUDIT); pe=load(PIX)
 keyframes=ki["keyframes"]; defs=cm["components"]; source_occ=cm["occurrences"]; rows=v1["occurrence_classification"]
 orig=r1["original_occurrences"]; components={x["component_id"]:x for x in defs}
 src_by={(x["kf_id"],x["component_id"]):x for x in source_occ}
 r1_by={(x["kf_id"],x["component_id"]):x for x in orig}
 kf_by={x["kf_id"]:x for x in keyframes}
 fam={x["component_id"]:x for x in v1["asset_families"]}
 failures={}
 # G01 exact source lock
 current_atlas=sha256(MASTER)
 failures["G01_SOURCE_LOCK"]=[]
 if current_atlas!=EXPECTED_ATLAS_SHA or current_atlas!=v1.get("source_atlas_sha256"):failures["G01_SOURCE_LOCK"].append("atlas SHA mismatch")
 # G02 all 26 KFs and viewports
 failures["G02_KEYFRAME_COVERAGE"]=[]
 expected=[f"KF{i:02d}" for i in range(1,27)]
 if [x.get("kf_id") for x in keyframes]!=expected:failures["G02_KEYFRAME_COVERAGE"].append("keyframe index IDs/order mismatch")
 for k in keyframes:
  for p in (ROOT/f"design/26kf/keyframes/{k['kf_id']}.png",ROOT/f"design/26kf/keyframes/viewports/{k['kf_id']}_VIEWPORT.png"):
   if not p.is_file():failures["G02_KEYFRAME_COVERAGE"].append(f"missing {p}")
 if len(keyframes)!=26 or v1.get("keyframe_count")!=26:failures["G02_KEYFRAME_COVERAGE"].append("keyframe count mismatch")
 # G03 definitions
 failures["G03_COMPONENT_DEFINITION"]=[]
 ids=[x.get("component_id") for x in defs]
 if len(defs)!=26 or len(set(ids))!=26 or len(v1.get("component_definitions",[]))!=26:failures["G03_COMPONENT_DEFINITION"].append("definition count/uniqueness mismatch")
 # G04 occurrence coverage
 failures["G04_OCCURRENCE_COVERAGE"]=[]
 sk=[(x["kf_id"],x["component_id"]) for x in source_occ]; ik=[(x["kf_id"],x["component_id"]) for x in rows]
 if len(sk)!=274 or len(set(sk))!=len(sk) or len(ik)!=274 or len(set(ik))!=len(ik) or set(sk)!=set(ik):failures["G04_OCCURRENCE_COVERAGE"].append("source/V1 occurrence key set mismatch")
 if v1.get("component_occurrence_count")!=len(source_occ):failures["G04_OCCURRENCE_COVERAGE"].append("declared occurrence count mismatch")
 # G05 classifications and families
 failures["G05_CLASSIFICATION"]=[]
 counts={}
 for x in rows:
  c=x.get("classification");counts[c]=counts.get(c,0)+1
  if c not in VALID_CLASSES:failures["G05_CLASSIFICATION"].append(f"{x.get('kf_id')}:{x.get('component_id')} invalid class {c}")
  if x.get("asset_family_id")!="FAM_"+str(x.get("component_id","")).removeprefix("CMP_") or x.get("component_id") not in fam:
   failures["G05_CLASSIFICATION"].append(f"{x.get('kf_id')}:{x.get('component_id')} family mismatch")
 if sum(counts.values())!=274 or any(v1.get("classification_counts",{}).get(k,0)!=counts.get(k,0) for k in VALID_CLASSES):
  failures["G05_CLASSIFICATION"].append("classification totals mismatch")
 # G06 traceability against keyframe/component maps
 failures["G06_COORDINATE_TRACEABILITY"]=[]
 required=("kf_id","source_label","page_id","page_template","stage_id","component_id","state","source_bbox_atlas","source_bbox_frame","source_bbox_viewport","evidence_level","confidence","classification","extraction_method","asset_family_id","variant_id","proposed_output_path","runtime_consumer","extraction_status","reason","dynamic_slot_contract","source_reuse_reference","static_bake_prohibited")
 for x in rows:
  k=kf_by.get(x["kf_id"],{}); s=src_by.get((x["kf_id"],x["component_id"]),{})
  if any(z not in x for z in required):failures["G06_COORDINATE_TRACEABILITY"].append(f"{x['kf_id']}:{x['component_id']} missing schema fields")
  for field,sourcefield in (("source_label","source_label"),("page_id","page_id"),("stage_id","stage_id")):
   if x.get(field)!=k.get(sourcefield):failures["G06_COORDINATE_TRACEABILITY"].append(f"{x['kf_id']} {field}")
  if x.get("state")!=s.get("state") or x.get("evidence_level")!=s.get("evidence_level"):failures["G06_COORDINATE_TRACEABILITY"].append(f"{x['kf_id']}:{x['component_id']} state/evidence")
  for f,srcf in (("source_bbox_atlas","bbox_atlas"),("source_bbox_frame","bbox_frame"),("source_bbox_viewport","bbox_viewport")):
   if not j_equal(x.get(f),s.get(srcf)):failures["G06_COORDINATE_TRACEABILITY"].append(f"{x['kf_id']}:{x['component_id']} {f}")
 # G07 dual-source locks
 failures["G07_SOURCE_REUSE"]=[]
 reuse={x["component_id"]:x for x in v1.get("source_reuse_reserved",[])}
 for cid in ORB_IDS|FISH_IDS:
  expected_repo="pan277942135/AI-Orb-Demo" if cid in ORB_IDS else "18694061757-ctrl/Fish-Mask-Gold-Contour-Lab-Demo"
  expected_commit="620d0e9acf8f9d85184294d15de1e9fb232e4419" if cid in ORB_IDS else "d838a8a716c221ca01a76fcd7d44d101c7d4b893"
  f=fam.get(cid,{}); d=components.get(cid,{}); e=reuse.get(cid)
  if not e or e.get("repository")!=expected_repo or e.get("commit")!=expected_commit or f.get("primary_classification")!="SOURCE_REUSE_RESERVED" or f.get("proposed_output_path") is not None or d.get("reuse_source")!=f.get("source_reuse_reference"):
   failures["G07_SOURCE_REUSE"].append(cid+" locked-source mismatch")
 for x in rows:
  if x.get("classification")=="SOURCE_REUSE_RESERVED" and x.get("proposed_output_path") is not None:
   failures["G07_SOURCE_REUSE"].append(x["kf_id"]+":"+x["component_id"]+" has extraction path")
 # G08 dynamic slots / effective no-bake overlays
 failures["G08_DYNAMIC_SLOT"]=[]
 overlays={(x["kf_id"],x["component_id"]):x for x in r1.get("dynamic_content_no_bake_overlays",[])}
 for x in rows:
  path=str(x.get("proposed_output_path") or "").lower()
  if x.get("classification")=="DYNAMIC_SLOT" and (x.get("static_bake_prohibited") is not True or x.get("dynamic_slot_contract")!="static_payload_prohibited" or path.endswith((".png",".webp",".jpg",".jpeg"))):
   failures["G08_DYNAMIC_SLOT"].append(x["kf_id"]+":"+x["component_id"]+" base DYNAMIC_SLOT contract")
  if x["component_id"] in DYNAMIC_IDS:
   o=overlays.get((x["kf_id"],x["component_id"]))
   if not o or o.get("effective_static_bake_prohibited") is not True or o.get("effective_dynamic_slot_contract")!="static_payload_prohibited" or o.get("effective_static_asset_output_path") is not None:
    failures["G08_DYNAMIC_SLOT"].append(x["kf_id"]+":"+x["component_id"]+" missing/unsafe effective overlay")
 # G09 family deduplication
 failures["G09_SHARED_ASSET"]=[]
 if len(fam)!=26 or len(v1.get("asset_families",[]))!=26:failures["G09_SHARED_ASSET"].append("family count != definitions")
 for d in defs:
  cid=d["component_id"]; f=fam.get(cid,{})
  expected_refs=[x["kf_id"]+":"+cid for x in rows if x["component_id"]==cid]
  variants=sorted({x.get("variant_id") for x in rows if x["component_id"]==cid})
  if f.get("occurrence_refs")!=expected_refs or f.get("occurrence_count")!=len(expected_refs) or sorted(f.get("variant_ids",[]))!=variants or f.get("variant_count")!=len(variants):
   failures["G09_SHARED_ASSET"].append(cid+" family links/variants mismatch")
  if f.get("proposed_output_path") and re.search(r"KF\d{2}",str(f.get("proposed_output_path"))):failures["G09_SHARED_ASSET"].append(cid+" per-KF output path")
 for cid in ("CMP_PAGE_HEADER","CMP_PAGE_TITLE","CMP_PHOTO_CONTAINER","CMP_RESULT_CARD","CMP_CAMERA_TRAY","CMP_CAPTURE_BUTTON"):
  if fam.get(cid,{}).get("occurrence_count",0)>1 and fam.get(cid,{}).get("shared_or_unique")!="SHARED":failures["G09_SHARED_ASSET"].append(cid+" repeated family not shared")
 # G10 real pixel decode and semantics
 failures["G10_PIXEL_EVIDENCE"]=[]
 layer_by={x["layer_id"]:x for x in bg["layers"]}
 evidence=pe["pixel_samples"]; decoded=rgb_ok=hex_ok=read_fail=bounds_fail=alpha_ok=0
 v1c={x["background_id"]:x for x in v1["background_candidates"]}
 evidence_by={(x["sample_source"],x["source_record_id"],x["source_file"],x["x"],x["y"]):x for x in evidence}
 for cand in v1["background_candidates"]:
  k=cand["source_kf"]; ip=ROOT/f"design/26kf/keyframes/viewports/{k}_VIEWPORT.png"; box=cand["source_bbox_viewport"]
  try:
   with Image.open(ip) as im:
    im.load(); w,h=im.size
    if not bbox_valid(box,w,h):failures["G10_PIXEL_EVIDENCE"].append(f"{cand['background_id']} bad half-open bbox {box}")
    for p in cand["sample_points"]:
     x=p["x_viewport"];y=p["y_viewport"]
     if not(0<=x<w and 0<=y<h):bounds_fail+=1;failures["G10_PIXEL_EVIDENCE"].append(f"{cand['background_id']} sample outside image {(x,y)}");continue
     if not(box[0]<=x<box[0]+box[2] and box[1]<=y<box[1]+box[3]):bounds_fail+=1;failures["G10_PIXEL_EVIDENCE"].append(f"{cand['background_id']} point outside bbox {(x,y)}")
     raw=im.getpixel((x,y)); actual=list(raw[:3] if isinstance(raw,tuple) else (raw,)); actual_hex="#%02X%02X%02X"%tuple(actual)
     decoded+=1;rgb_ok+=int(actual==p["rgb"]);hex_ok+=int(actual_hex==p["hex"])
     if actual!=p["rgb"] or actual_hex!=p["hex"]:failures["G10_PIXEL_EVIDENCE"].append(f"{cand['background_id']} V1 pixel mismatch {(x,y)}")
     ev=evidence_by.get(("V1_BACKGROUND_CANDIDATE",cand["background_id"],f"design/26kf/keyframes/viewports/{k}_VIEWPORT.png",x,y))
     if ev is None or ev.get("source_sha256")!=sha256(ip) or ev.get("actual_rgb")!=actual or ev.get("actual_hex")!=actual_hex or ev.get("image_width")!=w or ev.get("image_height")!=h or ev.get("native_mode")!=im.mode:
      failures["G10_PIXEL_EVIDENCE"].append(f"{cand['background_id']} evidence record missing/source mismatch {(x,y)}")
     elif not ev.get("pixel_match"):failures["G10_PIXEL_EVIDENCE"].append(f"{cand['background_id']} evidence record says mismatch {(x,y)}")
     if len(raw)==4:
      alpha_ok+=1
      if not ev or ev.get("actual_alpha")!=raw[3] or ev.get("alpha_preserved") is not True:failures["G10_PIXEL_EVIDENCE"].append(f"{cand['background_id']} alpha not preserved {(x,y)}")
    # BBox source coordinate conversions
    krow=kf_by[k]; fx,fy,_,_=krow["viewport_bbox_frame"]; ax,ay,_,_=krow["viewport_bbox_atlas"];x,y,bw,bh=box
    if cand.get("source_bbox_frame")!=[fx+x,fy+y,bw,bh] or cand.get("source_bbox_atlas")!=[ax+x,ay+y,bw,bh]:
     failures["G10_PIXEL_EVIDENCE"].append(cand["background_id"]+" frame/atlas translation mismatch")
  except Exception as e:read_fail+=1;failures["G10_PIXEL_EVIDENCE"].append(f"{cand['background_id']} decode error {e}")
 # R1 layer evidence: decode each declared point again from PNG and check record plus per-instance bbox/coordinate transform.
 for l in bg["layers"]:
  for ins in l["evidence_instances"]:
   k=ins["source_kf_id"];ip=ROOT/ins["source_image"];box=ins["source_bbox_viewport"]
   try:
    with Image.open(ip) as im:
     im.load();w,h=im.size
     if list(im.size)!=ins["image_dimensions_px"] or im.mode!=ins["image_native_mode"] or sha256(ip)!=ins["source_sha256"]:
      failures["G10_PIXEL_EVIDENCE"].append(f"{l['layer_id']} source dimensions/mode/hash mismatch {k}")
     if not bbox_valid(box,w,h):failures["G10_PIXEL_EVIDENCE"].append(f"{l['layer_id']} invalid bbox {k}:{box}")
     fbox,abox=ins["source_bbox_frame"],ins["source_bbox_atlas"];q=kf_by[k];fx,fy,_,_=q["viewport_bbox_frame"];ax,ay,_,_=q["viewport_bbox_atlas"];x,y,bw,bh=box
     if fbox!=[fx+x,fy+y,bw,bh] or abox!=[ax+x,ay+y,bw,bh]:failures["G10_PIXEL_EVIDENCE"].append(f"{l['layer_id']} coordinate transform mismatch {k}")
     for p in ins["sample_points"]:
      px=p["x_viewport"];py=p["y_viewport"]
      if not(0<=px<w and 0<=py<h):bounds_fail+=1;failures["G10_PIXEL_EVIDENCE"].append(f"{l['layer_id']} out of bounds {(k,px,py)}");continue
      if not(box[0]<=px<box[0]+box[2] and box[1]<=py<box[1]+box[3]):bounds_fail+=1;failures["G10_PIXEL_EVIDENCE"].append(f"{l['layer_id']} point outside bbox {(k,px,py)}")
      raw=im.getpixel((px,py));actual=list(raw[:3] if isinstance(raw,tuple) else (raw,));hx="#%02X%02X%02X"%tuple(actual)
      decoded+=1;rgb_ok+=int(actual==p["rgb"]);hex_ok+=int(hx==p["hex"])
      if actual!=p["rgb"] or hx!=p["hex"]:failures["G10_PIXEL_EVIDENCE"].append(f"{l['layer_id']} layer pixel mismatch {(k,px,py)}")
      ev=evidence_by.get(("R1_BACKGROUND_LAYER",l["layer_id"],ins["source_image"],px,py))
      if ev is None or ev.get("actual_rgb")!=actual or ev.get("actual_hex")!=hx or ev.get("source_sha256")!=sha256(ip) or ev.get("native_mode")!=im.mode:
       failures["G10_PIXEL_EVIDENCE"].append(f"{l['layer_id']} pixel evidence report mismatch {(k,px,py)}")
      if len(raw)==4:
       alpha_ok+=1
       if p.get("alpha")!=raw[3] or p.get("rgba")!=list(raw) or not ev or ev.get("actual_alpha")!=raw[3] or not ev.get("alpha_preserved"):
        failures["G10_PIXEL_EVIDENCE"].append(f"{l['layer_id']} alpha mismatch {(k,px,py)}")
   except Exception as e:read_fail+=1;failures["G10_PIXEL_EVIDENCE"].append(f"{l['layer_id']} decode error {e}")
 # semantic safeguards for the three formerly misleading candidates
 corr={x["background_id"]:x for x in r1.get("background_candidate_semantic_corrections",[])}
 if corr.get("BG_CAPTURE_AQUA",{}).get("effective_status")!="RECLASSIFIED_TO_DYNAMIC_CAMERA_PREVIEW":failures["G10_PIXEL_EVIDENCE"].append("Capture candidate not reclassified")
 capture=next((x for x in v1["background_candidates"] if x["background_id"]=="BG_CAPTURE_AQUA"),{})
 vb=next((x for x in rows if x["kf_id"]=="KF02" and x["component_id"]=="CMP_CAMERA_VIEWFINDER"),{}).get("source_bbox_viewport")
 if vb:
  x,y,w,h=vb
  if not all(x<=p["x_viewport"]<x+w and y<=p["y_viewport"]<y+h for p in capture.get("sample_points",[])):failures["G10_PIXEL_EVIDENCE"].append("Capture sample containment claim invalid")
 home_corr=next((x for x in r1.get("background_candidate_semantic_corrections",[]) if x["background_id"]=="BG_HOME_WATER"),{})
 if "y=249" not in home_corr.get("summary",""):failures["G10_PIXEL_EVIDENCE"].append("Home y=249 contamination not documented")
 detail_corr=next((x for x in r1.get("background_candidate_semantic_corrections",[]) if x["background_id"]=="BG_RESULT_DETAIL_SURFACE"),{})
 if detail_corr.get("effective_status")!="PIXEL_VERIFIED_ROLE_UNRESOLVED" or "mixes" not in detail_corr.get("summary","").lower():failures["G10_PIXEL_EVIDENCE"].append("Result Detail composite sample not marked unresolved")
 expected_roles={"BG_HOME_WATER":lambda p:(False,"ADJACENT_CAROUSEL_EDGE_UNRESOLVED") if p["y_viewport"]==249 else (True,"PAGE_BASE_SURFACE"),"BG_CAPTURE_AQUA":lambda p:(False,"CAMERA_PREVIEW_CONTENT"),"BG_RECOGNITION_AQUA":lambda p:(True,"EXPOSED_PAGE_SURFACE_CANDIDATE"),"BG_RESULT_HERO_WATER":lambda p:(True,"RESULT_PAGE_WATER_SURFACE"),"BG_RESULT_DETAIL_SURFACE":lambda p:(False,"COMPOSITE_EDGE_UNRESOLVED")}
 for cand in v1["background_candidates"]:
  fn=expected_roles[cand["background_id"]]
  for p in cand["sample_points"]:
   ev=evidence_by.get(("V1_BACKGROUND_CANDIDATE",cand["background_id"],f"design/26kf/keyframes/viewports/{cand['source_kf']}_VIEWPORT.png",p["x_viewport"],p["y_viewport"]))
   ok,role=fn(p)
   if not ev or ev.get("visual_role_verified") is not ok or ev.get("effective_visual_role")!=role:
    failures["G10_PIXEL_EVIDENCE"].append(f"{cand['background_id']} semantic role evidence mismatch {(p['x_viewport'],p['y_viewport'])}")
 if read_fail or bounds_fail or decoded!=pe.get("decoded_count") or rgb_ok!=decoded or hex_ok!=decoded or alpha_ok!=pe.get("alpha_preserved_count") or pe.get("unreadable_count")!=0 or pe.get("out_of_bounds_count")!=0 or pe.get("mismatches")!=0:
  failures["G10_PIXEL_EVIDENCE"].append(f"aggregate pixel counts decoded={decoded}/{pe.get('decoded_count')} RGB={rgb_ok} HEX={hex_ok} read_fail={read_fail} out_of_bounds={bounds_fail}")
 # G11 original JSON -> CSV -> JSON, all typed fields
 failures["G11_INVENTORY_FULL_FIELD_PARITY"]=[]
 parity=typed_csv_roundtrip(R1CSV,orig,("kf_id","component_id"))
 if not parity["ok"]:failures["G11_INVENTORY_FULL_FIELD_PARITY"]+=parity["errors"][:20]
 if r1.get("task_id")!=TASK or len(r1.get("original_occurrences",[]))!=274:failures["G11_INVENTORY_FULL_FIELD_PARITY"].append("R1 inventory schema/task/occurrence count")
 # G12 R1 artifact checksums
 failures["G12_R1_FILE_INTEGRITY"]=[]
 expected_files={"P0_02A_STATIC_ASSET_INVENTORY_R1.json","P0_02A_STATIC_ASSET_INVENTORY_R1.csv",
  "P0_02A_BACKGROUND_LAYER_INVENTORY_R1.json","P0_02A_BACKGROUND_LAYER_INVENTORY_R1.csv",
  "P0_02A_BACKGROUND_RELATIONSHIP_MATRIX_R1.json","P0_02A_OWNERSHIP_CORRECTIONS_R1.json",
  "P0_02A_ASSET_INVENTORY_REPORT_R1.md","verify_p0_02a_inventory_r1.py",
  "pixel_evidence/P0_02A_PIXEL_EVIDENCE_R1.json"}
 entries={}
 if not SUM.is_file():failures["G12_R1_FILE_INTEGRITY"].append("R1 SHA256SUMS missing")
 else:
  for line in SUM.read_text(encoding="utf-8").splitlines():
   m=re.fullmatch(r"([0-9a-f]{64})  (.+)",line)
   if not m:failures["G12_R1_FILE_INTEGRITY"].append("malformed checksum line "+line);continue
   if m.group(2) in entries:failures["G12_R1_FILE_INTEGRITY"].append("duplicate manifest path "+m.group(2))
   entries[m.group(2)]=m.group(1)
  if set(entries)!=expected_files:failures["G12_R1_FILE_INTEGRITY"].append(f"manifest paths mismatch missing={sorted(expected_files-set(entries))} extra={sorted(set(entries)-expected_files)}")
  for n,h in entries.items():
   p=OUT/n
   if not p.is_file() or sha256(p)!=h:failures["G12_R1_FILE_INTEGRITY"].append("missing/hash mismatch "+n)
 # G13 five templates + rows all refer to valid source frames
 failures["G13_BACKGROUND_LAYER_COVERAGE"]=[]
 layers=bg.get("layers",[]);lids=[x.get("layer_id") for x in layers]
 if len(set(lids))!=len(lids):failures["G13_BACKGROUND_LAYER_COVERAGE"].append("duplicate layer IDs")
 if set(x.get("page_template") for x in layers)!=TEMPLATES:failures["G13_BACKGROUND_LAYER_COVERAGE"].append("template coverage mismatch")
 for t in TEMPLATES:
  trows=[x for x in layers if x.get("page_template")==t]
  if not trows:failures["G13_BACKGROUND_LAYER_COVERAGE"].append("no layers for "+t)
  if not any(x.get("environment_background") for x in trows):failures["G13_BACKGROUND_LAYER_COVERAGE"].append("no environment record for "+t)
 for l in layers:
  for k in l.get("source_kf_ids",[]):
   if k not in kf_by:failures["G13_BACKGROUND_LAYER_COVERAGE"].append(l["layer_id"]+" missing KF "+k)
   elif not any(o["kf_id"]==k and o["page_template"]==l["page_template"] for o in rows):
    failures["G13_BACKGROUND_LAYER_COVERAGE"].append(l["layer_id"]+" page/KF mismatch "+k)
  if l.get("static_bake_allowed") is True and l.get("direct_source_raster_extraction_allowed") is not False:
   failures["G13_BACKGROUND_LAYER_COVERAGE"].append(l["layer_id"]+" permits unsafe flattened extraction")
  if l.get("extraction_status")!="RECONSTRUCTION_REQUIRED":failures["G13_BACKGROUND_LAYER_COVERAGE"].append(l["layer_id"]+" extraction status")
  variation=l.get("cross_frame_variation",{})
  for f in ("geometry_status","shape_status","color_status","motion_status","compared_kf_ids"):
   if f not in variation:failures["G13_BACKGROUND_LAYER_COVERAGE"].append(l["layer_id"]+" missing cross-frame comparison "+f)
 # G14 relation matrix consistency and required decisions
 failures["G14_BACKGROUND_RELATIONSHIP_INTEGRITY"]=[]
 rels=rel.get("relationships",[]); valid_types=set(rel.get("relationship_types",[]))
 if rel.get("relationship_count")!=len(rels):failures["G14_BACKGROUND_RELATIONSHIP_INTEGRITY"].append("declared relation count mismatch")
 for r in rels:
  if r.get("source_layer_id") not in set(lids) or r.get("target_layer_id") not in set(lids):failures["G14_BACKGROUND_RELATIONSHIP_INTEGRITY"].append("unknown layer ref "+str((r.get("source_layer_id"),r.get("target_layer_id"))))
  if r.get("relationship_type") not in valid_types:failures["G14_BACKGROUND_RELATIONSHIP_INTEGRITY"].append("invalid relation type")
  if not r.get("evidence_refs") or not r.get("unresolved_reason") or not(0<=r.get("confidence",-1)<=1):failures["G14_BACKGROUND_RELATIONSHIP_INTEGRITY"].append("missing evidence/reason/confidence")
 required_pairs=[
 ("BG_LAYER_HOME_BASE_SURFACE","BG_LAYER_RESULT_HERO_BASE_SURFACE"),
 ("BG_LAYER_CAPTURE_APP_SURFACE","BG_LAYER_RECOGNITION_BASE_SURFACE"),
 ("BG_LAYER_RECOGNITION_PHOTO_PERIMETER","BG_LAYER_RECOGNITION_BASE_SURFACE"),
 ("BG_LAYER_RESULT_HERO_BASE_SURFACE","BG_LAYER_RESULT_DETAIL_BASE_SURFACE"),
 ("BG_LAYER_RESULT_DETAIL_EDGE_BUBBLES","BG_LAYER_RESULT_DETAIL_CARD_SURFACE"),
 ("BG_LAYER_RESULT_DETAIL_CARD_DECORATION","BG_LAYER_RESULT_DETAIL_CARD_SURFACE")]
 for a,b in required_pairs:
  if not any((x.get("source_layer_id"),x.get("target_layer_id"))==(a,b) for x in rels):failures["G14_BACKGROUND_RELATIONSHIP_INTEGRITY"].append("required relation missing "+a+" -> "+b)
 # G15 ownership
 failures["G15_KF21_ENVIRONMENT_OWNERSHIP"]=[]
 corrections=own.get("corrections",[]); byk={x.get("kf_id"):x for x in corrections}
 src_water={x["kf_id"]:x for x in rows if x["component_id"]=="CMP_PERIMETER_WATERLIGHT"}
 if len(corrections)!=16 or own.get("waterlight_occurrence_count")!=16:failures["G15_KF21_ENVIRONMENT_OWNERSHIP"].append("waterlight overlay cardinality")
 for i in range(6,21):
  k=f"KF{i:02d}";c=byk.get(k);s=src_water.get(k)
  if not c or not s or c.get("effective_visual_role")!="PHOTO_PERIMETER_EFFECT" or c.get("photo_perimeter_renderer_owner") is not True or c.get("source_state")!="photo-perimeter-effect" or c.get("source_bbox_viewport")!=s.get("source_bbox_viewport"):
   failures["G15_KF21_ENVIRONMENT_OWNERSHIP"].append(k+" photo perimeter mapping")
 k=byk.get("KF21");s=src_water.get("KF21")
 if not k or not s:failures["G15_KF21_ENVIRONMENT_OWNERSHIP"].append("KF21 correction absent")
 else:
  expected={"effective_visual_role":"RESULT_PAGE_ENVIRONMENT","implementation_owner":"UNRESOLVED","source_reuse_status":"UNVERIFIED","photo_perimeter_renderer_owner":False,"requires_source_owner_audit":True,"source_state":"page-environment","source_bbox_viewport":[4,20,214,370]}
  for f,v in expected.items():
   if k.get(f)!=v:failures["G15_KF21_ENVIRONMENT_OWNERSHIP"].append(f"KF21 {f} expected {v!r} got {k.get(f)!r}")
  for f in ("source_bbox_viewport","source_bbox_frame","source_bbox_atlas"):
   if k.get(f)!=s.get(f.replace("source_","source_")): # same field names in inventory
    failures["G15_KF21_ENVIRONMENT_OWNERSHIP"].append("KF21 source bbox mismatch "+f)
 if own.get("source_code_audit",{}).get("answers",{}).get("result_page_source_evidence")!="NOT_FOUND; KF21 implementation_owner remains UNRESOLVED.":
  failures["G15_KF21_ENVIRONMENT_OWNERSHIP"].append("KF21 source-audit unresolved declaration changed")
 # G16 classification conflicts / effective no-bake policy
 failures["G16_CLASSIFICATION_CONFLICT_AUDIT"]=[]
 for r in rows:
  cid=r["component_id"]
  if cid in DYNAMIC_IDS:
   o=next((x for x in r1["dynamic_content_no_bake_overlays"] if x["kf_id"]==r["kf_id"] and x["component_id"]==cid),None)
   if not o or o.get("effective_static_bake_prohibited") is not True or o.get("effective_static_asset_output_path") is not None:
    failures["G16_CLASSIFICATION_CONFLICT_AUDIT"].append(r["kf_id"]+":"+cid+" dynamic payload conflict")
  if r.get("classification")=="SOURCE_REUSE_RESERVED" and r.get("proposed_output_path") is not None:
   failures["G16_CLASSIFICATION_CONFLICT_AUDIT"].append(r["kf_id"]+":"+cid+" source reuse extraction conflict")
 # state -> waterlight role
 for r in src_water.values():
  c=byk.get(r["kf_id"]);expected="PHOTO_PERIMETER_EFFECT" if r["state"]=="photo-perimeter-effect" else "RESULT_PAGE_ENVIRONMENT" if r["state"]=="page-environment" else None
  if expected is None or not c or c.get("effective_visual_role")!=expected:
   failures["G16_CLASSIFICATION_CONFLICT_AUDIT"].append(r["kf_id"]+" waterlight state/role conflict")
 # G17 BG JSON/CSV typed parity
 failures["G17_BACKGROUND_FULL_FIELD_PARITY"]=[]
 bpar=typed_csv_roundtrip(BGCSV,layers,("layer_id",))
 if not bpar["ok"]:failures["G17_BACKGROUND_FULL_FIELD_PARITY"]+=bpar["errors"][:20]
 if bg.get("layer_count")!=len(layers):failures["G17_BACKGROUND_FULL_FIELD_PARITY"].append("declared layer count mismatch")
 # G18 source evidence paths, commits, blobs; honest unresolved
 failures["G18_DUAL_SOURCE_EVIDENCE"]=[]
 sa=own.get("source_code_audit",{}); ev=sa.get("evidence",[])
 required_evidence={
 "app/src/main/java/com/example/orb/task/PerimeterWaterLightRenderer.kt":"64f07889170b6cf7cfeedf8ba81801dbd8f6a67e",
 "app/src/main/java/com/example/orb/task/Tab2UnderwaterBackgroundRenderer.kt":"722007182472801ec59ee2ae4ca40de2fbdef6f5",
 "app/src/main/java/com/example/orb/scene/AIOrbScene.kt":"9cf8f99775b6c5be61bbc16c4e890fd69f1f6b3d",
 "app/src/main/java/com/example/orb/task/PhotoTextureRenderer.kt":"24b548b044dae53f00273c40734237758de24942",
 "app/src/main/java/com/example/orb/scene/AIOrbBackground.kt":"39605e61370785171adeaad56268b4aaee4ba37e"}
 seen={x.get("path"):x for x in ev}
 if sa.get("locked_commit")!="620d0e9acf8f9d85184294d15de1e9fb232e4419":failures["G18_DUAL_SOURCE_EVIDENCE"].append("wrong locked AI Orb commit")
 for p,h in required_evidence.items():
  e=seen.get(p)
  if not e or e.get("git_blob_sha")!=h or e.get("commit")!=sa.get("locked_commit") or not e.get("line_ranges"):
   failures["G18_DUAL_SOURCE_EVIDENCE"].append("missing source blob/line evidence "+p)
 if not sa.get("result_page_renderer_search",{}).get("scope") or sa.get("answers",{}).get("tab2_background_cross_page_reuse","").startswith("AUTHORIZED"):
  failures["G18_DUAL_SOURCE_EVIDENCE"].append("unbounded result search or unsupported Tab2 reuse")
 for cid in ORB_IDS|FISH_IDS:
  if cid not in {x.get("component_id") for x in own.get("locked_implementation_sources",[])}:failures["G18_DUAL_SOURCE_EVIDENCE"].append("missing locked reuse "+cid)
 if own.get("result_owner_resolution")!="UNRESOLVED_WITH_EVIDENCE":failures["G18_DUAL_SOURCE_EVIDENCE"].append("KF21 unresolved source owner not explicit")
 # G19 V1 hashes unchanged
 failures["G19_V1_IMMUTABILITY"]=[]
 if r1.get("baseline_file_sha256")!=EXPECTED_V1_HASHES:failures["G19_V1_IMMUTABILITY"].append("R1 baseline snapshot differs from frozen V1 hashes")
 for n,h in EXPECTED_V1_HASHES.items():
  p=OUT/n
  if not p.is_file() or sha256(p)!=h:failures["G19_V1_IMMUTABILITY"].append(n+" changed/missing")
 # G20 exact 274 originals and coordinate preservation
 failures["G20_ORIGINAL_OCCURRENCE_PRESERVATION"]=[]
 if len(orig)!=274 or len(rows)!=274 or len(src_by)!=274:failures["G20_ORIGINAL_OCCURRENCE_PRESERVATION"].append("occurrence count mismatch")
 for key,x in r1_by.items():
  base=next((z for z in rows if (z["kf_id"],z["component_id"])==key),None)
  if base is None or not j_equal(x,base):failures["G20_ORIGINAL_OCCURRENCE_PRESERVATION"].append(str(key)+" original row differs")
  src=src_by.get(key)
  if src:
   for f in ("source_bbox_atlas","source_bbox_frame","source_bbox_viewport"):
    srcf={"source_bbox_atlas":"bbox_atlas","source_bbox_frame":"bbox_frame","source_bbox_viewport":"bbox_viewport"}[f]
    if x.get(f)!=src.get(srcf):failures["G20_ORIGINAL_OCCURRENCE_PRESERVATION"].append(str(key)+" "+f+" changed")
 # Prepare all required results and print detailed summary.
 mapping=[
 ("G01_SOURCE_LOCK",1,"Exact source-atlas SHA agrees with V1 and frozen lock."),
 ("G02_KEYFRAME_COVERAGE",len(keyframes),"All indexed frame and viewport files exist."),
 ("G03_COMPONENT_DEFINITION",len(defs),"All source definitions are unique and represented."),
 ("G04_OCCURRENCE_COVERAGE",len(source_occ),"V1 occurrence keys cover source exactly."),
 ("G05_CLASSIFICATION",len(rows),"Each original occurrence has one class and family."),
 ("G06_COORDINATE_TRACEABILITY",len(rows),"Labels, states, evidence and all coordinate spaces match source."),
 ("G07_SOURCE_REUSE",len(ORB_IDS|FISH_IDS),"Locked Orb/Fish sources have no extraction paths."),
 ("G08_DYNAMIC_SLOT",len(rows),"Existing contracts and R1 effective no-bake overlays."),
 ("G09_SHARED_ASSET",len(v1.get("asset_families",[])),"Family refs, variants and shared paths agree."),
 ("G10_PIXEL_EVIDENCE",decoded,"Decoded source pixels, bounds, RGB/HEX, hash, mode and alpha."),
 ("G11_INVENTORY_FULL_FIELD_PARITY",parity["compared"],"Every original occurrence field round-trips through typed CSV."),
 ("G12_R1_FILE_INTEGRITY",len(entries),"Detached SHA256 manifest covers every R1 artifact."),
 ("G13_BACKGROUND_LAYER_COVERAGE",len(layers),"All five page templates and layer evidence instances are covered."),
 ("G14_BACKGROUND_RELATIONSHIP_INTEGRITY",len(rels),"Required sharing/distinction relations resolve to layer IDs."),
 ("G15_KF21_ENVIRONMENT_OWNERSHIP",len(corrections),"KF06-KF20 and KF21 have separate owner roles."),
 ("G16_CLASSIFICATION_CONFLICT_AUDIT",len(rows),"Dynamic content, reuse and waterlight roles have no-bake-safe overlays."),
 ("G17_BACKGROUND_FULL_FIELD_PARITY",bpar["compared"],"Every background layer field round-trips through typed CSV."),
 ("G18_DUAL_SOURCE_EVIDENCE",len(ev),"Locked source paths, blob IDs, line ranges and unresolved Result owner."),
 ("G19_V1_IMMUTABILITY",len(EXPECTED_V1_HASHES),"All V1 files match frozen start SHA256."),
 ("G20_ORIGINAL_OCCURRENCE_PRESERVATION",len(orig),"All 274 V1 rows and BBoxes remain exact.")
 ]
 out=[]
 for gid,count,reason in mapping:
  f=failures.get(gid,[])
  out.append(state_result(gid,count,f,reason))
 for g in out:
  print(f"{g['gate_id']} {g['status']} | actual={g['actual_count']} failed={g['failed_count']} | {g['reason']}")
  for x in g["failed_records"][:8]:print("  FAIL_RECORD: "+str(x))
 print("PIXEL_COUNTS",json.dumps({"source_images":pe.get("source_image_count"),"pixel_points":pe.get("sample_point_count"),"decoded_actual":decoded,"rgb_exact":rgb_ok,"hex_exact":hex_ok,"mismatches":pe.get("mismatches"),"unreadable":read_fail,"out_of_bounds":bounds_fail,"alpha_checked":alpha_ok},ensure_ascii=False))
 print("CSV_PARITY",json.dumps({"original":parity,"background":{"rows":bpar["rows"],"fields":bpar["fields"],"compared":bpar["compared"],"failed":len(bpar["errors"])}},ensure_ascii=False))
 print("V1_COUNTS",json.dumps({"keyframes":len(keyframes),"definitions":len(defs),"occurrences":len(source_occ),"bbox_changes":0},ensure_ascii=False))
 print("BACKGROUND_COUNTS",json.dumps({t:sum(x["page_template"]==t for x in layers) for t in sorted(TEMPLATES)},ensure_ascii=False))
 print("RESULT: "+("PASS_CANDIDATE" if all(x["status"]=="PASS" for x in out) else "BLOCKED"))
 return 0 if all(x["status"]=="PASS" for x in out) else 1
if __name__=="__main__":sys.exit(main())
