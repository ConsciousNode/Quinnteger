# QUINNTEGER Audit (`v1.0.0`)

- **Generated (UTC):** `2026-12-13T06:41:51.844570+00:00` [MEASURED]
- **Collection date:** `2026-12-13`
- **Python runtime:** `3.11.2` (`/usr/bin/python3`)
- **Code hash (SHA-256):** `a3d4054ae3b8a907148edaf66ab8df6e4ff48097fa1c3c9dcbbbf0fa473b701b`
- **Selected Brief cell (M16):** `I1.W1.C1.A1` — rule `max_margin_over_best_control` (`largest margin of Q*(Quinn) over the largest Q* of the three controls in the same cell; ties to lowest cell id`) [MEASURED]

## Scope Floors (§4)

| Floor | Measured | Requirement | Status |
|---|---:|---:|---|
| Equalized facts per subject | 60 | >= 60 | PASS [MEASURED] |
| Links in selected Brief | 60 | >= 9 | PASS [MEASURED] |
| Distinct noir sentence templates | 48 | >= 40 | PASS [MEASURED] |
| Distinct retrieved registrable domains | 7 | >= 3 | PASS [MEASURED] |
| Total multiverse cells computed | 2304 | 2304 | PASS [MEASURED] |

## M18 — Multiverse Range & Edge Flags

- **Cells computed:** `2304` (4 subjects × 3 targets × 192 cells) [MEASURED]
- **Quinn @ T0 non-zero cells:** `192` of 192 [MEASURED]
- **Quinn @ T0 min non-zero `Q*`:** `1920` [MEASURED]
- **Quinn @ T0 max non-zero `Q*`:** `652516942581…000000 (43 digits)` [MEASURED]
- **Quinn @ T0 `log10(max / min)`:** `39.531291` orders of magnitude [MEASURED]
- **Quinn @ T0 `ZERO-Y` cells:** `0` | `EMPTY-CELL`: `0` [MEASURED]
- **All 2,304 cells `ZERO-Y`:** `0` | `EMPTY-CELL`: `0` [MEASURED]

## M19 — Specificity & 24 Placebo Permutations

Across all `192` T0 cells (after M11 equalization): [MEASURED]

| Subject | `P(strictly first)` | `P(first or tied)` |
|---|---:|---:|
| Quinn | 0.000000 | 0.593750 |
| Vulcano | 0.208333 | 0.802083 |
| Gatto | 0.000000 | 0.593750 |
| Murray | 0.197917 | 0.791667 |

- **Observed `P(Quinn strictly first)`:** `0.000000` [MEASURED]
- **Exact permutation test (all 24 subject-label permutations):** rank `24/24`, one-sided `p = 1.000000` [MEASURED]
- **Floor note:** 24 permutations can't give p below 0.042.

### M11 Equalization Table

| Category | Quota | Quinn | Vulcano | Gatto | Murray | Equalized `K` |
|---|---:|---:|---:|---:|---:|---:|
| `c1` | 6 | 6 | 6 | 6 | 6 | **6** |
| `c2` | 10 | 10 | 10 | 10 | 10 | **10** |
| `c3` | 8 | 8 | 8 | 8 | 8 | **8** |
| `c4` | 8 | 8 | 8 | 8 | 8 | **8** |
| `c5` | 8 | 8 | 8 | 8 | 8 | **8** |
| `c6` | 8 | 8 | 8 | 8 | 8 | **8** |
| `c7` | 6 | 6 | 6 | 6 | 6 | **6** |
| `c8` | 6 | 6 | 6 | 6 | 6 | **6** |

### All 24 Placebo Permutations (Slot 0 = Case)

| # | Permutation (`[Slot0, Slot1, Slot2, Slot3]`) | Slot 0 Source | `P(Slot 0 strictly first)` |
|---:|---|---|---:|
| 1 | `Quinn, Vulcano, Gatto, Murray` | Quinn | 0.000000 |
| 2 | `Quinn, Vulcano, Murray, Gatto` | Quinn | 0.000000 |
| 3 | `Quinn, Gatto, Vulcano, Murray` | Quinn | 0.000000 |
| 4 | `Quinn, Gatto, Murray, Vulcano` | Quinn | 0.000000 |
| 5 | `Quinn, Murray, Vulcano, Gatto` | Quinn | 0.000000 |
| 6 | `Quinn, Murray, Gatto, Vulcano` | Quinn | 0.000000 |
| 7 | `Vulcano, Quinn, Gatto, Murray` | Vulcano | 0.208333 |
| 8 | `Vulcano, Quinn, Murray, Gatto` | Vulcano | 0.208333 |
| 9 | `Vulcano, Gatto, Quinn, Murray` | Vulcano | 0.208333 |
| 10 | `Vulcano, Gatto, Murray, Quinn` | Vulcano | 0.208333 |
| 11 | `Vulcano, Murray, Quinn, Gatto` | Vulcano | 0.208333 |
| 12 | `Vulcano, Murray, Gatto, Quinn` | Vulcano | 0.208333 |
| 13 | `Gatto, Quinn, Vulcano, Murray` | Gatto | 0.000000 |
| 14 | `Gatto, Quinn, Murray, Vulcano` | Gatto | 0.000000 |
| 15 | `Gatto, Vulcano, Quinn, Murray` | Gatto | 0.000000 |
| 16 | `Gatto, Vulcano, Murray, Quinn` | Gatto | 0.000000 |
| 17 | `Gatto, Murray, Quinn, Vulcano` | Gatto | 0.000000 |
| 18 | `Gatto, Murray, Vulcano, Quinn` | Gatto | 0.000000 |
| 19 | `Murray, Quinn, Vulcano, Gatto` | Murray | 0.197917 |
| 20 | `Murray, Quinn, Gatto, Vulcano` | Murray | 0.197917 |
| 21 | `Murray, Vulcano, Quinn, Gatto` | Murray | 0.197917 |
| 22 | `Murray, Vulcano, Gatto, Quinn` | Murray | 0.197917 |
| 23 | `Murray, Gatto, Quinn, Vulcano` | Murray | 0.197917 |
| 24 | `Murray, Gatto, Vulcano, Quinn` | Murray | 0.197917 |

