import sys, json, numpy as np
from scipy import ndimage as ndi
from collections import deque
W = sys.argv[1]; pid = sys.argv[2]; p = sys.argv[3] if len(sys.argv) > 3 else 0.5
d = np.load(f"{W}/work/{pid}_voxel_{p}.npz"); occ = d["occ"]; edt = d["edt"]; mn = d["mn"]; pitch = float(d["pitch"])
nx, ny, nz = occ.shape
ii, jj, kk = np.nonzero(occ)
xyz = np.stack([mn[0] + ii * pitch, mn[1] + jj * pitch, mn[2] + kk * pitch], 1)
# anchors: base = occupied voxels with z < 2.5 ; whale = occupied voxels with z > 72 (whale body / tail region)
base_sel = xyz[:, 2] < 2.5
whale_sel = xyz[:, 2] > 72
print("base voxels", base_sel.sum(), "whale voxels", whale_sel.sum())
print("base centroid", xyz[base_sel].mean(0).round(1), "whale centroid", xyz[whale_sel].mean(0).round(1), "whale z range", xyz[whale_sel][:, 2].min().round(1), xyz[whale_sel][:, 2].max().round(1))
occ_lab = occ.astype(np.uint8)
def conn_labels(mask):
    return ndi.label(mask, structure=np.ones((3, 3, 3), dtype=int))
# use anchor sets -> label ids
lab, n = conn_labels(occ)
base_labs = set(np.unique(lab[base_sel.nonzero()[0] if False else np.nonzero(occ & (np.indices(occ.shape)[2] * pitch + mn[2] < 2.5))])) - {0}
print("labels present in base z<2.5:", sorted(base_labs)[:10], "n comps", n)
def connected_at(t):
    mask = occ & (edt >= t)
    lb, _ = conn_labels(mask)
    b = lb[occ & (np.indices(occ.shape)[2] * pitch + mn[2] < 2.5)]
    w = lb[(np.indices(occ.shape)[2] * pitch + mn[2] > 72)]
    bset = set(np.unique(b)) - {0}; wset = set(np.unique(w)) - {0}
    return len(bset & wset) > 0
lo, hi = 0.0, float(edt[occ].max())
for _ in range(16):
    mid = (lo + hi) / 2
    if connected_at(mid): lo = mid
    else: hi = mid
print("maximin bottleneck radius (voxel EDT): %.3f mm -> neck width ~ %.2f mm" % (lo, 2 * lo))
print("max EDT", edt[occ].max())
# path at threshold just below bottleneck -> locate narrowest voxel(s)
thr = max(lo - 0.06, 0)
mask = occ & (edt >= thr)
lb, _ = conn_labels(mask)
zz = np.indices(occ.shape)[2] * pitch + mn[2]
b = lb[mask & (zz < 2.5)]; w = lb[mask & (zz > 72)]
common = sorted((set(np.unique(b)) - {0}) & (set(np.unique(w)) - {0}))
print("common label at thr", round(thr, 3), common[:5])
comp = lb == common[0]
# BFS from base voxels to whale voxels within comp
src = np.argwhere(comp & (zz < 2.5)); dst = np.argwhere(comp & (zz > 72))
from scipy.sparse.csgraph import dijkstra
from scipy.sparse import csr_matrix
# build sparse graph on comp voxels
idx = -np.ones(occ.shape, np.int32); ci = np.argwhere(comp); idx[tuple(ci.T)] = np.arange(len(ci))
rows = []; cols = []
for di, dj, dk in [(1,0,0),(0,1,0),(0,0,1),(1,1,0),(1,-1,0),(1,0,1),(1,0,-1),(0,1,1),(0,1,-1),(1,1,1),(1,1,-1),(1,-1,1),(1,-1,-1)]:
    a = ci; b2 = ci + np.array([di, dj, dk])
    ok = (b2[:,0] < nx) & (b2[:,1] < ny) & (b2[:,2] < nz) & (b2[:,0] >= 0) & (b2[:,1] >= 0) & (b2[:,2] >= 0)
    b2c = np.clip(b2, 0, [nx-1, ny-1, nz-1])
    ok &= comp[b2c[:,0], b2c[:,1], b2c[:,2]]
    rows.append(idx[a[ok][:,0], a[ok][:,1], a[ok][:,2]]); cols.append(idx[b2[ok][:,0], b2[ok][:,1], b2[ok][:,2]])
rows = np.concatenate(rows); cols = np.concatenate(cols)
N = len(ci); G = csr_matrix((np.ones(len(rows), np.float32), (rows, cols)), shape=(N, N)); G = G + G.T
# single-source djikstra: from base voxel closest to base centroid
bc = np.argmin(np.linalg.norm(ci - (src.mean(0)), axis=1))  # node nearest to base anchor centroid
dist, pred = dijkstra(G, directed=False, indices=int(bc), return_predecessors=True)
t_arr = np.unique(idx[tuple(dst.T)])
tgt = t_arr[np.argmin(dist[t_arr])]
print("dist to whale node:", float(dist[tgt]), "reachable whale voxels:", int((dist[t_arr] < 1e9).sum()), "/", len(t_arr))
path = [int(tgt)]
while path[-1] != int(bc) and len(path) < N + 5:
    pv_ = int(pred[path[-1]])
    if pv_ < 0: break
    path.append(pv_)
path = np.array(path)
pv = ci[path]; zzpath = pv[:,2] * pitch + mn[2]; e = edt[tuple(pv.T)]
print("path length voxels", len(path), "min EDT on path %.3f at z=%.1f" % (e.min(), zzpath[e.argmin()]))
k = e.argmin()
print("bottleneck voxel xyz(mm):", round(mn[0]+pv[k,0]*pitch,1), round(mn[1]+pv[k,1]*pitch,1), round(mn[2]+pv[k,2]*pitch,1))
# profile of edt along path (z ordered)
order = np.argsort(zzpath)
prof = [(round(float(zzpath[i]),1), round(float(e[i]),2), round(float(mn[0]+pv[i,0]*pitch),1), round(float(mn[1]+pv[i,1]*pitch),1)) for i in order]
# compress: show local minima below 1.2
print("path z-profile (z, edt, x, y) every ~5%:")
for i in np.linspace(0, len(prof)-1, 20).astype(int): print("  ", prof[i])
json.dump(dict(pitch=pitch, bottleneck_radius=round(float(lo),3), neck_width_mm=round(float(2*lo),2), bottleneck_xyz=[round(float(mn[0]+pv[k,0]*pitch),1), round(float(mn[1]+pv[k,1]*pitch),1), round(float(mn[2]+pv[k,2]*pitch),1)], path_voxels=int(len(path)), profile=prof), open(f"{W}/work/{pid}_bottleneck.json","w"), indent=1)
