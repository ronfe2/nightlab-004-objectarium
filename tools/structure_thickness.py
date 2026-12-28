import sys, json, numpy as np, trimesh, open3d as o3d
W = sys.argv[1]; pid = sys.argv[2]
d = np.load(f"{W}/work/{pid}_R0_norm.npz"); V = d["V"].astype(np.float32); F = d["F"].astype(np.uint32)
scene = o3d.t.geometry.RaycastingScene()
scene.add_triangles(o3d.core.Tensor(V), o3d.core.Tensor(F))
tri = V[F.astype(np.int64)]
n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); a = np.linalg.norm(n, axis=1) / 2
n_unit = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
rng = np.random.default_rng(11)
fi = rng.choice(len(F), 40000, p=a / a.sum())
u = rng.random((len(fi), 2)); s = u.sum(1); s[s > 1] = 2 - s[s > 1]; u = u / np.maximum(u.sum(1, keepdims=True), 1e-9); u[:, 1] = 1 - u.sum(1) if False else u[:, 1]
# simple barycentric
r1 = np.sqrt(rng.random(len(fi))); r2 = rng.random(len(fi))
pts = (1 - r1)[:, None] * tri[fi, 0] + (r1 * (1 - r2))[:, None] * tri[fi, 1] + (r1 * r2)[:, None] * tri[fi, 2]
nn = n_unit[fi]
orig = np.concatenate([pts + nn * 0.05, pts - nn * 0.05]).astype(np.float32)
dirs = np.concatenate([-nn, nn]).astype(np.float32)
rays = o3d.core.Tensor(np.concatenate([orig, dirs], 1))
res = scene.list_intersections(rays)
print("keys", list(res.keys()), "splits", res["ray_splits"].numpy()[:4], "nrays", len(orig))
splits = res["ray_splits"].numpy(); th_all = res["t_hit"].numpy()
N = len(pts)
def thick(start, count):
    val = np.full(count, np.nan)
    for i in range(count):
        r = start + i
        seg = th_all[splits[r]:splits[r + 1]]
        seg = seg[seg > 0.08]
        if len(seg): val[i] = seg.min()
    return val
t1 = thick(0, N); t2 = thick(N, N)
th = np.nanmin(np.stack([t1, t2]), 0)
ok = np.isfinite(th)
print("thickness samples", ok.sum(), "/", N)
z = pts[:, 2]
out = {}
for name, sel in [("all", ok), ("base z<25", ok & (z < 25)), ("column 25<=z<52", ok & (z >= 25) & (z < 52)), ("whale z>=52", ok & (z >= 52))]:
    v = th[sel]
    out[name] = dict(n=int(len(v)), p10=round(float(np.percentile(v, 10)), 2), p50=round(float(np.median(v)), 2),
                     p90=round(float(np.percentile(v, 90)), 2), min=round(float(v.min()), 2), max=round(float(v.max()), 2),
                     frac_lt_0_8=round(float((v < 0.8).mean()), 2), frac_lt_1_2=round(float((v < 1.2).mean()), 2))
    print(name, out[name])
json.dump(dict(percentiles=out, note="ray thickness along +-face-normal (first non-self hit); main comp faces sampled 40k; face normals sign-inconsistent -> min of both directions"), open(f"{W}/work/{pid}_thickness.json", "w"), indent=1)
