#!/usr/bin/env python3
"""Draw the random sample that the authors validate by hand.

Two strata of the frame screening (../phase4_eligibility/frame_screening.csv):
  discordant         records on whose eligibility screeners A and B differ (decided by the third screener)
  jointly_excluded   records that A and B both found not eligible
N records are drawn from each stratum without replacement, with a fixed seed, and the two samples
are shuffled together so that the reader cannot tell the stratum of a record.

Writes, next to this script:
  sample_for_author.csv   uid, title, year, venue, and two empty columns: author_decision
                          ("eligible" or "not eligible" under ../criteria.md) and author_note
  sample_key.csv          uid, stratum, the codes of the three screeners and the final decision;
                          not to be opened before the author's decisions are entered

Usage: python3 make_sample.py [N per stratum, default 60] [seed, default 20261206]
"""
import sys
from pathlib import Path

import pandas as pd

here = Path(__file__).resolve().parent
n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261206

d = pd.read_csv(here.parent / "phase4_eligibility" / "frame_screening.csv", dtype=str).sort_values("uid")
strata = {
    "discordant": d[d["decided_by"] == "third screener"],
    "jointly_excluded": d[d["eligible_votes"] == "0 of 2"],
}
parts = []
for i, (name, frame) in enumerate(strata.items()):
    s = frame.sample(n=n, random_state=seed + i).copy()
    s["stratum"] = name
    parts.append(s)
    print(f"{name}: {n} of {len(frame)} records")
sample = pd.concat(parts).sample(frac=1, random_state=seed).reset_index(drop=True)

author = sample[["uid", "title", "year", "venue"]].copy()
author["author_decision"] = ""
author["author_note"] = ""
author.to_csv(here / "sample_for_author.csv", index=False)
sample[["uid", "stratum", "code_A", "code_B", "code_C", "final"]].to_csv(here / "sample_key.csv", index=False)
print(f"seed {seed}; wrote sample_for_author.csv and sample_key.csv ({len(sample)} records)")
