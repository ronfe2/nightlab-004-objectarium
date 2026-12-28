import sys, re, json, numpy as np
p = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else None
types = {}; cur = "None"; z = 0.0
sup_layers = set(); all_layers = set(); sup_pts = []
layer = 0
sup_types = {"Support material", "Support material interface"}
totE = 0.0
with open(p, errors="ignore") as f:
    for line in f:
        if line.startswith(";TYPE:"):
            cur = line.strip()[6:]; continue
        if line.startswith(";Z:"):
            z = float(line.strip()[3:]); layer += 1; continue
        if line.startswith(";LAYER_CHANGE"):
            all_layers.add(z); continue
        if line.startswith("G1") or line.startswith("G0"):
            m = re.search(r" E([-0-9.]+)", line)
            if m and float(m.group(1)) > 0:
                e = float(m.group(1)); types[cur] = types.get(cur, 0.0) + e; totE += e
                if cur in sup_types:
                    sup_layers.add(round(z, 2))
                    xm = re.search(r" X([-0-9.]+)", line); ym = re.search(r" Y([-0-9.]+)", line)
                    if xm and ym and len(sup_pts) < 400000: sup_pts.append((float(xm.group(1)), float(ym.group(1)), z))
diam = 1.75; area = np.pi * (diam / 2) ** 2  # mm2
mass_per_mm = area * 0.001 * 1.24   # g/mm (PLA 1.24 g/cm3)
res = {}
for k, e in sorted(types.items(), key=lambda kv: -kv[1]):
    res[k] = dict(extrude_mm=round(e, 1), mass_g=round(e * mass_per_mm, 2))
supE = sum(types.get(k, 0) for k in sup_types)
print("total E mm", round(totE, 1), "→ g", round(totE * mass_per_mm, 2))
print("support E mm", round(supE, 1), "→ g", round(supE * mass_per_mm, 2), "share", round(100 * supE / totE, 1), "%")
print("by type:", json.dumps({k: v["mass_g"] for k, v in res.items()}, ensure_ascii=False))
print("layers", len(all_layers), "support layers", len(sup_layers), "support z range", (min(sup_layers), max(sup_layers)) if sup_layers else None)
if sup_pts:
    a = np.array(sup_pts)
    print("support xy extent", a[:, 0].min().round(1), a[:, 0].max().round(1), a[:, 1].min().round(1), a[:, 1].max().round(1))
    zs = sorted(sup_layers); seg = [zs[0]]
    for i in range(1, len(zs)):
        if zs[i] - zs[i - 1] > 0.5: seg.append(zs[i - 1]); seg.append(zs[i])
    seg.append(zs[-1]); print("support z segments:", seg[:20])
if out: json.dump(dict(by_type=res, support_mass_g=round(supE * mass_per_mm, 2), support_share_pct=round(100 * supE / totE, 1), total_mass_g=round(totE * mass_per_mm, 2), n_layers=len(all_layers), sup_layers=len(sup_layers), sup_z=[min(sup_layers), max(sup_layers)] if sup_layers else None), open(out, "w"), indent=1)
