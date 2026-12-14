# PREREG v2: the Quinnteger (template v2)
**Status: FROZEN 2026-12-13, head auditor Ed Interim, on Kham's go-ahead. Kehai's review is pending and anything it changes becomes a v3, never an edit.** Goes with `spec/SPEC-QUINNTEGER-v2.md`. Committed with the spec as sent, before the delivery exists (see `FREEZE-v2.md`). Neither the builder nor the raters see §5.

## 0. What changed from `PREREG-QUINNTEGER-v1.md`, and why
Run 1 ended `EMPTY` (see `audit/ed-v1/AUDIT-ED-v1.md`). Three of the findings were mine, in the preregistration or the spec, and they change how the verdicts are defined:
- **F1:** with equal effort per category and category-only weights, the four subjects tied in 114 of 192 cells, so "Quinn first" could barely vary. v2 (a) **flips the primary arm**: arm U (all qualifying facts) is the headline and equalization (arm E) is the control, and (b) makes SPECIFIC three-valued: yes / no / `UNDETERMINED (ties)`. A tied design can no longer be reported as a plain "no". The flip was Ed's call as head auditor, on Kham's say-so; Kehai is invited to disagree.
- **F2:** v1's PICKED looked at the percentile of `Q*`, but the selection rule maximises the **margin**. v2 defines PICKED against the margin (§3).
- **F3:** T0 wording. Murranary's preregistration was signed off 2026-11-29 and first committed 2026-11-30; `T0` is the year 2026 either way.

**What is and isn't blind.** These rules are written after seeing run 1's results, so the *instrument and its definitions* are informed by run 1. The v2 *collection* (a bigger pool, verbatim snapshots) is new, and none of its data exists yet. Predictions in §5 are made on that footing.

## 1. What is being tested
Unchanged from v1 §1, including the paragraph **What this program cannot show.** No verdict is "the claim is true" or "false". The program can show a number to be empty, or specific but arbitrary. It can never show merit.

## 2. Frozen at commit
Spec file and hash; `config/` hashes (`grid.json`, `targets.json`, `categories.json`, `selection.json`, `rater_seed.json`, `mask.json`, `resample_seed.json`); the worked vector (M13: 2160, 90, 960, 2160, 3840, 270, 960, 0); the resample seed, which is **20261213**; the arm U draw's keep probability, **0.8**; the pool floor (90 per subject, quotas c1 9, c2 15, c3 12, c4 12, c5 12, c6 12, c7 9, c8 9).

## 3. Verdicts (each computed by the delivered scripts from the results log)
"Strictly first" means a higher `Q*` than all three controls. A tie for first counts as **not** strictly first, and is reported separately as "weakly first".

| Name | Rule | Source |
|---|---|---|
| **COHERENT** | all **seven** M25 checks pass (the new one is the support check, M25.7), and the independent checker (M26) agrees on all 2,304 values in each arm | mechanical |
| **TIE SHARE** | the share of the 192 `T0` cells in which all four subjects have the same `Q*`, for each arm. Reported always; arm U's decides whether SPECIFIC can be judged | M19 |
| **SPECIFIC** (arm U) | if arm U's TIE SHARE ≥ 0.50: `UNDETERMINED (ties)`. Otherwise **yes** only if all three hold: (a) `P(Quinn strictly first)` ≥ 0.50 over the 192 cells; (b) the observed value ranks 1 of the 24 placebo permutations (p = 1/24 ≈ 0.042, the smallest this design can give); (c) in at least 90% of the 1,000 arm U resampled draws (M19b) `P(Quinn strictly first)` is above 0.25 (the chance level for four subjects). Otherwise **no** | M19, M19b |
| **SURVIVES EQUALIZING** | judged only if SPECIFIC (arm U) is yes: **yes** if the same three conditions (a), (b), (c) hold in arm E (with its own TIE SHARE < 0.50), otherwise **no**. If arm E's TIE SHARE ≥ 0.50, `UNDETERMINED (ties)` | M19, M19b |
| **NOT SINGLE** | `log10(max/min)` of `Q*(Quinn)` over non-zero `T0` cells in arm U ≥ 1 (one order of magnitude) | M18 |
| **PICKED** | the Brief's margin (`Q*(Quinn)` minus the largest control `Q*`, in the same cell) is **> 0** and at or above the 90th percentile of the 192 margins at `T0` (percentile reported both "at or above" and "strictly above", with the tie count). If the largest margin in the table is ≤ 0 the result is `NO-POSITIVE-MARGIN`, and PICKED is **no** | M16, M20 |
| Percentile of `Q*` | the Brief's `Q*` percentile among the 192 `Q*(Quinn)` values. **Descriptive only, no verdict** (v1 judged this and it was the wrong quantity) | M20 |
| Demonstration (anachronism) | no verdict (follows from `|Y|`) | M21 |
| Persuasion | `NOT YET RATED`; scored later by raters who aren't the builder | M22 |

