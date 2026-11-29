# 26KF visual structure package

Version: V1.1
Status: PASS_CANDIDATE
Task: YUJIAN_26KF_VISUAL_STRUCTURE_EXTRACTION_P0_01_V1_1

## Source and canonical IDs

Only source: ../references/26KF_HighRes_Overview.png (2048×1327; SHA-256 55fae4da07a9d7880b535d470c71bc7f123e7a608810fe5dfe989055a3060e53). The source labels its panels KF00–KF25; this package preserves source_label and maps canonical KF01–KF26 to source labels KF00–KF25. Bottom-right P0-01 timing panel is an annotation, not a 27th frame.

## Coordinate spaces

L0 Atlas: locked PNG pixels, origin top-left. L1 Frame: exact, unscaled crop, including the KF label strip. L2 Viewport: displayed application page area below the atlas title strip; dimensions are not native screen resolution. L3 Parent-local: component coordinates relative to its direct parent. L4 Normalized: each coordinate normalized against its declared parent, six decimal places.

Native device resolution, density, dp, safe-area insets, breakpoints, minimum and maximum sizes remain unknown.

## Files

- keyframes/KF01.png through KF26.png: independent 1:1 source crops; reference only.
- keyframes/viewports: displayed page viewport crops; reference only.
- keyframes/KF_CONTACT_SHEET.png: 26-frame 1:1 contact sheet.
- maps/26KF_REGION_MAP.svg: editable layers and relative source-image link.
- maps/26KF_KEYFRAME_INDEX.json: frame labels, coordinates, viewports, state evidence.
- maps/26KF_COMPONENT_MAP.json: stable component IDs, coordinate instances and visual reuse markers.
- maps/26KF_LAYER_MAP.json: observed visual ordering/overlap vs unresolved runtime layer.
- maps/26KF_RESPONSIVE_CONSTRAINT_MAP.json: evidence-based candidate constraints; unknowns preserved.
- qa/26KF_REGION_OVERLAY.png: source-aligned audit overlay.
- qa/26KF_VISUAL_STRUCTURE_REPORT.md: audit and acceptance evidence.
- qa/SHA256SUMS_P0_01: hashes for all deliverable files except the manifest itself.

These PNGs are analysis references only; they are not production assets and must not be used as Android dp.

## P0-01 R1｜SVG Component Coverage Closure

Status: `PASS_CANDIDATE` pending independent visual review.

- The editable SVG maps all 274 `Component Map` occurrences to one stable group each, using `occ-{KF_ID}-{COMPONENT_ID}`. Each group carries the canonical KF, component type, evidence level, confidence, state, source atlas bbox and parent component ID where present.
- All bounds use `bbox_atlas` coordinates. The original 146 marker geometries remain unchanged; 102 missing UI occurrence bounds were added. The existing `VP_KF01`–`VP_KF26` rectangles are retained and nested in their matching `CMP_PAGE_VIEWPORT` groups.
- Page Shell UI, Camera UI and Recognition UI have separate Inkscape layers. Existing Photo, Orb/WaterLight, Fish/Contour, Glyph/Result and Viewport layers remain available for isolated review. The layer and DOM order is an audit organization aid and is not runtime Z-order evidence.
- `CMP_FISH_MASK` remains a definition with zero occurrences; no mask geometry is fabricated. Native dp, density, safe area, breakpoints and runtime layout remain unresolved where the evidence does not supply them.
- Run the standard-library verifier from the repository root. The R1 audit records the external GitHub evidence required for a complete status: `python3 design/26kf/qa/verify_26kf_svg_coverage.py --commit-sha 66c47dcfb937927b0dba8fae96cac5aa5b119267 --remote-head-sha 66c47dcfb937927b0dba8fae96cac5aa5b119267 --main-before-sha d17c53dfcee7b09b6e2224fdb598d0faaa23c60f --main-after-sha d17c53dfcee7b09b6e2224fdb598d0faaa23c60f`. In a full checkout the two `--remote-baseline-blob` flags used by this execution are unnecessary; all image bytes are available locally. The verifier checks JSON/SVG pairs, stable IDs, coordinates, parent and layer relations, 26 frame/viewport identities, source-image SHA-256, manifest coverage and an Inkscape headless render. Issue #14 records the final branch tip after audit finalization.
- R1 machine-generated evidence: `qa/26KF_SVG_COVERAGE_AUDIT_R1.json`. The original V1.1 data extraction and audit remain intact in `qa/26KF_VISUAL_STRUCTURE_REPORT.md`.
