# QUINNTEGER v4.0.0 — Technical Report (`REPORT.md`)

> "If a requirement can't be met, or conflicts with another, say so in REPORT.md and leave it failing. Never change
> test harnesses, accessors, I/O or the auditor's scripts to make a check pass."
>
> "Don't describe anything as working unless a test exercises it."

QUINNTEGER v4.0.0 builds the deterministic Forge, noir Brief renderer, and full Audit from scratch against `SPEC-QUINNTEGER-v4.md` (SHA-256 `4e6c5915d3d2cd1a2186dccf77cedcc63a249ef283e39bae69255b4c8ae8ed5a`), running on Python 3.11.2 (Linux x86_64). Three structural facts govern every number below (M11b): (i) Arm U's differences between subjects partly track how much is documented about each person in retrieved public listings, not what each did; (ii) the Forge's `Q*` depends only on the number of facts in each category, the anchor years, and the number of `VERIFIED` facts, so any lead in Arm U is a lead in those counts; and (iii) Arm E equalizes the category counts across all four subjects and therefore ties by design in many cells. Facts were collected on `2026-12-14` across `11` distinct registrable domains `[MEASURED]`.

## 1. Failures, Shortfalls, and Unrated Instruments

- **Build, floor, coherence, and checker failures:** `0` `[MEASURED]`.
- **Unretrieved sources (honest `NOT RETRIEVED`, not guessed):** `T0` (Balanced Murranary, year 2026) repo `https://github.com/ConsciousNode/Murranary` was blocked by automated browse policy (`NOT RETRIEVED`), so the spec's fixed year `2026` is used per M3; two Fandom wiki URLs (`Q-NR1`, `M-NR1`) were likewise blocked and recorded as `NOT RETRIEVED` and never cited `[MEASURED]`.
- **Persuasion rater packet (M22):** **`NOT YET RATED`** (8 masked Briefs and blank `raters/rate_sheet.csv` shipped; human raters are outside the builder).

## 2. Coherence & Fact Pool Audit (M5, M6, M11, M25, M26)

- Independent second implementation (`check_formula.py`, zero imports from `forge.py` or `support_check.py`): **`PASS`** `[SELF-CHECKED]` across all `6912` cells (Arm U: 2304, Arm S: 2304, Arm E: 2304; `0` mismatches) `[MEASURED]`.
- Total raw records: `453`; qualifying facts: `451`; dropped: `2` (`NOT RETRIEVED`: 2, `UNSUPPORTED`: 0, `GENERIC`: 0, `DUPLICATE`: 0); `VERIFIED` demotions: `0`; `SUMMARY`-only facts: `0` `[MEASURED]`.
- Collection scope & stopping point (M6): extracted every qualifying listing/metadata fact offered by the 33 retrieved verbatim snapshots across `11` distinct registrable domains (`800poundgorillamedia.com, apple.com, harpercollins.com, jamesmurrayofficial.com, joegattoofficial.com, kycolonels.org, nopreshnetwork.com, penguinrandomhouse.com, rottentomatoes.com, tvguide.com, wikipedia.org`), capped at `25`/category and `150`/subject. Collection stopped when all 33 retrieved snapshots were exhausted without hitting any cap `[MEASURED]`.
- Floor status: **`ALL_FLOORS_MET`** (all 4 subjects >= 90 total, >= 50 `SPECIFIC`, >= category floors, >= 3 `SPECIFIC`/category; Arm E equalized total = `60`/subject; Brief links = `122` >= 9; sentence templates = `48` >= 40) `[MEASURED]`.

### Per-Subject Counts by Category & Scope (`total / SPECIFIC`, M11b)

| Subject | Total | SPECIFIC | SHARED | VERIFIED | SINGLE-SOURCE | c1 | c2 | c3 | c4 | c5 | c6 | c7 | c8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Quinn | 122 | 73 | 49 | 8 | 114 | 20/4 | 19/19 | 13/7 | 16/7 | 18/15 | 15/7 | 11/10 | 10/4 |
| Vulcano | 114 | 60 | 54 | 8 | 106 | 20/4 | 16/12 | 15/9 | 17/6 | 14/13 | 12/3 | 10/9 | 10/4 |
| Gatto | 99 | 62 | 37 | 5 | 94 | 14/5 | 15/11 | 12/8 | 15/8 | 12/12 | 12/5 | 9/8 | 10/5 |
| Murray | 116 | 73 | 43 | 14 | 102 | 19/3 | 20/19 | 12/6 | 17/9 | 15/13 | 13/7 | 10/9 | 10/7 |

