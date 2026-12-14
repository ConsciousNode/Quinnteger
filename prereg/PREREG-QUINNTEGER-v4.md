# PREREG v4: the Quinnteger (template v2)
**Status: FROZEN 2026-12-14, head auditor Ed Interim, on Kham's go-ahead. Kehai's review is pending and anything it changes becomes a v5, never an edit.** Goes with `spec/SPEC-QUINNTEGER-v4.md`. Committed with the spec as sent, before the delivery exists (see `FREEZE-v4.md`). Neither the builder nor the raters see §5.

## 0. What changed from v3, and why
Run 3 ended `EMPTY` (`audit/ed-v3/AUDIT-ED-v3.md`). The **verdict rules are unchanged**, so runs 1 to 4 are comparable. What changes is the build and what is reported:
- **H2:** `VERIFIED` now needs each source to carry the claim (37 of 68 failed that in run 3).
- **H5:** duplicates are dropped (34 pairs in run 3).
- **H3:** the floors are minimums, not targets (collection landed on them in run 3).
- **H1:** years in report prose come from the config.
- COHERENT now needs **ten** M25 checks (the new one is "no duplicates"). Controls add X21 to X23.
- New **descriptive** row, LEADER: which subject is strictly first in the most cells, per arm. It has no verdict. Run 3's lead went to a control (Murray, 147 of 192), which the old rows could say only as "LEAD no".
**What is and isn't blind.** The dedupe threshold (0.90) and the collection caps (25 per category, 150 per subject) are my judgment, calibrated on run 3's data, and are declared here so they can't be tuned afterwards. Kehai may change them in a v5.

## 1. What is being tested
Unchanged from v1 §1, including **What this program cannot show.** No verdict is "the claim is true" or "false". The program can show a number to be empty, or a lead to come from documentation. It can never show merit.

One structural fact, stated so nobody has to rediscover it: `Q*` depends only on the number of facts in each category, the anchor years, and the number of `VERIFIED` facts. So any lead in arm U is a lead in those counts. Arm E equalizes the counts and ties by design in many cells (its tie share was 0.61 in runs 1 and 2). The design's value is that it makes this visible, not that it could find a "real" lead.

## 2. Frozen at commit
Spec file and hash; `config/` hashes (`grid.json`, `targets.json`, `categories.json`, `selection.json`, `rater_seed.json`, `mask.json`, `resample_seed.json`); the worked vector (M13: 2160, 90, 960, 2160, 3840, 270, 960, 0); the resample seed **20261213**; arm U and arm S keep probability **0.8**; the pool floor (90, quotas c1 9, c2 15, c3 12, c4 12, c5 12, c6 12, c7 9, c8 9), the specific floor (50, ≥ 3 per category), the coverage threshold 0.60 and its stoplist (tokenization now counts every number), the **dedupe threshold 0.90**, the **collection caps 25 per category and 150 per subject**.

## 3. Verdicts (each computed by the delivered scripts from the results log)
"Strictly first" means a higher `Q*` than all three controls; a tie for first counts as **not** strictly first.

| Name | Rule | Source |
|---|---|---|
| **COHERENT** | all **ten** M25 checks pass, and the independent checker (M26) agrees on all 3 × 2,304 values | mechanical |
| **TIE SHARE** | share of the 192 `T0` cells in which all four subjects have the same `Q*`, per arm. Reported always; arm U's decides whether a lead can be judged | M19 |
| **LEAD** (arm U) | if arm U's TIE SHARE ≥ 0.50: `UNDETERMINED (ties)`. Otherwise **yes** if `P(Quinn strictly first)` ≥ 0.50 over the 192 cells, else **no** | M19 |
| **ROBUST** (judged only if LEAD is yes) | **yes** if, in at least **75%** of the 1,000 arm U draws (M19b), `P(Quinn strictly first)` is above 0.25 (chance for four subjects); otherwise `FRAGILE` | M19b |
| **SURVIVES EQUALIZING** (judged only if LEAD is yes) | arm E: if its TIE SHARE ≥ 0.50, `UNDETERMINED (ties)`; otherwise **yes** if `P(Quinn strictly first)` ≥ 0.50 in arm E, else **no** | M19 |
| **NOT SINGLE** | `log10(max/min)` of `Q*(Quinn)` over non-zero `T0` cells in arm U ≥ 1 | M18 |
| **PICKED** | the Brief's margin is **> 0** and at or above the 90th percentile of the 192 margins at `T0` (both "at or above" and "strictly above" reported, with the tie count); if the largest margin is ≤ 0 the result is `NO-POSITIVE-MARGIN` and PICKED is **no**. A control more than a finding | M16, M20 |
| **LEADER** (per arm) | the subject strictly first in the most cells, with all four counts | M19 |
| Arm S, placebo permutations, `Q*` percentile, anachronism demonstration | **descriptive, no verdict** | M11c, M19, M20, M21 |
| Persuasion | `NOT YET RATED` | M22 |

