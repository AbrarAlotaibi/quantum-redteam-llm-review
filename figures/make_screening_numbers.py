"""Numbers of the eligibility screening of the sampling frame, as LaTeX macros.

Usage:  python figures/make_screening_numbers.py      (from the repository root)
        python figures/make_screening_numbers.py <frame_screening folder> <selected_studies.csv> <out .tex>
Every number that the article quotes on the screening of the sampling frame (Section 2.3, the
flow figure, and the table of eligible records by role) is computed here from the screening
records and written to figures/data/screening_numbers.tex; none is typed into the manuscript.

The macros eligible, oneonly and neither count the records by the two main screeners after the
abstracts were retrieved; the pool macros (poolR1 ...) count the records eligible by both.
The macros that start with adj and final give the outcome after the third screener.
The macros that start with val give the validation of a random sample by the first author
(search/frame_screening/validation), with Wilson 95% intervals, if the decisions are entered.
"""
import csv, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
args = sys.argv[1:] or [ROOT / "search" / "frame_screening", ROOT / "search" / "selected_studies.csv",
                        ROOT / "figures" / "data" / "screening_numbers.tex"]
d, sel_path, out = Path(args[0]), args[1], Path(args[2])
rows = lambda p: list(csv.DictReader(open(p, encoding="utf-8", newline="")))
fs, roles, sel = rows(d / "phase4_eligibility" / "frame_screening.csv"), rows(d / "phase5_selection" / "eligible_by_role.csv"), rows(sel_path)


def kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in set(ca) | set(cb)) / n / n
    return po, (po - pe) / (1 - pe)


el = lambda c: c in ("IC1", "IC2")
pairs = [(r["code_A"], r["code_B"]) for r in fs]
po, k_all = kappa(pairs)
_, k_el = kappa([(el(a), el(b)) for a, b in pairs])
both = [r for r in roles if r["eligible_by"] == "both screeners"]
_, k_role = kappa([(r["role_A"], r["role_B"]) for r in both])
st = Counter((r["decided_by"], r["final"]) for r in fs)
rep = [r for r in sel if r["route"] == "representative"]
both_uids = {r["uid"] for r in fs if r["decided_by"] == "both screeners" and r["final"] == "eligible"}
in_frame = [r for r in rep if r["uid"]]
assert all(r["uid"] in both_uids for r in in_frame), "a selected study in the frame is not eligible by both screeners"
fmt = lambda n: "{:,}".format(n).replace(",", "{,}")
adj_el, adj_not = st[("third screener", "eligible")], st[("third screener", "not eligible")]
vals = {
    "screened": fmt(len(fs)), "eligible": fmt(st[("both screeners", "eligible")]), "oneonly": fmt(adj_el + adj_not),
    "neither": fmt(st[("both screeners", "not eligible")]),
    "agreepct": "%d" % round(100 * po), "kappaall": "%.2f" % k_all, "kappaelig": "%.2f" % k_el, "kapparole": "%.2f" % k_role,
    "rep": str(len(rep)), "inframe": str(len(in_frame)), "snowball": str(len(rep) - len(in_frame)),
    "icone": str(sum(r["criterion"] == "IC1" for r in rep)), "ictwo": str(sum(r["criterion"] == "IC2" for r in rep)),
    "roleunassigned": str(sum(not r["role"] for r in both)),
    "primary": str(len(sel)),
    "setaside": str(sum(1 for _ in open(Path(sel_path).parent / "full_text_exclusions.csv", encoding="utf-8")) - 1),
    "adjeligible": fmt(adj_el), "adjnot": fmt(adj_not), "finaleligible": fmt(st[("both screeners", "eligible")] + adj_el),
    "finalnot": fmt(st[("both screeners", "not eligible")] + adj_not),
    "rescreened": fmt(sum(r["screening_round"] != "1" for r in fs)), "noabstract": fmt(sum(r["abstract_available"] == "no" for r in fs)),
}
for role in ("R1", "R2", "R3", "R4", "R5", "R6"):
    vals["pool" + role] = fmt(sum(r["role"] == role for r in both))
    vals["finalpool" + role] = fmt(sum(r["role"] == role for r in roles))
va = d / "validation" / "author_decisions.csv"
if va.exists():
    from math import sqrt

    def wilson(x, n, z=1.959964):
        p = x / n
        c = (p + z * z / (2 * n)) / (1 + z * z / n)
        h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
        return p, max(0.0, c - h), min(1.0, c + h)

    key = {r["uid"]: r for r in rows(d / "validation" / "sample_key.csv")}
    dec = rows(va)
    strata = {"dis": ("discordant", adj_el + adj_not), "ex": ("jointly_excluded", st[("both screeners", "not eligible")])}
    vals["valtotal"] = str(len(dec))
    vals["valchanged"] = str(sum(r["initial_screen"] != r["author_decision"] for r in dec))
    for tag, (name, size) in strata.items():
        g = [r for r in dec if key[r["uid"]]["stratum"] == name]
        x = sum(r["author_decision"] == "eligible" for r in g)
        p, lo, hi = wilson(x, len(g))
        vals["val%sn" % tag], vals["val%sel" % tag] = str(len(g)), str(x)
        vals["val%sinit" % tag] = str(sum(r["initial_screen"] == "eligible" for r in g))
        vals["val%spct" % tag], vals["val%slo" % tag], vals["val%shi" % tag] = ("%d" % round(100 * v) for v in (p, lo, hi))
        # records of the whole stratum that would be eligible at the validated rate, to the nearest ten
        vals["val%sest" % tag], vals["val%sestlo" % tag], vals["val%sesthi" % tag] = (fmt(int(round(size * v, -1))) for v in (p, lo, hi))
    g = [r for r in dec if key[r["uid"]]["stratum"] == "discordant"]
    x = sum(el(key[r["uid"]]["code_C"]) == (r["author_decision"] == "eligible") for r in g)
    p, lo, hi = wilson(x, len(g))
    vals["valagreec"] = str(x)
    vals["valagreecpct"], vals["valagreeclo"], vals["valagreechi"] = ("%d" % round(100 * v) for v in (p, lo, hi))
lines = ["%% Generated by make_screening_numbers.py from the frame screening records. Do not edit.",
         "\\newcommand{\\scr}[1]{\\csname scr@#1\\endcsname}"]
lines += ["\\expandafter\\def\\csname scr@%s\\endcsname{%s}" % kv for kv in vals.items()]
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
for kv in vals.items():
    print("%-15s %s" % kv)
