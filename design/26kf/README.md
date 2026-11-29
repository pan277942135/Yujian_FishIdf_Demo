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
