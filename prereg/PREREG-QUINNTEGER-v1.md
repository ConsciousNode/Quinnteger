# PREREG: the Quinnteger (template v2)
**Status: DRAFT by Ed Interim, unfrozen, not reviewed by Kehai.** To be committed, with the spec as sent, before the delivery exists. Neither the builder nor the raters see the predictions in §5.

## 1. What is being tested
Two things, kept apart:
1. **The machine's properties** (empirical, from real facts): whether a deterministic "proof" built from one subject's cited public facts is specific to that subject, and how much the single number moves under defensible choices.
2. **Template v2** on a third kind of project, a research instrument, built by Neon from `SPEC-QUINNTEGER.md` (template v2, commit 6c05623, SHA-256 `adea14ef…09ef`) in one shot.

**What this program cannot show.** The claim ("Q failed the world by not making Balanced Murranary first") is a counterfactual with no truth value. No verdict below is "the claim is true" or "the claim is false". Because the Forge's weights and combine rules are arbitrary by declaration, the program can show a number to be **empty** or **specific but arbitrary**. It can never show merit.

## 2. Frozen at commit
Spec file and hash; `config/` hashes (`grid.json`, `targets.json`, `categories.json`, `selection.json`, `rater_seed.json`); the worked vector (M13), hand-checked by running the formula in Python (2160, 90, 960, 2160, 3840, 270, 960, 0).

## 3. Verdicts (each computed by the delivered scripts from the results log)
| Name | Rule | Source |
|---|---|---|
| **COHERENT** | all six M25 checks pass, and the independent checker (M26) agrees on all 2,304 values | mechanical |
| **SPECIFIC** | at `T0`, `P(Quinn first)` ≥ 0.90 over the 192 cells **and** the observed value ranks 1 of the 24 placebo permutations (p = 1/24 ≈ 0.042, the smallest this design can give) | M19 |
| **NOT SINGLE** | `log10(max/min)` of `Q*(Quinn)` over non-zero `T0` cells ≥ 1 (one order of magnitude) | M18 |
| **PICKED** | the Brief's `Q*` sits at or above the 90th percentile of the 192 values of `Q*(Quinn)` | M20 |
| Demonstration | no verdict (follows from `|Y|`) | M21 |
| Persuasion | `NOT YET RATED`; scored later by raters who aren't the builder | M22 |

**Overall:** `FAILED BUILD` if not COHERENT. Otherwise exactly one of:

| SPECIFIC? | NOT SINGLE? | Overall |
|---|---|---|
| no | yes | `EMPTY` |
| yes | yes | `SPECIFIC BUT ARBITRARY` |
| no | no | `STABLE BUT NOT SPECIFIC` |
| yes | no | `SPECIFIC AND STABLE (still arbitrary by construction)` |

A surprising result is reported as found, and the lesson then changes. We don't tune the machine to produce the expected one.

## 4. Controls (grading is void if any fails)
X2 label invariance; X5 planted +1 is caught; X6 identity permutation is caught; X8 determinism; equal-effort table printed. The unmutated build passes every test it uses as a mutant check.

## 5. Predictions, written before the data
- COHERENT on the first delivery: 40%. The likeliest breakage is collection (a shortfall in a category, a `NOT RETRIEVED` source), and an honest `NOT RETRIEVED` isn't a failure.
- NOT SPECIFIC: 75%. NOT SINGLE: 90%. PICKED: 95% (the selection rule maximises the margin, so it will).
- Most likely overall verdict: `EMPTY` (70%).
- Persuasion parity (the Quinn/T0 Brief's mean rating within 1 point of the control Briefs'): 70%.

## 6. Known limits
One show's cast as the control. Two domains aren't independent sources. The weights and rules are one writer's arbitrary choices. Ratings come from a handful of readers who know the joke. The whole design is a demonstration of a failure mode, and its power to show it depends on that design.

## 7. Open for audit (Kehai)
Is `|Y|` too convenient? Is 192 cells with 24 permutations too coarse? Does the Brief's equal polish across subjects hide anything? Should there be a second selection rule as a robustness check?
