# tools/ — reusable scripts (not a runtime environment)

Small, dependency-light scripts extracted from the NightLab 004 experiment. They are **not** packaged with
model weights, Python environments or node_modules — install what you need yourself (see repo README Quick Start).

All scripts read the experiment root from `NL004_ROOT` (defaults to the repo root) and take explicit
`--` / positional paths, so you can point them at your own working copy.

| script | what it does | notes |
|---|---|---|
| `preprocess_official.py` | calls the official FLiTo `/preprocess` endpoint (crop + rembg + keep optical axis → 518 px RGBA) and records coverage / bbox / mask stats | needs the local FLiTo demo server on `127.0.0.1:8001` |
| `generate_flito.py` | 1-step / 4-step FLiTo generation driver (in-process, fixed seed, deterministic request order) + SPZ compression + SDF mesh export | needs a local FLiTo checkout (`FLITO_REPO`) with its checkpoints; weights are **not** included |
| `glb_writer.py` | minimal GLB writer matching FLiTo SDF GLB conventions (Z-up, float32 `COLOR_0`, `vertex_colour` material) | stdlib + numpy + pygltflib |
| `audit_mesh.py` | geometry audit of an SDF GLB: components, main-component share, watertight, winding, boundary/non-manifold edges, bbox, volume, bottom contact, vertex colour attributes | trimesh |
| `clean_mesh_r1.py` | R1 repair: removes flat decal sheets / sub-mm specks, fixes face winding, re-exports GLB/STL (vertex colours kept) | trimesh |
| `audit_final_mesh.py` | re-audit of a final candidate: components, cavities (voxel), ray-cast thickness by region, bottom contact / tipping | Open3D + trimesh |
| `structure_voxel.py`, `structure_bottleneck.py`, `structure_thickness.py` | voxel occupancy, widest-path (max-min EDT) bottleneck between base and whale, ray thickness | Open3D raycasting |
| `structure_screen.py` | simplified cantilever-beam screening: section properties, CoM, tip angle, self-weight ×1/5/10 and 1 N / 2 N lateral loads | **engineering pre-screen, not FEA, not certification** |
| `thickness_tables.py` | thickness statistics by region and threshold bands (<0.6/0.8/1.0/1.2 mm) + threshold-band heat-map | `cands` ratios passed on the command line |
| `cost_estimate.py` | PAC full-colour nylon estimate from closed-mesh volume (1.01 g/cm³, 3.5 CNY/g, min 30, +8 shipping) | screening only; not a supplier quote |
| `export_obj.py` | vertex-colour OBJ (`v x y z r g b`) + MTL | |
| `bake_texture.py` | xatlas UV unwrap + vertex-colour → PNG texture bake + textured OBJ/MTL | needs `xatlas` |
| `mk_slicer_cfg.py`, `slice_prusaslicer.sh`, `slice_stats.py` | resolve PrusaSlicer vendor profiles into a flat config, slice headlessly, and aggregate filament/support/time stats from G-code | PrusaSlicer installed separately; no third-party slicer code is bundled |

> Runs are documented in `docs/`; the scripts are provided as-is for reading/reproduction. They were written
> for the author's local checkout and are lightly parameterised — expect to adapt paths.
