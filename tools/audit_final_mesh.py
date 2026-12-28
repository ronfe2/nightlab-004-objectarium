import sys, json, time, numpy as np, trimesh, open3d as o3d
from scipy import ndimage as ndi
W = sys.argv[1]; name = sys.argv[2]; NS = int(sys.argv[3]) if len(sys.argv) > 3 else 25000
d = np.load(f"{W}/work/{name}_norm.npz"); V = d["V"]; F = d["F"].astype(np.int64); C = d["C"]
m = trimesh.Trimesh(V, F, process=False, validate=False)
# ---- components ----
comps = sorted(trimesh.graph.connected_components(m.face_adjacency, nodes=np.arange(len(F)), min_len=1), key=lambda fl: -m.area_faces[np.asarray(fl)].sum())
rows = []
for i, fl in enumerate(comps):
    fl = np.asarray(fl); vs = V[np.unique(F[fl])]
    rows.append(dict(i=i, faces=int(len(fl)), area=round(float(m.area_faces[fl].sum()), 2), wt=bool(trimesh.Trimesh(vs, m.faces[fl], process=False).is_watertight) if False else None,
                     zmin=round(float(vs[:, 2].min()), 1), zmax=round(float(vs[:, 2].max()), 1)))
main_faces = np.asarray(comps[0]); main = trimesh.Trimesh(V[np.unique(F[main_faces])], None, process=False) if False else None
# main comp watertight via submesh
mv_idx = np.unique(F[main_faces]); mp = -np.ones(len(V), np.int64); mp[mv_idx] = np.arange(len(mv_idx))
mm = trimesh.Trimesh(V[mv_idx], mp[F[main_faces]], process=False, validate=False)
comps_info = dict(n=len(comps), main_faces=int(len(main_faces)), main_area=round(float(m.area_faces[main_faces].sum()), 1),
                  main_share_pct=round(100 * float(m.area_faces[main_faces].sum()) / float(m.area.sum()), 2),
                  main_watertight=bool(mm.is_watertight), main_winding=bool(mm.is_winding_consistent),
                  others=len(comps) - 1, others_area=round(float(m.area.sum() - m.area_faces[main_faces].sum()), 1),
                  other_list=[dict(i=r["i"], area=r["area"], zmin=r["zmin"], zmax=r["zmax"]) for r in rows[1:]])
# ---- voxel ----
P = 0.25
sc = o3d.t.geometry.RaycastingScene(); sc.add_triangles(o3d.core.Tensor(V.astype(np.float32)), o3d.core.Tensor(F.astype(np.uint32)))
mn = V.min(0) - 1.0; mx = V.max(0) + 1.0
shape = tuple(int(np.ceil((mx[i] - mn[i]) / P)) + 1 for i in range(3))
gx, gy, gz = np.meshgrid(mn[0] + np.arange(shape[0]) * P, mn[1] + np.arange(shape[1]) * P, mn[2] + np.arange(shape[2]) * P, indexing="ij")
pts = np.stack([gx, gy, gz], -1).reshape(-1, 3).astype(np.float32)
occ = sc.compute_occupancy(o3d.core.Tensor(pts)).numpy().reshape(shape).astype(bool)
# ---- cavities (empty regions not connected to outside) ----
lab, nl = ndi.label(~occ)  # 6-conn default is fine for air
border = set(np.unique(np.concatenate([lab[0].ravel(), lab[-1].ravel(), lab[:, 0].ravel(), lab[:, -1].ravel(), lab[:, :, 0].ravel(), lab[:, :, -1].ravel()])))
cav = []
for l in range(1, nl + 1):
    if l in border: continue
    sel = lab == l; vol = float(sel.sum()) * P ** 3 / 1000.0
    if vol < 1e-4: continue
    ii, jj, kk = np.nonzero(sel)
    cav.append(dict(id=l, volume_cm3=round(vol, 4), bbox=[round(float(gx[ii, jj, kk].max() - gx[ii, jj, kk].min()), 1), round(float(gy[ii, jj, kk].max() - gy[ii, jj, kk].min()), 1), round(float(gz[ii, jj, kk].max() - gz[ii, jj, kk].min()), 1)],
                    center=[round(float(gx[ii, jj, kk].mean()), 1), round(float(gy[ii, jj, kk].mean()), 1), round(float(gz[ii, jj, kk].mean()), 1)]))
cav.sort(key=lambda c: -c["volume_cm3"])
vol_mat = float(occ.sum()) * P ** 3 / 1000.0; vol_cav = sum(c["volume_cm3"] for c in cav)
# ---- surface sampling + thickness by rays ----
tri = V[F]; nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); ar = np.linalg.norm(nrm, axis=1) / 2
rng = np.random.default_rng(3); fi = rng.choice(len(F), NS, p=ar / ar.sum())
r1 = np.sqrt(rng.random(NS)); r2 = rng.random(NS)
pts_s = (1 - r1)[:, None] * tri[fi, 0] + (r1 * (1 - r2))[:, None] * tri[fi, 1] + (r1 * r2)[:, None] * tri[fi, 2]
nn = nrm[fi] / np.maximum(np.linalg.norm(nrm[fi], axis=1, keepdims=True), 1e-12)
orig = np.concatenate([pts_s + nn * 0.05, pts_s - nn * 0.05]).astype(np.float32); dirs = np.concatenate([-nn, nn]).astype(np.float32)
res = sc.list_intersections(o3d.core.Tensor(np.concatenate([orig, dirs], 1)))
splits = res["ray_splits"].numpy(); th = res["t_hit"].numpy()
def firsthit(start, cnt):
    out = np.full(cnt, np.nan)
    for i in range(cnt):
        seg = th[splits[start + i]:splits[start + i + 1]]; seg = seg[seg > 0.08]
        if len(seg): out[i] = seg.min()
    return out