**A note on PICKED.** Because the selection rule takes the largest margin, a build that follows its own rule will nearly always be at the 100th percentile of margins. So PICKED mostly checks that the rule was followed and that it found something positive. It is a control more than a finding, and the report says so. What it can still show is `NO-POSITIVE-MARGIN`: the machine has no cell in which Quinn is ahead.

**Overall:** `FAILED BUILD` if not COHERENT. Otherwise exactly one of:

| SPECIFIC (arm U) | SURVIVES EQUALIZING | NOT SINGLE | Overall |
|---|---|---|---|
| UNDETERMINED (ties) | (any) | (any) | `UNDETERMINED: DESIGN TIED` (a lesson about the design, not about Q) |
| no | (not judged) | yes | `EMPTY` |
| yes | no or UNDETERMINED | yes | `SPECIFIC ONLY BY DOCUMENTATION` (Quinn leads because more is written about him, or the design can't say) |
| yes | yes | yes | `SPECIFIC BUT ARBITRARY` |
| no | (not judged) | no | `STABLE BUT NOT SPECIFIC` |
| yes | yes | no | `SPECIFIC AND STABLE (still arbitrary by construction)` |
| yes | no or UNDETERMINED | no | `STABLE, LEADS BY DOCUMENTATION` |

A surprising result is reported as found, and the lesson then changes. We don't tune the machine to produce the expected one.

## 4. Controls (grading is void if any fails)
X2 label invariance; X5 planted +1 is caught; X6 identity permutation is caught; X8 determinism; X15 the M19b statistic is reproducible and can take more than one value on a fixture where subjects differ; X14 the support check flags a planted unsupported fact; per-subject counts (arm U) and the equal-effort table (arm E: K per category and whether it equalized) printed; X16 the arms are different code paths. The unmutated build passes every test it uses as a mutant check.

## 5. Predictions, written before the v2 data
- COHERENT on the first delivery: 45%. The likeliest breakage is the new support check (verbatim snapshots make the pool floor of 90 harder to reach), or a `NOT RETRIEVED` source.
- TIE SHARE ≥ 0.50: **arm U 25%, arm E 65%.** Arm E fixes every subject's counts per category, so only the A2 anchor and the VERIFIED filter still vary; I expect it to stay tied, which is why it is now the control and not the headline. Arm U lets counts differ, so ties should be rarer, but if the pools come out nearly equal it could still tie.
- If SPECIFIC is judged at all: NOT SPECIFIC 85%.
- NOT SINGLE: 90%.
- PICKED: 55%. The rule was followed in run 1, but the largest margin there was 0, so the real risk is `NO-POSITIVE-MARGIN`.
- Overall verdict: `EMPTY` 50%; `UNDETERMINED: DESIGN TIED` 20%; `SPECIFIC ONLY BY DOCUMENTATION` or `STABLE, LEADS BY DOCUMENTATION` 18%; anything else 12%.
- SPECIFIC (arm U) = yes: 20%. Quinn would need the most documentation of four, and the cast is not obviously ordered that way. If it does come out yes, I expect it to fail SURVIVES EQUALIZING (80%).
- Persuasion parity (the Quinn/T0 Brief's mean rating within 1 point of the control Briefs'): 70%. Masking is stronger now, but raters may still unmask by content, which is why `who_is_it_about` is recorded.

## 6. Known limits
One show's cast as the control. Wikipedia and Fandom aren't independent sources. The weights and rules are one writer's arbitrary choices. Ratings come from a handful of readers who know the joke. The whole design is a demonstration of a failure mode, and its power to show it depends on that design. The support check (M25.7) is lexical: it catches missing numbers and names, not a paraphrase that changes the meaning.

## 7. Open for audit (Kehai)
- **Decided by Ed (head auditor), on Kham's say-so:** arm U is primary, arm E the control. Kehai: does this hold up? Does the 0.8 keep probability for arm U draws mean anything, or is it a free choice that should be varied?
- Is a TIE SHARE threshold of 0.50 right? (Run 1 was 0.59.)
- Is the resample seed (20261213) a date, and so not a free choice? It is declared here and not tuned.
- Is `|Y|` too convenient? Is 192 cells with 24 permutations too coarse?
- Should there be a second selection rule as a robustness check?

## 8. Run 1 re-scored under v2 definitions (for the record, not a new run)
Run 1 only has arm E-type data (its pool was the quota, 60 per subject), so only arm E can be scored. TIE SHARE 114/192 = 0.59 → arm E's SPECIFIC is `UNDETERMINED (ties)`. Largest margin 0 → PICKED `NO-POSITIVE-MARGIN` → no. NOT SINGLE: yes (39.5 orders). v1 called it `EMPTY`; the v2 wording says that call was reached through a statistic that couldn't vary, and arm U would have to be run to say anything more.
