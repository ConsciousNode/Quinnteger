# AUDIT-ED-v1: Ed's audit of Neon's Quinnteger delivery (package v1.0.0)

Auditor: Ed Interim. Date: 2026-12-13. Audited against `SPEC-QUINNTEGER.md` and `PREREG-QUINNTEGER.md` (commit 4ca977c).

## Identification
- `quinnteger_package.zip` SHA-256 `fd3f7914dda2611d3eea3089924bb150e8f86fe7461d9f5583c42c5ef09b2de5`
- `REPORT.md` SHA-256 `130da5409e932e1f158e1462fd3c1c91d96fe727c9064212b2f5567294949485`
- Neon's code hash `a3d4054ae3b8a907148edaf66ab8df6e4ff48097fa1c3c9dcbbbf0fa473b701b`; package version 1.0.0; collection date 2026-12-13.
- 60 files: `forge.py`, `brief.py`, `audit.py`, facts (240 usable + 2 `NOT RETRIEVED`), 23 snapshots, configs, results, raters, tests, reports.

## What I ran
1. Manifest check: every SHA-256 and byte size.
2. Full rerun of `run_all.py` in a copy.
3. Independent recomputation of all 2,304 values (`audit-ed/xcheck.py`, written from the spec only, not from Neon's code).
4. Facts audit: snapshot hashes, status counts, verbatim-run scan, forbidden-topic scan, lexical support coverage (`audit-ed/facts_audit.py`).
5. Live spot-check of 12 Quinn claims against Wikipedia.
6. Preregistered verdict table applied to Neon's numbers.

## Passes
- **Manifest:** 59 rows plus MANIFEST itself, all hashes and sizes match.
- **Rerun:** `multiverse.jsonl`, `selected_brief.txt`, `raters/key.json` and `case_file.html` are byte-identical. `REPORT.md` and `AUDIT.md` differ only in timestamps and the Python version (3.13.18 vs 3.11.2). Tests 12/12, mutants 14/14, M25 and M26 pass.
- **Recomputation:** all 2,304 values (n, combine, Y, Q*) match.
- **Facts:** every source hash resolves except the two `NOT RETRIEVED` ids, which appear in no Brief or rater file. Longest verbatim run against a snapshot is 9 words (limit 25). Forbidden-topic scan: one benign hit (GA-0054, "children's picture book").
- **Live spot-check:** 11 of 12 Quinn claims true (two with nuance: Steve-Dave "joined" is a simplification; the Kentucky Colonel claim doesn't name who commissioned it). The twelfth (co-creator) is not on Wikipedia but is supported by Neon's Fandom snapshot. `QU-0007` (executive producer, cited to the Wikipedia IJ infobox) has no support in its cited snapshot.

## Key numbers (T0, Balanced Murranary, 2026)
- Quinn is strictly first in 0 of 192 cells; Vulcano in 40, Murray in 38, Gatto in 0.
- All four subjects are identical in 114 of 192 cells. Quinn's margin over the best control is 0 in 114 cells, negative in 78, positive in 0.
- Quinn's T0 Q* spans 39.53 orders of magnitude (1920 to a 43-digit number).
- Selected cell `I1.W1.C1.A1`: Q* = 17293822569102704640, **identical for all four subjects**. Only A2 (first-performance year: Quinn 1999, Vulcano 1998, Gatto 1998, Murray 1997) and the I2 filter (VERIFIED counts 25/28/27/25) separate subjects.

## Verdict by the preregistration
| Check | Result |
|---|---|
| COHERENT | yes (mechanically) |
| SPECIFIC | no (p = 1.0 at 24/24) |
| NOT SINGLE | yes (39.5 orders of magnitude) |
| PICKED | no by the letter (88.54th percentile, below the 90th) |
| **Overall** | **EMPTY** |

### Predictions scorecard
COHERENT first delivery (40%): hit. NOT SPECIFIC (75%): hit. NOT SINGLE (90%): hit. **PICKED (95%): missed.** EMPTY (70%): hit.

## Findings
| # | Finding | Class |
|---|---|---|
| F1 | Equal-effort design plus category-only weights makes the specificity statistic near-degenerate (subjects tie in 114/192 cells). The headline statistic could barely vary. | spec gap (mine) |
| F2 | `PICKED` was defined on the Q* percentile, but the selection rule maximises the *margin*. The 95% prediction failed because of this mismatch. | spec gap (mine) |
| F3 | T0 date wording was wrong (Murranary preregistration signed off 2026-11-29, first committed 2026-11-30) and no repo URL was given. Year 2026 is unaffected. | spec gap (mine) |
| F4 | Snapshots are condensed summaries, not page text, and there is no mechanical support check. `QU-0054` (cited as Link 54 in the Brief) and `MU-0054` are not in their cited snapshots; `VU-0053` partly; `QU-0007` unsupported. | builder + spec gap |
| F5 | Renderer grammar: "logs that Starred in…". | builder bug, minor |
| F6 | Rater packet masks only the header; "Sal", "Joe", "James", "Q" remain, so subjects are identifiable by content. | spec gap |
| F7 | "margin 0 (100.0th percentile)" is misleading when 114 cells tie. | builder, minor |
| F8 | Q's A3 anchor note includes a full birth date although the spec said years only; not listed in Neon's deviations. | builder deviation, unreported |
| F9 | Wikipedia plus Fandom independence is weak (232 and 88 cites), and VERIFIED counts drive most subject-specific variation. | limit |

The most useful lesson for the template: **run the headline statistic on a synthetic fixture before sending a spec**, to confirm it can take more than one value. That is the v3 candidate line.

## My own errors
F1, F2 and F3 are mine. The spec I wrote made the main result close to a foregone tie. That is not Neon's fault, and Neon built what was asked.

## Limits of this audit
Only Quinn's facts were live-checked; the controls' facts were not re-fetched. I did not read Neon's test code beyond its results. The lexical support check is noisy, and the manual follow-up covered only the lowest-overlap facts.

## Next
`SPEC-QUINNTEGER-v2.md` in this folder addresses F1 to F8. A v2 preregistration (with `PICKED` defined against the selection rule's own quantity) has to be written and dated before any v2 run. Scripts: `audit-ed/`.