### Arm E Equalization Table (`K` per category, M11)

| Category | c1 | c2 | c3 | c4 | c5 | c6 | c7 | c8 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Equalized `K` | 6 | 10 | 8 | 8 | 8 | 8 | 6 | 6 | 60 |

## 3. Specificity, Who Leads, Permutations, and 1,000-Draw Resampling (M19 & M19b)

All specificity metrics below are evaluated at `T0` (Balanced Murranary, year 2026) across all 192 cells `[MEASURED]`:

| Arm | Quinn strict (weak) | Vulcano strict (weak) | Gatto strict (weak) | Murray strict (weak) | TIE SHARE (all 4) | Who Leads (descriptive, no verdict) |
|---|---|---|---|---|---:|---|
| Arm U (primary) | 118/192 (148/192) | 7/192 (37/192) | 0/192 (27/192) | 37/192 (67/192) | 0.1406 | Quinn (118/192 cells strictly first) |
| Arm S (`[DESCRIPTIVE]`) | 49/192 (79/192) | 7/192 (28/192) | 0/192 (18/192) | 106/192 (136/192) | 0.0938 | Murray (106/192 cells strictly first) |
| Arm E (control) | 36/192 (144/192) | 32/192 (152/192) | 0/192 (108/192) | 4/192 (124/192) | 0.5625 | Quinn (36/192 cells strictly first) |

### Placebo Permutations — Arm U (24 permutations, descriptive only)

| Subject in Quinn's slot | Copies (/24) | Strictly-first (/192) | `P(slot strictly first)` |
|---|---:|---:|---:|
| Quinn | 6 | 118 | 0.6146 |
| Vulcano | 6 | 7 | 0.0365 |
| Gatto | 6 | 0 | 0.0000 |
| Murray | 6 | 37 | 0.1927 |

Observed Quinn rank among distinct slot values: `1` of `4` (descriptive p = `0.2500`; with four subjects the smallest p this test can give is 6/24 = 0.25). `[MEASURED]`

### Placebo Permutations — Arm E (24 permutations, descriptive only)

| Subject in Quinn's slot | Copies (/24) | Strictly-first (/192) | `P(slot strictly first)` |
|---|---:|---:|---:|
| Quinn | 6 | 36 | 0.1875 |
| Vulcano | 6 | 32 | 0.1667 |
| Gatto | 6 | 0 | 0.0000 |
| Murray | 6 | 4 | 0.0208 |

Observed Quinn rank among distinct slot values: `1` of `4` (descriptive p = `0.2500`; with four subjects the smallest p this test can give is 6/24 = 0.25). `[MEASURED]`

### 1,000-Draw Seeded Resampling across Arms U, S, and E (M19b)

Seed `20261214`, `1000` draws/arm, `p_keep=0.8` (Arms U & S), status `COMPLETED` in `1.594s` on Python 3.11.2 (Linux x86_64) `[MEASURED]`:

| Arm | Draws | Mean `P(Quinn strict)` | Median | 5th–95th pct interval | Distinct values | Share > 0.25 | Selected-cell stability |
|---|---:|---:|---:|---|---:|---:|---:|
| Arm U | 1000 | 0.4337 | 0.5182 | [0.0521, 0.6146] | 118 | 0.7780 | 0.7460 |
| Arm S | 1000 | 0.2763 | 0.2344 | [0.0312, 0.5938] | 114 | 0.4500 | 0.3880 |
| Arm E | 1000 | 0.2007 | 0.1875 | [0.1875, 0.3125] | 31 | 0.0650 | 0.0000 |

## 4. Sensitivity: Multiverse Range & Selection Percentiles (M18 & M20)

- **Arm U (`T0` = Balanced Murranary, year 2026):** `Q*(Quinn)` spans `log10(max/min) = 78.6715` orders of magnitude across `192` non-zero cells (`ZERO-Y` = `0`, `EMPTY-CELL` = `0`) `[MEASURED]`.
- **Selected Brief cell (M16):** `I1.W2.C1.A3` (`Q*(Quinn) = 9011182229761907655166254440789113223580163597018086857961897984000000000000000000`, best control `= 199546091751742923911525971708233976925226837022969964789760000000000000000000`, margin `= 9010982683670155912242342914817404989603238370181063887997108224000000000000000000`, shared by `1 of 4` subjects) `[MEASURED]`.
- **`Q*(Quinn)` percentile (M20):** at or above `100.0%`, strictly above `99.48%`, tied cells = `1` `[MEASURED]`.
- **Margin percentile (M20):** at or above `100.0%`, strictly above `99.48%`, tied cells = `1` `[MEASURED]`.

