# Third-Party Notices

NightLab 004 — Objectarium does **not** bundle FLiTo model weights, the FLiTo source tree, the FLiTo
`pixi` environment, PrusaSlicer binaries or Python/Node environments. You install and run those
yourself under their own terms.

## FLiTo (Apple ML research) — not included
- Single-image → 3D Gaussian / SDF-mesh model used for every reconstruction in this repo.
- Source / model cards: official Apple `ml-flito` repository (see its README and licence files for the
  code and checkpoint usage terms). Checkpoints (`flito_1step`, `flito_4step_mfinit`, voxel decoder,
  DINOv2 backbone, `bria-rmbg`) are downloaded separately by the user.
- `tools/preprocess_official.py` and `tools/generate_flito.py` only *call* the official demo functions
  and API; no upstream source is copied here.

## three.js — included (MIT)
- Files: `museum/vendor/three.module.js`, `three.core.js`, `vendor/addons/loaders/GLTFLoader.js`,
  `.../controls/OrbitControls.js`, `.../utils/BufferGeometryUtils.js` (three.js r1xx, MIT licence,
  © 2010-2025 three.js authors — SPDX-License-Identifier: MIT, see the header in `three.module.js`).
- https://threejs.org/ · https://github.com/mrdoob/three.js

## PrusaSlicer — referenced only, not included
- Headless slicing experiments used a separately installed PrusaSlicer 2.9.8 (AGPL-3.0, © Prusa Research).
  No PrusaSlicer code, profiles or binaries are redistributed here; `tools/mk_slicer_cfg.py` reads the
  user's own installed vendor profile ini. https://www.prusa3d.com/page/prusaslicer_424/

## Python dependencies — not included
`numpy`, `scipy`, `trimesh`, `open3d`, `pygltflib`, `Pillow`, `matplotlib`, `scikit-image`, `xatlas`,
`manifold3d` are installed by the user via pip/pixi and remain under their own licences (MIT/BSD/Apache-2.0
style). `tools/` only imports them.

## Design inputs (examples/inputs, museum/assets/inputs)
- The 12 original design stills (`D01A..D03B` PNG and `NEON-D01A..D03B` JPEG) were generated for this
  experiment with two commercial image generators (GPT image generation; Neon = Gemini image generation).
  They are included as experiment inputs, as delivered for the experiment; no third-party photographs,
  product images or trademarks are included.

## Not in this repository
- Phase 2 material (photographs of a real product and every mesh/render derived from them) — excluded,
  not licensed for redistribution here.
- Any other NightLab project, personal data, credentials, local paths or proxies.

## Project licence
- MIT (see `LICENSE`) for the project's own code, docs and generated assets in this repo. Third-party
  components remain under their respective licences.
