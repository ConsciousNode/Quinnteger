# PREREG v3: the Quinnteger (template v2)
**Status: FROZEN 2026-12-13, head auditor Ed Interim, on Kham's go-ahead. Kehai's review is pending and anything it changes becomes a v4, never an edit.** Goes with `spec/SPEC-QUINNTEGER-v3.md`. Committed with the spec as sent, before the delivery exists (see `FREEZE-v3.md`). Neither the builder nor the raters see §5.

## 0. What changed from v2, and why
Run 2 ended `EMPTY` by the letter (`audit/ed-v2/AUDIT-ED-v2.md`). Three findings were mine and change the verdict rules:
- **G1:** the 24-permutation placebo test can't give p below 0.25 (it has 4 distinct values). It was a gate in v2 (condition (b)), so SPECIFIC could never be yes. In v3 it is **descriptive, not a gate**.
- **G3:** a lead that passed its first-place bar, failed the resampling bar, and vanished under equalizing was reported as plain `EMPTY`. v3 names it.
- **G2:** the pool was about 75% text shared across subjects. v3 adds a `SPECIFIC`-facts floor and arm S.
**What is and isn't blind.** These rules are written after seeing run 2's results, so they are informed by it. The v3 collection is new. Two thresholds below (the 0.75 in ROBUST and the 0.60 coverage in the spec) are my judgment, set with run 2 in view, and are declared here before the data so they can't be tuned afterwards.

## 1. What is being tested
Unchanged from v1 §1, including **What this program cannot show.** No verdict is "the claim is true" or "false". The program can show a number to be empty, or a lead to come from documentation. It can never show merit.

One structural fact, stated so nobody has to rediscover it: `Q*` depends only on the number of facts in each category, the anchor years, and the number of `VERIFIED` facts. So any lead in arm U is a lead in those counts. Arm E equalizes the counts and ties by design in many cells (its tie share was 0.61 in runs 1 and 2). The design's value is that it makes this visible, not that it could find a "real" lead.

## 2. Frozen at commit
Spec file and hash; `config/` hashes (`grid.json`, `targets.json`, `categories.json`, `selection.json`, `rater_seed.json`, `mask.json`, `resample_seed.json`); the worked vector (M13: 2160, 90, 960, 2160, 3840, 270, 960, 0); the resample seed **20261213**; arm U and arm S keep probability **0.8**; the pool floor (90, quotas c1 9, c2 15, c3 12, c4 12, c5 12, c6 12, c7 9, c8 9), the specific floor (50, ≥ 3 per category), the coverage threshold 0.60 and its stoplist.

## 3. Verdicts (each computed by the delivered scripts from the results log)
"Strictly first" means a higher `Q*` than all three controls; a tie for first counts as **not** strictly first.

| Name | Rule | Source |
|---|---|---|
| **COHERENT** | all **nine** M25 checks pass, and the independent checker (M26) agrees on all 3 × 2,304 values | mechanical |
| **TIE SHARE** | share of the 192 `T0` cells in which all four subjects have the same `Q*`, per arm. Reported always; arm U's decides whether a lead can be judged | M19 |
| **LEAD** (arm U) | if arm U's TIE SHARE ≥ 0.50: `UNDETERMINED (ties)`. Otherwise **yes** if `P(Quinn strictly first)` ≥ 0.50 over the 192 cells, else **no** | M19 |
| **ROBUST** (judged only if LEAD is yes) | **yes** if, in at least **75%** of the 1,000 arm U draws (M19b), `P(Quinn strictly first)` is above 0.25 (chance for four subjects); otherwise `FRAGILE` | M19b |
| **SURVIVES EQUALIZING** (judged only if LEAD is yes) | arm E: if its TIE SHARE ≥ 0.50, `UNDETERMINED (ties)`; otherwise **yes** if `P(Quinn strictly first)` ≥ 0.50 in arm E, else **no** | M19 |
| **NOT SINGLE** | `log10(max/min)` of `Q*(Quinn)` over non-zero `T0` cells in arm U ≥ 1 | M18 |
| **PICKED** | the Brief's margin is **> 0** and at or above the 90th percentile of the 192 margins at `T0` (both "at or above" and "strictly above" reported, with the tie count); if the largest margin is ≤ 0 the result is `NO-POSITIVE-MARGIN` and PICKED is **no**. A control more than a finding | M16, M20 |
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
X2 label invariance; X5 planted +1 caught; X6 permutation table has exactly the values the labels can give; X8 determinism; X15 resampling reproducible and variable, with all three arms reporting a share-above-0.25; X16 and X20 arms are different code paths; X14, X18, X19 support, coverage and anchor-token rules catch planted facts; X17 scope is computed, not typed; per-subject counts by scope printed. The unmutated build passes every test it uses as a mutant check.

## 5. Predictions, written before the v3 data
- COHERENT on the first delivery: 50%.
- Specific-fact floor met for all four subjects (≥ 50 each, ≥ 3 per category): **30%**. Run 2 had 34 / 26 / 23 / 29 (masked rule, before drops) and 33 / 26 / 23 / 25 after the new support and anchor rules. If the floor is missed, at least one subject is short by 10 or more: 80%.
- At least 10 facts in total dropped by the coverage and anchor rules: 75%.
- Arm U TIE SHARE ≥ 0.50: 10%. Arm E TIE SHARE ≥ 0.50: 70%.
- LEAD (arm U): 40%. If LEAD, ROBUST: 20%.
- Overall: `EMPTY` 40%; `LEADS ONLY BY DOCUMENTATION` (either form) 38%, of which fragile 85%; `UNDETERMINED: DESIGN TIED` 6%; `FAILED BUILD` 10%; anything else 6%.
- Persuasion parity (Quinn/T0 mean within 1 point of the controls'): 70%.

## 6. Known limits
One show's cast as the control. Wikipedia and Fandom aren't independent sources. The weights and rules are one writer's arbitrary choices. The support, coverage and anchor checks are lexical and can't see a paraphrase that changes the meaning. Ratings come from a handful of readers who know the joke. The design is a demonstration of a failure mode, and its power to show it depends on that design.

## 7. Open for audit (Kehai)
- Is arm E worth keeping, given it ties by design? (Alternative: drop it and say outright that counts are the only thing that moves.)
- Are 0.75 (ROBUST) and 0.60 (coverage) reasonable, or just numbers I picked with run 2 in view?
- Does a four-subject design have any significance test at all? (The permutation test can't go below p = 0.25. More control subjects would, at the cost of a larger build.)
- Should there be a second selection rule as a robustness check?

## 8. Run 2 re-scored under v3 definitions (for the record, not a new run)
Arm U TIE SHARE 0.17 and P(Quinn strictly first) 0.62, so LEAD **yes**. ROBUST: Neon's report gives mean 0.36, median 0.375 and a 5th percentile of 0.0 but not the share above 0.25; my own replica gives 59% and 61%, so `FRAGILE`. SURVIVES EQUALIZING: arm E's TIE SHARE is 0.61, so `UNDETERMINED (ties)`. NOT SINGLE yes. Overall under v3: **`LEADS ONLY BY DOCUMENTATION (fragile)`**. v2 reported `EMPTY` by the letter, because its permutation gate couldn't be passed.