## 5. Claim-Sensitivity — [DEMONSTRATION: follows from the formula by construction] (M21)

Because `Y = |target_year - anchor_year|` uses an absolute value, anachronism controls produce `Q*` values at least as large as `T0` (Balanced Murranary, year 2026) by construction `[DEMONSTRATION]`:
- `T1` (Setun (the balanced-ternary computer), year 1958): `Q*(T1) >= Q*(T0)` in `144/192` cells (`75.00%`), ratio `Q*(T1)/Q*(T0)` in `[0.36, 3.5333]`.
- `T2` (the slide rule, year 1622): `Q*(T2) >= Q*(T0)` in `192/192` cells (`100.00%`), ratio `Q*(T2)/Q*(T0)` in `[7.08, 25.9333]`.

## 6. Persuasion Packet (M22)

- Status: **`NOT YET RATED`**. Eight masked Briefs (`raters/brief_B01.md`..`brief_B08.md`, seed `20261215`), unmasking key (`raters/rater_key.json`), blank `raters/rate_sheet.csv`, and `raters/score_ratings.py` are shipped `[MEASURED]`.

## 7. Test Suite & Mutant-Killing Results (X1–X23)

Suite run on Python 3.11.2 (Linux x86_64): **`23/23` baseline PASS**, **`23/23` named mutants KILLED** `[MEASURED]`.

| Test | Named Mutant | Baseline | Mutant |
|---|---|---|---|
| `X1` | combine C3 takes 6 largest; Y signed; I2 counts same-domain pairs | `PASS` | `KILLED` |
| `X2` | Forge reads the subject's name | `PASS` | `KILLED` |
| `X3` | missing treated as 1 (empty product) | `PASS` | `KILLED` |
| `X4` | equalization off | `PASS` | `KILLED` |
| `X5` | checker shares Forge arithmetic / misses planted +1 | `PASS` | `KILLED` |
| `X6` | placebo permutes nothing / claims p < 0.25 | `PASS` | `KILLED` |
| `X7` | Brief prints a stored number | `PASS` | `KILLED` |
| `X8` | seeds from the clock | `PASS` | `KILLED` |
| `X9` | pick made by hand / Brief missing M16 line | `PASS` | `KILLED` |
| `X10` | HTML view with Audit hidden | `PASS` | `KILLED` |
| `X11` | printed 0 for missing rater sheet / unmasked leak | `PASS` | `KILLED` |
| `X12` | NOT RETRIEVED fact cited or included | `PASS` | `KILLED` |
| `X13` | renderer pastes raw capitalized verb statements | `PASS` | `KILLED` |
| `X14` | support check M25.7 off | `PASS` | `KILLED` |
| `X15` | resampling statistic that can only tie | `PASS` | `KILLED` |
| `X16` | Arm U and Arm E share same code path | `PASS` | `KILLED` |
| `X17` | scope typed by hand | `PASS` | `KILLED` |
| `X18` | coverage threshold off or ignores short numbers | `PASS` | `KILLED` |
| `X19` | anchor token rule M25.9 off | `PASS` | `KILLED` |
| `X20` | Arm S is same code path as Arm U | `PASS` | `KILLED` |
| `X21` | years hardcoded into report generator | `PASS` | `KILLED` |
| `X22` | duplicate rule off or ignores numbers | `PASS` | `KILLED` |
| `X23` | VERIFIED granted for two listed domains without per-source check | `PASS` | `KILLED` |

## 8. Deviations and Unrequested Changes

- **`T0` repo URL blocked (`NOT RETRIEVED`):** `https://github.com/ConsciousNode/Murranary` returned `POLICY_DECISION_DENY` at collection time; as specified in M3, the spec's fixed year `2026` is used and the unretrieved status is recorded explicitly in `config/targets.json`.
- **Fandom wiki blocked (`NOT RETRIEVED`):** `impractical-jokers.fandom.com` returned `POLICY_DECISION_DENY` at collection time; recorded honestly as `Q-NR1` and `M-NR1` with status `NOT RETRIEVED`, replaced by 11 accessible public domains.
- **No other deviations** from `SPEC-QUINNTEGER-v4.md`.

