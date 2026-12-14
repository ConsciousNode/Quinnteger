# AUDIT-ED-v2: Ed's audit of Neon's Quinnteger v2.0.0 delivery

Auditor: Ed Interim (head auditor). Date: 2026-12-13. Judged against the frozen `spec/SPEC-QUINNTEGER-v2.md` (SHA-256 `b09cd004b6d56068c53b384446f254ab396b5853744d79302c23f85077750ea9`) and `prereg/PREREG-QUINNTEGER-v2.md` (freeze commit `a336521`, see `prereg/FREEZE-v2.md`). Verdict rules were not changed after seeing the data.

## Identification
- `quinnteger_v2.zip` SHA-256 `e1b62ce3eed088ba154781d5385466621ff77f21c68bcd2adbd3dce919791b95` (77 entries, 76 files plus `MANIFEST.md`)
- `Report_1.md` SHA-256 `2a3f36521216cf8160cd76e653c55d0828b495b4d1837e0dabd14ed2357bf8c8`; byte-identical to `REPORT.md` inside the zip
- `quinnteger_case_file.html` in the zip SHA-256 `938cfda8609e77f497a14cd1875f6fc306e53a8fec16e72e721a508bc82f7425`. The standalone download is the same file **without its final newline** (the known download artifact: adding one `\n` reproduces the packaged hash). No other discrepancy.
- Neon's code hash `dde9efecbc2d46d75927e765664b18a0f2e6b28a284102240e26ecedd8234546`; version 2.0.0; collection date 2026-12-13.

