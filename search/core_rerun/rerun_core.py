#!/usr/bin/env python3
"""Repeat the core search S1 (Q AND L AND S, no year limit) and list what is new.

Uses the queries, parsers and deduplication of ../search.py unchanged. The raw responses of the
repeat go to raw_<date>/ beside this script (not released: they contain abstracts), and the
records are compared with the records that the first run of S1 returned (../candidates.csv).

Writes:
  rerun_<date>_records.csv   every unique record of the repeat: uid, title, year, venue, doi, arxiv_id,
                             url, sources, and status (screened in the first run, or new)
  rerun_<date>_summary.txt   counts per source, unique records, new records, and records of the first
                             run that the indexes no longer return
  rerun_<date>_new_with_abstracts.csv   the new records with abstracts, for screening (not released)

Usage: python3 -I rerun_core.py <date, e.g. 2026-12-06> [--no-fetch]
"""
import csv
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
date = sys.argv[1]
spec = importlib.util.spec_from_file_location("search", os.path.join(HERE, "..", "search.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)
S.RAW = os.path.join(HERE, "raw_" + date)
os.makedirs(S.RAW, exist_ok=True)

mans = {}
for src in S.SOURCES:
    mans[src] = S.load_manifest("%s_S1" % src) if "--no-fetch" in sys.argv else S.FETCHERS[src]("S1")
recs = []
for src in S.SOURCES:
    if mans[src] and mans[src]["pages"]:
        recs.extend(S.PARSERS[src](mans[src]))
groups, _ = S.dedup(recs)
rows = sorted((S.merge_group(g) for g in groups), key=lambda r: (-(r["year"] or 0), S.norm_title(r["title"])))

first = [r for r in csv.DictReader(open(os.path.join(HERE, "..", "candidates.csv"), encoding="utf-8-sig", newline=""))
         if "S1" in r["sources"].replace("S1", " S1 ").split() or ":S1" in r["sources"]]
first = [r for r in first if any("S1" in part.split(":")[1].split(",") for part in r["sources"].split("; "))]
old_uid = {r["uid"] for r in first}
old_doi = {d.strip().lower() for r in first for d in r["doi"].split(";") if d.strip()}
old_ax = {a.strip() for r in first for a in r["arxiv_id"].split(";") if a.strip()}
old_title = {S.norm_title(r["title"]) for r in first}


def known(r):
    return (r["uid"] in old_uid or any(d.strip().lower() in old_doi for d in r["doi"].split(";") if d.strip())
            or any(a.strip() in old_ax for a in r["arxiv_id"].split(";") if a.strip())
            or S.norm_title(r["title"]) in old_title)


new = [r for r in rows if not known(r)]
now_keys = ({r["uid"] for r in rows} | {S.norm_title(r["title"]) for r in rows})
gone = [r for r in first if r["uid"] not in now_keys and S.norm_title(r["title"]) not in now_keys]

cols = ["uid", "title", "year", "venue", "doi", "arxiv_id", "url", "sources"]
with open(os.path.join(HERE, "rerun_%s_records.csv" % date), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols + ["status"])
    for r in rows:
        w.writerow([r[c] for c in cols] + ["new" if r in new else "screened in the first run"])
with open(os.path.join(HERE, "rerun_%s_new_with_abstracts.csv" % date), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(cols + ["abstract"])
    for r in new:
        w.writerow([r[c] for c in cols] + [r["abstract_full"]])
lines = ["Repeat of the core search S1 on %s" % date, ""]
for src in S.SOURCES:
    m = mans[src]
    lines.append("%-17s reported %s, retrieved %s, complete %s, fetched %s" % (
        S.SOURCE_LABEL[src], m["reported_count"], m["retrieved"], m["complete"],
        m["pages"][0]["fetched_utc"] if m["pages"] else "-"))
lines += ["", "unique records in the repeat: %d" % len(rows),
          "unique records of S1 in the first run (2026-10-23): %d" % len(first),
          "new records: %d" % len(new),
          "records of the first run that the indexes no longer return: %d" % len(gone)]
lines += ["  gone: %s | %s" % (r["uid"], r["title"][:90]) for r in gone]
open(os.path.join(HERE, "rerun_%s_summary.txt" % date), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("\n".join(lines))
