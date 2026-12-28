# Cross-model same-prompt experiment (GPT vs Neon)

Two image generators were asked for the same three subjects and the same two design briefs; the 12
resulting stills went through the **identical** FLiTo 1-step pipeline (same preprocess, seed 20261227,
single slot serial).

| source | format | files |
|---|---|---|
| GPT | 1254×1254 PNG | `examples/inputs/D01A…D03B.png` |
| Neon (Gemini `image_gen:generate_image`, 1:1, 1K) | 1024×1024 JPEG | `examples/inputs/NEON-D01A…NEON-D03B.jpg` |

Both input sets were SHA-256 verified against their delivery manifests before use; no resolution
normalisation or transcoding was done before the official preprocess.

## Observations (n=6 per source — descriptive, no significance claimed)

- **Mask fragmentation** — design type A gives multi-component masks on both sides (GPT 5/5, Neon 3/8);
  type B is single-component everywhere → the difference is the *design*, not the generator.
- **Gaussians** — GPT 682k–982k (median ≈790k), Neon 589k–820k (median ≈705k).
- **Mesh components** — GPT median 157, Neon 121; boundary edges 1506 vs 730; watertight 1/6 vs 2/6.
- **Volume / watertight parts** — type A watertight volumes 10.4–18.5 cm³; type B ≈0.
- **Visual** — both sources produce comparable, recognisable reconstructions of the same subject
  (see `examples/comparisons/compare_D0*_2x2.jpg`: 4-up = GPT-A / GPT-B / Neon-A / Neon-B).

## Reading

Neon inputs yielded slightly cleaner topology on average; GPT inputs carry a bit more fine detail.
Neither source produced a "print-ready" mesh without repair. Blinded human scoring was prepared
(12-item blind sheet, NL5-01 … NL5-12) but **no human scores were filled in** — the experiment reports
geometry evidence only and makes no claim about which generator is better.
