# Reconstruction quality — what works, what breaks

## What the meshes look like

All Phase 5 / 6 SDF meshes share a **hollow double-walled shell** anatomy: an outer surface and an inner
surface separated by an air gap (voxel test: a point at the whale's centre is *outside* the surface).
For the whale & lighthouse item (100 mm longest edge): material volume 20.3 cm³, wall thickness median
1.44 mm, 10th percentile 0.40 mm, 23 % of surface below 0.8 mm. The shell is closed (watertight) but thin.

## The 12-item original set (GPT + Neon, 3 subjects × 2 designs)

| | outcome |
|---|---|
| watertight main shell | 4 / 12 at 80 mm audit scale (GPT-D03A, NEON-D01A, NEON-D03A, and one more among the A designs; B designs 0/6) |
| connected components | 61–223 per mesh (most are tiny fragments) |
| boundary edges (total) | GPT 1506 · Neon 730 |
| non-manifold edges | 0 in all 12 |
| winding consistent | **none** — every GLB has inconsistent face winding (fixed later in R1) |
| self-intersection | `unknown` (no CGAL/pymeshlab in the environment; Open3D check timed out) |
| vertex colours | `COLOR_0` on all 12; not colour-managed (see below) |
| bottom contact (1.6 mm band, convex hull) | 221–2530 mm², no flat base |

**Design type A (free-form) vs B (compact).** B inputs are simpler (single connected mask, no cords /
droplets / gulls) yet their meshes are *less* closed: watertight 0/6 for B vs 3/6 for A; boundary edges
total 1930 (B) vs 306 (A); B's watertight-part volume is ≈0 (large surfaces are not closed).

**GPT vs Neon.** Neon-derived inputs gave slightly cleaner meshes (median components 121 vs 157;
boundary edges 730 vs 1506; watertight 2/6 vs 1/6) and 10–15 % fewer Gaussians. GPT designs fill more of
the frame (native subject bbox w×h 0.64–0.94 / 0.76–0.96 vs 0.55–0.83 / 0.61–0.82), but after the
official crop both end up with similar subject size in the 518 px input. n = 6 per group → descriptive only.

## Typical failure modes

1. **Thin parts break away** — hood cords, water droplets, seagull wire supports, wave tips become
   separate tiny shells (or vanish). In the whale (Neon) mesh, 3 "gull" shells ended up *inside* the
   whale's hollow cavity (signed distance < 0 → invisible, unprintable).
2. **Flat decal sheets** — 90–171 paper-thin (0.07–0.1 mm) floating sheets per mesh, e.g. water-surface
   patches hovering 0.5–0.8 mm above the base. Meaningless for print; removed in R1.
3. **Hollow shells / thin walls** — see above; 23 % of the surface < 0.8 mm at 100 mm.
4. **Inconsistent winding** — every GLB needs `fix_winding` before slicing or boolean work.
5. **Back / bottom guesses** — unseen sides are plausible but simplified; the underside of the base is
   an untextured grey shell.
6. **Colour is approximate** — vertex colours come from the Gaussian field, are not colour-managed,
   and appear *brighter* than the design when interpreted as linear (glTF spec) and *darker* when read
   as sRGB. The SPZ (Gaussian splat) render matches the design almost exactly
   (whale-blue median 0.282/0.451/0.600 vs design 0.290/0.459/0.600), the GLB vertex colour does not.
7. **Leftover 2D text** — on the real-product photos (Phase 2) embossed/printed label text is partly
   reconstructed as raised geometry; not an issue for the clean AI designs.

## NL5-06: design edit (2D) vs mesh post-processing (3D)

- Remove the two seagulls + wire supports from the design image (`nl506_design_edit.jpg`) and generate
  3 seeds: all 3 meshes become **non-watertight** (450–588 boundary edges; closed volume ≈ 0), i.e. the
  edit produced *worse* geometry.
- Instead keep the original designs (3/3 watertight) and remove the unwanted shells at the **mesh**
  stage: components 198→10 / 144→13 / 187→9, area removed 3.0–5.4 %, main shell untouched and still
  watertight (0 boundary edges). Whale-back spout and some wires belong to the main shell and cannot be
  separated without cutting it.
