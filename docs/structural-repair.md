# Structural repair — from R0 to S1.5 (whale & lighthouse, NL5-10)

## Connectivity first (R0, 100 mm)

105 closed components; main component 596,140 faces = 98.876 % of area, watertight. **Whale body, wave
column, sea surface, base and lighthouse are all in the main component → truly connected** (shared
surface), not merely overlapping shells. The path is: whale belly (z 52–60) tapers continuously into the
wave column, whose narrowest "waist" is at z≈50 (outer loop 112.6 mm² / inner 34 mm² → ring wall
2.6–3.0 mm); the column widens upward into the whale and joins the sea/base around z 20–25.

Narrowest material link (0.25 mm voxels, 26-connected EDT, widest-path between base and whale): radius
0.559 mm → **≈1.12 mm** (0.5 mm grid: 1.41 mm), located in the whale shell wall rather than at a joint.
The real constraint is the thin shell, not a junction.

## Repair ladder

| version | change | volume @100 mm | notes |
|---|---|---|---|
| R0 | raw SDF GLB | — | winding inconsistent, 105 components, 90–171 flat decal sheets |
| R1 | face winding fixed + 92 meaningless shells removed (flat sheets + specks), designed small parts kept | 20.68 cm³ | watertight, 0 boundary/non-manifold, 13 components |
| R2 | R1 + base pad (z 0–2.0, section at z=5) + column sleeve (z 34–54, +1.2 mm) | 28.9 cm³ | still separate overlapping shells — improved thickness at the waist but the weak section moved to z 32 |
| S1 | R1 + base pad + full-height column sleeve (z 26–54, filleted ends) | 30.7 cm³ | weakest section moves to z 26; σ demand drops |
| S2 | R1 + base pad + **second** wave-crest column (z 20–60) | 27.8 cm³ | two supports; original weak section unchanged, load sharing not credited in the screening |
| **S1.5** | R1 + **smoothed full-height sleeve** (quadratic centre-line, +1.0/0.8 mm, shifted 0.6 mm to the back, filleted ends) + **bevelled base pad** (z 0–1.7 + 1.7→2.55 inward 1.9 mm), **boolean-unioned** (manifold engine) | 20.82 cm³ @90 mm | 3 components (fused solid 99.74 % + 2 wave fragments), 0 cavities, watertight, 0 non-manifold; union residue shells dropped |

Boolean union was actually performed for S1.5 only (trimesh.boolean.union, engine=manifold): 274,895
vertices / 549,942 faces, single watertight solid. S1/S2 remain overlapping shells. Vertex colours of
new geometry are nearest-source projections (max 0.33 mm) from the R1 main component only.

## Structural screening of the final 90 mm candidates (0.25 mm voxel model of the exported meshes)

| | S1.5 | S1 |
|---|---|---|
| volume / mass | 20.82 cm³ / 21.0 g | 22.35 cm³ / 22.6 g |
| overall centre of mass (x, y, z) mm | (3.6, −0.6, 25.7) | (3.3, −0.3, 26.1) |
| whale body volume / mass | 4.20 cm³ / 4.24 g | 4.04 cm³ / 4.08 g |
| critical section | z 37 mm: A 96.4 mm², I_min 579 mm⁴, c 6.3 mm, eq. Ø 11.1 mm | z 44 mm: A 52.6 mm², I_min 153.5 mm⁴, c 5.8 mm, eq. Ø 8.2 mm |
| σ demand: self-weight ×1 / ×5 / ×10 | 0.003 / 0.016 / 0.032 MPa | 0.005 / 0.024 / 0.049 MPa |
| σ demand: head 1 N / 2 N | 0.27 / 0.54 MPa | 0.12 / 0.24 MPa |
| σ demand: tail 1 N / 2 N | 0.50 / **1.15 MPa** | 1.72 / **3.43 MPa** |
| bottom: convex-hull contact, CoM inside, margin, tip angle | 2133 mm², yes, 11.9 mm, **24.8°** | 1662 mm², yes, 6.1 mm, 13.2° |

Model: cantilever beam at the critical section, σ = M·c/I + N/A, E(PA12) ≈ 1700 MPa used only for
deflection (0.005–0.24 mm at those loads). PA12 tensile strength ≈ 45–48 MPa is quoted only as an order
of magnitude. **This is engineering pre-screening, not FEA and not a safety certification.** The numbers
show that static stress is tiny compared with material strength — the real risks are thin walls
(≈39 % of surface < 1.2 mm), 7–11 mm necks, tipping margin, and print-process acceptance.

## Scale effects (80 / 90 / 100 mm)

Volume ∝ s³; lateral-load stress ∝ 1/s² (S1.5 2 N tail: 1.15 MPa @90 → 1.45 MPa @80); tip angle is
scale-invariant. At 80 mm the thinnest walls drop to ≈0.90 mm.