t1 = firsthit(0, NS); t2 = firsthit(NS, NS); T = np.nanmin(np.stack([t1, t2]), 0)
ok = np.isfinite(T)
# ---- regions (in 100 mm-equivalent coords) ----
scale_eq = 100.105 / float(np.max(V.max(0) - V.min(0)))
q = pts_s * scale_eq
x, y, z = q[:, 0], q[:, 1], q[:, 2]
reg = np.empty(NS, dtype=object)
for i in range(NS):
    if z[i] < 22: r = "base"
    elif (x[i] + 4.5) ** 2 + (y[i] - 25.8) ** 2 < 49 and 20 < z[i] < 60: r = "lighthouse"
    elif z[i] >= 88: r = "tail_fin"
    elif 25 <= x[i] <= 40 and 44 <= z[i] < 60: r = "pectoral_fin"
    elif z[i] >= 52: r = "whale_body"
    elif (x[i] - 7) ** 2 + (y[i] + 1.5) ** 2 < 16 ** 2: r = "column"
    else: r = "rocks"
    reg[i] = r
regions = {}
allo = T[ok]; s_all = 100.0 / np.max(V.max(0) - V.min(0))  # thickness normalised to 100mm-equivalent for thresholds
for r in sorted(set(reg)):
    sel = (reg == r) & ok
    if sel.sum() == 0: continue
    v = T[sel] * scale_eq
    regions[r] = dict(n=int(sel.sum()), area_share_pct=round(100 * float(sel.sum()) / float(ok.sum()), 1),
                      p10=round(float(np.percentile(v, 10)), 2), p50=round(float(np.median(v)), 2), p90=round(float(np.percentile(v, 90)), 2),
                      min=round(float(v.min()), 2),
                      frac_lt_0_8=round(float((v < 0.8).mean()) * 100, 1), frac_lt_1_2=round(float((v < 1.2).mean()) * 100, 1), frac_lt_3_0=round(float((v < 3.0).mean()) * 100, 1))
vall = T[ok] * scale_eq
load_bearing = np.isin(reg, ["base", "column", "whale_body"]) & ok
deco = (~np.isin(reg, ["base", "column", "whale_body"])) & ok
def fr(mask, thr): return round(float((T[mask] * scale_eq < thr).mean()) * 100, 1)
# ---- bottom & stability ----
zz = gz; occz = occ
zmin = occz.sum(axis=(0, 1)).nonzero()[0].min(); zb = gz[0, 0, zmin]
bot = occ & (gz < mn[2] + float((gz[:, :, zmin] - mn[2]).mean()) + 1.6)
ii, jj, kk = np.nonzero(bot); bpts = np.stack([gx[ii, jj, kk], gy[ii, jj, kk]], 1)
from scipy.spatial import ConvexHull
h = ConvexHull(bpts); hp = bpts[h.vertices]
from matplotlib.path import Path as MP
com = np.array([gx[occ].mean(), gy[occ].mean(), gz[occ].mean()])
ins = bool(MP(hp).contains_point(com[:2]))
dmin = min(abs(np.cross(hp[(a + 1) % len(hp)] - hp[a], com[:2] - hp[a])) / np.linalg.norm(hp[(a + 1) % len(hp)] - hp[a]) for a in range(len(hp)))
dmin = float(dmin) if ins else -float(dmin)
out = dict(name=name, components=comps_info, voxel=dict(pitch=P, material_vol_cm3=round(vol_mat, 3), n_cavities=len(cav), cavity_vol_cm3=round(vol_cav, 4),
           cavities=cav[:20], total_cavity_pct=round(100 * vol_cav / vol_mat, 2)),
           thickness_eq100=dict(all=dict(p10=round(float(np.percentile(vall, 10)), 2), p50=round(float(np.median(vall)), 2), p90=round(float(np.percentile(vall, 90)), 2),
                                         frac_lt_0_8=round(float((vall < 0.8).mean()) * 100, 1), frac_lt_1_2=round(float((vall < 1.2).mean()) * 100, 1), frac_lt_3_0=round(float((vall < 3.0).mean()) * 100, 1)),
                                load_bearing=dict(frac_lt_0_8=fr(load_bearing, 0.8), frac_lt_1_2=fr(load_bearing, 1.2), frac_lt_3_0=fr(load_bearing, 3.0)),
                                decorative=dict(frac_lt_0_8=fr(deco, 0.8), frac_lt_1_2=fr(deco, 1.2), frac_lt_3_0=fr(deco, 3.0))),
           regions=regions, com=[round(float(v), 2) for v in com], base=dict(contact_area_mm2=round(float(h.volume), 1), inside=ins, margin_mm=round(dmin, 2), tip_angle_deg=(round(float(np.degrees(np.arctan(dmin / com[2]))), 1) if ins else None)))
# thickness samples saved for heatmap
np.savez_compressed(f"{W}/work/{name}_thickness.npz", pts=pts_s[ok].astype(np.float32), T=(T[ok] * scale_eq).astype(np.float32), region=reg[ok].astype("U16"))
json.dump(out, open(f"{W}/work/{name}_audit.json", "w"), indent=1, ensure_ascii=False, default=str)
print(name, "comps", comps_info["n"], "main%", comps_info["main_share_pct"], "main_wt", comps_info["main_watertight"], "cavities", len(cav), "cav_vol", round(vol_cav, 3),
      "thick p50", out["thickness_eq100"]["all"]["p50"], "lt1.2%", out["thickness_eq100"]["all"]["frac_lt_1_2"], "lt0.8%", out["thickness_eq100"]["all"]["frac_lt_0_8"],
      "base", out["base"])
