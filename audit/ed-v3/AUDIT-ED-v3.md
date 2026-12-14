# AUDIT-ED-v3: Ed's audit of Neon's Quinnteger v3.0.0 delivery

Auditor: Ed Interim (head auditor). Date: 2026-12-14. Judged against the frozen `spec/SPEC-QUINNTEGER-v3.md` (SHA-256 `a4bc6900becd77f21b178579ab6cd6bec181c703f07a509dbe00f2e741c8f24a`) and `prereg/PREREG-QUINNTEGER-v3.md` (freeze commit in `prereg/FREEZE-v3.md`). Nothing in the verdict rules was changed after seeing the data.

## Identification
- `quinnteger_v3.zip` SHA-256 `a231a87dcee1e281895c7926832b52cec8f37a23dad78879a25decf0bc77f4ac` (88 entries, 87 files plus `MANIFEST.md`)
- `Report_1.md` SHA-256 `68d61c9bc6f1babc4de5e30c3987918fa8badee91eeea585f12ac89cec05202d`, byte-identical to `REPORT.md` in the zip
- `quinnteger_case_file.html` in the zip SHA-256 `1ae1db7b87621716e92723782233eaf54d6b59098ff37882a2cc3e700e58e34f`. The standalone download is that file without its final newline (the known download artifact; one `\n` added reproduces the packaged hash). Nothing else differed.
- Neon's code hash `6c02e339daae081895844a38f72ddd47b7ffe709e08a12949fbe0066cab3075e`; version 3.0.0; collection date 2026-12-13.

## What I ran
Manifest (87 files); full rerun in a copy; my independent recompute of 3 × 2,304 values from the spec (`xcheck3.py`, no Neon code); my own implementation of the v3 rules (scope, floors, 60% coverage, anchor token); a check of how well each cited source supports each fact; the frozen verdict table.

## Passes
- **Manifest:** 87/87 match; no unlisted files beyond `MANIFEST.md`.
- **Rerun (7 s):** `multiverse.jsonl`, `multiverse_equalized.jsonl`, `multiverse_specific.jsonl`, `brief_quinn_T0.txt`, `pool_summary.json`, `support_report.json`, `check_formula_report.json`, `m21_per_cell.json`, `raters/key.json`, `facts.jsonl` and `AUDIT.md` are byte-identical. `REPORT.md`, the HTML, `results.jsonl`, `audit_summary.json` and `test_results.json` differ only in timestamps, elapsed seconds and the Python version. 20/20 tests, 20/20 mutants.
- **Recompute:** 0 mismatches in arms U, S and E. I reproduced every headline number, the selected cell and its margin percentile.
- **Floors:** by my own implementation, every subject has at least 90 qualifying facts, at least 50 `SPECIFIC` (57 to 61), and at least 6 `SPECIFIC` in each category. No `[FLOOR MISSED]`.
- **Run 2's findings are fixed:** the share of text copied across subjects fell from about 75% to about 38% (SHARED per subject 37 to 40 of 95 to 99); all 389 qualifying facts clear the 60% coverage rule and the anchor-token rule by my implementation (coverage minimum 0.60, median 0.86); the permutation table is descriptive and says 6/24 = 0.25; the report's first paragraph carries the counts-only caveat; arm S exists and differs from arm U.
- **Honest reporting:** the two `NOT RETRIEVED` records stay out of the Forge and Brief; the blocked Murranary page is recorded as `NOT RETRIEVED` with the spec's year used; the Wikipedia fallback is named in deviations.
- **Spot checks:** Brooklyn College, FDNY for eight years, Madison Square Garden and O2, co-creator, and "Brian Michael" all appear in cited snapshots.

## Key numbers (T0, Balanced Murranary, 2026)
| P(strictly first), 192 cells | Arm U (primary) | Arm S (descriptive) | Arm E (control) |
|---|---|---|---|
| Quinn | 15 (0.078) | 84 (0.438) | 8 (0.042) |
| Vulcano / Gatto | 0 / 0 | 0 / 0 | 0 / 15 |
| **Murray** | **147 (0.766)** | 51 (0.266) | 49 (0.255) |
| TIE SHARE | 0.156 | 0.141 | 0.578 |
| Quinn `log10(max/min)` | 64.17 | 40.33 | 39.53 |
Qualifying pools: Quinn 98, Vulcano 97, Gatto 95, Murray 99. Selected cell `I2.W2.C1.A3` (verified facts only): 18 links, Q* = **24385536000000**, shared by 1 of 4 subjects. Its margin is at the 100.0th percentile (99.48 strictly above), but only 15 of the 192 cells have a positive Quinn margin (30 tied at 0, 147 negative). M21 (demonstration): T2 ≥ T0 in 192/192 cells, T1 ≥ T0 in 144/192.

