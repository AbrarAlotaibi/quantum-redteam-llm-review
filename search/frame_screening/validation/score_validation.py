#!/usr/bin/env python3
"""Compare the authors' decisions on the validation sample with the screeners' decisions.

Reads sample_for_author.csv (with author_decision filled in as "eligible" or "not eligible") and
sample_key.csv, and prints, with Wilson 95% intervals:
  jointly_excluded   the share of records that the author finds eligible (records the screening missed)
  discordant         the share that the author finds eligible, and the author's agreement with the
                     third screener and with each of the first two

Usage: python3 score_validation.py [sample_for_author.csv]
"""
import sys
from math import sqrt
from pathlib import Path

import pandas as pd

here = Path(__file__).resolve().parent
a = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else here / "sample_for_author.csv", dtype=str).fillna("")
k = pd.read_csv(here / "sample_key.csv", dtype=str).fillna("")
d = a.merge(k, on="uid", validate="one_to_one")
d["author"] = d["author_decision"].str.strip().str.lower()
todo = d[~d["author"].isin(["eligible", "not eligible"])]
if len(todo):
    sys.exit(f"{len(todo)} of {len(d)} records have no decision yet (author_decision must be 'eligible' or 'not eligible')")
ELIGIBLE = {"IC1", "IC2"}


def wilson(x, n, z=1.959964):
    p = x / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"{x}/{n} = {p:.2f} [{max(0.0, c - h):.2f}, {min(1.0, c + h):.2f}]"


for name, g in d.groupby("stratum"):
    e = g["author"] == "eligible"
    print(f"{name} ({len(g)} records)")
    print("  author finds eligible:              ", wilson(int(e.sum()), len(g)))
    if name == "discordant":
        for col, label in (("code_C", "third screener"), ("code_A", "screener A"), ("code_B", "screener B")):
            agree = (g[col].isin(ELIGIBLE) == e).sum()
            print(f"  author agrees with {label + ':':17s}", wilson(int(agree), len(g)))