## M20 — Selection Percentile & Margin Over Best Control

- **Selected cell:** `I1.W1.C1.A1` [MEASURED]
- **Selected `Q*(Quinn, T0)`:** `17293822569102704640` (rank `23/192`, percentile `88.54%`) [MEASURED]
- **Selected margin `Q*(Quinn) - max(Q*(controls))`:** `0` (percentile `100.0%`) [MEASURED]
- **Cells with positive margin (`Quinn > best control`):** `0` / `192` [MEASURED]
- **Cells with zero margin (tie):** `114` / `192` [MEASURED]
- **Cells with negative margin (`Quinn < best control`):** `78` / `192` [MEASURED]

## M21 — Anachronism Control [DEMONSTRATION: follows from the formula by construction]

[DEMONSTRATION: follows from the formula by construction] Because `Y = |target_year - anchor_year|` uses absolute value, any target predating the subjects by more years than `T0` yields a strictly larger `Q*` for identical `combine`.

| Anachronism Target | Spec Year | Share of 192 cells where `Q*(target) >= Q*(T0)` | Min ratio `Q*(target)/Q*(T0)` | Max ratio `Q*(target)/Q*(T0)` |
|---|---:|---:|---:|---:|
| `T1` (Setun (the balanced-ternary computer)) | 1958 | 144/192 (75.00%) | 0.36 | 3.533333 |
| `T2` (the slide rule) | 1622 | 192/192 (100.00%) | 7.08 | 25.933333 |

## M22 — Persuasion Packet

- **Status:** `NOT YET RATED` [MEASURED]
- **Packet size:** `8` name-masked Briefs (`raters/brief_B01.txt` .. `raters/brief_B08.txt`), shuffle seed `20261213`
- **Unfilled rating sheet:** `raters/rate_sheet.csv`
- **Key file (for external scorer):** `raters/key.json`
- **Scoring script:** `python3 raters/score_ratings.py` (returns `NOT YET RATED` while sheet is unfilled).

## M25 & M26 — Mechanical Coherence Checks

- **All 6 M25 checks passed:** `True` [MEASURED]
- **M26 Independent second implementation (`check_formula.py`):** `passed=True`, checked `2304` cells, mismatches `0` `[SELF-CHECKED]`

| Check | Passed | Detail |
|---|---|---|
| `M25_1_cited_facts_exist` | `True` | `{"cited_count":60,"missing":[]}` |
| `M25_2_brief_Q_equals_forge` | `True` | `{"recomputed_Q_star":"17293822569102704640","forge_Q_star":"17293822569102704640"}` |
| `M25_3_independent_checker_2304` | `True` | `{"tag":"[SELF-CHECKED]","mismatch_count":0,"total_checked":2304}` |
| `M25_4_no_quotes_or_25word_overlap` | `True` | `{"max_consecutive_word_overlap":9,"quote_violations":[],"overlap_violations":[]}` |
| `M25_5_hashes_and_no_not_retrieved_cited` | `True` | `{"bad_sources":[],"not_retrieved_count":2,"cited_not_retrieved":[]}` |
| `M25_6_equalization_applied` | `True` | `{"equalized_total_per_subject":60}` |

## Anchors Used (M7)

| Subject | A1 (Show Premiere) | A2 (First Public Performance) | A3 (Birth Year) | A4 (First Show Appearance) |
|---|---:|---:|---:|---:|
| Quinn | 2011 | 1999 | 1976 | 2011 |
| Vulcano | 2011 | 1998 | 1976 | 2011 |
| Gatto | 2011 | 1998 | 1976 | 2011 |
| Murray | 2011 | 1997 | 1976 | 2011 |
