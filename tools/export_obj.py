"""Export vertex-colour OBJ (+MTL) from a normalized npz. OBJ 'v x y z r g b' convention; MTL with white Kd."""
import sys, json, numpy as np, os
W = sys.argv[1]; pid = sys.argv[2]; rid = sys.argv[3]; outdir = sys.argv[4]
d = np.load(f"{W}/work/{pid}_{rid}_norm.npz"); V = d["V"]; F = d["F"].astype(np.int64); C = np.clip(d["C"][:, :3], 0, 1)
os.makedirs(outdir, exist_ok=True)
base = f"{pid}_{rid}_vertexcolor"
obj = os.path.join(outdir, base + ".obj"); mtl = os.path.join(outdir, base + ".mtl")
with open(obj, "w") as f:
    f.write(f"# {pid} {rid} vertex-colour OBJ (units: mm, Z-up; vertex colour = COLOR_0 linear values as-is)\n")
    f.write(f"mtllib {base}.mtl\n")
    f.write(f"o {pid}_{rid}\n")
    for v, c in zip(V, C):
        f.write(f"v {v[0]:.4f} {v[1]:.4f} {v[2]:.4f} {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}\n")
    f.write("usemtl vertexcolour\n")
    for a, b, c in F + 1:
        f.write(f"f {a} {b} {c}\n")
with open(mtl, "w") as f:
    f.write("newmtl vertexcolour\nKa 0 0 0\nKd 1 1 1\nKs 0 0 0\nNs 10\nd 1\nillum 1\n")
print("wrote", obj, round(os.path.getsize(obj) / 1e6, 1), "MB", "verts", len(V), "faces", len(F))