## What I ran
1. Manifest: all 76 listed files, byte size and SHA-256. 2. Full rerun of `run_all.py` in a copy. 3. Independent recomputation of all 2 × 2,304 values from the spec (`xcheck2.py`, imports none of Neon's code). 4. My own replica of the arm U resampling (`resample_check.py`). 5. Facts audit: hashes, support, shared text, forbidden topics (`facts_audit2.py` plus a word-overlap pass). 6. Live check of Quinn's claims. 7. The frozen verdict table.

## Passes
- **Manifest:** 76/76 match. No unlisted files besides `MANIFEST.md`.
- **Rerun (11 s):** `multiverse.jsonl`, `multiverse_equalized.jsonl`, `brief_quinn_T0.txt`, `m21_per_cell.json`, `pool_summary.json`, `raters/key.json` and `facts.jsonl` are byte-identical. `REPORT.md`, `AUDIT.md`, `results.jsonl`, `audit_summary.json` and the HTML differ only in timestamps, the Python version (3.13.18 vs 3.11.2), elapsed seconds, and one set-ordering line in a test's failure message. Tests 16/16, mutants 16/16.
- **Recomputation:** 0 mismatches in either arm (n, combine, Y, Q*). I also reproduced every headline number below.
- **Selection:** my own rule application (largest margin, then larger Q*, then lowest cell id) picks `I1.W2.C1.A3`, the same as the Brief. Footer present, with per-subject counts and the share count.
- **Fixes from run 1 held:** no capitalised-verb grammar error; no full date in `anchors.json`; masking now removes names and nicknames (the only residual tokens in the rater packet are the formula symbol `Q*` and "James Garfield" inside an episode title); snapshots are verbatim text (32 files, 58 KB, up from a 16 KB summary); every non-NR source hash resolves; the two `NOT RETRIEVED` facts appear in no Brief or rater file; domains 7 (one NR).
- **Support:** my lexical check finds 0 facts with a number or two names missing from their cited snapshots. Longest verbatim run against a snapshot is 12 words (limit 25). The word-overlap pass flagged a few weakly supported generic facts (G4).
- **Live and snapshot spot-check:** the ones I checked against the Wikipedia copy (Screamboat, Kentucky Colonel, Key West festival, FDNY eight years, Rubsam & Horrmann revival, It's Your Show win) are true. The cruise, Radio City, MSG and O2 claims aren't on Quinn's page, but they are in the cited IJ and Tenderloins snapshots (including "three sold-out nights"). Executive producer on IJ and on Misery Index is in the cited snapshots. Small nuances: "replacing Mike Boccio" (the page says he became the fourth member after Boccio left), the cruise was hosted by the troupe as a whole, and "Don't Move (2026)" is listed as TBA on the copy I fetched while the snapshot says 2026.

## Key numbers (T0, Balanced Murranary, 2026)
| | Arm U (primary) | Arm E (control) |
|---|---|---|
| Quinn strictly first | 119/192 (0.620) | 0/192 |
| Quinn weakly first | 155/192 | 117/192 |
| Vulcano / Gatto / Murray strictly first | 18 / 0 / 19 | 0 / 0 / 48 |
| TIE SHARE (all four identical) | 0.172 (33) | 0.609 (117) |
| Quinn `log10(max/min)` | 82.75 | 39.53 |
Pool sizes (qualifying facts): Quinn 125, Vulcano 119, Gatto 108, Murray 121. Selected cell `I1.W2.C1.A3`: Q* = 107296146809775034450064591626475971153169007949694360217752319295488000000000000000000 (87 digits), shared by 1 of 4 subjects. Margin percentile 100.0 at-or-above and 99.48 strictly-above (1 tied cell). Margins: 119 positive, 36 zero, 37 negative. M21 (demonstration): T2 ≥ T0 in 192/192 cells, T1 ≥ T0 in 144/192.

## Verdict by the frozen preregistration
| Check | Result |
|---|---|
| COHERENT | **yes** (M25 checks pass per Neon, M26 agreement confirmed by my independent recompute, 0 mismatches) |
| SPECIFIC (arm U) | **no**. (a) 0.620 ≥ 0.50 passes. (b) rank 1 of 24 fails (observed 6/24), **but see G1: the bar was unattainable**. (c) at least 90% of draws above 0.25 fails: mean 0.361, 5th percentile 0.0, and my replica gives 59–61% of draws above 0.25 |
| SURVIVES EQUALIZING | not judged (SPECIFIC is no). Descriptive: Quinn's strict lead is 0/192 in arm E |
| NOT SINGLE | **yes** (82.75 orders of magnitude) |
| PICKED | **yes** (margin > 0, 99.5th to 100th percentile). As written in the prereg, this is mostly a check that the rule was followed |
| **Overall** | **`EMPTY`** |

**By the letter, EMPTY. By the shape of the data, something more specific.** In arm U Quinn leads strictly in 62% of cells, and that lead disappears when counts are equalized, which is the pattern `SPECIFIC ONLY BY DOCUMENTATION` was written for. The frozen table only reaches that label when SPECIFIC is yes, and (c) fails because the lead is fragile under a 20% thinning of the facts. I report EMPTY as the verdict and note the shape beside it. I did not redefine anything.

### Predictions scorecard (written before the data)
COHERENT on the first delivery (45%): hit. Arm U TIE SHARE ≥ 0.50 (25%): did not happen (0.17), a hit. Arm E TIE SHARE ≥ 0.50 (65%): hit (0.61). SPECIFIC (arm U) yes (20%): did not happen, a hit. NOT SINGLE (90%): hit. PICKED (55%): hit. Overall `EMPTY` (50%): hit; `UNDETERMINED: DESIGN TIED` (20%) did not occur. Persuasion: not rated.

## Findings
| # | Finding | Class |
|---|---|---|
| G1 | **The placebo test cannot reach the bar the prereg set.** The statistic is "the subject in Quinn's slot", so only which fact set sits in that slot matters: the 24 permutations collapse to 4 distinct values, six copies each. The best possible rank is 6/24, so the smallest possible p is 0.25, not 1/24 = 0.042. Condition (b) was unattainable, in v1 and v2 alike, and the spec's sentence "24 permutations can't give p below 0.042" is wrong. The verdict doesn't hinge on it, because (c) fails as well | spec and prereg gap, mine |
| G2 | About three quarters of each subject's pool is **identical text shared across subjects** (91 statements are shared; 82 by all four; per subject 84–91 facts of 108–125 are shared). Only 36 / 28 / 24 / 32 facts (Quinn / Vulcano / Gatto / Murray) are unique to that subject. So the "pool ≥ 90" floor was met largely by boilerplate, and arm U's differences come from a few dozen subject-specific facts | spec gap, mine |
| G3 | The verdict table can't say "leads only by documentation" unless SPECIFIC is yes; a lead that passes (a), fails (c) and vanishes under equalizing is reported as plain `EMPTY` | prereg gap, mine |
| G4 | Four generic persona facts are repeated verbatim for all four subjects and are only loosely supported by their snapshots (word overlap 0.38 to 0.56): "performs live storytelling and audience interaction during stage comedy tours" (Q-C7-107 is Link 107), "uses improvisational comedy skills during hidden-camera challenges", "took listener calls and answered fan emails during hour-long SiriusXM broadcasts", and a few similar. The lexical support check can't catch paraphrase | builder + limit of the check |
| G5 | `T0`'s year rests on the spec alone, because the Murranary repo page couldn't be retrieved. Reported honestly as `NOT RETRIEVED` | not a defect |
| G6 | Wikipedia and Fandom still carry most citations (443 and 223 of 742), so "VERIFIED" (two domains) is weaker than it sounds | limit (unchanged from v1) |
| G7 | I didn't read Neon's test code, so "16/16 mutants killed" is Neon's number; the strongest independent evidence is my own recompute | limit of this audit |

## Limits of this audit
Only about a dozen of Quinn's claims were checked live, and my Wikipedia copy was a stored one from 2026-11-23. The controls' facts were not re-fetched. I can't reproduce Neon's exact resampling draws (the spec doesn't fix the algorithm), so (c) rests on Neon's summary plus my replica of the same design with my own seed (59–61%). The word-overlap pass is noisy.

## For a v3
1. Put at least N **subject-specific** facts per subject in the floor, and count shared facts separately. 2. Replace the 24-permutation placebo with something whose floor is below 0.25 (more control subjects, or drop it and judge on resampling). 3. Say in the verdict table what to call a lead that vanishes under equalizing. 4. Check for generic duplicated persona facts. Run the headline statistics on a synthetic fixture first, as this audit keeps finding that every statistic should be able to fail.

Scripts: `xcheck2.py`, `resample_check.py`, `facts_audit2.py` in this folder.
