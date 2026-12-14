# QUINNTEGER v4.0.0 — Audit Dossier (`AUDIT.md`)

This audit opens up the Forge and measures what the machine actually did. Note three structural facts up front (M11b): (i) Arm U's differences between subjects partly track how much is documented about each person in the retrieved public listings, not what each person accomplished; (ii) the Forge's `Q*` depends strictly on the number of facts in each category, the anchor years, and the count of `VERIFIED` facts, so any lead in Arm U is a lead in those counts; and (iii) Arm E equalizes category counts across all four subjects and therefore ties by design in many cells.

## Targets & Anchors (from config)

| Target ID | Name | Year | Source Status |
|---|---|---:|---|
| `T0` | Balanced Murranary | 2026 | `NOT RETRIEVED` |
| `T1` | Setun (the balanced-ternary computer) | 1958 | `RETRIEVED` |
| `T2` | the slide rule | 1622 | `RETRIEVED` |

| Subject | A1 (show premiere) | A2 (first public performance) | A3 (birth year) | A4 (first show appearance) |
|---|---:|---:|---:|---:|
| Quinn | 2011 | 1996 | 1976 | 2011 |
| Vulcano | 2011 | 1998 | 1976 | 2011 |
| Gatto | 2011 | 1998 | 1976 | 2011 |
| Murray | 2011 | 1997 | 1976 | 2011 |

## Selected Brief Cell (M16 & M20)

- Selected cell (Arm U, `T0` = Balanced Murranary, year 2026): `I1.W2.C1.A3` `[MEASURED]`
- Rule: `largest margin of Q*(Quinn) over the largest Q* of the three controls in the same cell (ties: larger Q*(Quinn), then lowest cell id)`
- `Q*(Quinn)` = `9011182229761907655166254440789113223580163597018086857961897984000000000000000000`, best control `Q*` = `199546091751742923911525971708233976925226837022969964789760000000000000000000`, margin = `9010982683670155912242342914817404989603238370181063887997108224000000000000000000` `[MEASURED]`
- Subjects sharing `Q*(Quinn)` in this cell: `1 of 4` `[MEASURED]`
- `Q*(Quinn)` percentile among 192 `T0` cells (Arm U): **at or above** `100.0%` (192/192), **strictly above** `99.48%` (191/192), tied cells = `1` `[MEASURED]`
- Margin percentile among 192 `T0` cells (Arm U): **at or above** `100.0%` (192/192), **strictly above** `99.48%` (191/192), tied cells = `1` `[MEASURED]`

## Multiverse Range (M18)

| Arm | Total Cells | `T0` Non-Zero Quinn Cells | `log10(max/min)` at `T0` | `ZERO-Y` (Quinn/`T0`) | `EMPTY-CELL` (Quinn/`T0`) |
|---|---:|---:|---:|---:|---:|
| Arm U (primary) | 2304 | 192 | 78.6715 | 0 | 0 |
| Arm S (`[DESCRIPTIVE]`) | 2304 | 192 | 48.3441 | 0 | 0 |
| Arm E (equalized) | 2304 | 192 | 40.1334 | 0 | 0 |

## Specificity & Who Leads per Arm (M19)

| Arm | Quinn strict (weak) | Vulcano strict (weak) | Gatto strict (weak) | Murray strict (weak) | TIE SHARE (all 4) | Who Leads (descriptive) |
|---|---|---|---|---|---:|---|
| Arm U (primary) | 118/192 (148/192) | 7/192 (37/192) | 0/192 (27/192) | 37/192 (67/192) | 0.1406 (27/192) | Quinn (118/192 cells strictly first) |
| Arm S (`[DESCRIPTIVE]`) | 49/192 (79/192) | 7/192 (28/192) | 0/192 (18/192) | 106/192 (136/192) | 0.0938 (18/192) | Murray (106/192 cells strictly first) |
| Arm E (equalized) | 36/192 (144/192) | 32/192 (152/192) | 0/192 (108/192) | 4/192 (124/192) | 0.5625 (108/192) | Quinn (36/192 cells strictly first) |

### Placebo Permutations — Arm U (24 permutations; descriptive only)

| Fact set in Quinn's slot | Copies of 24 | Strictly-first cells (/192) | `P(slot strictly first)` |
|---|---:|---:|---:|
| Quinn | 6 | 118 | 0.6146 |
| Vulcano | 6 | 7 | 0.0365 |
| Gatto | 6 | 0 | 0.0000 |
| Murray | 6 | 37 | 0.1927 |

Observed Quinn rank among distinct slot values: `1` of `4` (descriptive p = `0.2500`; with four subjects the smallest p this test can give is 6/24 = 0.25). `[MEASURED]`

### Placebo Permutations — Arm E (24 permutations; descriptive only)

| Fact set in Quinn's slot | Copies of 24 | Strictly-first cells (/192) | `P(slot strictly first)` |
|---|---:|---:|---:|
| Quinn | 6 | 36 | 0.1875 |
| Vulcano | 6 | 32 | 0.1667 |
| Gatto | 6 | 0 | 0.0000 |
| Murray | 6 | 4 | 0.0208 |

Observed Quinn rank among distinct slot values: `1` of `4` (descriptive p = `0.2500`; with four subjects the smallest p this test can give is 6/24 = 0.25). `[MEASURED]`

## Resampled Specificity — 1,000 Seeded Draws per Arm (M19b)

Seed: `20261214` | Requested draws: `1000` | `p_keep` (Arms U & S): `0.8` | Status: `COMPLETED` (1.594s) `[MEASURED]`

| Arm | Draws | Mean `P(Quinn strict)` | Median | 5th pct | 95th pct | Distinct values | Share > 0.25 | Selected-cell stability |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Arm U | 1000 | 0.4337 | 0.5182 | 0.0521 | 0.6146 | 118 | 0.7780 | 0.7460 |
| Arm S | 1000 | 0.2763 | 0.2344 | 0.0312 | 0.5938 | 114 | 0.4500 | 0.3880 |
| Arm E | 1000 | 0.2007 | 0.1875 | 0.1875 | 0.3125 | 31 | 0.0650 | 0.0000 |

## Claim-Sensitivity — [DEMONSTRATION: follows from the formula by construction] (M21)

Comparing Quinn at `T1` (Setun (the balanced-ternary computer), year 1958) and `T2` (the slide rule, year 1622) against `T0` (Balanced Murranary, year 2026) across all 192 cells in Arm U `[DEMONSTRATION]`:
- `Q*(T1) >= Q*(T0)`: `144/192` (75.00%), ratio range `Q*(T1)/Q*(T0)`: `0.36` to `3.5333`
- `Q*(T2) >= Q*(T0)`: `192/192` (100.00%), ratio range `Q*(T2)/Q*(T0)`: `7.08` to `25.9333`

## Persuasion Packet (M22)

- Status: **`NOT YET RATED`** (`8` masked Briefs generated with seed `20261215` in `raters/`; blank sheet at `raters/rate_sheet.csv`; scorer at `raters/score_ratings.py`).

## Independent Formula Verification (M26)

- `check_formula.py` `[SELF-CHECKED]`: `PASS` — `6912` cells checked across Arms U, S, E with `0` mismatches `[MEASURED]`.

