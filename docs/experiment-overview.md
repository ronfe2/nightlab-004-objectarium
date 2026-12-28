# Experiment overview — NightLab 004 · Objectarium

**Question 1.** Can a single photograph become a collectible 3D object on a local Mac?
**Question 2.** Can AI-generated designs produce more convincing 3D objects than photographs of real products?
**Question 3.** Can these digital objects become affordable, physically manufacturable desk sculptures?

Everything here is an **experiment**: one Apple Silicon Mac (M3 Max, 128 GB), the official FLiTo
1-step model running locally (MPS + MLX decoders), no paid APIs, no cloud, no printing service used.

## Phases

| Phase | What was done | Status |
|---|---|---|
| 1 | Official FLiTo toolchain installed locally + one real inference run | ✅ done |
| 2 | 6 photos of a real product (a museum-style miniature set): preprocess → 1-step → SPZ / SDF GLB / 4-step comparison; printability probe on the meshes | ✅ done (photos are third-party material — **not** included in this repo) |
| 3 | Interactive museum front-end (Neon UI) wired to the local 3DGS/GLB runtime | ✅ done |
| 4 | Quality root-cause analysis + printability probes (mesh audit, thickness, bottom contact, candidates) | ✅ done |
| 5 | **12 original designs** (6 GPT + 6 Neon, 3 subjects × 2 designs): same FLiTo 1-step, fixed seed, single-slot serial; blind-review page, mesh audit, cost model | ✅ done |
| 6 | Selected candidate (whale & lighthouse) deep-dive: connectivity, hollow-shell anatomy, R1/R2 repairs; NL5-06 edited-design vs original three-seed pairs; PrusaSlicer slicing | ✅ done |
| 6.5 | Manufacturing convergence: S1.5 (smoothed sleeve + blended base, boolean union), wall-thickness heat-maps, structural screening, colour-five-column comparison, quote package, NL5-06 mesh-stage cleanup | ✅ done |

**Not done / not verified (read `limitations.md`):** no physical print was ever ordered or received; no
supplier quote or file pre-check; WJP pricing unknown; self-intersection check still `unknown`;
structural numbers are a hand calculation, not FEA; commercial viability untested.

## The 12 original designs (Phase 5)

Three subjects × two design briefs (A = free-form, thin parts; B = compact one-piece) × two image
generators (GPT = 1254² PNG, Neon/Gemini = 1024² JPEG). All 12 were preprocessed by the same official
`/preprocess`, generated in one slot serially with `flito_1step` + seed `20261227`, and audited with the
same script.

| subject | A (free-form) | B (compact) |
|---|---|---|
| fox cub with paper boat | D01A | D01B |
| alpine cottage | D02A | D02B |
| whale & lighthouse | D03A | D03B |

Raw inputs live in `examples/inputs/` (`D0x*.png` GPT, `NEON-D0x*.jpg` Neon). Overview sheets are in
`examples/overview/` (518 input + six SPZ views per item). Two 2×2 same-subject comparisons are in
`examples/comparisons/`.

## Roles of the three questions in this repo

1. **Single photo → collectible?** Yes in the "digital collectible" sense (watertight-capable 3DGS +
   SDF meshes from a single 518 px image in seconds), with characteristic failure modes: thin shells,
   detached fine parts, hollow interiors (see `reconstruction-quality.md`).
2. **AI designs vs real photos?** The 12 AI-designed originals were *cleaner* as inputs — single object,
   even lighting, no background clutter, consistent front view — so reconstruction succeeds more often
   than on the product photos of Phase 2 (whose failures were dominated by text, multi-object framing and
   specular highlights; see Phase 2/4 notes in `reconstruction-quality.md`).
3. **Affordable desk sculpture?** Unknown-but-plausible: a 90 mm full-colour nylon estimate is around
   **82 CNY including shipping** (volume 20.8 cm³ → 21 g → 73.6 CNY + 8 CNY), inside a 100 CNY budget —
   but wall thickness (≈39 % of surface below 1.2 mm) and vendor acceptance are untested
   (`printability.md`).
