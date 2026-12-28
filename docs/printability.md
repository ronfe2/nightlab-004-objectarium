# Printability — mesh audit, wall thickness, slicing experiment, cost

**Nothing in this repo has been printed.** All content is software-side screening plus one headless
slicer run. No supplier quote or file pre-check exists; commercial viability is untested.

## Mesh audit (12 originals, 80 mm audit scale)

| field | range across the 12 |
|---|---|
| triangles | 606,684 – 1,038,002 |
| connected components | 61 – 223 (main component area share 94.1 – 99.8 %) |
| watertight main component | 4 / 12 |
| non-manifold edges | 0 |
| winding consistent | 0 / 12 |
| self-intersection | `unknown` |
| bottom contact hull (1.6 mm band) | 221 – 2530 mm² |
| vertex colour attribute | `COLOR_0` on all 12 |

## Wall thickness (whale & lighthouse, 90 mm candidate, ray casting on 20,000 surface samples)

- S1.5 (recommended): median 1.42 mm, p10 0.43 mm, p90 2.92 mm.
  Below thresholds (share of surface area): **<0.6 mm 16.1 % · <0.8 mm 23.1 % · <1.0 mm 30.2 % · <1.2 mm 38.5 %**.
  Load-bearing regions (base + column + whale body) <1.2 mm: 40.1 %; decorative (fins, lighthouse, rocks):
  30.2 %. Regional medians: column **4.43 mm** (after sleeve), whale body 1.39, tail fin 2.56, pectoral
  fin 1.47, lighthouse 1.48, rocks 1.51, base 1.33.
- S1 (before the S1.5 sleeve): median 1.28 mm; <1.2 mm 46.4 %.
- Enclosed cavities: S1.5 **0** (after boolean union); S1/R2 have a handful of 0.02 cm³-scale pockets
  between overlapping shells. Powder can escape everywhere else (the hollow interior connects to the
  outside).

## Slicing experiment (PrusaSlicer 2.9.8 CLI, headless, isolated data dir)

Printer `Original Prusa MK4S 0.4 nozzle` · print `0.20mm SPEED @MK4S 0.4` (0.20 mm layers, 2 perimeters,
15 % infill) · `Prusament PLA` · support `snug`, threshold 35°, auto (`support_material_auto=1`).
Only error-severity log line: "Reversing even wall line causes it to be printed CCW instead of CW!"

| model | model g | support g | total g | estimated time |
|---|---|---|---|---|
| R1 100 mm | 25.4 | 32.9 | 58.3 | 6h04m |
| R2 100 mm | 27.0 | 33.1 | 60.0 | 5h58m |
| R2 80 mm | 14.2 | 18.2 | 32.3 | 3h43m |
| R2 120 mm | 44.6 | 53.7 | 98.2 | 8h44m |
| S1 100 mm | 30.3 | 31.2 | 61.6 | 5h52m |
| S2 100 mm | 30.5 | 31.3 | 61.8 | 6h05m |

Support is 52–56 % of the filament: whale belly over the column, tail flukes, pectoral fins, lighthouse
eaves and wave crests all overhang. Removing that support is the main practical difficulty; support
starts at layer 1 and continues to ~z 95 (layer preview image in `examples/structural/`).

## Cost estimate (screening only — **not a quote**)

Assumptions (public list price observed 2026-12): full-colour nylon (PAC / HP Jet Fusion 580)
**3.5 CNY/g**, density **1.01 g/cm³**, minimum fee 30 CNY, inbound shipping ~8 CNY; WJP has no reliable
public unit price → not priced.

| candidate (90 mm) | volume cm³ | weight g | print fee | landed (incl. 8) |
|---|---|---|---|---|
| **S1.5 (recommended)** | 20.82 | 21.03 | 73.6 | **81.6 CNY** |
| S1 | 22.35 | 22.57 | 79.0 | 87.0 CNY |
| S2 (two-column backup) | 20.29 | 20.49 | 71.7 | 79.7 CNY |

Print-fee budgets vs max material weight: 35 CNY → 10.0 g · 45 → 12.9 g · 55 → 15.7 g · 70 → 20.0 g.

## Vendor design-advice screening (public guidance, not an order criterion)

- **PAC (full-colour nylon)**: general structures ≥1.2 mm, fine details ≥0.8 mm. S1.5 has 38.5 % of its
  surface below 1.2 mm and 23.1 % below 0.8 mm → expect a thin-wall warning from the vendor.
- **WJP**: hollow designs not advised; if hollow, walls below 3 mm are flagged (90.4 % of S1.5's
  surface). A solid candidate was generated for volume evaluation only (per-slice 2-D fill):
  S1 90 mm ≈ 26.5 cm³ solid envelope (mesh 22.2 cm³), i.e. ~27 % more material than the hollow candidate;
  no WJP price → not quoted.

**Bottom line:** a 90 mm full-colour nylon sample is plausibly ~82 CNY, inside a 100 CNY budget; but
thin walls, the unanswered self-intersection question and unknown vendor acceptance mean it is **not**
ready to be called manufacturable. No order was placed.