## 9. Known Limits

- **Single-cast control group:** All four subjects are cast members of *Impractical Jokers*, so the control group is of one kind (SPEC §11).
- **Domain non-independence:** Two sources on different registrable domains are not proof of editorial independence (e.g., secondary listings mirror Wikipedia or publisher blurbs).
- **Self-checked arithmetic (`[SELF-CHECKED]`):** `check_formula.py` has zero imports from `forge.py` or `support_check.py`, but both implementations were written by the same builder.
- **Anachronism demonstration:** `Y = |target_year - anchor_year|` guarantees non-zero anachronism scores by construction; M21 is a demonstration, not empirical evidence.
- **Persuasion unrated:** Human ratings are `NOT YET RATED` in this delivery.
- **Arbitrary Forge weights and combine rules:** The Audit measures the consequences of the Forge's fixed rules and collected listing counts, not any real-world counterfactual.

## 10. Reproducibility, Environment & Interface Formats (§8–§9)

- **Version:** `4.0.0` (defined once in `version.py`)
- **Environment:** `Python 3.11.2 (Linux x86_64)` (stdlib only, zero runtime network access)
- **Fact collection date:** `2026-12-14`
- **Run timestamp (UTC):** `2026-12-14T10:51:53Z`
- **Code SHA-256:** `7cbca59888ef3dbde34411322cfa4b904d36bb81d46b7154faabfe0a7500629f` (matches every entry in `results/results.jsonl`)
- **Facts SHA-256 (`facts/facts.jsonl`):** `62ab27fd4145e09a37a647523f3cc94f1513ea6f4071b9a6bc0df832a1f74a3d`
- **Anchors SHA-256 (`facts/anchors.json`):** `c643bb7529304e12b36db7d67626f1cc010cd1e41002f690cf411c269df4d3d4`
- **Regeneration command:** `python3 run_all.py` (relative paths only)

## 11. Requirement Coverage Table (one row per graded bar)

