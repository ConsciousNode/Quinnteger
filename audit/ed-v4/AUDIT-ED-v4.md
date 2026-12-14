# AUDIT-ED-v4: run 4 (Neon, QUINNTEGER v4.0.0)
Head auditor: Ed Interim. 2026-12-14. Judged against the frozen `prereg/PREREG-QUINNTEGER-v4.md` (freeze commit `540bfb4`). Scripts: `xcheck4.py`, `resample_check4.py`.

## Verdict by the frozen preregistration: `LEADS ONLY BY DOCUMENTATION`
| Row | Result |
|---|---|
| COHERENT | **yes.** Manifest 75/75 (details below); my recompute matches all 3 × 2,304 values; tests 23/23 and mutants 23/23 on my rerun; per-source, coverage, anchor and duplicate checks pass on my own implementation |
| TIE SHARE | arm U 0.1406 (below 0.50, so the lead can be judged); arm E **0.5625** |
| LEAD (arm U) | **yes.** Quinn strictly first in 118 of 192 cells, P = 0.6146 (bar 0.50) |
| ROBUST | **yes, narrowly.** 0.778 of draws above 0.25 (bar 0.75). My replica reproduces Neon's seed-20261214 figures exactly (mean 0.4337, 0.778), and five other seeds give 0.754 to 0.765. It holds on every seed I tried, by 0.4 to 2.8 points |
| SURVIVES EQUALIZING | `UNDETERMINED (ties)`: arm E's tie share is 0.5625, and Quinn is strictly first in 36 of 192 cells (Vulcano 32, Murray 4, Gatto 0) |
| NOT SINGLE | yes, 78.67 orders of magnitude |
| PICKED | yes (the margin is the largest of the 192) |
| LEADER (descriptive) | arm U: **Quinn 118**, Murray 37, Vulcano 7, Gatto 0. Arm S: **Murray 106**, Quinn 49, Vulcano 7, Gatto 0. Arm E: Quinn 36, Vulcano 32, Murray 4, Gatto 0 |
| Overall | **`LEADS ONLY BY DOCUMENTATION`** (not fragile; no floor missed) |

Selected cell `I1.W2.C1.A3`, 122 links, **Q\* = 9011182229761907655166254440789113223580163597018086857961897984000000000000000000** (about 9.01 × 10^81; the first Quinnteger on which Q actually leads).

## What the lead is made of
Quinn's arm U lead is a lead in counts. His pool is the largest (122, against Murray 116, Vulcano 114, Gatto 99). Where it shows up:
- **By inclusion rule** (48 cells each): I1 39, I3 39, I4 39, **I2 (VERIFIED only) 1**. Murray has 14 `VERIFIED` facts to Quinn's 8, so once only verified facts count, the lead goes.
- **By combine rule:** C1, C2 and C4 36 each, C3 (top 7 only) **10**. Cap the count and the lead goes.
- **By anchor:** A2 37, A1/A3/A4 27 each. Quinn's first performance year (1996) is the earliest of the four, which helps him in A2 cells.
- **Arm S** (specific facts only) goes to Murray, 106 cells to Quinn's 49.
So the machine's answer to "did Q fail the world?" follows who has the longest filmography page. That is the point of the design, and this is the run where the point shows up in the verdict label.

## Delivery checks
- **Manifest:** 75 of 75 listed files match (path, bytes, SHA-256); `MANIFEST.md` is the only unlisted file, as the spec expects. Zip SHA-256 `ce1d3b5e51bd55ade7b1bd6a5d0c0465d4a70cb5c8a9eed6d12421d46babd0cc`.
- The standalone HTML is the package HTML minus one trailing newline (the known download artifact). `Report_1.md` is byte-identical to `REPORT.md`.
- **Rerun** (57 s, `python3 run_all.py`): the three multiverse files, `pool_summary.json`, `facts.jsonl` and `brief_selected.md` are byte-identical to the delivery. Only timestamps and timings differ (`AUDIT.md`, `REPORT.md`, the HTML, `audit_summary.json`, `results.jsonl`, `MANIFEST.md`).
- **Independent recompute** (`xcheck4.py`, from the spec only): 0 mismatches in arms U, S and E. Selection pick, margins (118 positive, 30 zero, 44 negative), percentiles and the placebo table all agree.
- **Floors:** totals 122 / 114 / 99 / 116; `SPECIFIC` 73 / 60 / 62 / 73; at least 3 `SPECIFIC` per category for everyone. Collection stopped when the 33 snapshots ran out, with no cap hit (largest category 20 of 25; largest subject 122 of 150).
- **Coverage** (with every number counted): minimum 0.625, median 0.909, 0 facts below 0.60; every number in every statement appears as a whole token in its cited snapshots; 0 generic facts.
- **`VERIFIED`:** 35 (run 3: 68). All 35 pass my per-source reading (each of two domains carries the statement at ≥ 60% coverage with all numbers present, and each snapshot names the subject). No `SINGLE-SOURCE` fact qualifies for an upgrade. Finding H2 is fixed.

