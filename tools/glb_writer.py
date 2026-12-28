"""Minimal GLB writer matching Phase 5 FLiTo SDF GLB conventions:
   Z-up (LiTo frame, viewer rotates -90 about X), float32 positions, normals, COLOR_0 as float VEC3 linear,
   one material 'vertex_colour' (baseColorFactor 1,1,1,1; metallic 0; roughness 0.8)."""
import struct, numpy as np
from pygltflib import (GLTF2, Scene, Node, Mesh, Primitive, Attributes, Accessor, BufferView, Buffer,
                       Material, PbrMetallicRoughness, ARRAY_BUFFER, ELEMENT_ARRAY_BUFFER, FLOAT, UNSIGNED_INT, VEC3, VEC4, SCALAR)


def write_glb(path, V, F, C=None, normals=True, name="sdf_mesh"):
    V = np.asarray(V, dtype=np.float32); F = np.asarray(F, dtype=np.uint32)
    parts = []; views = []; accs = []; off = 0
    def add(arr, target, ctype, atype, count, comps, mn=None, mx=None):
        nonlocal off
        b = arr.tobytes(); pad = (-len(b)) % 4
        views.append(BufferView(buffer=0, byteOffset=off, byteLength=len(b), target=target))
        off += len(b) + pad
        accs.append(Accessor(bufferView=len(views) - 1, componentType=ctype, count=count, type=atype, min=mn, max=mx))
        parts.append(b + b"\x00" * pad)
        return len(accs) - 1
    a_idx = add(F.reshape(-1), ELEMENT_ARRAY_BUFFER, UNSIGNED_INT, SCALAR, int(F.size), 1)
    a_pos = add(V.reshape(-1), ARRAY_BUFFER, FLOAT, VEC3, len(V), 3, V.min(0).tolist(), V.max(0).tolist())
    attrs = dict(POSITION=a_pos)
    if normals:
        tri = V[F.astype(np.int64)]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        N = np.zeros_like(V)
        for k in range(3):
            np.add.at(N, F[:, k].astype(np.int64), n)
        ln = np.linalg.norm(N, axis=1, keepdims=True); N = (N / np.maximum(ln, 1e-12)).astype(np.float32)
        attrs["NORMAL"] = add(N.reshape(-1), ARRAY_BUFFER, FLOAT, VEC3, len(V), 3)
    if C is not None:
        C3 = np.asarray(C, dtype=np.float32)[:, :3]
        attrs["COLOR_0"] = add(C3.reshape(-1), ARRAY_BUFFER, FLOAT, VEC3, len(C3), 3)
    bin_blob = b"".join(parts)
    g = GLTF2(scene=0, scenes=[Scene(nodes=[0])], nodes=[Node(mesh=0, name=name)],
              meshes=[Mesh(name=name, primitives=[Primitive(attributes=Attributes(**attrs), indices=a_idx, material=0, mode=4)])],
              materials=[Material(name="vertex_colour", pbrMetallicRoughness=PbrMetallicRoughness(
                  baseColorFactor=[1.0, 1.0, 1.0, 1.0], metallicFactor=0.0, roughnessFactor=0.8))],
              accessors=accs, bufferViews=views, buffers=[Buffer(byteLength=len(bin_blob))])
    g.set_binary_blob(bin_blob)
    g.save_binary(path)
    return path

if __name__ == "__main__":
    import sys
    p = sys.argv[1]; d = np.load(p)
    write_glb(sys.argv[2], d["V"], d["F"], d["C"] if "C" in d else None)
    print("ok", sys.argv[2])
