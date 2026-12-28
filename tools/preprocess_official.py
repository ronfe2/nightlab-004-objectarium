#!/usr/bin/env python3
"""Phase 5 — generic preprocess for any source group (GPT PNGs or Neon JPEGs).

Same official /preprocess call & flags as Phase 2 (crop + rembg bria-rmbg onnx CPU + keep optical axis + 518 px).
Extra per-item metrics: original size, subject bbox fraction on the original (rembg at native resolution),
foreground coverage after crop/rembg, subject pixel range in the 518 input, mask components, border touching.

usage: python p5_preprocess_any.py --src-dir phase5/sources/neon/inputs --ext .jpg --out-root phase5/preprocess_neon \
                                   --ids NEON-D01A=neon:D01A.jpg,...
"""
import argparse, base64, json, os, time, urllib.request, uuid
import numpy as np
from PIL import Image
from scipy import ndimage
import os as _os
NL004_ROOT = _os.environ.get("NL004_ROOT", _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

NL = NL004_ROOT
BASE = "http://127.0.0.1:8001"


def multipart(fields, files):
    b = "----nl004p5b" + uuid.uuid4().hex
    body = bytearray()
    for k, v in fields.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
    for k, (fn, data, ct) in files.items():
        body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{fn}"\r\nContent-Type: {ct}\r\n\r\n'.encode()
        body += data + b"\r\n"
    body += f"--{b}--\r\n".encode()
    return bytes(body), f"multipart/form-data; boundary={b}"


def native_subject_bbox(path):
    """rembg bria-rmbg at native resolution → bbox fraction of the original image."""
    try:
        from rembg import remove, new_session
        import io
        sess = new_session("bria-rmbg")
        im = Image.open(path).convert("RGB")
        out = remove(im, session=sess, only_mask=True)
        a = np.asarray(out.convert("L")) > 128
        ys, xs = np.where(a)
        if len(xs) == 0:
            return None
        W, H = im.size
        return {"x0": int(xs.min()), "x1": int(xs.max()), "y0": int(ys.min()), "y1": int(ys.max()),
                "w_frac": round((xs.max() - xs.min() + 1) / W, 4), "h_frac": round((ys.max() - ys.min() + 1) / H, 4),
                "area_frac": round(float(a.mean()), 4)}
    except Exception as e:
        return {"error": str(e)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src-dir", required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--ids", required=True, help="comma list of OUTID=FILENAME (filename relative to src-dir)")
    ap.add_argument("--skip-native-bbox", action="store_true")
    a = ap.parse_args()
    src_dir = a.src_dir if os.path.isabs(a.src_dir) else os.path.join(NL, a.src_dir)
    out_root = a.out_root if os.path.isabs(a.out_root) else os.path.join(NL, a.out_root)
    for spec in a.ids.split(","):
        out_id, fname = spec.split("=", 1)
        raw = os.path.join(src_dir, fname)
        outdir = os.path.join(out_root, out_id)
        os.makedirs(outdir, exist_ok=True)
        im = Image.open(raw).convert("RGB")
        orig_size = list(im.size)
        im.save(os.path.join(outdir, "input_original.png"))
        buf = open(os.path.join(outdir, "input_original.png"), "rb").read()
        fields = {"crop": "true", "remove_bg": "true", "keep_optical_axis": "true", "alpha_power": "1.0",
                  "alpha_sharpness": "1.0", "decontaminate": "false", "rotation_mask_fusion": "min"}
        body, ct = multipart(fields, {"image": (out_id + ".png", buf, "image/png")})
        req = urllib.request.Request(BASE + "/preprocess", data=body, headers={"Content-Type": ct})
        t0 = time.time()
        with urllib.request.urlopen(req, timeout=900) as r:
            out = json.loads(r.read())
        dt = time.time() - t0
        open(os.path.join(outdir, "preprocessed_rembg_rgba.png"), "wb").write(base64.b64decode(out["image_base64"]))
        if out.get("cropped_with_bg_base64"):
            open(os.path.join(outdir, "cropped_rembg_bg.png"), "wb").write(base64.b64decode(out["cropped_with_bg_base64"]))
        rgba = Image.open(os.path.join(outdir, "preprocessed_rembg_rgba.png")).convert("RGBA")
        alpha = rgba.getchannel("A"); alpha.save(os.path.join(outdir, "mask_rembg.png"))
        A = np.asarray(alpha) > 128
        lab, ncomp = ndimage.label(A)
        ys, xs = np.where(A)
        b518 = None
        if len(xs):
            b518 = {"x0": int(xs.min()), "x1": int(xs.max()), "y0": int(ys.min()), "y1": int(ys.max()),
                    "w_px": int(xs.max() - xs.min() + 1), "h_px": int(ys.max() - ys.min() + 1),
                    "w_frac": round((xs.max() - xs.min() + 1) / A.shape[1], 4),
                    "h_frac": round((ys.max() - ys.min() + 1) / A.shape[0], 4)}
        touch = {"left": bool(A[:, 0].any()), "right": bool(A[:, -1].any()), "top": bool(A[0, :].any()), "bottom": bool(A[-1, :].any())}
        meta = {
            "id": out_id, "source_file": fname, "original_size": orig_size,
            "seconds": round(dt, 2), "size_518": list(rgba.size),
            "fg_coverage": round(float(A.mean()), 4), "mask_components": int(ncomp),
            "subject_bbox_518": b518, "mask_border_touching": touch,
            "native_bbox_rembg": None if a.skip_native_bbox else native_subject_bbox(raw),
            "crop": True, "remove_bg": True, "rembg_model": "bria-rmbg (onnx CPU)",
        }
        json.dump(meta, open(os.path.join(outdir, "preprocess_rembg.json"), "w"), indent=2)
        print(out_id, json.dumps(meta, ensure_ascii=False)[:400], flush=True)


if __name__ == "__main__":
    main()