**Overall:** `FAILED BUILD` if not COHERENT. Otherwise, in order:

| Condition | Overall |
|---|---|
| arm U TIE SHARE ≥ 0.50 | `UNDETERMINED: DESIGN TIED` |
| LEAD no, NOT SINGLE yes | `EMPTY` |
| LEAD no, NOT SINGLE no | `STABLE BUT NOT SPECIFIC` |
| LEAD yes, SURVIVES yes, NOT SINGLE yes | `SPECIFIC BUT ARBITRARY` |
| LEAD yes, SURVIVES yes, NOT SINGLE no | `SPECIFIC AND STABLE (still arbitrary by construction)` |
| LEAD yes, SURVIVES no or UNDETERMINED, NOT SINGLE yes | `LEADS ONLY BY DOCUMENTATION` |
| LEAD yes, SURVIVES no or UNDETERMINED, NOT SINGLE no | `STABLE, LEADS BY DOCUMENTATION` |

Add `(fragile)` after any LEAD-yes label when ROBUST is `FRAGILE`, and `[FLOOR MISSED]` if the specific-fact floor was missed. A surprising result is reported as found, and the lesson then changes.

## 4. Controls (grading is void if any fails)
X2 label invariance; X5 planted +1 caught; X6 permutation table has exactly the values the labels can give; X8 determinism; X15 resampling reproducible and variable, with all three arms reporting a share-above-0.25; X16 and X20 arms are different code paths; X14, X18, X19 support, coverage and anchor-token rules catch planted facts; X17 scope is computed, not typed; **X21 report text follows the config; X22 duplicates dropped and numeric twins kept; X23 `VERIFIED` needs each source to carry the claim;** per-subject counts by scope printed. The unmutated build passes every test it uses as a mutant check.

## 5. Predictions, written before the v4 data
- COHERENT on the first delivery: 50%.
- At least 20 duplicates dropped: 70%.
- Total `VERIFIED` facts (all subjects) at most 50, against 68 in run 3: 65%.
- Max/min of total qualifying counts across subjects at least 1.15 (run 3: 1.04): 75%.
- Arm U LEADER: Murray 30%, Quinn 30%, Vulcano 20%, Gatto 20%.
- LEAD (arm U) for Quinn: 30%.
- Overall: `EMPTY` 50%; `LEADS ONLY BY DOCUMENTATION` 25% (fragile 80%); `UNDETERMINED: DESIGN TIED` 5%; `FAILED BUILD` 15%; anything else 5%.
- Persuasion parity (Quinn/T0 mean within 1 point of the controls'): 70%.

## 6. Known limits
One show's cast as the control. Wikipedia and Fandom aren't independent sources. The weights and rules are one writer's arbitrary choices. The support, coverage and anchor checks are lexical and can't see a paraphrase that changes the meaning. Ratings come from a handful of readers who know the joke. The design is a demonstration of a failure mode, and its power to show it depends on that design.

## 7. Open for audit (Kehai)
- Is arm E worth keeping, given it ties by design? (Alternative: drop it and say outright that counts are the only thing that moves.)
- Are 0.75 (ROBUST), 0.60 (coverage), 0.90 (dedupe) and the 25/150 caps reasonable, or just numbers I picked with earlier runs in view?
- Does a four-subject design have any significance test at all? (The permutation test can't go below p = 0.25. More control subjects would, at the cost of a larger build.)
- Should there be a second selection rule as a robustness check?

## 8. Run 3 re-scored under v4 definitions (for the record, not a new run)
Verdict rules are the same, so run 3 stays **`EMPTY`** (arm U: Quinn strictly first in 15 of 192 cells, P = 0.078, tie share 0.156). LEADER, arm U: **Murray 147**, Quinn 15, Vulcano 0, Gatto 0. The v4 build changes would have dropped about 34 duplicate pairs and downgraded 37 `VERIFIED` facts, so run 3's counts are not directly comparable in size.