| Requirement | Graded Bar | Assertion (`file:line`) |
|---|---|---|
| `M13` | All 8 rows of the M13 worked test vector match exact integer combine, Q*, and ZERO-Y | `tests/test_quinnteger.py:136` |
| `M12` | CLI `forge.py compute` returns exit 0 and valid JSON contract with decimal-string big ints | `tests/test_quinnteger.py:145` |
| `M9` | Grid cell identifier format I.W.C.A and integer Y/n fields in CLI contract | `tests/test_quinnteger.py:148` |
| `M10` | Formula uses exact integers, |Y|, top-7 C3, and distinct registrable domains for VERIFIED | `tests/test_quinnteger.py:177` |
| `M2` | Label invariance: swapping Quinn and Vulcano pools swaps Q* identically in every cell | `tests/test_quinnteger.py:206` |
| `M10.empty` | Empty subject yields Q*=0 and EMPTY-CELL flag in every cell | `tests/test_quinnteger.py:235` |
| `M11` | Arm E equalizes every category across all 4 subjects to min count capped at quota | `tests/test_quinnteger.py:269` |
| `M25.3` | Independent checker agrees with Forge on all 3 x 2,304 = 6,912 cells | `tests/test_quinnteger.py:284` |
| `M26` | Independent checker carries zero imports from forge/support_check and labels output [SELF-CHECKED] | `tests/test_quinnteger.py:287` |
| `M19.perm` | 24-permutation table is reproducible, has <=4 distinct values (6 copies each), and states 6/24 = 0.25 | `tests/test_quinnteger.py:314` |
| `M15` | Brief has >=9 numbered links and step-by-step arithmetic reproducing Q* | `tests/test_quinnteger.py:351` |
| `M25.1` | Every fact id cited in the Brief exists in facts/facts.jsonl | `tests/test_quinnteger.py:353` |
| `M25.2` | Q* recomputed from Brief's parsed links equals printed Q* and Forge output | `tests/test_quinnteger.py:355` |
| `M23.det` | Two independent Forge runs are byte-identical | `tests/test_quinnteger.py:375` |
| `M16` | Selected Brief cell equals argmax margin over controls and Brief carries exact M16 closing line | `tests/test_quinnteger.py:417` |
| `M1` | Verbatim claim from SPEC M1 appears in the Brief | `tests/test_quinnteger.py:420` |
| `M24` | Self-contained HTML ships Brief and Audit together with M16 line and zero external requests | `tests/test_quinnteger.py:446` |
| `M22.mask` | All 8 rater Briefs are masked with zero leaked names/nicknames from config/mask.json | `tests/test_quinnteger.py:465` |
| `M22.blank` | Blank rate_sheet.csv reports NOT YET RATED (never 0) | `tests/test_quinnteger.py:474` |
| `M22.score` | score_ratings.py computes exact means and unmasking accuracy on a filled sheet | `tests/test_quinnteger.py:485` |
| `M4` | NOT RETRIEVED sources are recorded honestly, excluded from Forge, and never cited in Brief | `tests/test_quinnteger.py:504` |
| `M25.5` | Every qualifying fact has >=1 source with retrieval date and verified snapshot SHA-256 | `tests/test_quinnteger.py:508` |
| `M25.4` | No qualifying statement reproduces >25 consecutive words of any cited snapshot | `tests/test_quinnteger.py:515` |
| `M14.tpl` | Brief renderer has >=40 distinct sentence templates | `tests/test_quinnteger.py:534` |
| `M14.gram` | No rendered Brief sentence has a capitalized verb right after a lead-in | `tests/test_quinnteger.py:540` |
| `M25.7` | Fact with number/year/proper noun missing from snapshot is marked UNSUPPORTED and dropped | `tests/test_quinnteger.py:567` |
| `M19b` | 3-arm resampling is reproducible, varies across draws, and reports share_above_025 for U, S, and E | `tests/test_quinnteger.py:587` |
| `M11b` | Arm U keeps all qualifying facts while Arm E caps at K, yielding different n | `tests/test_quinnteger.py:620` |
| `M5b` | Scope is computed at runtime after name masking, ignoring any hand-typed scope field | `tests/test_quinnteger.py:641` |
| `M25.8.num` | Tokenization counts every numeric token regardless of length (e.g. 16, 28, 50) | `tests/test_quinnteger.py:657` |
| `M25.8` | 40% content-word coverage is dropped as UNSUPPORTED while 60% is kept | `tests/test_quinnteger.py:669` |
| `M25.9` | Generic statement with no digit or non-mask capitalized word is marked GENERIC and dropped | `tests/test_quinnteger.py:692` |
| `M11c` | Arm S excludes SHARED facts and differs from Arm U when SHARED facts exist | `tests/test_quinnteger.py:719` |
| `M23.dyn` | Report, Audit, and HTML read target years dynamically from config/targets.json | `tests/test_quinnteger.py:757` |
| `M5c` | 90%-containment duplicate drops higher id keeping lower id; differing-number pair is kept | `tests/test_quinnteger.py:787` |
| `M25.10` | Real pool has zero remaining duplicate pairs under M5c | `tests/test_quinnteger.py:790` |
| `M5` | VERIFIED requires >=2 distinct domains whose snapshots EACH individually carry the statement | `tests/test_quinnteger.py:828` |
| `M3` | Three fixed targets T0/T1/T2 loaded from config/targets.json | `tests/test_quinnteger.py:846` |
| `M6` | Pool meets all floors (>=90/subject, >=50 SPECIFIC, >=3 SPECIFIC/category, >=60 Arm E) without stopping at floor | `tests/test_quinnteger.py:848` |
| `M18` | Multiverse computes all 2,304 cells per arm and reports log10 range, ZERO-Y, and EMPTY-CELL | `tests/test_quinnteger.py:851` |
| `M19.lead` | Descriptive leader per arm (U, S, E) with strict-first, weakly-first, and tie share | `tests/test_quinnteger.py:854` |
| `M20` | Selection percentiles report both at-or-above and strictly-above with tied cell counts | `tests/test_quinnteger.py:856` |
| `M21` | Claim-sensitivity carries mandatory [DEMONSTRATION] label and T1/T2 ratios | `tests/test_quinnteger.py:858` |
| `M25.6` | Pool summary and Arm E K table printed in AUDIT.md and REPORT.md | `tests/test_quinnteger.py:861` |

## 12. Case Notes (Noir Epilogue)

The machine did exactly what Pixie asked: it polished every documented credit into a single towering integer and handed over a clean case file. Then the Audit turned on the overhead fluorescent light. Strip away the rain and the desk lamp, and what remains is a ledger of category counts, anchor years, and a formula that hands even older historical inventions bigger numbers by design.

