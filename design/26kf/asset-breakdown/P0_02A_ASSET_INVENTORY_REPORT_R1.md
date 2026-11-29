# P0-02A Static Asset Inventory R1

Task: YUJIAN_26KF_P0_02A_R1_BACKGROUND_OWNERSHIP_PIXEL_PARITY_CLOSURE

## Scope and protection
R1 adds correction overlays and a layered environment inventory. It does not extract production assets, alter 274 V1 occurrences, modify P0-01 inputs, or start P0-02B. Original V1 files remain unchanged.
- Frozen parent commit: 1088b2e9d1c2eab501d1f91cfb55bd7283747c35
- Copied source data: 274 occurrences, 26 component definitions, 26 keyframes.
- CSV cells are canonical JSON literals, preserving nested values, null, empty strings, booleans and numeric types.

## Background and decoration layer coverage

| Page template | Layers | Static/material candidates | Dynamic/content exclusions | Decoration/unresolved |
|---|---:|---:|---:|---:|
| HOME | 6 | 1 | 5 | 4 |
| FISH_CAPTURE | 2 | 0 | 2 | 1 |
| FISH_RECOGNITION | 6 | 1 | 5 | 1 |
| RESULT_HERO | 7 | 1 | 6 | 4 |
| RESULT_DETAIL | 9 | 2 | 7 | 4 |

Layers are isolated candidates and specifications, not production crops. Flattened-frame extraction remains prohibited.

## Pixel evidence
- Source images decoded: 8.
- Sample points: 86; exact RGB/HEX matches: 86.
- Native PNG channels and alpha are retained. Full records: pixel_evidence/P0_02A_PIXEL_EVIDENCE_R1.json.
- V1 corrections: KF01 three y=249 samples are adjacent carousel content; all KF02 samples fall inside Camera Viewfinder; KF22 edge samples remain composite/unresolved. Pixel equality does not make them background evidence.

## KF21 ownership correction
- Original observation remains CMP_PERIMETER_WATERLIGHT, state page-environment, viewport bbox [4,20,214,370].
- Effective role RESULT_PAGE_ENVIRONMENT; implementation_owner UNRESOLVED; source_reuse_status UNVERIFIED; photo_perimeter_renderer_owner false.
- KF06-KF20 remain 15 PHOTO_PERIMETER_EFFECT occurrences and are distinct from KF21.
- Locked AI Orb source audit shows PerimeterWaterLightRenderer follows rounded-photo bounds; Tab2 background renderers are explicitly scoped to Tab2. No direct Result-page environment owner was found. Evidence includes commit, tree, blob SHA and lines in P0_02A_OWNERSHIP_CORRECTIONS_R1.json.

## Background relationship decisions
- HOME vs RESULT_HERO base: SHARED_CANDIDATE_UNVERIFIED.
- FISH_CAPTURE vs FISH_RECOGNITION: SHARED_CANDIDATE_UNVERIFIED; capture candidate pixels are Camera Preview.
- Recognition photo perimeter vs page base: DISTINCT.
- RESULT_HERO vs RESULT_DETAIL: SHARED_CANDIDATE_UNVERIFIED; detail is card-occluded.
- Detail card surface, card decoration and outer bubbles are independent records.
- No palette-only relationship is promoted to SHARED_CONFIRMED.
- Per-frame BBoxes and same-coordinate RGB comparisons are recorded in each layer; silhouette and motion remain unverified from stills.

## Gates
Run python3 design/26kf/asset-breakdown/verify_p0_02a_inventory_r1.py from the repository root. It computes G01-G20 from source files and emitted artifacts and reports counts, failed records and reasons; no status is stored as an input.

## Outstanding source questions
- P1 — KF21 result environment owner unresolved. Locked source search found no direct result-page renderer. Do not bind KF21 to the photo-perimeter renderer or Tab2 background. Trace target result-page source or retain explicit unresolved ownership.
- P1 — Capture page base and Result Detail outer material separation incomplete. KF02 is viewfinder-dominated and KF22-KF26 expose narrow gutters. Do not extract a flattened crop; inspect clean source states.
- P2 — Particle geometry/motion unresolved from still images. No particle count or motion is frozen.

Gate summary is emitted by verifier execution. Final PASS_CANDIDATE is allowed only when all G01-G20 pass; unresolved owners remain explicit.