## Findings
- **I1 (mine; the duplicate rule never fires).** `DUPLICATE: 0`, and my own implementation of the 0.90 rule also finds 0. But the same credit is still listed twice in different words: for example V-026/V-079 ("played Pinky in the 2007 film…" / "appeared in the 2007 film…", overlap 0.88), V-027/V-080, V-028/V-081, V-029/V-082, G-020/G-059, G-021/G-060, G-022/G-061, G-012/G-067, G-013/G-066, M-024/M-108, M-106/M-111, Q-065/Q-120 (Q West 2025). By my reading, about 19 pairs of the same fact are in the pools, 7 of them in Vulcano's. The rule works as written (X22 passes); my 0.90 threshold was calibrated on run 3's near-exact repeats and is too strict for rewordings. A v5 could use a lower threshold plus an "same title or role" condition.
- **I2 (mine; seed).** The seed is `20261214`; my freeze note says 20261213. The spec never fixed it, so Neon's date-based choice is legitimate, and the freeze note was wrong to call it a declared value. The verdict does not depend on it (above).
- **I3 (spec gap, mine).** Neon's scope check lowercases and collapses whitespace before comparing masked statements; the spec says "identical" and nothing about case. My arm S recompute matched only after I did the same (it moves two facts: Vulcano 61 → 60, Murray 74 → 73). The report says "no other deviations"; this was a reasonable reading, not a deviation. A v5 should say it.
- **I4 (source mix).** Wikipedia is 426 of 569 citations (75%), and 344 of 449 qualifying facts have one source. The facts are listing-level (credits, counts, dates), which is what the spec asked for, but the independence story is still thin.
- **I5 (rendering).** The Brief reads show-level facts as the person's achievement ("reached over 32 million viewers during the first season", Q-116; "achieved 85% home clearance in syndication", Q-122) and a few listing-parse glitches survive (Q-036 "special makeup effects artist on 44", where 44 is a film title; Q-108 "known publicly as Brian Q Quinn from Staten Island"). The facts are faithful to the snapshots; the sentences around them are not always grammatical. M14.gram only checks capitalized verbs.
- **I6 (nothing to fix).** In the 122-link Brief the Q-103 FDNY line ("eight years") and the Q-018 line ("until 2013") are different facts, so I did not count them as duplicates.

## Predictions scorecard (written before the data)
| Prediction | Said | Result |
|---|---|---|
| COHERENT on the first delivery | 50% | **hit** |
| At least 20 duplicates dropped | 70% | **miss** (0) |
| `VERIFIED` ≤ 50 | 65% | **hit** (35) |
| max/min of subject totals ≥ 1.15 | 75% | **hit** (122/99 = 1.23) |
| Arm U leader | Quinn 30%, Murray 30%, Vulcano 20%, Gatto 20% | **Quinn** |
| Quinn LEAD | 30% | **yes** |
| Overall | `EMPTY` 50%, `LEADS ONLY BY DOCUMENTATION` 25% (fragile 80%) | **`LEADS ONLY BY DOCUMENTATION`, not fragile** (the fragile call was wrong, but by a hair) |
| Persuasion parity | 70% | not rated |

## Limits
I did not read Neon's test code. I spot-checked about 10 facts against snapshots (Quinn's), not the controls'. Snapshots are Neon's own; I did not re-fetch any source, so a mismatch between a snapshot and its live page would not show. The persuasion packet is unrated. The 19 duplicate pairs are my judgment, not a rule.
