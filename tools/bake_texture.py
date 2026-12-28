"""UV-unwrap (xatlas) + bake vertex colours into a PNG texture; write OBJ+MTL+PNG (print-candidate texture version)."""
import sys, os, json, time, numpy as np, xatlas
from PIL import Image
from scipy import ndimage as ndi
from skimage import draw
W = sys.argv[1]; pid = sys.argv[2]; rid = sys.argv[3]; outdir = sys.argv[4]; TEX = int(sys.argv[5]) if len(sys.argv) > 5 else 2048
os.makedirs(outdir, exist_ok=True)
d = np.load(f"{W}/work/{pid}_{rid}_norm.npz"); V = d["V"].astype(np.float32); F = d["F"].astype(np.uint32); C = np.clip(d["C"][:, :3], 0, 1).astype(np.float32)
t0 = time.time()
vmapping, indices, uvs = xatlas.parametrize(V, F)
print("xatlas: %.1fs  new verts %d faces %d uv range [%.3f,%.3f]" % (time.time() - t0, len(vmapping), len(indices), uvs.min(), uvs.max()))
Vn = V[vmapping]; Cn = C[vmapping]; Fn = indices.astype(np.int64)
# bake
img = np.zeros((TEX, TEX, 3), np.float32); filled = np.zeros((TEX, TEX), bool)
P = np.stack([uvs[:, 0] * (TEX - 1), (1.0 - uvs[:, 1]) * (TEX - 1)], 1)
t0 = time.time()
for i in range(len(Fn)):
    a, b, c = Fn[i]; p = P[[a, b, c]]
    x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)
    x0 = max(x0, 0); y0 = max(y0, 0); x1 = min(x1, TEX - 1); y1 = min(y1, TEX - 1)
    if x1 < x0 or y1 < y0: continue
    rr, cc = draw.polygon(p[:, 1], p[:, 0], shape=(TEX, TEX))
    if len(rr) == 0: continue
    xs = cc.astype(np.float32); ys = rr.astype(np.float32)
    d00 = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
    if abs(d00) < 1e-12: continue
    w1 = ((xs - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (ys - p[0, 1])) / d00
    w2 = ((p[1, 0] - p[0, 0]) * (ys - p[0, 1]) - (xs - p[0, 0]) * (p[1, 1] - p[0, 1])) / d00
    w0 = 1 - w1 - w2
    col = w0[:, None] * Cn[a] + w1[:, None] * Cn[b] + w2[:, None] * Cn[c]
    img[rr, cc] = col; filled[rr, cc] = True
print("bake: %.1fs  covered %.1f%%" % (time.time() - t0, 100 * filled.mean()))
# dilate into empty texels (nearest filled) to avoid seams
if (~filled).any():
    idx = ndi.distance_transform_edt(~filled, return_distances=False, return_indices=True)
    img = img[idx[0], idx[1]]
img = np.clip(img, 0, 1)
# write sRGB 8-bit PNG: vertex colours are linear -> store as sRGB PNG (standard for textures)
def lin2srgb(c): return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)
srgb = (lin2srgb(img) * 255 + 0.5).astype(np.uint8)
base = f"{pid}_{rid}_texture"
Image.fromarray(srgb).save(os.path.join(outdir, base + ".png"))
with open(os.path.join(outdir, base + ".mtl"), "w") as f:
    f.write(f"newmtl textured\nKa 0 0 0\nKd 1 1 1\nKs 0 0 0\nNs 10\nd 1\nillum 1\nmap_Kd {base}.png\n")
with open(os.path.join(outdir, base + ".obj"), "w") as f:
    f.write(f"# {pid} {rid} texture OBJ (mm, Z-up) — UV xatlas 2048, texture baked from COLOR_0 (linear->sRGB PNG)\nmtllib {base}.mtl\no {pid}_{rid}\n")
    for v in Vn: f.write(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f}\n")
    for uv in uvs: f.write(f"vt {uv[0]:.6f} {uv[1]:.6f}\n")
    f.write("usemtl textured\n")
    for a, b, c in Fn + 1: f.write(f"f {a}/{a} {b}/{b} {c}/{c}\n")
print("wrote", base, "obj", round(os.path.getsize(os.path.join(outdir, base + '.obj')) / 1e6, 1), "MB, png", round(os.path.getsize(os.path.join(outdir, base + '.png')) / 1e6, 2), "MB")
json.dump(dict(uv="xatlas", tex=TEX, covered_pct=round(100 * float(filled.mean()), 1), new_verts=int(len(Vn)), faces=int(len(Fn))), open(os.path.join(outdir, base + "_meta.json"), "w"), indent=1)
