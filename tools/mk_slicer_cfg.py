#!/usr/bin/env python3
"""Resolve PrusaSlicer vendor profiles (inherits chains) into a flat config.ini for CLI --load."""
import sys, re, configparser, os
R = os.environ.get("PRUSASLICER_PROFILES", "/Applications/PrusaSlicer.app/Contents/Resources/profiles/PrusaResearch.ini")
txt = open(R, encoding="utf-8").read()
secs = {}; cur = None
for line in txt.splitlines():
    m = re.match(r"^\[(.+)\]$", line.strip())
    if m:
        cur = m.group(1); secs[cur] = {}; continue
    if cur is None or not line.strip() or line.lstrip().startswith("#"): continue
    if "=" in line:
        k, v = line.split("=", 1); secs[cur][k.strip()] = v.strip()

def resolve(name):
    out = {}; seen = set()
    def rec(n):
        if n in seen: return
        if n not in secs:
            for pref in ("printer:", "print:", "filament:"):
                if pref + n in secs: n = pref + n; break
        seen.add(n)
        if n not in secs: raise KeyError(n)
        d = secs[n]
        for parent in [p.strip() for p in d.get("inherits", "").split(";") if p.strip()]:
            rec(parent)
        for k, v in d.items():
            if k != "inherits": out[k] = v
    rec(name); return out

printer = sys.argv[1]; printp = sys.argv[2]; fil = sys.argv[3]; outp = sys.argv[4]
p1 = resolve(f"printer:{printer}"); p2 = resolve(f"print:{printp}"); p3 = resolve(f"filament:{fil}")
print("resolved sizes", len(p1), len(p2), len(p3))
warn = [k for k in p1 if k in p2] + [k for k in p3 if k in p2 or k in p1]
print("overlapping keys (printer/print/filament):", sorted(set(warn))[:20])
keys = {}
keys.update(p1); keys.update(p2); keys.update(p3)
with open(outp, "w") as f:
    f.write("# PrusaSlicer config for CLI --load (resolved from vendor profiles)\n")
    for k, v in keys.items():
        if k in ("compatible_printers", "compatible_printers_condition", "compatible_prints", "compatible_prints_condition", "inherits"): continue
        f.write(f"{k} = {v}\n")
print("wrote", outp, len(keys), "keys")
