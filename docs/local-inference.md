# Local inference pipeline (single image → SPZ / SDF GLB)

Everything is local. **No model weights are shipped in this repository** — install FLiTo yourself from its
official page/repository and point `FLITO_REPO` at the checkout.

## Hardware / software used

- MacBook Pro, Apple **M3 Max**, 128 GB unified memory (macOS)
- Official [FLiTo](https://github.com/apple/ml-flito) toolchain (commit `8772dd06…`, 2026-12-21) with its
  `pixi` environment; checkpoints `flito_1step` (iter 170000) and `flito_4step_mfinit`
- Decoders: Gaussian decoder and DINOv2 on MLX; torch device `mps`; SDF mesh via FlexiCubes (CPU)
- Python env used for audits: `trimesh 4.12`, `numpy`, `scipy`, `open3d 0.19`, `pygltflib`, `PIL`,
  `xatlas` (texture bake), `manifold3d` (boolean union, via trimesh)

## Pipeline

1. **Preprocess** — official demo endpoint `POST /preprocess` (`crop=true, remove_bg=true,
   keep_optical_axis=true, alpha_power=1, alpha_sharpness=1, decontaminate=false,
   rotation_mask_fusion=min`). Output: 518×518 RGBA. Background removal is `bria-rmbg` (onnx, CPU).
   `tools/preprocess_official.py` also records coverage, mask components and subject bbox.
2. **Generate** — `tools/generate_flito.py` drives the demo functions in-process:
   fixed seed (`random`, `numpy`, `torch`, `mlx.random.seed` = `20261227`), `sampling_steps=1`,
   inference mode `meanflow`, solver `euler`, `cfg_scale=1.0`, `use_ema`.
   Timings observed on M3 Max: sampling 3.0–5.4 s, decoding 1.4–3.9 s, saving ≈0.1 s → **4.9–8.8 s per item**.
3. **SPZ** — `Gaussians.ply_to_spz(antialiased=True)`; 1.9–3.6 s; 589k–982k Gaussians per item; 14–25 MB.
4. **SDF mesh (GLB)** — `decode_sdf_mesh_with_progress(colour="gaussians")`: 15–34 s; 0.6–1.04 M
   triangles; PLY 146–243 MB; GLB 19–33 MB; `COLOR_0` float vertex colours + `vertex_colour` material.
5. **Audit / repair** — `tools/audit_mesh.py`, `tools/clean_mesh_r1.py`, `tools/audit_final_mesh.py`.

## Notes

- Run the processor with `no_proxy='*'` unset proxies (on macOS Python inherits the system proxy and
  HuggingFace downloads crawl).
- A fixed seed does **not** guarantee bit-identical reruns on MLX: the same input+seed produced
  704,000 vs 742,592 Gaussians on two runs of one design (kept both, did not cherry-pick).
- Single-slot serial generation only; the demo server also exposes a 4-step model for comparison
  (used in Phase 2 only; 4-step was slower without a visible quality gain at this scale).
