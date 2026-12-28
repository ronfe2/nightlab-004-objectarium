import sys, json, time, numpy as np, trimesh, open3d as o3d
from scipy import ndimage as ndi
W = sys.argv[1]; pid = sys.argv[2]; pitch = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5
d = np.load(f"{W}/work/{pid}_R0_norm.npz"); V = d["V"].astype(np.float32); F = d["F"].astype(np.uint32)
t0 = time.time()
scene = o3d.t.geometry.RaycastingScene()
scene.add_triangles(o3d.core.Tensor(V), o3d.core.Tensor(F))
mn = V.min(0) - 1.0; mx = V.max(0) + 1.0
nx, ny, nz = [int(np.ceil((mx[i] - mn[i]) / pitch)) + 1 for i in range(3)]
gx, gy, gz = np.meshgrid(mn[0] + np.arange(nx) * pitch, mn[1] + np.arange(ny) * pitch, mn[2] + np.arange(nz) * pitch, indexing="ij")
pts = np.stack([gx, gy, gz], -1).reshape(-1, 3).astype(np.float32)
print("grid", (nx, ny, nz), "pts", len(pts), "t", round(time.time() - t0, 1))
occ = scene.compute_occupancy(o3d.core.Tensor(pts)).numpy().reshape(nx, ny, nz).astype(bool)
print("occupied", int(occ.sum()), "frac", round(float(occ.mean()), 4), "t", round(time.time() - t0, 1))
edt = ndi.distance_transform_edt(occ) * pitch
print("EDT in occupied: max %.2f  p99 %.2f  p50 %.2f  mean %.2f" % (edt[occ].max(), np.percentile(edt[occ], 99), np.percentile(edt[occ], 50), edt[occ].mean()))
vol = occ.sum() * pitch ** 3
print("voxel volume (material) mm3:", round(float(vol), 1), "cm3:", round(float(vol) / 1000, 2))
np.savez_compressed(f"{W}/work/{pid}_voxel_{pitch}.npz", occ=occ, edt=edt.astype(np.float32), mn=mn, pitch=pitch)
json.dump(dict(pitch=pitch, mn=mn.tolist(), shape=[nx, ny, nz], occ=int(occ.sum()), vol_cm3=round(float(vol) / 1000, 3),
               edt_max=float(edt[occ].max()), edt_p99=float(np.percentile(edt[occ], 99)), edt_median=float(np.median(edt[occ])),
               seconds=round(time.time() - t0, 1)), open(f"{W}/work/{pid}_voxel_{pitch}.json", "w"), indent=1)
