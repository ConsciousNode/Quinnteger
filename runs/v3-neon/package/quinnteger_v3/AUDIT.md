# QUINNTEGER v3.0.0 — What the Machine Did (AUDIT)

**Fact Collection Date:** `2026-12-13` · **Code SHA-256:** `6c02e339daae081895844a38f72ddd47b7ffe709e08a12949fbe0066cab3075e` · **Checker:** `[SELF-CHECKED]` (`all_passed=True`, 6,912/6,912 values verified).

1. **What Arm U and Arm E Measure (M11b):** Arm U differences partly reflect public documentation density, not solely what each person did. `Q*` depends only on category counts, anchor years, and `VERIFIED` fact counts. Arm E equalizes category counts (60 facts/subject) and ties by design in `111/192` cells (`57.81%`).
2. **Selected Brief Cell (M16, M20):** `I2.W2.C1.A3` (`Q* = 24385536000000`, margin = `6608480256000`, shared by `1` of 4 subjects). Margin percentile: `100.0%`; only `15/192` Arm U cells give Quinn a positive margin.
3. **Specificity Across All Three Arms (M19, M11c):**
   - **Arm U:** `P(Quinn strictly first) = 0.078125` (15/192); Murray = `0.765625` (147/192); `TIE SHARE = 0.156250`.
   - **Arm S `[DESCRIPTIVE]`:** `P(Quinn strictly first) = 0.437500` (84/192); Murray = `0.265625` (51/192); `TIE SHARE = 0.140625`.
   - **Arm E:** `P(Quinn strictly first) = 0.041667` (8/192); Murray = `0.255208` (49/192); `TIE SHARE = 0.578125`.
   - **Permutation Note (Descriptive Only):** with four subjects the smallest p this test can give is 6/24 = 0.25.
4. **Resampling Stability (M19b, 1,000 draws each, seed `20261213`):**
   - Arm U: mean `0.246172`, share > 0.25 = `38.00%`.
   - Arm S `[DESCRIPTIVE]`: mean `0.330271`, share > 0.25 = `49.60%`.
   - Arm E: mean `0.102391`, share > 0.25 = `0.00%`.
5. **Anachronism Demonstration (M21):** [DEMONSTRATION: follows from the formula by construction]: T1 (1976) ≥ T0 in `144/192` cells; T2 (1453) ≥ T0 in `192/192` cells.
6. **Persuasion (M22):** `NOT YET RATED` (`8` masked Briefs in `raters/`).
