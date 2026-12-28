#!/usr/bin/env python3
"""NL-004 Phase 5 — sequential, seeded FLiTo generation for the six GPT-generated original inputs.

Runs in-process (no HTTP server) using the official demo's own functions:
  demo.load_model_slot(...)              -> ModelSlot (same loader the demo uses)
  demo.generate_3d_with_progress(...)    -> generation (sampling/decoding/saving/timings)
  demo.gs_utils.Gaussians.ply_to_spz     -> SPZ (byte-identical to /compress-spz)
  demo.decode_sdf_mesh_with_progress(...) -> SDF mesh GLB (A01/B01/C01)

A fixed RNG seed (mx.random.seed + torch/np/random) is applied before every generation so a rerun
reproduces the same asset. Outputs are copied to results/phase2/assets/<ID>/.

usage:
  python p2_generate.py --ids A01,A02,B01,B02,C01,C02 --model a --seed 20261227
  python p2_generate.py --ids A01,B01,C01 --model b --seed 20261227 --with-mesh
"""
import argparse
import json
import os
import random

# same flags the official demo sets at import (must precede `import torch` so MPS fallback is live)
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import shutil
import sys
import time

import numpy as np
import torch

NL004_ROOT = os.environ.get("NL004_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NL = NL004_ROOT
REPO = os.environ.get("FLITO_REPO", os.path.join(NL, "ml-flito"))
sys.path.insert(0, os.path.join(REPO, "demos/flito"))
sys.path.insert(0, os.path.join(REPO, "src"))
os.chdir(REPO)

import fastapi_flito_demo as demo  # noqa: E402
from PIL import Image  # noqa: E402

PRE = os.environ.get("NL004_PRE", os.path.join(NL, "work/preprocess"))
OUT = os.environ.get("NL004_OUT", os.path.join(NL, "work/assets"))
MODEL_SPEC = {
    "a": ("flito_1step", os.path.join(REPO, "artifacts/checkpoints/v1.0/flito_1step.ckpt"), 1),
    "b": ("flito_4step_mfinit", os.path.join(REPO, "artifacts/checkpoints/v1.0/flito_4step_mfinit.ckpt"), 4),
}


def gaussian_count(ply_path):
    with open(ply_path, "rb") as f:
        for _ in range(40):
            line = f.readline()
            if line.startswith(b"element vertex"):
                return int(line.split()[-1])
            if not line:
                break
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True)
    ap.add_argument("--model", required=True, choices=list(MODEL_SPEC))
    ap.add_argument("--seed", type=int, default=20261227)
    ap.add_argument("--mesh-ids", default="", help="comma separated ids to decode SDF mesh for (empty=off)")
    ap.add_argument("--preprocess-tag", default="rembg")
    ap.add_argument("--out-root", default=None, help="override output dir (default phase5/assets)")
    ap.add_argument("--pre-root", default=None, help="override preprocess dir (default phase5/preprocess)")
    args = ap.parse_args()
    global OUT, PRE
    if args.pre_root:
        PRE = args.pre_root if os.path.isabs(args.pre_root) else os.path.join(NL, args.pre_root)
    if args.out_root:
        OUT = args.out_root if os.path.isabs(args.out_root) else os.path.join(NL, args.out_root)
    ids = [x.strip() for x in args.ids.split(",") if x.strip()]
    slug, ckpt, steps = MODEL_SPEC[args.model]
    tag = f"1step" if args.model == "a" else "4step"

    t0 = time.time()
    slot = demo.load_model_slot(
        model_id=args.model, checkpoint_url=ckpt, device=torch.device("mps"),
        gs_decoder_backend_arg="auto", dino_backend_arg="auto", compile_model=True,
    )
    demo.model_slots[args.model] = slot
    load_s = time.time() - t0
    print(f"[gen] slot {args.model} ({slug}) loaded in {load_s:.1f}s  steps={slot.default_sampling_steps} "
          f"mode={slot.default_inference_mode} cfg={slot.default_cfg_scale} solver={slot.default_ode_sampling_method}",
          flush=True)

    mesh_ids = [x.strip() for x in args.mesh_ids.split(",") if x.strip()]
    if mesh_ids:
        ns = argparse.Namespace(
            sdf_mesh="auto", sdf_mesh_conv_backend="auto", sdf_mesh_flexicubes_device=None,
            voxel_decoder_checkpoint_url=demo.FINETUNED_VOXEL_DECODER_URL, no_sdf_mesh_warmup=True,
        )
        demo.setup_sdf_mesh(ns)

    for cid in ids:
        pre_png = os.path.join(PRE, cid, f"preprocessed_{args.preprocess_tag}_rgba.png")
        outdir = os.path.join(OUT, cid)
        os.makedirs(outdir, exist_ok=True)
        rgba = Image.open(pre_png).convert("RGBA")
        cond = torch.from_numpy(np.asarray(rgba).astype(np.float32) / 255.0)  # (518,518,4) [0,1]

        # fixed seed
        random.seed(args.seed)
        np.random.seed(args.seed)
        torch.manual_seed(args.seed)
        import mlx.core as mx
        mx.random.seed(args.seed)

        t00 = time.time()
        events = list(demo.generate_3d_with_progress(
            slot, sampling_steps=slot.default_sampling_steps, cfg_scale=slot.default_cfg_scale,
            cond_rgba=cond, compress_spz=False,
            inference_mode=slot.default_inference_mode, ode_sampling_method=slot.default_ode_sampling_method,
        ))
        wall = time.time() - t00
        done = [e for e in events if e.get("type") == "complete"]
        if not done:
            print(f"[gen] {cid} FAILED: {json.dumps(events[-1], ensure_ascii=False)[:400]}", flush=True)
            continue
        ev = done[-1]
        src_ply = os.path.join(demo.ASSETS_DIR, ev["ply_filename"])
        dst_ply = os.path.join(outdir, f"{cid}_{slug}_{tag}.ply")
        shutil.copy2(src_ply, dst_ply)

        # SPZ (same call as the demo's /compress-spz)
        t1 = time.time()
        dst_spz = os.path.join(outdir, f"{cid}_{slug}_{tag}.spz")
        tmp = dst_spz + ".tmp"
        demo.gs_utils.Gaussians.ply_to_spz(ply_filename=dst_ply, spz_filename=tmp, antialiased=True)
        os.replace(tmp, dst_spz)
        spz_s = time.time() - t1

        rec = {
            "id": cid, "model": slug, "variant": tag, "seed": args.seed, "steps": steps,
            "sampling_mode": slot.default_inference_mode, "solver": slot.default_ode_sampling_method,
            "cfg_scale": slot.default_cfg_scale, "device": str(slot.device),
            "gs_decoder_backend": slot.gs_decoder_backend, "dino_backend": slot.dino_backend,
            "timings": ev["timings"], "total_time": ev["total_time"], "wall": round(wall, 2),
            "result_id": ev["result_id"],
            "ply": dst_ply, "ply_bytes": os.path.getsize(dst_ply),
            "spz": dst_spz, "spz_bytes": os.path.getsize(dst_spz), "spz_seconds": round(spz_s, 2),
            "gaussian_count": gaussian_count(dst_ply),
            "preprocess_png": pre_png,
        }
        print(f"[gen] {cid} {tag}: sampling={ev['timings'].get('sampling', 0):.2f}s "
              f"decoding={ev['timings'].get('decoding', 0):.2f}s saving={ev['timings'].get('saving', 0):.2f}s "
              f"total={ev['total_time']:.2f}s | ply={rec['ply_bytes']/1e6:.1f}MB spz={rec['spz_bytes']/1e6:.2f}MB "
              f"({spz_s:.2f}s) gaussians={rec['gaussian_count']}", flush=True)

        if cid in mesh_ids:
            t2 = time.time()
            mev = list(demo.decode_sdf_mesh_with_progress(result_id=ev["result_id"], model_id=args.model, cells=None, colour="gaussians"))
            mdone = [e for e in mev if e.get("type") == "complete"]
            if mdone:
                m = mdone[-1]
                glb_src = os.path.join(demo.ASSETS_DIR, m["glb_filename"])
                dst_glb = os.path.join(outdir, f"{cid}_{slug}_{tag}_sdf.glb")
                shutil.copy2(glb_src, dst_glb)
                rec["sdf_mesh"] = {"total_time": m["total_time"], "timings": m["timings"], "stats": m.get("stats"),
                                   "glb": dst_glb, "glb_bytes": os.path.getsize(dst_glb),
                                   "wall": round(time.time() - t2, 2)}
                print(f"[gen] {cid} SDF mesh: {m['total_time']:.2f}s glb={os.path.getsize(dst_glb)/1e6:.2f}MB "
                      f"faces={m.get('stats', {}).get('num_faces')}", flush=True)
            else:
                rec["sdf_mesh"] = {"error": json.dumps(mev[-1], ensure_ascii=False)[:300]}
                print(f"[gen] {cid} SDF mesh FAILED: {rec['sdf_mesh']['error']}", flush=True)

        with open(os.path.join(outdir, f"gen_{tag}.json"), "w") as f:
            json.dump(rec, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
