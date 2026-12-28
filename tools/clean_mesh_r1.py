import sys, json, numpy as np, trimesh
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from p6_glb import write_glb
W = sys.argv[1]; pid = sys.argv[2]
d = np.load(f"{W}/work/{pid}_R0_norm.npz"); V = d["V"]; F = d["F"].astype(np.int64); C = d["C"]
m = trimesh.Trimesh(V, F, process=False, validate=False)
comps = sorted(trimesh.graph.connected_components(m.face_adjacency, nodes=np.arange(len(F)), min_len=1), key=lambda fl: -m.area_faces[np.asarray(fl)].sum())
labels = []; rm = np.zeros(len(F), bool)
for i, fl in enumerate(comps):
    fl = np.asarray(fl); vs = V[np.unique(F[fl])]; bb = vs.max(0) - vs.min(0); a = float(m.area_faces[fl].sum())
    lab = "main" if i == 0 else ("flat_sheet" if bb[2] < 0.3 else ("speck" if a < 0.1 else "keep"))
    labels.append(lab)
    if lab in ("flat_sheet", "speck"): rm[fl] = True
kf = F[~rm]; used = np.unique(kf); rmp = -np.ones(len(V), np.int64); rmp[used] = np.arange(len(used))
V1 = V[used]; F1 = rmp[kf]; C1 = C[used]
m1 = trimesh.Trimesh(V1, F1, process=False, validate=False)
trimesh.repair.fix_winding(m1)
if m1.volume < 0: m1.invert()
F1 = np.asarray(m1.faces).astype(np.int32)
print(pid, "labels", {k: labels.count(k) for k in set(labels)})
print(pid, "R1: verts", len(V1), "faces", len(F1), "winding", m1.is_winding_consistent, "watertight", m1.is_watertight, "vol", round(float(m1.volume), 1))
e, cnt = np.unique(m1.edges_sorted, axis=0, return_counts=True)
print(pid, "boundary", int((cnt == 1).sum()), "nonmanifold", int((cnt > 2).sum()), "euler", m1.euler_number)
cs = m1.split(only_watertight=False)
print(pid, "comps after", len(cs), "watertight comps", sum(c.is_watertight for c in cs))
np.savez_compressed(f"{W}/work/{pid}_R1_norm.npz", V=V1, F=F1, C=C1.astype(np.float32))
write_glb(f"{W}/work/{pid}_R1_color.glb", V1, F1, C1)
trimesh.Trimesh(V1, F1, process=False).export(f"{W}/work/{pid}_R1_mono.stl")
json.dump(dict(pid=pid, labels={k: labels.count(k) for k in set(labels)}, verts=int(len(V1)), faces=int(len(F1)), winding=bool(m1.is_winding_consistent),
               watertight=bool(m1.is_watertight), volume_mm3=round(float(m1.volume), 1), boundary_edges=int((cnt == 1).sum()),
               nonmanifold_edges=int((cnt > 2).sum()), euler=int(m1.euler_number), comps=len(cs),
               comps_watertight=int(sum(c.is_watertight for c in cs))), open(f"{W}/work/{pid}_R1_stats.json", "w"), indent=1)
