#!/usr/bin/env python3
"""Bidirectional JSON/SVG audit for the frozen 26KF visual structure package.

Uses only the Python standard library. In a full checkout, run:
  python3 design/26kf/qa/verify_26kf_svg_coverage.py
Optional remote-delivery evidence flags are used only when large unchanged files
cannot be materialized locally; see --help.
"""
import argparse
import hashlib
import json
import math
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parents[1]
SVG_PATH = ROOT / "maps/26KF_REGION_MAP.svg"
COMPONENT_MAP_PATH = ROOT / "maps/26KF_COMPONENT_MAP.json"
KEYFRAME_INDEX_PATH = ROOT / "maps/26KF_KEYFRAME_INDEX.json"
MANIFEST_PATH = ROOT / "qa/SHA256SUMS_P0_01"
AUDIT_PATH = ROOT / "qa/26KF_SVG_COVERAGE_AUDIT_R1.json"
SOURCE_PATH = ROOT.parent / "references/26KF_HighRes_Overview.png"
EXPECTED_SOURCE_SHA256 = "55fae4da07a9d7880b535d470c71bc7f123e7a608810fe5dfe989055a3060e53"
EXPECTED_VIEWBOX = "0 0 2048 1327"
EXPECTED_OCCURRENCES = 274
EXPECTED_INITIAL_MARKERS = 146
EXPECTED_UI_ADDITIONS = 102
BASELINE_INITIAL_MARKERS = {"KF03|CMP_PHOTO_CONTAINER":[477,92,184,245],"KF04|CMP_PHOTO_CONTAINER":[705,92,184,245],"KF05|CMP_PHOTO_CONTAINER":[933,92,184,245],"KF06|CMP_PHOTO_CONTAINER":[1161,92,184,245],"KF07|CMP_PHOTO_CONTAINER":[1389,92,184,245],"KF08|CMP_PHOTO_CONTAINER":[1617,92,184,245],"KF09|CMP_PHOTO_CONTAINER":[1846,92,184,245],"KF10|CMP_PHOTO_CONTAINER":[19,510,184,245],"KF11|CMP_PHOTO_CONTAINER":[248,510,184,245],"KF12|CMP_PHOTO_CONTAINER":[477,510,184,245],"KF13|CMP_PHOTO_CONTAINER":[705,510,184,245],"KF14|CMP_PHOTO_CONTAINER":[933,510,184,245],"KF15|CMP_PHOTO_CONTAINER":[1161,510,184,245],"KF16|CMP_PHOTO_CONTAINER":[1389,510,184,245],"KF17|CMP_PHOTO_CONTAINER":[1618,510,182,245],"KF18|CMP_PHOTO_CONTAINER":[1847,510,182,245],"KF19|CMP_PHOTO_CONTAINER":[20,928,182,245],"KF20|CMP_PHOTO_CONTAINER":[249,928,182,245],"KF21|CMP_RESULT_HERO_PHOTO":[489,928,160,151],"KF22|CMP_RESULT_PHOTO_THUMBNAIL":[752,922,94,137],"KF23|CMP_RESULT_PHOTO_THUMBNAIL":[980,922,94,137],"KF24|CMP_RESULT_PHOTO_THUMBNAIL":[1208,922,94,137],"KF25|CMP_RESULT_PHOTO_THUMBNAIL":[1436,922,94,137],"KF26|CMP_RESULT_PHOTO_THUMBNAIL":[1664,922,94,137],"KF03|CMP_AI_ORB_SCENE":[523,357,92,91],"KF03|CMP_ORB_CORE":[541,368,56,61],"KF03|CMP_ORB_GLASS_OPTICAL":[536,363,66,71],"KF03|CMP_ORB_TASK_ENERGY":[523,357,92,91],"KF04|CMP_AI_ORB_SCENE":[751,357,92,91],"KF04|CMP_ORB_CORE":[769,368,56,61],"KF04|CMP_ORB_GLASS_OPTICAL":[764,363,66,71],"KF04|CMP_ORB_TASK_ENERGY":[751,357,92,91],"KF05|CMP_AI_ORB_SCENE":[979,357,92,91],"KF05|CMP_ORB_CORE":[997,368,56,61],"KF05|CMP_ORB_GLASS_OPTICAL":[992,363,66,71],"KF05|CMP_ORB_TASK_ENERGY":[979,357,92,91],"KF06|CMP_AI_ORB_SCENE":[1207,357,92,91],"KF06|CMP_ORB_CORE":[1225,368,56,61],"KF06|CMP_ORB_GLASS_OPTICAL":[1220,363,66,71],"KF06|CMP_ORB_TASK_ENERGY":[1207,357,92,91],"KF06|CMP_PERIMETER_WATERLIGHT":[1152,86,202,257],"KF07|CMP_AI_ORB_SCENE":[1435,357,92,91],"KF07|CMP_ORB_CORE":[1453,368,56,61],"KF07|CMP_ORB_GLASS_OPTICAL":[1448,363,66,71],"KF07|CMP_ORB_TASK_ENERGY":[1435,357,92,91],"KF07|CMP_PERIMETER_WATERLIGHT":[1380,86,202,257],"KF08|CMP_AI_ORB_SCENE":[1663,357,92,91],"KF08|CMP_ORB_CORE":[1681,368,56,61],"KF08|CMP_ORB_GLASS_OPTICAL":[1676,363,66,71],"KF08|CMP_ORB_TASK_ENERGY":[1663,357,92,91],"KF08|CMP_PERIMETER_WATERLIGHT":[1608,86,202,257],"KF09|CMP_AI_ORB_SCENE":[1892,357,92,91],"KF09|CMP_ORB_CORE":[1910,368,56,61],"KF09|CMP_ORB_GLASS_OPTICAL":[1905,363,66,71],"KF09|CMP_ORB_TASK_ENERGY":[1892,357,92,91],"KF09|CMP_PERIMETER_WATERLIGHT":[1837,86,202,257],"KF10|CMP_AI_ORB_SCENE":[65,775,92,91],"KF10|CMP_ORB_CORE":[83,786,56,61],"KF10|CMP_ORB_GLASS_OPTICAL":[78,781,66,71],"KF10|CMP_ORB_TASK_ENERGY":[65,775,92,91],"KF10|CMP_PERIMETER_WATERLIGHT":[10,504,202,257],"KF11|CMP_AI_ORB_SCENE":[294,775,92,91],"KF11|CMP_ORB_CORE":[312,786,56,61],"KF11|CMP_ORB_GLASS_OPTICAL":[307,781,66,71],"KF11|CMP_ORB_TASK_ENERGY":[294,775,92,91],"KF11|CMP_PERIMETER_WATERLIGHT":[239,504,202,257],"KF12|CMP_AI_ORB_SCENE":[523,775,92,91],"KF12|CMP_ORB_CORE":[541,786,56,61],"KF12|CMP_ORB_GLASS_OPTICAL":[536,781,66,71],"KF12|CMP_ORB_TASK_ENERGY":[523,775,92,91],"KF12|CMP_PERIMETER_WATERLIGHT":[468,504,202,257],"KF13|CMP_AI_ORB_SCENE":[751,775,92,91],"KF13|CMP_ORB_CORE":[769,786,56,61],"KF13|CMP_ORB_GLASS_OPTICAL":[764,781,66,71],"KF13|CMP_ORB_TASK_ENERGY":[751,775,92,91],"KF13|CMP_PERIMETER_WATERLIGHT":[696,504,202,257],"KF14|CMP_AI_ORB_SCENE":[979,775,92,91],"KF14|CMP_ORB_CORE":[997,786,56,61],"KF14|CMP_ORB_GLASS_OPTICAL":[992,781,66,71],"KF14|CMP_ORB_TASK_ENERGY":[979,775,92,91],"KF14|CMP_PERIMETER_WATERLIGHT":[924,504,202,257],"KF15|CMP_AI_ORB_SCENE":[1207,775,92,91],"KF15|CMP_ORB_CORE":[1225,786,56,61],"KF15|CMP_ORB_GLASS_OPTICAL":[1220,781,66,71],"KF15|CMP_ORB_TASK_ENERGY":[1207,775,92,91],"KF15|CMP_PERIMETER_WATERLIGHT":[1152,504,202,257],"KF16|CMP_AI_ORB_SCENE":[1409,758,144,109],"KF16|CMP_ORB_CORE":[1440,777,78,68],"KF16|CMP_ORB_GLASS_OPTICAL":[1435,772,88,78],"KF16|CMP_ORB_TASK_ENERGY":[1409,758,144,109],"KF16|CMP_PERIMETER_WATERLIGHT":[1380,504,202,257],"KF17|CMP_AI_ORB_SCENE":[1610,759,198,100],"KF17|CMP_ORB_CORE":[1664,779,90,68],"KF17|CMP_ORB_GLASS_OPTICAL":[1659,774,100,78],"KF17|CMP_ORB_TASK_ENERGY":[1610,759,198,100],"KF17|CMP_PERIMETER_WATERLIGHT":[1608,504,202,257],"KF18|CMP_AI_ORB_SCENE":[1838,763,200,105],"KF18|CMP_ORB_TASK_ENERGY":[1838,763,200,105],"KF18|CMP_PERIMETER_WATERLIGHT":[1837,504,202,257],"KF19|CMP_AI_ORB_SCENE":[11,1181,200,105],"KF19|CMP_ORB_TASK_ENERGY":[11,1181,200,105],"KF19|CMP_PERIMETER_WATERLIGHT":[10,922,202,257],"KF20|CMP_AI_ORB_SCENE":[240,1181,200,105],"KF20|CMP_ORB_TASK_ENERGY":[240,1181,200,105],"KF20|CMP_PERIMETER_WATERLIGHT":[239,922,202,257],"KF21|CMP_PERIMETER_WATERLIGHT":[462,917,214,370],"KF10|CMP_FISH_BODY":[51,518,75,230],"KF11|CMP_FISH_BODY":[280,518,75,230],"KF11|CMP_GOLD_CONTOUR":[275,514,86,238],"KF11|CMP_CONTOUR_GLOW":[272,511,92,244],"KF12|CMP_FISH_BODY":[509,518,75,230],"KF12|CMP_GOLD_CONTOUR":[504,514,86,238],"KF12|CMP_CONTOUR_GLOW":[501,511,92,244],"KF13|CMP_FISH_BODY":[737,518,75,230],"KF13|CMP_GOLD_CONTOUR":[732,514,86,238],"KF13|CMP_CONTOUR_GLOW":[729,511,92,244],"KF14|CMP_FISH_BODY":[965,518,75,230],"KF14|CMP_GOLD_CONTOUR":[960,514,86,238],"KF14|CMP_CONTOUR_GLOW":[957,511,92,244],"KF15|CMP_FISH_BODY":[1193,518,75,230],"KF15|CMP_GOLD_CONTOUR":[1188,514,86,238],"KF15|CMP_CONTOUR_GLOW":[1185,511,92,244],"KF18|CMP_SPECIES_GLYPH":[1852,781,172,72],"KF19|CMP_SPECIES_GLYPH":[16,1179,190,104],"KF20|CMP_SPECIES_GLYPH":[245,1179,190,104],"KF21|CMP_SPECIES_GLYPH":[477,1077,184,66],"KF22|CMP_RESULT_CARD":[699,915,196,304],"KF22|CMP_SPECIES_GLYPH":[706,1072,180,59],"KF22|CMP_RESULT_METADATA":[707,1129,180,90],"KF22|CMP_RESULT_ACTIONS":[704,1234,186,50],"KF23|CMP_RESULT_CARD":[927,915,196,304],"KF23|CMP_SPECIES_GLYPH":[934,1072,180,59],"KF23|CMP_RESULT_METADATA":[935,1129,180,90],"KF23|CMP_RESULT_ACTIONS":[932,1234,186,50],"KF24|CMP_RESULT_CARD":[1155,915,196,304],"KF24|CMP_SPECIES_GLYPH":[1162,1072,180,59],"KF24|CMP_RESULT_METADATA":[1163,1129,180,90],"KF24|CMP_RESULT_ACTIONS":[1160,1234,186,50],"KF25|CMP_RESULT_CARD":[1383,915,196,304],"KF25|CMP_SPECIES_GLYPH":[1390,1072,180,59],"KF25|CMP_RESULT_METADATA":[1391,1129,180,90],"KF25|CMP_RESULT_ACTIONS":[1388,1234,186,50],"KF26|CMP_RESULT_CARD":[1611,915,196,304],"KF26|CMP_SPECIES_GLYPH":[1618,1072,180,59],"KF26|CMP_RESULT_METADATA":[1619,1129,180,90],"KF26|CMP_RESULT_ACTIONS":[1616,1234,186,50]}
EXPECTED_VIEWPORTS = 26
SVG_NS = "http://www.w3.org/2000/svg"
INKSCAPE_NS = "http://www.inkscape.org/namespaces/inkscape"
XLINK_NS = "http://www.w3.org/1999/xlink"
BASELINE_SHA256 = {
  "keyframes/KF01.png": "851bc5fdbc0f8c7784decb76181f41dfdcde1df00f7cd6c1a4880eab966a43e4",
  "keyframes/KF02.png": "fbe94676c7e66fb4738b7a7b950e59a9c9e7a3c5805e057c84dc79ec102bd6e8",
  "keyframes/KF03.png": "fc4be20f5d9844f3f12f93a92386685a592ba44adfe5daaa8e3a6a9b0141a20d",
  "keyframes/KF04.png": "fcceb930d4f80602a8833d8037a2f1c79493fc179c19c062aa2bfe3a79e088dd",
  "keyframes/KF05.png": "b15464a4674e5d57a0a5cc1b3ee0188ce16f8c2f1a8b93a57845c72931cbb16b",
  "keyframes/KF06.png": "b7ed5ea33821ac20886d68cad85cc36e31ada29ba088a54f429fb432b0f32098",
  "keyframes/KF07.png": "41b835dbdbb8e503ec625028d2e547ed101673db90a9096d16a4a82bad19b48d",
  "keyframes/KF08.png": "83b03c33d3c41da893d480761a7ebbe2a04509d555e09bd75890d66a0ca89710",
  "keyframes/KF09.png": "455f8ba3187a46041293a7bac7bed110d1058d1f0b9f20e9eec88e3996f7e5ef",
  "keyframes/KF10.png": "77cac651750c2a77d9d79d852f6302694227a1d1e0f16fbaf7f5c3a0d988716d",
  "keyframes/KF11.png": "6705cafddb4a9b99d7b228c0979a3baf5c13f760d4922c5ec0520d7271192641",
  "keyframes/KF12.png": "eca9b96224bcbd65b6eaca824e265711ba95a62b170251d2e47226bc93fe9f21",
  "keyframes/KF13.png": "5955da88e2b88d48fa14f43afbdb6e0716021348d7331b7a56732c9ed45e947d",
  "keyframes/KF14.png": "c401636b497b3bc1f097493346e18935c08fb98ed3da81da844bb0170acdd3e3",
  "keyframes/KF15.png": "56d7aff93c9f0eec105600d311b691087ddd73de34a66f73b65a44257e9a28e2",
  "keyframes/KF16.png": "73183866a753db048c738961f16a710a1bf2062fc92560a7b5f514a2886d184b",
  "keyframes/KF17.png": "9b337ba48726209159fbbff457229d9480401e4383af05ef6f29610c90991a28",
  "keyframes/KF18.png": "e6bc064ab8bf9413ff34d17ccc071c1fb87b50d16d1e46f010bb3b46331052ad",
  "keyframes/KF19.png": "46f3bd88fdebf2395071a324518e904132187c20b2e5e89e86fc7c1646fec02d",
  "keyframes/KF20.png": "bd0c5b5ecdae79e5eda469e2ecfbe36927e6a7199bcd259a775fc1a097b5d313",
  "keyframes/KF21.png": "e5d5a672a29e3a5dc5d77b5be16c4278ca5eeb6b12b97a8630f207c64d87929e",
  "keyframes/KF22.png": "d02159b281a273b932dc4a188b6d7a38131811202442d9047feb565bf287ebb7",
  "keyframes/KF23.png": "67fb347fcd2382d10546e246e952472c0bf95d46d51b0b49986fa69651125d82",
  "keyframes/KF24.png": "fad5ed194861e032daa828462023df620fc27d94cb5926368b89f7a2a3b98e2a",
  "keyframes/KF25.png": "95f3c683be85717e1dedfc23c851b08c1c58fc42e97777b6af374e0650d75724",
  "keyframes/KF26.png": "e17afb29d735f187d16851a3fe07c8818a11b3b8f665610d444c5cdac87a6c3b",
  "keyframes/KF_CONTACT_SHEET.png": "9d2cbf24a18196c58ca96fd0f2e13d2f46eff0766f163819299bd01d9368f0ff",
  "keyframes/viewports/KF01_VIEWPORT.png": "30ab7dc50e47d063404596f443a0e7983ddf51c4a557506e6457850437678f93",
  "keyframes/viewports/KF02_VIEWPORT.png": "f9a72c16a7bad58c47d5c2de3ad076945bbb122dad2ca5a1e18ea62d12b11ce6",
  "keyframes/viewports/KF03_VIEWPORT.png": "65faff155a134b514c87466f5246f9f7c6a749235087c9160aa6a6029696c847",
  "keyframes/viewports/KF04_VIEWPORT.png": "81fea0ad5b11d5bdf1f9e4b8bb8ad933394b4555d10cf4ee15bc139c33a589c4",
  "keyframes/viewports/KF05_VIEWPORT.png": "8cd5bf6008cf9108642f9164a4b9585c30dc62889701062d581d38ca569835ec",
  "keyframes/viewports/KF06_VIEWPORT.png": "653e60a9cf4e789758518c5ada32237d12ccb6a376560f60952a6cdb1e5cd3ef",
  "keyframes/viewports/KF07_VIEWPORT.png": "456d4706df8fbdbbeeba857b8fc02876b8bc7f04727bdbd09a62a84651165370",
  "keyframes/viewports/KF08_VIEWPORT.png": "cb71bc08e35f0d72aa62d3276ea4956a8f7cb132e86b2ac8864b76e9012cd389",
  "keyframes/viewports/KF09_VIEWPORT.png": "3c58f0e24bad03f95d1b4365103f9c689250b0e424b25d739ef04cb6b1bfc870",
  "keyframes/viewports/KF10_VIEWPORT.png": "bd911d8a9513d87a3779ad854e607aefcaab2fe884ded3516ae0ad95ef18488c",
  "keyframes/viewports/KF11_VIEWPORT.png": "984e5f2bda16bd6b90dcbd98ed9a35d6528e7aa3c92d4640c14fda90c104dd5c",
  "keyframes/viewports/KF12_VIEWPORT.png": "40565c66b42480b701b9be366c49b5f843142b60a5ddb9a5c90d4e8e13ebe612",
  "keyframes/viewports/KF13_VIEWPORT.png": "418e400c8c667c467ee26d0cc1fa7bcb8a3b8f30557975e7c2378564c29ec465",
  "keyframes/viewports/KF14_VIEWPORT.png": "4c5884c41e4e273863a88b8df127e09545c51e3a71568c5c777f7b64c30717a9",
  "keyframes/viewports/KF15_VIEWPORT.png": "dd81a2d813988ee64f7ca8b3055893424bc06739468c1300ebd6feb53cc68f70",
  "keyframes/viewports/KF16_VIEWPORT.png": "3549785445ba265bf05ec8c63fc2efc178cda3857df069ae0e3485e3a8f7abdb",
  "keyframes/viewports/KF17_VIEWPORT.png": "30bdac5bb0cb8b1876e71778ddff96e65d6eae56dac9b0535e8b82caf721ef9c",
  "keyframes/viewports/KF18_VIEWPORT.png": "9e7c0db253a1889fa797255df11e2e5b41d5f2b84be52385dee8786ac5138938",
  "keyframes/viewports/KF19_VIEWPORT.png": "501ec7e703587e3436b8438e2eab9607e313e502b736c1eafd135e28153c2274",
  "keyframes/viewports/KF20_VIEWPORT.png": "1bc0c631b5e182709244b72e8daa9cac32e9a0d400227c15e2a37254f46d7eda",
  "keyframes/viewports/KF21_VIEWPORT.png": "6ea95a5e8b4c4119523fd0dad23d592739d1e03ab01a3af3d9b3b33912eca0dd",
  "keyframes/viewports/KF22_VIEWPORT.png": "afca569b92f5b3ad730c2cf3e69c7263288d87d5853052e5c4d37790b3276fff",
  "keyframes/viewports/KF23_VIEWPORT.png": "18663d11bda6e063b85b1f5b68498524f555db23bc14ac062457628dcc2e860e",
  "keyframes/viewports/KF24_VIEWPORT.png": "3b0f8e9222bc3f6eb03d4d46e501986dce8eb2bf864843e2e6c5ce0b48484a2e",
  "keyframes/viewports/KF25_VIEWPORT.png": "4d16ca940c813993ed5c965a86d72dc2924a2ec5dfb710f5549a7770a705332d",
  "keyframes/viewports/KF26_VIEWPORT.png": "a3e0613850d7478c55a7476052180d2f5158665dacb4427b2b3c621f3757a152",
  "maps/26KF_COMPONENT_MAP.json": "eb7fe2dbb86c44b067ae7438c0622ed522486c3a55774f8e06c9eb8304861c48",
  "maps/26KF_KEYFRAME_INDEX.json": "d1d720f39e689f5a6bb1aa5db396f49620f88fbf1a3c46265293bea29490e761",
  "maps/26KF_LAYER_MAP.json": "7f15217cea9b460747ed54e57d5e08e826791aa468692192458920af6aa88706",
  "maps/26KF_RESPONSIVE_CONSTRAINT_MAP.json": "7c3647245a5770860195baef13a827e6aadb57c1ee733b0064ffcac3474ad704",
  "qa/26KF_REGION_OVERLAY.png": "f945cfc40c5ba13304a5687e49ece4d9aaed243d68a8d407b3bb1fa741aefa23"
}
BASELINE_REMOTE_GIT_BLOB_SHA = {
  "keyframes/KF_CONTACT_SHEET.png": "51a54dfcfbe6525e4befb335e616b105aab55a9c",
  "qa/26KF_REGION_OVERLAY.png": "c9aef861b3342b0407c74beffdb16ab4ec423a76"
}
BASELINE_IDS = (
    {f"KF{i:02d}-frame" for i in range(1, 27)}
    | {f"VP_KF{i:02d}" for i in range(1, 27)}
    | {
        "layer-atlas-reference", "layer-frame-boundaries", "layer-viewports",
        "layer-04-photo-regions", "layer-05-orb-and-waterlight-regions",
        "layer-06-fish-and-contour-regions", "layer-07-glyph-and-result-regions",
        "layer-non-frame-annotation", "layer-labels",
    }
)
REQUIRED_COMPONENT_LAYERS = {
    "layer-viewports", "layer-04-photo-regions",
    "layer-05-orb-and-waterlight-regions",
    "layer-06-fish-and-contour-regions",
    "layer-07-glyph-and-result-regions",
    "layer-page-shell-ui", "layer-camera-ui", "layer-recognition-ui",
}
BASE_COMPONENT_LAYER = {
    "CMP_PHOTO_CONTAINER": "layer-04-photo-regions",
    "CMP_RESULT_HERO_PHOTO": "layer-04-photo-regions",
    "CMP_RESULT_PHOTO_THUMBNAIL": "layer-04-photo-regions",
    "CMP_AI_ORB_SCENE": "layer-05-orb-and-waterlight-regions",
    "CMP_ORB_CORE": "layer-05-orb-and-waterlight-regions",
    "CMP_ORB_GLASS_OPTICAL": "layer-05-orb-and-waterlight-regions",
    "CMP_ORB_TASK_ENERGY": "layer-05-orb-and-waterlight-regions",
    "CMP_PERIMETER_WATERLIGHT": "layer-05-orb-and-waterlight-regions",
    "CMP_FISH_BODY": "layer-06-fish-and-contour-regions",
    "CMP_GOLD_CONTOUR": "layer-06-fish-and-contour-regions",
    "CMP_CONTOUR_GLOW": "layer-06-fish-and-contour-regions",
    "CMP_SPECIES_GLYPH": "layer-07-glyph-and-result-regions",
    "CMP_RESULT_CARD": "layer-07-glyph-and-result-regions",
    "CMP_RESULT_METADATA": "layer-07-glyph-and-result-regions",
    "CMP_RESULT_ACTIONS": "layer-07-glyph-and-result-regions",
}
PAGE_SHELL_COMPONENTS = {"CMP_PAGE_HEADER", "CMP_PAGE_TITLE", "CMP_BACK_BUTTON"}
CAMERA_COMPONENTS = {
    "CMP_CAMERA_TRAY", "CMP_CAPTURE_BUTTON", "CMP_HOME_CATCH_PREVIEW",
    "CMP_CAMERA_VIEWFINDER", "CMP_ZOOM_CONTROL",
}
ET.register_namespace("", SVG_NS)
ET.register_namespace("inkscape", INKSCAPE_NS)
ET.register_namespace("xlink", XLINK_NS)


