# Repeat of the core search (6 December 2026)

The core search S1 (Q AND L AND S, no year limit) was first run on 23 October 2026 and returned 54 unique records (`../s1_screening.csv`). It was repeated on 6 December 2026 with the same strings, sources, parsers and deduplication (`rerun_core.py` calls `../search.py` unchanged), to bring the search up to the date of submission.

| | 23 October 2026 | 6 December 2026 |
|---|---|---|
| OpenAlex | 58 | 72 |
| arXiv | 1 | 1 |
| Semantic Scholar | 17 | 20 |
| Unique records | 54 | 69 |

Of the 69 records, 50 were screened in the first run and 19 are new. Four records of the first run are no longer returned by the indexes (all four had been excluded); they are listed in `rerun_2026-12-06_summary.txt`. The two runs together give 73 unique records.

## Screening of the 19 new records

`rerun_2026-12-06_screening.csv` holds the primary screening of the 19 new records under the rule of the first run (`../agreement_check/criteria.md`), with the basis and a reason for each decision. The first author reviewed all 19 decisions on 6 December 2026 and agreed with each; the columns `author_review` and `author_note` hold the review.

| Decision | Records |
|---|---|
| INCLUDE | 1 |
| RELATED_REVIEW | 2 |
| EXCLUDE-E1 (post-quantum or quantum cryptography) | 2 |
| EXCLUDE-E2 (fails Q, S or L) | 9 |
| EXCLUDE-E3 (not a scholarly study) | 5 |

The included record is "QGJ: Semantic Jailbreaks Against Hybrid Quantum-Classical Safety Gates" (IEEE CCPQT 2026, doi:10.1109/CCPQT71140.2026.11780296), added to IEEE Xplore on 19 November 2026. It was read in full and scored on QA1 to QA5 (`../../audit/audit_scores.json`, key `wang2026qgj`); it is the fourth core inclusion and the 37th primary study (`../selected_studies.csv`). In it the quantum component is the safety gate under attack, and the attack is classical. The agreement check by two further screeners (`../agreement_check/`) covers the 54 records of the first run only.

## Coverage check in the publisher databases

The same strings were run again on 6 December 2026 in IEEE Xplore, the ACM Digital Library and ScienceDirect, as described in `../manual_counts.md`: IEEE Xplore 3 records, ACM Digital Library 0, ScienceDirect 2 (twelve sub-queries), the same records as on 24 October 2026. IEEE Xplore does not return the QGJ paper for this string, because it matches the quoted phrase "large language model" literally and the abstract has the plural; the open indexes return it.

## Files

| File | Content |
|---|---|
| `rerun_core.py` | repeats S1 and compares it with the first run |
| `rerun_2026-12-06_records.csv` | the 69 unique records of the repeat, each marked as screened in the first run or new |
| `rerun_2026-12-06_summary.txt` | counts per source, new records, and records no longer returned |
| `rerun_2026-12-06_screening.csv` | decisions and reasons for the 19 new records |

The raw responses and the abstracts of the new records are not included (see "What is not included" in the main README).
