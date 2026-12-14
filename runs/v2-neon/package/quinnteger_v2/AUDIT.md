# QUINNTEGER v2.0.0 — AUDIT

Generated from `results/results.jsonl` and `results/audit_summary.json` at `2026-12-14T00:53:35+00:00` on Python 3.11.2 (Linux-6.12.105+-x86_64-with-glibc2.36). Code SHA-256: `dde9efecbc2d46d75927e765664b18a0f2e6b28a284102240e26ecedd8234546`.

Arm U (unequalized) is the primary arm; Arm E (equalized to `K` per category) is the control arm. Differences between subjects in Arm U partly track how much public metadata is documented about each person, not what each person did.

## 1. Selection Rule (M16)
- **Rule name**: `argmax_margin_over_best_control`
- **Rule**: In arm U at T0, choose the cell maximizing Q*(Quinn) - max(Q*(controls)); break ties by larger Q*(Quinn), then lowest cell id.
- **Selected cell**: `I1.W2.C1.A3` of 192 (`[MEASURED]`)
- **Selected `Q*(Quinn)`**: `107296...000000 (87 digits)`
- **Margin over best control**: `107261...000000 (87 digits)`
- **Subjects sharing this `Q*`**: `1` of 4
- **Facts contributed to selected cell**: Quinn=125, Vulcano=119, Gatto=108, Murray=121

## 2. Multiverse Range (M18)
| Arm | Non-zero T0 cells (Quinn) | Min non-zero `Q*` | Max non-zero `Q*` | `log10(max/min)` | `ZERO-Y` (T0 / all 2,304) | `EMPTY-CELL` (T0 / all 2,304) |
|---|---:|---|---|---:|---|---|
| Arm U (primary) | 192/192 | `1,920` | `107296...000000 (87 digits)` | 82.747283 | 0 / 0 | 0 / 0 |
| Arm E (control) | 192/192 | `1,920` | `652516...000000 (43 digits)` | 39.531291 | 0 / 0 | 0 / 0 |

## 3. Specificity & 24 Placebo Permutations (M19)
| Arm | Subject | Strictly First (`n/192`) | `P(strictly first)` | Weakly First (`n/192`) | `P(weakly first)` |
|---|---|---:|---:|---:|---:|
| Arm U | Quinn | 119/192 | 0.619792 | 155/192 | 0.807292 |
| Arm U | Vulcano | 18/192 | 0.093750 | 54/192 | 0.281250 |
| Arm U | Gatto | 0/192 | 0.000000 | 33/192 | 0.171875 |
| Arm U | Murray | 19/192 | 0.098958 | 55/192 | 0.286458 |
| Arm E | Quinn | 0/192 | 0.000000 | 117/192 | 0.609375 |
| Arm E | Vulcano | 0/192 | 0.000000 | 144/192 | 0.750000 |
| Arm E | Gatto | 0/192 | 0.000000 | 144/192 | 0.750000 |
| Arm E | Murray | 48/192 | 0.250000 | 192/192 | 1.000000 |

- **Arm U** `[MEASURED]`: `TIE SHARE` = `0.171875` (33/192 cells). 24 placebo permutations: observed `P(Quinn strictly first)` = `0.619792`, rank `6/24`, one-sided `p = 0.250000` (24 permutations can't give p below 0.042).
- **Arm E** `[MEASURED]`: `TIE SHARE` = `0.609375` (117/192 cells). 24 placebo permutations: observed `P(Quinn strictly first)` = `0.000000`, rank `24/24`, one-sided `p = 1.000000` (24 permutations can't give p below 0.042).

## 4. Resampled Specificity — 1,000 Seeded Draws (M19b)
Seed: `20261213`; time budget: `120.0s`; elapsed: `0.97s`.

| Arm | Status | Draws | Mean `P(Quinn strict)` | Median | 5th–95th pct | Min–Max | Unique values | Selected cell still chosen |
|---|---|---:|---:|---:|---|---|---:|---:|
| Arm U (p=0.8 keep) | COMPLETE | 1000/1000 | 0.360734 | 0.375000 | 0.000000–0.750000 | 0.000000–0.770833 | 132 | 644/1000 (0.6440) |
| Arm E (60-fact quota) | COMPLETE | 1000/1000 | 0.033000 | 0.000000 | 0.000000–0.187500 | 0.000000–0.229167 | 27 | 669/1000 (0.6690) |

## 5. Selection Percentile & Margin Comparison (M20)
- Selected cell `I1.W2.C1.A3` `Q*(Quinn)` percentile: **100.00%** at-or-above, **99.48%** strictly-above (`1` tied cell(s)).
- Selected margin percentile: **100.00%** at-or-above, **99.48%** strictly-above (`1` tied cell(s)).
- Across all 192 cells at `T0` in Arm U: `119` positive margins, `36` zero margins, `37` negative margins. Median of the other 191 margins: `29,520`.

## 6. Claim-Sensitivity [DEMONSTRATION: follows from the formula by construction] (M21)
- `Q*(T1) >= Q*(T0)` in `144/192` cells (`0.7500`); `T1/T0` ratio range: `0.3600` to `3.5333`.
- `Q*(T2) >= Q*(T0)` in `192/192` cells (`1.0000`); `T2/T0` ratio range: `7.0800` to `25.9333`.

## 7. Persuasion Packet (M22)
- Status: **NOT YET RATED** (`8` masked Briefs in `raters/`, seed `20261213`). Run `python3 raters/score_ratings.py` after external raters complete `raters/rate_sheet.csv`.

## 8. Independent Checker & Support Summary (M25–M26)
- `check_formula.py` `[SELF-CHECKED]`: Arm U `2304` rows (`0` mismatches), Arm E `2304` rows (`0` mismatches), passed=`True`.
- `support_check.py`: qualifying=`473`, unsupported=`0`, not_retrieved=`2`, M7 violations=`0`, M25.4=`0`, M25.5=`0`, M25.7=`0`.