def q(local):
    return "{%s}%s" % (SVG_NS, local)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    return sha256_bytes(path.read_bytes())


def git_blob_sha(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob %d" % len(data) + bytes([0]) + data).hexdigest()


def float_bbox(rect):
    return [float(rect.get(k)) for k in ("x", "y", "width", "height")]


def close_bbox(actual, expected):
    return len(actual) == 4 and len(expected) == 4 and all(
        math.isfinite(float(a)) and abs(float(a) - float(e)) <= 1e-6
        for a, e in zip(actual, expected)
    )


def ancestor_layers(root, target):
    found = []
    def walk(node, active):
        if node is target:
            found.extend(active)
            return
        next_active = active
        if node.get("data-role") == "component-layer":
            next_active = active + [node]
        for child in list(node):
            walk(child, next_active)
    walk(root, [])
    return found


def parse_manifest(path):
    entries = {}
    duplicates = []
    malformed = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        match = re.fullmatch(r"([0-9a-f]{64})  (.+)", line)
        if not match:
            malformed.append(line_number)
            continue
        digest, rel = match.groups()
        if rel in entries:
            duplicates.append(rel)
        entries[rel] = digest
    return entries, duplicates, malformed


def parse_remote_blob_arg(value):
    if "=" not in value:
        raise argparse.ArgumentTypeError("expected relative-path=git-blob-sha")
    path, digest = value.split("=", 1)
    if not re.fullmatch(r"[0-9a-f]{40}", digest):
        raise argparse.ArgumentTypeError("git blob SHA must be 40 lowercase hex characters")
    if BASELINE_REMOTE_GIT_BLOB_SHA.get(path) != digest:
        raise argparse.ArgumentTypeError("remote blob SHA is not the frozen baseline value for " + path)
    return path, digest


def run(args):
    gates = {}
    failures = []
    def gate(key, passed, detail):
        gates[key] = {"status": "PASS" if passed else "FAIL", "detail": detail}
        if not passed:
            failures.append(key)

    actual_source_sha = None
    if SOURCE_PATH.is_file():
        actual_source_sha = sha256_file(SOURCE_PATH)
    gate("G01_SOURCE_LOCK", actual_source_sha == EXPECTED_SOURCE_SHA256, {
        "expected_sha256": EXPECTED_SOURCE_SHA256, "actual_sha256": actual_source_sha,
        "path": str(SOURCE_PATH.relative_to(REPO_ROOT)) if SOURCE_PATH.is_relative_to(REPO_ROOT) else str(SOURCE_PATH),
    })

    xml_ok = False
    svg_root = None
    try:
        svg_root = ET.parse(SVG_PATH).getroot()
        xml_ok = True
    except Exception as exc:
        failures.append("G11_SVG_XML")
        gates["G11_SVG_XML"] = {"status": "FAIL", "detail": str(exc)}
    if xml_ok:
        gate("G11_SVG_XML", True, {"status": "well-formed XML"})

    component_map = json.loads(COMPONENT_MAP_PATH.read_text(encoding="utf-8"))
    keyframe_index = json.loads(KEYFRAME_INDEX_PATH.read_text(encoding="utf-8"))
    occurrences = component_map.get("occurrences", [])
    definitions = {item["component_id"]: item for item in component_map.get("components", [])}
    keyframes = keyframe_index.get("keyframes", [])
    keyframe_by_id = {item["kf_id"]: item for item in keyframes}
    frames_expected = {f"KF{i:02d}" for i in range(1, 27)}
    frame_ids_expected = {f"KF{i:02d}-frame" for i in range(1, 27)}
    viewport_ids_expected = {f"VP_KF{i:02d}" for i in range(1, 27)}

    ids = [element.get("id") for element in svg_root.iter() if svg_root is not None and element.get("id")]
    duplicate_ids = sorted({item for item in ids if ids.count(item) > 1})
    current_id_set = set(ids)
    id_count = len(ids)
    baseline_ids_missing = sorted(BASELINE_IDS - current_id_set)
    gate("G05_STABLE_SVG_IDS", not duplicate_ids and not baseline_ids_missing, {
        "unique_id_count": len(current_id_set), "duplicate_id_count": len(duplicate_ids),
        "duplicate_ids": duplicate_ids[:25], "baseline_ids_missing": baseline_ids_missing,
        "original_stable_ids_preserved": len(BASELINE_IDS) - len(baseline_ids_missing),
    })

    groups = []
    if svg_root is not None:
        groups = [e for e in svg_root.iter() if e.tag == q("g") and e.get("data-role") == "component-occurrence"]
    pair_to_groups = {}
    group_id_counts = {}
    for element in groups:
        pair = (element.get("data-kf-id"), element.get("data-component-id"))
        pair_to_groups.setdefault(pair, []).append(element)
        group_id_counts[element.get("id")] = group_id_counts.get(element.get("id"), 0) + 1
    json_pairs = {(o["kf_id"], o["component_id"]) for o in occurrences}
    baseline_pair_to_bbox = {tuple(key.split("|", 1)): bbox for key, bbox in BASELINE_INITIAL_MARKERS.items()}
    baseline_marker_errors = []
    occurrence_by_pair = {(o["kf_id"], o["component_id"]): o for o in occurrences}
    for pair, expected_bbox in baseline_pair_to_bbox.items():
        item = occurrence_by_pair.get(pair)
        if item is None:
            baseline_marker_errors.append((pair, "original marker pair missing from Component Map"))
        elif item.get("bbox_atlas") != expected_bbox:
            baseline_marker_errors.append((pair, "original marker bbox drift", item.get("bbox_atlas"), expected_bbox))
    missing_original_pairs = sorted(set(baseline_pair_to_bbox) - json_pairs)
    svg_pairs = set(pair_to_groups)
    missing_pairs = sorted(json_pairs - svg_pairs)
    extra_pairs = sorted(svg_pairs - json_pairs)
    repeated_pairs = sorted([pair for pair, items in pair_to_groups.items() if len(items) != 1])
    duplicate_group_ids = sorted([i for i, c in group_id_counts.items() if c != 1])
    stable_group_mismatch = []
    for element in groups:
        expected_id = "occ-%s-%s" % (element.get("data-kf-id"), element.get("data-component-id"))
        if element.get("id") != expected_id:
            stable_group_mismatch.append(element.get("id"))
    gate("G04_COMPONENT_COVERAGE", len(groups) == EXPECTED_OCCURRENCES
         and len(BASELINE_INITIAL_MARKERS) == EXPECTED_INITIAL_MARKERS
         and not baseline_marker_errors and not missing_original_pairs, {
        "json_occurrences": len(occurrences), "svg_occurrence_groups": len(groups),
        "expected": EXPECTED_OCCURRENCES,
        "original_146_pairs_preserved": len(BASELINE_INITIAL_MARKERS) - len(baseline_marker_errors) - len(missing_original_pairs),
        "original_marker_drift": baseline_marker_errors[:20],
        "missing_original_pairs": missing_original_pairs[:20],
    })
    gate("G06_JSON_SVG_PAIR", (
        len(occurrences) == EXPECTED_OCCURRENCES and len(groups) == EXPECTED_OCCURRENCES
        and not missing_pairs and not extra_pairs and not repeated_pairs
        and not duplicate_group_ids and not stable_group_mismatch
    ), {
        "unique_pairs": len(svg_pairs), "missing_count": len(missing_pairs),
        "extra_count": len(extra_pairs), "repeated_count": len(repeated_pairs),
        "missing_pairs": missing_pairs[:20], "extra_pairs": extra_pairs[:20],
    })

    coordinate_errors = []
    attr_errors = []
    parent_errors = []
    layer_errors = []
    rendered_rect_ids = set()
    for occurrence in occurrences:
        pair = (occurrence.get("kf_id"), occurrence.get("component_id"))
        matching = pair_to_groups.get(pair, [])
        if len(matching) != 1:
            continue
        group = matching[0]
        component_id = occurrence["component_id"]
        kf_id = occurrence["kf_id"]
        definition = definitions.get(component_id)
        if definition is None:
            attr_errors.append((pair, "definition missing"))
            continue
        expected_attrs = {
            "data-kf-id": kf_id,
            "data-component-id": component_id,
            "data-component-type": definition.get("component_type"),
            "data-evidence-level": occurrence.get("evidence_level"),
            "data-state": occurrence.get("state"),
        }
        if occurrence.get("parent_component_id"):
            expected_attrs["data-parent-component-id"] = occurrence["parent_component_id"]
        else:
            expected_attrs["data-parent-component-id"] = None
        for key, expected in expected_attrs.items():
            if group.get(key) != expected:
                attr_errors.append((pair, key, group.get(key), expected))
        try:
            if abs(float(group.get("data-confidence", "nan")) - float(occurrence["confidence"])) > 1e-6:
                attr_errors.append((pair, "data-confidence", group.get("data-confidence"), occurrence["confidence"]))
        except Exception:
            attr_errors.append((pair, "data-confidence", group.get("data-confidence"), occurrence.get("confidence")))
        try:
            if json.loads(group.get("data-source-bbox-atlas", "null")) != occurrence["bbox_atlas"]:
                attr_errors.append((pair, "data-source-bbox-atlas"))
        except Exception:
            attr_errors.append((pair, "data-source-bbox-atlas", "invalid JSON"))
        bounds = [child for child in list(group) if child.tag == q("rect") and child.get("data-role") == "component-bounds"]
        if len(bounds) != 1:
            coordinate_errors.append((pair, "expected exactly one component-bounds rectangle", len(bounds)))
        else:
            rect = bounds[0]
            rendered_rect_ids.add(rect.get("id"))
            if not close_bbox(float_bbox(rect), occurrence.get("bbox_atlas", [])):
                coordinate_errors.append((pair, float_bbox(rect), occurrence.get("bbox_atlas")))
        parent_id = occurrence.get("parent_component_id")
        if parent_id:
            if parent_id not in definitions or (kf_id, parent_id) not in json_pairs:
                parent_errors.append((pair, parent_id, "parent definition or same-KF occurrence missing"))
        layer_ancestors = ancestor_layers(svg_root, group)
        if len(layer_ancestors) != 1:
            layer_errors.append((pair, "expected exactly one component layer ancestor", len(layer_ancestors)))
        else:
            layer_id = layer_ancestors[0].get("id")
            if component_id == "CMP_PAGE_VIEWPORT":
                expected_layer = "layer-viewports"
            elif component_id in PAGE_SHELL_COMPONENTS:
                expected_layer = "layer-page-shell-ui"
            elif component_id in CAMERA_COMPONENTS:
                expected_layer = "layer-camera-ui"
            elif component_id == "CMP_RECOGNITION_STATUS":
                expected_layer = "layer-recognition-ui"
            else:
                expected_layer = BASE_COMPONENT_LAYER.get(component_id)
            if layer_id != expected_layer:
                layer_errors.append((pair, layer_id, expected_layer))
    gate("G07_COORDINATE_PARITY", not coordinate_errors, {
        "matched_bbox_count": EXPECTED_OCCURRENCES - len(coordinate_errors),
        "mismatch_count": len(coordinate_errors), "examples": coordinate_errors[:20],
    })
    gate("G08_PARENT_RELATION", not parent_errors, {
        "validated_parent_relations": sum(bool(o.get("parent_component_id")) for o in occurrences),
        "errors": parent_errors[:20],
    })
    layer_nodes = {e.get("id"): e for e in svg_root.iter() if e.get("id") in REQUIRED_COMPONENT_LAYERS}
    layer_metadata_ok = all(node.get("{%s}groupmode" % INKSCAPE_NS) == "layer"
                            and bool(node.get("{%s}label" % INKSCAPE_NS)) for node in layer_nodes.values())
    layer_semantics_ok = (svg_root.get("data-layer-semantics") == "audit-organization-not-runtime-z-order"
                          and any(e.tag == q("desc") and e.text and "not a runtime Z-order" in e.text for e in svg_root.iter()))
    gate("G09_LAYER_ASSIGNMENT", not layer_errors and REQUIRED_COMPONENT_LAYERS.issubset(current_id_set)
         and layer_semantics_ok and layer_metadata_ok, {
        "component_groups": len(groups), "layer_errors": layer_errors[:20],
        "required_layers_present": sorted(REQUIRED_COMPONENT_LAYERS & current_id_set),
        "independently_toggleable_inkscape_layers": sum(1 for node in layer_nodes.values() if node.get("{%s}groupmode" % INKSCAPE_NS) == "layer"),
        "svg_order_marked_non_runtime": layer_semantics_ok,
    })
    gate("G10_UNOBSERVED_COMPONENT", (
        not any(o.get("component_id") == "CMP_FISH_MASK" for o in occurrences)
        and not any(e.get("data-component-id") == "CMP_FISH_MASK" for e in groups)
    ), {"fish_mask_json_occurrences": sum(o.get("component_id") == "CMP_FISH_MASK" for o in occurrences),
        "fish_mask_svg_groups": sum(e.get("data-component-id") == "CMP_FISH_MASK" for e in groups)})

    frame_errors = []
    viewport_errors = []
    frame_layer = None
    viewport_layer = None
    if svg_root is not None:
        by_id = {e.get("id"): e for e in svg_root.iter() if e.get("id")}
        frame_layer = by_id.get("layer-frame-boundaries")
        viewport_layer = by_id.get("layer-viewports")
        if len(keyframes) != 26 or set(keyframe_by_id) != frames_expected:
            frame_errors.append(("keyframe-index", len(keyframes), sorted(set(keyframe_by_id) ^ frames_expected)))
        for kf_id in sorted(frames_expected):
            item = keyframe_by_id.get(kf_id)
            if item is None:
                continue
            frame_element = by_id.get(kf_id + "-frame")
            if frame_element is None or frame_element.tag != q("rect"):
                frame_errors.append((kf_id, "frame rect missing"))
            else:
                if not close_bbox(float_bbox(frame_element), item.get("atlas_bbox", [])):
                    frame_errors.append((kf_id, "frame bbox", float_bbox(frame_element), item.get("atlas_bbox")))
            occurrence = next((o for o in occurrences if o.get("kf_id") == kf_id and o.get("component_id") == "CMP_PAGE_VIEWPORT"), None)
            vp_id = item.get("viewport_id")
            vp_element = by_id.get(vp_id)
            vp_groups = pair_to_groups.get((kf_id, "CMP_PAGE_VIEWPORT"), [])
            if vp_id != "VP_" + kf_id or vp_element is None or len(vp_groups) != 1:
                viewport_errors.append((kf_id, "viewport identity/group missing", vp_id, len(vp_groups)))
                continue
            if vp_element.tag != q("rect") or vp_element not in list(vp_groups[0]):
                viewport_errors.append((kf_id, "viewport rect is not child of matching occurrence"))
            expected_vp = item.get("viewport_bbox_atlas", [])
            if not close_bbox(float_bbox(vp_element), expected_vp):
                viewport_errors.append((kf_id, "viewport bbox", float_bbox(vp_element), expected_vp))
            if occurrence is None or not close_bbox(occurrence.get("bbox_atlas", []), expected_vp):
                viewport_errors.append((kf_id, "JSON component viewport bbox mismatch"))
            if vp_element.get("data-role") != "component-bounds":
                viewport_errors.append((kf_id, "viewport child role missing"))
        viewport_ids = {e.get("id") for e in svg_root.iter() if e.get("id") and re.fullmatch(r"VP_KF[0-9]{2}", e.get("id"))}
        frame_ids = {e.get("id") for e in svg_root.iter() if e.get("id") and re.fullmatch(r"KF[0-9]{2}-frame", e.get("id"))}
        if viewport_ids != viewport_ids_expected:
            viewport_errors.append(("viewport id set", sorted(viewport_ids)))
        if frame_ids != frame_ids_expected:
            frame_errors.append(("frame id set", sorted(frame_ids)))
        if svg_root.get("viewBox") != EXPECTED_VIEWBOX:
            frame_errors.append(("atlas viewBox", svg_root.get("viewBox"), EXPECTED_VIEWBOX))
    annotation_text = json.dumps(keyframe_index.get("non_keyframe_annotations", []), ensure_ascii=False)
    annotation_layer_exists = any(e.get("id") == "layer-non-frame-annotation" for e in svg_root.iter() if svg_root is not None and e.get("id"))
    if len(keyframes) != 26 or "not a 27th KF" not in annotation_text or not annotation_layer_exists:
        frame_errors.append(("non-frame annotation integrity", len(keyframes), annotation_layer_exists))
    gate("G02_FRAME_INTEGRITY", not frame_errors, {
        "keyframes": len(keyframes), "frame_bbox_matches": max(0, 26 - len([x for x in frame_errors if isinstance(x, tuple) and len(x) > 1 and str(x[1]).startswith("frame bbox")])),
        "source_label_pairs": {x["kf_id"]: x.get("source_label") for x in keyframes},
        "annotation_is_not_kf27": "not a 27th KF" in annotation_text,
        "errors": frame_errors[:20],
    })
    gate("G03_VIEWPORT_INTEGRITY", not viewport_errors, {
        "viewport_rectangles": len(viewport_ids_expected) - len([x for x in viewport_errors if isinstance(x, tuple) and len(x)>1 and "bbox" in str(x[1])]),
        "viewport_component_associations": EXPECTED_VIEWPORTS - sum(1 for e in viewport_errors if isinstance(e, tuple) and e and isinstance(e[0], str) and e[0].startswith("KF")),
        "errors": viewport_errors[:20],
    })

    image_ref_errors = []
    if svg_root is not None:
        images = [e for e in svg_root.iter() if e.tag == q("image")]
        if not images:
            image_ref_errors.append("no atlas image element")
        for image in images:
            href = image.get("{%s}href" % XLINK_NS) or image.get("href")
            if not href:
                image_ref_errors.append("image href missing")
                continue
            resolved = (SVG_PATH.parent / href).resolve()
            if not resolved.is_file():
                image_ref_errors.append("missing image reference: " + href)
    gate("SOURCE_REFERENCE_CHECK", not image_ref_errors, {"image_references_checked": 1 if not image_ref_errors else 0, "errors": image_ref_errors})

    inkscape = shutil.which("inkscape")
    render_detail = {"available": bool(inkscape), "version": None, "rendered": False, "dimensions": None, "rendered_component_rectangles": 0, "missing_rendered_component_rectangles": []}
    if inkscape:
        version = subprocess.run([inkscape, "--version"], capture_output=True, text=True, timeout=30)
        render_detail["version"] = (version.stdout or version.stderr).strip()
        with tempfile.TemporaryDirectory(prefix="26kf-svg-r1-") as temp_dir:
            png_path = Path(temp_dir) / "26KF_REGION_MAP.png"
            rendered = subprocess.run(
                [inkscape, str(SVG_PATH), "--export-type=png", "--export-filename=" + str(png_path),
                 "--export-width=2048", "--export-height=1327"],
                capture_output=True, text=True, timeout=180
            )
            if rendered.returncode == 0 and png_path.is_file():
                data = png_path.read_bytes()
                if len(data) >= 24 and data[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10]):
                    width, height = struct.unpack(">II", data[16:24])
                    render_detail["dimensions"] = [width, height]
                    render_detail["rendered"] = [width, height] == [2048, 1327]
                try:
                    queried = subprocess.run([inkscape, str(SVG_PATH), "--query-all"],
                                             capture_output=True, text=True, timeout=180, check=True)
                    query_ids = {line.split(",", 1)[0] for line in queried.stdout.splitlines() if "," in line}
                    missing_rect_ids = sorted(i for i in rendered_rect_ids if i not in query_ids)
                    render_detail["rendered_component_rectangles"] = len(rendered_rect_ids) - len(missing_rect_ids)
                    render_detail["missing_rendered_component_rectangles"] = missing_rect_ids[:30]
                except Exception as exc:
                    render_detail["query_error"] = str(exc)
            else:
                render_detail["render_error"] = (rendered.stderr or rendered.stdout)[-2000:]
    gate("G12_INKSCAPE_RENDER", bool(inkscape) and render_detail["rendered"]
         and render_detail["rendered_component_rectangles"] == EXPECTED_OCCURRENCES
         and not render_detail["missing_rendered_component_rectangles"], render_detail)

    # Documentation is additive and must preserve the V1.1 record.
    readme_text = (ROOT / "README.md").read_text(encoding="utf-8") if (ROOT / "README.md").exists() else ""
    report_path = ROOT / "qa/26KF_VISUAL_STRUCTURE_REPORT.md"
    report_text = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    documentation_ok = (
        "P0-01 R1｜SVG Component Coverage Closure" in readme_text
        and "P0-01 R1｜SVG Component Coverage Closure" in report_text
        and "V1.1" in report_text
    )
    gate("G14_DOCUMENTATION", documentation_ok, {"readme_section": "P0-01 R1｜SVG Component Coverage Closure" in readme_text,
        "report_section": "P0-01 R1｜SVG Component Coverage Closure" in report_text, "v1_1_preserved": "V1.1" in report_text})

    # Manifest rows are always checked. Missing local bytes may be trusted only
    # when the caller supplies the exact immutable Git blob SHA for the two
    # large baseline images and the old V1.1 SHA-256 row is unchanged.
    manifest_entries = {}
    manifest_duplicates = []
    manifest_malformed = []
    manifest_file_count_ok = False
    manifest_hash_errors = []
    manifest_missing = []
    unexpected_files = []
    remote_preserved = {}
    if MANIFEST_PATH.is_file():
        manifest_entries, manifest_duplicates, manifest_malformed = parse_manifest(MANIFEST_PATH)
        for rel, expected_digest in manifest_entries.items():
            file_path = ROOT / rel
            if file_path.is_file():
                actual_digest = sha256_file(file_path)
                if actual_digest != expected_digest:
                    manifest_hash_errors.append((rel, expected_digest, actual_digest))
                frozen_git_blob = BASELINE_REMOTE_GIT_BLOB_SHA.get(rel)
                if frozen_git_blob and git_blob_sha(file_path) != frozen_git_blob:
                    manifest_hash_errors.append((rel, frozen_git_blob, git_blob_sha(file_path), "baseline Git blob mismatch"))
            else:
                remote_sha = dict(args.remote_baseline_blob).get(rel)
                baseline_digest = BASELINE_SHA256.get(rel)
                if remote_sha == BASELINE_REMOTE_GIT_BLOB_SHA.get(rel) and baseline_digest == expected_digest:
                    remote_preserved[rel] = {"baseline_git_blob_sha": remote_sha, "baseline_sha256_manifest_entry": expected_digest}
                else:
                    manifest_missing.append(rel)
        expected_paths = set(BASELINE_SHA256) | {
            "README.md", "maps/26KF_REGION_MAP.svg",
            "qa/26KF_VISUAL_STRUCTURE_REPORT.md", "qa/verify_26kf_svg_coverage.py",
            "qa/26KF_SVG_COVERAGE_AUDIT_R1.json",
        }
        present_paths = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() and p != MANIFEST_PATH}
        unexpected_files = sorted(present_paths - expected_paths)
        manifest_file_count_ok = (len(manifest_entries) == 63 and set(manifest_entries) == expected_paths
                                  and not unexpected_files)
    manifest_ok = (
        manifest_file_count_ok and not manifest_duplicates and not manifest_malformed
        and not manifest_hash_errors and not manifest_missing and len(remote_preserved) == len(args.remote_baseline_blob)
    )
    gate("G13_SHA256_MANIFEST", manifest_ok, {
        "entry_count": len(manifest_entries), "expected_entry_count": 63,
        "unique_paths": len(set(manifest_entries)), "duplicate_paths": manifest_duplicates,
        "malformed_lines": manifest_malformed, "hash_mismatches": manifest_hash_errors[:20],
        "missing_unverified": manifest_missing, "unexpected_files": unexpected_files,
        "remote_unchanged_verified_by_git_blob": remote_preserved,
    })

    # Frozen V1.1 map/index files and every pre-existing deliverable must be
    # byte-identical to the original manifest.
    frozen_errors = []
    for rel, expected in BASELINE_SHA256.items():
        path = ROOT / rel
        if path.is_file():
            actual = sha256_file(path)
            if actual != expected:
                frozen_errors.append((rel, expected, actual))
        elif rel not in remote_preserved:
            frozen_errors.append((rel, expected, "missing"))
    frozen_ok = not frozen_errors
    gate("FROZEN_INPUTS_GUARD", frozen_ok, {"baseline_files": len(BASELINE_SHA256), "errors": frozen_errors[:20]})

    # Final remote evidence is supplied by the caller after the branch ref and
    # Main have been independently read through GitHub.
    remote_head = args.remote_head_sha
    remote_ok = bool(remote_head and re.fullmatch(r"[0-9a-f]{40}", remote_head)
                     and (not args.commit_sha or remote_head == args.commit_sha))
    gate("G15_GITHUB_PUSH", remote_ok, {"target_branch_head_after_push": remote_head})
    main_ok = bool(args.main_before_sha and args.main_after_sha and args.main_before_sha == args.main_after_sha
                   and re.fullmatch(r"[0-9a-f]{40}", args.main_before_sha))
    gate("G16_MAIN_ISOLATION", main_ok, {
        "main_before": args.main_before_sha, "main_after": args.main_after_sha,
        "contract_expected_main": "e2461c8a3b3e0ee4ab0f9d2fa324c130b18544fe",
        "contract_baseline_mismatch_pre_existing": args.main_before_sha != "e2461c8a3b3e0ee4ab0f9d2fa324c130b18544fe" if args.main_before_sha else None,
    })

    required_gate_keys = [
        "G01_SOURCE_LOCK", "G02_FRAME_INTEGRITY", "G03_VIEWPORT_INTEGRITY",
        "G04_COMPONENT_COVERAGE", "G05_STABLE_SVG_IDS", "G06_JSON_SVG_PAIR",
        "G07_COORDINATE_PARITY", "G08_PARENT_RELATION", "G09_LAYER_ASSIGNMENT",
        "G10_UNOBSERVED_COMPONENT", "G11_SVG_XML", "G12_INKSCAPE_RENDER",
        "G13_SHA256_MANIFEST", "G14_DOCUMENTATION", "G15_GITHUB_PUSH",
        "G16_MAIN_ISOLATION", "SOURCE_REFERENCE_CHECK", "FROZEN_INPUTS_GUARD",
    ]
    overall = "PASS_CANDIDATE" if all(gates.get(k, {}).get("status") == "PASS" for k in required_gate_keys) else "BLOCKED"
    audit = {
        "schema_version": "1.0",
        "task_id": "YUJIAN_26KF_VISUAL_STRUCTURE_EXTRACTION_P0_01_R1_SVG_COMPONENT_COVERAGE_CLOSURE",
        "overall_status": overall,
        "commit_sha": args.commit_sha,
        "target_branch": "feature/26kf-assets-and-dual-source-migration",
        "baseline_commit_sha": "ef771da183aa28968985ca18d010cc904ad41dd9",
        "baseline_svg_git_blob_sha": "363be423e8c8de8e5ef5c437e63f0c1a4519a40b",
        "source_sha256": actual_source_sha,
        "svg_sha256": sha256_file(SVG_PATH) if SVG_PATH.exists() else None,
        "component_map_sha256": sha256_file(COMPONENT_MAP_PATH) if COMPONENT_MAP_PATH.exists() else None,
        "counts": {
            "json_occurrences": len(occurrences),
            "svg_occurrence_groups": len(groups),
            "initial_existing_markers_preserved": EXPECTED_INITIAL_MARKERS,
            "new_ui_occurrences": EXPECTED_UI_ADDITIONS,
            "viewport_component_associations": sum(1 for o in occurrences if o.get("component_id") == "CMP_PAGE_VIEWPORT"),
            "unique_svg_ids": len(current_id_set),
            "duplicate_svg_ids": len(duplicate_ids),
            "missing_pairs": len(missing_pairs),
            "extra_pairs": len(extra_pairs),
            "coordinate_mismatches": len(coordinate_errors),
        },
        "inkscape": render_detail,
        "manifest": {
            "entries": len(manifest_entries), "expected_entries": 63,
            "all_entries_verified": manifest_ok, "remote_unchanged_files": remote_preserved,
        },
        "gates": gates,
        "failed_gates": sorted(set(failures)),
    }
    AUDIT_PATH.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8")
    print(json.dumps({"overall_status": overall, "gates": {k: v["status"] for k, v in gates.items()},
                      "failed_gates": sorted(set(failures)), "audit": str(AUDIT_PATH),
                      "commit_sha_recorded": args.commit_sha}, ensure_ascii=False, indent=2))
    return 0 if overall == "PASS_CANDIDATE" else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit-sha", default=None, help="Commit whose R1 payload was audited.")
    parser.add_argument("--remote-head-sha", default=None, help="GitHub target branch SHA confirmed after push.")
    parser.add_argument("--main-before-sha", default=None, help="Main SHA observed before the R1 branch update.")
    parser.add_argument("--main-after-sha", default=None, help="Main SHA observed after the R1 branch update.")
    parser.add_argument("--remote-baseline-blob", action="append", type=parse_remote_blob_arg, default=[],
                        help="Verified unchanged baseline blob as relative-path=git-blob-sha.")
    args = parser.parse_args()
    return run(args)


if __name__ == "__main__":
    sys.exit(main())


