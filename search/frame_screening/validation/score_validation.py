#!/usr/bin/env python3
"""Compare the author's decisions on the validation sample with the screeners' decisions.

Reads author_decisions.csv and sample_key.csv and prints, with Wilson 95% intervals:
  jointly_excluded   the share of records that the author finds eligible (records the screening missed)
  discordant         the share that the author finds eligible, and the author's agreement with the
                     third screener and with each of the first two
The author decided each record twice: from the title and abstract (column initial_screen), which is
what the screeners saw, and after checking the publication (column author_decision, with the code in
author_code and the reason in author_note). Both are reported; the article quotes the second.

Usage: python3 score_validation.py [author_decisions.csv]      (writes validation_report.txt beside it)
"""
import sys
from math import sqrt
from pathlib import Path

import pandas as pd

here = Path(__file__).resolve().parent
a = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else here / "author_decisions.csv", dtype=str).fillna("")
k = pd.read_csv(here / "sample_key.csv", dtype=str).fillna("")
d = a.merge(k, on="uid", validate="one_to_one")
OK = ["eligible", "not eligible"]
todo = d[~d["author_decision"].isin(OK) | ~d["initial_screen"].isin(OK)]
if len(todo):
    sys.exit(f"{len(todo)} of {len(d)} records have no decision yet")
ELIGIBLE = {"IC1", "IC2"}
assert (d["author_code"].isin(ELIGIBLE) == (d["author_decision"] == "eligible")).all(), "code and decision disagree"


def wilson(x, n, z=1.959964):
    p = x / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"{x}/{n} = {p:.3f} [{max(0.0, c - h):.3f}, {min(1.0, c + h):.3f}]"


out = [f"Validation sample: {len(d)} records; decisions changed after checking the publication: "
       f"{int((d['initial_screen'] != d['author_decision']).sum())}"]
for name, g in d.groupby("stratum"):
    out.append(f"\n{name} ({len(g)} records)")
    for col, label in (("author_decision", "after checking the publication"), ("initial_screen", "from title and abstract")):
        e = g[col] == "eligible"
        out.append(f"  author finds eligible, {label}: {wilson(int(e.sum()), len(g))}")
        if name == "discordant":
            for scr, who in (("code_C", "third screener"), ("code_A", "screener A"), ("code_B", "screener B")):
                agree = int((g[scr].isin(ELIGIBLE) == e).sum())
                out.append(f"    agrees with {who + ':':16s} {wilson(agree, len(g))}")
    out.append("  author's codes: " + ", ".join(f"{c} {n}" for c, n in g["author_code"].value_counts().items()))
text = "\n".join(out) + "\n"
print(text, end="")
(here / "validation_report.txt").write_text(text, encoding="utf-8")