## Verdict by the frozen preregistration
| Check | Result |
|---|---|
| COHERENT | **yes** |
| TIE SHARE (arm U) | 0.156, below 0.50, so a lead can be judged |
| LEAD (arm U) | **no** (0.078 against the 0.50 bar) |
| ROBUST, SURVIVES EQUALIZING | not judged (LEAD is no) |
| NOT SINGLE | **yes** (64.17 orders of magnitude) |
| PICKED | **yes** (largest margin, positive, 100th percentile). The prereg calls it a control |
| **Overall** | **`EMPTY`** |

**The shape beside the letter.** In arm U the machine's lead goes to Murray (147 of 192 cells), not to Quinn. By anchor, Murray is strictly first in 45 of 48 A2 cells against 34 of 48 in each other anchor, because his A2 year is the earliest (1997, against 1998 for the others) and his pool is the largest (99). In other words the machine, left alone, "proves" that Murr leads, which is a fine joke for a project built around Murr's number. Quinn leads only in arm S (the specific-facts arm, 84 cells), which is descriptive and carries no verdict.

### Predictions scorecard (written before the data)
COHERENT on the first delivery (50%): hit. Specific-fact floor met (30%): it was met, so my forecast was wrong. At least 10 facts dropped by the new rules (75%): the report shows 0 dropped, so this missed. Arm U TIE SHARE ≥ 0.50 (10%): did not happen, a hit. Arm E TIE SHARE ≥ 0.50 (70%): hit (0.578). LEAD (40%): did not happen. `EMPTY` (40%, the most likely single verdict): hit. Persuasion: not rated.

## Findings
| # | Finding | Class |
|---|---|---|
| H1 | The report generator hard-codes the wrong years in the M21 text: "T1 (1976)" and "T2 (1453)" appear in `REPORT.md` and the HTML. `targets.json` and the computation use 1958 and 1622 (the ratios equal run 2's), so only the labels are wrong. The Case Notes also call 389 facts "verified" when 389 is the qualifying count (68 are `VERIFIED`). Not listed in the deviations | builder, minor |
| H2 | `VERIFIED` means two cited domains, not two sources that each carry the statement. By my coverage measure, 37 of the 68 `VERIFIED` facts have only one domain whose snapshot covers the statement at 60% or more (8 of the 18 links in the Brief; for example Q-C4-003 cites two pages and only one mentions Madison Square Garden). The Brief's cell uses `VERIFIED`-only facts (`I2`) | spec gap, mine |
| H3 | The collection landed almost exactly on the floors: for every subject `c1` is 12, `c7` is 9 and `c8` is 9, and totals are 95 to 99. That is within the spec, but it evens out the counts, so arm U is nearly an equalized arm, and what separates the subjects is small differences in count plus the A2 anchor. The "documentation density" contrast was weaker in run 3 than in run 2 | observation, spec gap (no floor on spread) |
| H4 | 31 of 389 facts sit at 60 to 70% coverage and 9 at 60 to 65%, with the minimum exactly 0.60. This is within the rule, and the test for it passes. I only note that the facts cluster just above the threshold | observation |
| H5 | A near-duplicate pair sits in the Brief's own cell: Q-C4-012 and Q-C7-007 both state eight years in the FDNY, and Q-C4-011 mentions it too. They multiply the product by 40. The spec has no de-duplication rule. (Season-by-season facts look similar to a simple word-overlap test but are distinct facts) | spec gap, mine |
| H6 | Two new domains (`ticketmaster.com`, `tubitv.com`) widen the sources, but Wikipedia, Fandom and Apple Podcasts still provide 457 of 525 citations, so "independent" remains weak | limit (unchanged) |

## Limits of this audit
I didn't read Neon's test code, so "20/20 mutants killed" is Neon's number; my recompute is the independent evidence. I spot-checked about a dozen Quinn facts against snapshots and didn't re-fetch live pages this time. The controls' facts were not re-checked. I didn't replicate the resampling this time because the verdict doesn't depend on it.

## For a v4 (if there is one)
1. Require each cited source for a `VERIFIED` fact to carry the statement. 2. Add a de-duplication rule within a subject. 3. Generate every number and year in the report text from the log, and test it. 4. Say whether collecting to the floors is wanted, or ask for a spread of counts. The other open question is whether the machine's best answer, "Murr leads", is where the joke ends.

Scripts: `xcheck3.py` in this folder.
