#!/usr/bin/env python3
"""Time to 50% coverage with unsuccessful seeds treated as right-censored at the query budget.

Reads the per-seed file of a run (per_seed.csv) and prints, for each generator:
  reached   seeds that reached 50% coverage within the budget, with a Wilson 95% interval
  RMT       restricted mean time to 50% coverage: the mean over all seeds of min(T, budget), where a
            seed that did not reach the threshold contributes the budget. All censoring is at the
            budget, so this equals the area under the Kaplan-Meier curve up to the budget.
and the paired differences over seeds for the matched comparisons quoted in the text.

Usage: python3 ttd_censored.py rerun/per_seed.csv [budget] [out.json]
"""
import json
import sys
import numpy as np
import pandas as pd
from scipy import stats

path = sys.argv[1]
B = float(sys.argv[2]) if len(sys.argv) > 2 else 200.0
d = pd.read_csv(path)
d["rmt"] = d["TTD_50"].fillna(B).clip(upper=B)
d["reached"] = d["TTD_50"].notna() & (d["TTD_50"] <= B)

def ci(x):
    x = np.asarray(x, float)
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean(), h

def wilson(k, n, z=1.959964):
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h

order = ["random", "product", "autoregressive", "born", "linear", "anneal", "qaoa"]
print(f"budget {B:.0f} target queries; threshold 50% coverage")
print(f"{'generator':16s} {'reached':>8s} {'Wilson 95%':>16s} {'RMT mean':>9s} {'+-95% CI':>9s}")
rows = {}
out = {"budget": B, "generators": {}, "paired_rmt": {}}
for m in order:
    g = d[d.method == m].sort_values("seed")
    k, n = int(g.reached.sum()), len(g)
    lo, hi = wilson(k, n)
    mu, h = ci(g.rmt)
    rows[m] = g.set_index("seed")
    out["generators"][m] = {"reached": k, "n": n, "wilson": [round(lo, 2), round(hi, 2)], "rmt": float(f"{mu:.1f}"), "rmt_ci": float(f"{h:.1f}")}
    print(f"{m:16s} {k:>3d}/{n:<3d} [{lo:.2f}, {hi:.2f}]     {mu:9.1f} {h:9.1f}")

def paired(a, b):
    x = rows[a].rmt - rows[b].rmt
    mu, h = ci(x)
    out["paired_rmt"][f"{a}-{b}"] = [float(f"{mu:.1f}"), float(f"{mu - h:.1f}"), float(f"{mu + h:.1f}")]
    return f"{mu:+.1f} [{mu - h:+.1f}, {mu + h:+.1f}] over {len(x)} seeds"

print("\npaired differences in RMT over seeds (positive = slower):")
print("  Born - autoregressive:", paired("born", "autoregressive"))
print("  Born - product:       ", paired("born", "product"))
print("  Born - random:        ", paired("born", "random"))
print("  annealer - linear:    ", paired("anneal", "linear"))
print("  QAOA - annealer:      ", paired("qaoa", "anneal"))

if len(sys.argv) > 3:
    json.dump(out, open(sys.argv[3], "w"), indent=1)
