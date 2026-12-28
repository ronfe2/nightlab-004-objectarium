# Limitations & unverified items

Read this before quoting any number from this repository.

## Not done

- **No physical print was ordered, received or photographed.** No FDM sample, no full-colour nylon
  sample, no resin sample.
- **No supplier quote** and no vendor file pre-check. The PAC cost figures use a public promotional
  price (3.5 CNY/g) with assumed density/shipping — they are a **screening estimate, not a quote**.
  WJP has no reliable public unit price and is not priced.
- **No commercial validation** (no sales channel test, no market price).
- No multi-colour or full-colour printing pipeline was tested.

## Unverified / unknown

- **Self-intersection**: `unknown` for every mesh. Open3D's `get_self_intersecting_triangles()` timed
  out on ~600 k faces (global and z-slab chunked attempts). Watertight + manifold is not proof of no
  self-intersection.
- **Structural analysis** is a hand beam calc on a voxelised model (0.25 mm) — not FEA, not certified.
  Stress concentrations, buckling, fatigue, drop and creep are not modelled.
- **Colour management**: FLiTo's mesh vertex colours are not colour-managed. Displayed as linear→sRGB
  (glTF convention) the whale looks brighter than the design; read as raw sRGB it is darker. Neither is
  exact. SPZ rendering matches the design. Vendor colour-space handling of OBJ vertex colours / MTL+PNG
  is unknown.
- **Wall thickness** is measured by ray casting along ±face normal from 20 k area-weighted samples —
  median/percentile estimates, not a certified minimum wall analysis.
- **Hollow/holes of the original mesh**: the interior of the shell is connected to the outside; some
  pockets (0.02 cm³ scale) exist between overlapping shells in S1/S2.
- Human blind scores were prepared but never filled in — no human quality ranking exists.

## Scope boundaries

- Phase 2 used photographs of a real (third-party) product; those inputs, their derived meshes and
  renders are **not** in this repository.
- FLiTo weights, the FLiTo source tree, PrusaSlicer binaries, Python environments, node_modules and
  large intermediate files are **not** included. Install them yourself under their own licences.
- The 12 designs in `examples/inputs/` are original AI-generated images created for this experiment.
- "Calendar" / "sticky-note diorama" ideas appear only as roadmap items; no geometry exists for them.
