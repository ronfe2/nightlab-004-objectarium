#!/usr/bin/env python3
"""Phase 5 — geometry audit of the 12 SDF GLBs at the 80 mm experimental scale.

Reads phase5/manifest.json, writes phase5/mesh-audit.json + phase5/mesh-audit.csv.
Fields: vertices, faces, connected components, main-component share (area), watertight, winding,
boundary edges, non-manifold edges, degenerate/duplicate faces, bbox, volume, bottom contact,
vertex colours, self-intersection (unknown — no pymeshlab/CGAL available).
"""
import csv, json, os, time
import numpy as np
import trimesh
from scipy.spatial import ConvexHull
import os as _os
NL004_ROOT = _os.environ.get("NL004_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

NL = NL004_ROOT
P5 = os.path.join(NL, "phase5")
TARGET = 80.0


def load_mesh(path):
    sc = trimesh.load(path, force="scene", process=False)
    parts = []
    for node in sc.graph.nodes_geometry:
        T, gname = sc.graph[node]
        g = sc.geometry[gname].copy()
        g.apply_transform(T)
        parts.append(g)
    return trimesh.util.concatenate(parts) if len(parts) > 1 else parts[0]


def glb_attrs(path):
    try:
        import pygltflib
        g = pygltflib.GLTF2().load(path)
        prims = g.meshes[0].primitives if g.meshes else []
        attrs = sorted({k for p in prims for k, v in (p.attributes.__dict__ or {}).items() if v is not None})
        return {"attributes": attrs, "materials": len(g.materials or []), "textures": len(g.textures or []),
                "images": len(g.images or []), "nodes": len(g.nodes or [])}
    except Exception as e:
        return {"error": str(e)}


def audit(path):
    m = load_mesh(path)
    s = TARGET / float(max(m.extents))
    m = m.copy(); m.apply_scale(s)
    comps = sorted(m.split(only_watertight=False), key=lambda c: -float(c.area))
    tot_area = sum(float(c.area) for c in comps) or 1.0
    edges = m.edges_sorted
    _, cnt = np.unique(edges, axis=0, return_counts=True)
    tri = m.area_faces
    f_sorted = np.sort(m.faces, axis=1)
    dup = int(len(f_sorted) - len(np.unique(f_sorted, axis=0)))
    v = m.vertices
    zmin = v[:, 2].min()
    pts = v[v[:, 2] < zmin + 0.02 * TARGET][:, :2]
    contact = float(ConvexHull(pts).volume) if len(pts) > 3 else None
    n = m.face_normals; a = m.area_faces
    planar = {f'{ax}{"+" if sg > 0 else "-"}': round(float(a[(n[:, i] * sg) > 0.9].sum() / a.sum() * 100), 2)
              for i, ax in enumerate("XYZ") for sg in (1, -1)}
    vol = float(sum(abs(c.volume) for c in comps if c.is_watertight))
    return {
        "scale_mm_per_unit": round(s, 4),
        "bbox_mm": [round(float(x), 2) for x in m.extents],
        "vertices": int(len(m.vertices)), "faces": int(len(m.faces)),
        "connected_components": int(len(comps)),
        "main_component_area_share_pct": round(float(comps[0].area) / tot_area * 100, 2),
        "top_components": [{"faces": int(len(c.faces)), "watertight": bool(c.is_watertight),
                            "area_share_pct": round(float(c.area) / tot_area * 100, 2)} for c in comps[:6]],
        "watertight": bool(m.is_watertight), "main_component_watertight": bool(comps[0].is_watertight),
        "winding_consistent": bool(m.is_winding_consistent),
        "boundary_edges": int((cnt == 1).sum()), "nonmanifold_edges": int((cnt > 2).sum()),
        "degenerate_faces": int((tri < 1e-14).sum()), "duplicate_faces": dup,
        "self_intersection": "unknown (no pymeshlab / CGAL in this environment)",
        "volume_cm3_watertight_parts": round(vol / 1000.0, 3),
        "bottom_contact_mm2": None if contact is None else round(contact, 1),
        "bottom_contact_pct_of_bbox": None if contact is None else round(contact / (m.extents[0] * m.extents[1]) * 100, 2),
        "planar_area_share_pct_by_direction": planar,
        "gltf": glb_attrs(path),
    }


def main():
    man = json.load(open(os.path.join(P5, "manifest.json")))
    out = {}
    rows = []
    for it in man["items"]:
        g = it["files"].get("glb")
        if not g:
            out[it["internal_id"]] = {"error": "no glb"}
            continue
        t0 = time.time()
        p = os.path.join(P5, g["path"])
        r = audit(p)
        r["seconds"] = round(time.time() - t0, 1)
        r["internal_id"] = it["internal_id"]; r["source"] = it["source"]; r["design"] = it["design"]
        r["subject"] = it["subject_en"]
        out[it["internal_id"]] = r
        cols = [c for c in (r["gltf"].get("attributes") or [])]
        rows.append({"internal_id": it["internal_id"], "source": it["source"], "id": it["id"],
                     "subject": it["subject_en"], "faces": r["faces"], "vertices": r["vertices"],
                     "components": r["connected_components"], "main_area_share_pct": r["main_component_area_share_pct"],
                     "watertight": r["watertight"], "winding_consistent": r["winding_consistent"],
                     "boundary_edges": r["boundary_edges"], "nonmanifold_edges": r["nonmanifold_edges"],
                     "volume_cm3": r["volume_cm3_watertight_parts"], "bbox_mm": "x".join(str(x) for x in r["bbox_mm"]),
                     "bottom_contact_mm2": r["bottom_contact_mm2"], "vertex_colors": "COLOR_0" in cols,
                     "self_intersection": "unknown"})
        print(it["internal_id"], "comp", r["connected_components"], "main%", r["main_component_area_share_pct"],
              "wt", r["watertight"], "bnd", r["boundary_edges"], "nm", r["nonmanifold_edges"],
              "vol", r["volume_cm3_watertight_parts"], f"{r['seconds']}s")
    json.dump(out, open(os.path.join(P5, "mesh-audit.json"), "w"), indent=2, ensure_ascii=False)
    if rows:
        with open(os.path.join(P5, "mesh-audit.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print("wrote mesh-audit.json / .csv", len(rows), "items")


if __name__ == "__main__":
    main()
