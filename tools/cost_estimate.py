#!/usr/bin/env python3
"""NL-004 · manufacturing cost estimate (screening only, not a quote).

Volume (cm³, closed-mesh envelope) -> weight -> PAC (full-colour nylon) print fee + shipping.
Assumptions (public list price used in Phase 6.5, 2026-12): density 1.01 g/cm³, 3.5 CNY/g,
minimum fee 30 CNY, inbound-to-Beijing shipping ~8 CNY.  WJP has no reliable list price -> not priced.

usage:
  python cost_estimate.py --volume 20.82 --size 90
  python cost_estimate.py --table volumes_cm3_at_100mm.json     # {"name": volume_at_100mm, ...}
"""
import argparse, json, math

DENSITY = 1.01      # g/cm³ (PA12 MJF assumption)
PRICE_PER_G = 3.5   # CNY/g (PAC full-colour nylon public promotional price)
MIN_FEE = 30.0      # CNY
SHIPPING = 8.0      # CNY


def quote(volume_cm3):
    w = volume_cm3 * DENSITY
    fee = max(MIN_FEE, w * PRICE_PER_G)
    return dict(volume_cm3=round(volume_cm3, 2), weight_g=round(w, 2), print_fee_cny=round(fee, 2),
                landed_cny=round(fee + SHIPPING, 2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--volume", type=float, help="closed-mesh volume in cm³ at --size")
    ap.add_argument("--size", type=float, default=100.0, help="longest edge in mm for --volume")
    ap.add_argument("--table", help="JSON {name: volume_cm3 at 100 mm} -> quotes at 80/90/100/120 mm")
    ap.add_argument("--sizes", default="80,90,100,120")
    ap.add_argument("--max-fee", type=float, nargs="*", default=[35, 45, 55, 70],
                    help="print-fee budgets -> maximum allowed material weight")
    a = ap.parse_args()
    if a.volume is not None:
        print(json.dumps(quote(a.volume), ensure_ascii=False))
    if a.table:
        base = json.load(open(a.table))
        for name, v100 in base.items():
            for s in [float(x) for x in a.sizes.split(",")]:
                q = quote(v100 * (s / 100.0) ** 3); q.update(name=name, size_mm=s)
                print(json.dumps(q, ensure_ascii=False))
    for fee in a.max_fee:
        print(f"fee {fee} CNY -> max material weight {fee / PRICE_PER_G:.2f} g "
              f"({fee / PRICE_PER_G / DENSITY:.2f} cm³)")


if __name__ == "__main__":
    main()
