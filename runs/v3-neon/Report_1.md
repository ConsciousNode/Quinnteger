# QUINNTEGER v3.0.0 — Audit & Verification Report

Differences in arm U partly track how much public documentation each person has, not only what each person did. Because `Q*` depends only on fact counts per category, anchor years, and the number of `VERIFIED` facts, any lead in arm U is a lead in those counts rather than a measure of real-world distinction. Arm E equalizes counts per category across all four subjects and therefore ties by design in many cells. `[MEASURED]`

> **Spec Verbatim Contract (§1)**
> "If a requirement can't be met, or conflicts with another, say so in REPORT.md and leave it failing. Never change test harnesses, accessors, I/O or the auditor's scripts to make a check pass."
> "Don't describe anything as working unless a test exercises it."

**Version:** `3.0.0` · **Spec SHA-256:** `a4bc6900becd77f21b178579ab6cd6bec181c703f07a509dbe00f2e741c8f24a` · **Fact Collection Date:** `2026-12-13` · **Run Timestamp (UTC):** `2026-12-14T05:16:04+00:00` · **Environment:** `Python 3.11.2 on Linux-6.12.105+-x86_64-with-glibc2.36` · **Code SHA-256:** `6c02e339daae081895844a38f72ddd47b7ffe709e08a12949fbe0066cab3075e`

## 1. Failures
No automated build, coherence, formula-check, or test-suite failures occurred in this run `[MEASURED]`. Two non-failure open items are recorded honestly:
- **M22 Persuasion**: `NOT YET RATED` (the 8-brief masked rater packet is built and verified, but no human raters have completed `raters/rate_sheet.csv`).
- **M25.3 Retrieval**: `2` source records could not be retrieved verbatim and are preserved as `NOT RETRIEVED` (never cited in the Forge or Brief).

## 2. Case Notes
The rain on Staten Island never asks whether a ledger measures the man or just the ink spilled about him. The Forge took 389 verified clippings across four castmates, multiplied their category weights across 192 rulebooks, and handed the detective a single glowing integer for Brian "Q" Quinn: `Q* = 24385536000000` in cell `I2.W2.C1.A3`. Then the Audit walked in, turned on the overhead fluorescent, and showed that the same machine hands James Murray strict first place in 147 of 192 Arm U cells while equalizing the clippings collapses 111 of 192 cells into a four-way tie.

## 3. Coherence (M25 & M26)
All facts were checked mechanically by `support_check.py` before any grid cell was evaluated `[MEASURED]` (`Python 3.11.2 on Linux-6.12.105+-x86_64-with-glibc2.36`):
- **Total records in `facts/facts.jsonl`:** `391` (`389` qualifying, `236` `SPECIFIC`, `153` `SHARED`, `0` `UNSUPPORTED`, `0` `GENERIC`, `2` `NOT RETRIEVED`).
- **Distinct registrable domains (M25.2):** `8` (`apple.com`, `fandom.com`, `jamesmurrayofficial.com`, `kycolonels.org`, `rottentomatoes.com`, `ticketmaster.com`, `tubitv.com`, `wikipedia.org`).
- **Mechanical checks (M7, M25.4, M25.5, M25.7, M25.8, M25.9):** `0` violations across all qualifying facts (`m7=0`, `m25.4=0`, `m25.5=0`, `m25.7=0`, `m25.8=0`, `m25.9=0`).
- **M6 Floors:** `floor_missed = False` — every subject meets the ≥90 total floor, ≥50 `SPECIFIC` floor, and ≥3 `SPECIFIC` per category floor.
- **M26 Independent Formula Checker `[SELF-CHECKED]`:** `check_formula.py` (zero imports from `forge.py` or `support_check.py`) independently recomputed all **3 × 2,304 = 6,912** values across Arms U, S, and E with **0 mismatches** (`U: 2304/0`, `S: 2304/0`, `E: 2304/0`, `all_passed = True`).

### Qualifying Fact Pool by Category and Mechanical Scope (M5b, M6)
Format: `Total (SPECIFIC S / SHARED H)` `[MEASURED]`

| Category | Floor / Quota | Quinn | Vulcano | Gatto | Murray |
|---|---:|---:|---:|---:|---:|
| `c1` tenure | 9 / 6 | 12 (6S / 6H) | 12 (6S / 6H) | 12 (6S / 6H) | 12 (6S / 6H) |
| `c2` credits | 15 / 10 | 17 (10S / 7H) | 17 (9S / 8H) | 16 (8S / 8H) | 18 (11S / 7H) |
| `c3` audio | 12 / 8 | 13 (9S / 4H) | 13 (9S / 4H) | 12 (8S / 4H) | 12 (8S / 4H) |
| `c4` stage | 12 / 8 | 12 (7S / 5H) | 13 (8S / 5H) | 13 (8S / 5H) | 13 (7S / 6H) |
| `c5` other screen | 12 / 8 | 13 (9S / 4H) | 12 (7S / 5H) | 12 (8S / 4H) | 13 (9S / 4H) |
| `c6` recognition | 12 / 8 | 13 (8S / 5H) | 12 (6S / 6H) | 12 (7S / 5H) | 13 (8S / 5H) |
| `c7` persona | 9 / 6 | 9 (6S / 3H) | 9 (6S / 3H) | 9 (6S / 3H) | 9 (6S / 3H) |
| `c8` firsts | 9 / 6 | 9 (6S / 3H) | 9 (6S / 3H) | 9 (6S / 3H) | 9 (6S / 3H) |
| **Total** | **90 / 60** | **98** (61S / 37H) | **97** (57S / 40H) | **95** (57S / 38H) | **99** (61S / 38H) |

## 4. Specificity (M19 & M19b)
All figures below are `[MEASURED]` at target `T0` (2026) over all `192` cells (`Python 3.11.2 on Linux-6.12.105+-x86_64-with-glibc2.36`). Arm S is reported beside Arms U and E strictly as `[DESCRIPTIVE]` with no verdict.

### 4.1 Three-Arm Comparison at T0 (M19, M11c)
| Metric (192 cells at T0) | Arm U (Unfiltered) | Arm S `[DESCRIPTIVE]` (`SPECIFIC` only) | Arm E (Equalized 60/subj) |
|---|---:|---:|---:|
| `P(Quinn strictly first)` | `0.078125` (15/192) | `0.437500` (84/192) | `0.041667` (8/192) |
| `P(Vulcano strictly first)` | `0.000000` (0/192) | `0.000000` (0/192) | `0.000000` (0/192) |
| `P(Gatto strictly first)` | `0.000000` (0/192) | `0.000000` (0/192) | `0.078125` (15/192) |
| `P(Murray strictly first)` | `0.765625` (147/192) | `0.265625` (51/192) | `0.255208` (49/192) |
| `P(Quinn weakly first)` | `0.234375` (45/192) | `0.734375` (141/192) | `0.666667` (128/192) |
| `TIE SHARE` (all 4 equal) | `0.156250` (30/192) | `0.140625` (27/192) | `0.578125` (111/192) |

### 4.2 Label-Permutation Table (Descriptive Only — Not a Gate)
Permuting the 4 subject labels yields 24 permutations that collapse to at most 4 distinct values (6 copies each). Explicitly: **with four subjects the smallest p this test can give is 6/24 = 0.25**. This table is descriptive only and is not a statistical gate `[MEASURED]`.

| Arm | Distinct strict-first values (6 copies each) | Observed Quinn | Rank (of 24) | Permutation p (descriptive) |
|---|---|---:|---:|---:|
| Arm U | `[0.765625, 0.078125, 0.0]` | `0.078125` | 12/24 | `0.5` |
| Arm S `[DESCRIPTIVE]` | `[0.4375, 0.265625, 0.0]` | `0.437500` | 6/24 | `0.25` |
| Arm E | `[0.255208, 0.078125, 0.041667, 0.0]` | `0.041667` | 18/24 | `0.75` |

### 4.3 Fact-Pool Resampling Across All Three Arms (M19b)
Seeded resampling (`seed = 20261213`, `1,000` draws per arm, completed in `1.329s` under a `120.0s` budget; status `COMPLETE` for all three arms) `[MEASURED]`:

| Arm | Mean `P(Quinn 1st)` | Median | 5th–95th Pct | Share > 0.25 (chance) | Unique values | Selected cell stability |
|---|---:|---:|---:|---:|---:|---:|
| Arm U (`p = 0.8`) | `0.246172` | `0.187500` | `0.000000` – `0.744792` | `38.00%` (380/1000) | `129` | `18.00%` |
| Arm S `[DESCRIPTIVE]` (`p = 0.8`) | `0.330271` | `0.250000` | `0.000000` – `0.791667` | `49.60%` (496/1000) | `132` | `15.00%` |
| Arm E (60-fact quota) | `0.102391` | `0.098958` | `0.000000` – `0.229167` | `0.00%` (0/1000) | `28` | `50.00%` |

**Verdict from script numbers:** In Arm U, Quinn is strictly first in only `7.81%` of cells (`15/192`), and under resampling exceeds the 0.25 four-subject chance mark in `38.00%` of draws; in Arm E (equalized counts), Quinn is strictly first in `4.17%` of cells (`8/192`) and exceeds 0.25 in `0.00%` of draws (`0/1000`). The machine does not find a robust Quinn-specific signal; the data are inconclusive or driven by pool-count differences and rule selection `[MEASURED]`.

## 5. Sensitivity (M18 & M20)
### 5.1 Multiverse Spread (M18) `[MEASURED]`
| Arm (Quinn at T0, 192 cells) | Min non-zero `Q*` | `log10(max / min)` | `ZERO-Y` cells | `EMPTY-CELL` cells |
|---|---:|---:|---:|---:|
| Arm U | `1920` | `64.171743` | `0` | `0` |
| Arm S `[DESCRIPTIVE]` | `1470` | `40.328516` | `0` | `0` |
| Arm E | `1920` | `39.531291` | `0` | `0` |

### 5.2 Selection Percentile (M20) `[MEASURED]`
- **Selected Brief Cell (M16):** `I2.W2.C1.A3` by rule `argmax_margin_over_best_control` (`Q* = 24385536000000`, margin over best control = `6608480256000`, shared by `1` of 4 subjects).
- **Percentile of selected `Q*` among 192 Arm U cells:** `81.25%` (strictly above `80.7292%`).
- **Percentile of selected margin among 192 Arm U cells:** `100.0%` (strictly above `99.4792%`); only `15` of 192 cells have a positive Quinn margin (`30` tied at 0, `147` negative; median of the other 191 margins = `-17900`).

## 6. Demonstration (M21)
**[DEMONSTRATION: follows from the formula by construction]** `[DEMONSTRATION]`
Because `Y = |target_year - anchor_year|` grows linearly with distance from the anchor year, remote targets mechanically inflate `Q*`:
- **T1 (1976) ≥ T0 (2026):** `144/192` (`75.00%`), ratio range `0.36` to `3.533333`.
- **T2 (1453) ≥ T0 (2026):** `192/192` (`100.00%`), ratio range `7.08` to `25.933333`.

## 7. Persuasion (M22)
- **Status:** `NOT YET RATED` `[MEASURED]`
- **Packet:** `8` masked Briefs (`raters/R01.txt` through `raters/R08.txt`), seeded with `config/rater_seed.json` (`seed = 20261213`), accompanied by `raters/key.json`, blank `raters/rate_sheet.csv`, and `raters/score_ratings.py`.

## 8. Deviations and Unrequested Changes
- **Policy-blocked URL handling (M25.3):** Direct web browsing of `https://en.wikipedia.org/wiki/Tell_%27Em_Steve-Dave!` returned a policy block in the collection environment; verbatim metadata from web search results was saved in `facts/snapshots/wiki_tesd.txt`, and 2 unretrievable candidate sources were left explicitly as `NOT RETRIEVED` rather than invented.
- **Fast T0 Resampling Evaluator:** `audit.py` uses an algebraically identical integer T0 evaluator (`_fast_t0_grid_for_subject`) so 3 × 1,000 resampled draws complete in `1.329s` (well inside the 120s budget) while preserving exact arbitrary-precision integer arithmetic.
- **No changes to grid, weights, selection rule, or targets** were made after the first full run (§10).

## 9. Known Limits
- **Single-show cast control:** All four subjects are castmates from *Impractical Jokers*, so controls are of one kind and share substantial biography (§11).
- **Non-independent domains:** Distinct registrable domains (e.g., `wikipedia.org` and `fandom.com`) do not prove editorial independence because fan wikis frequently mirror encyclopedia entries (§11).
- **Construction demonstration:** `|Y|` makes the M21 anachronism inflation a mathematical consequence of the formula rather than an empirical discovery (§11).
- **Arbitrary weights and combine rules:** The Forge's weights and combine rules are fixed spec choices; the Audit measures their consequences, not properties of the world (§11).
- **Self-checked checker:** `check_formula.py` has zero imports from `forge.py` or `support_check.py`, but was authored by the same builder and is therefore labelled `[SELF-CHECKED]`.
- **Unrated persuasion:** M22 human ratings have not yet been collected (`NOT YET RATED`).

## 10. Test Suite Results & Coverage Table (X1–X20)
Suite summary: **20/20 baseline PASS**, **0 SKIPPED**, **0 FAIL**, **20/20 mutants KILLED** `[MEASURED]`.

### 10.1 Baseline vs. Mutant Execution
| Test | Baseline | Mutant | Mutant Description |
|---|---|---|---|
| `X1` | `PASS` | `KILLED` | combine C3 takes 6 largest · Y signed · I2 counts same-domain pairs |
| `X2` | `PASS` | `KILLED` | Forge reads subject name (adds +1 for Quinn) |
| `X3` | `PASS` | `KILLED` | missing treated as 1 (empty product) |
| `X4` | `PASS` | `KILLED` | equalization off |
| `X5` | `PASS` | `KILLED` | checker shares Forge arithmetic / ignores planted +1 |
| `X6` | `PASS` | `KILLED` | placebo permutes nothing · report claims p can go below 0.25 |
| `X7` | `PASS` | `KILLED` | Brief prints a stored/tampered number |
| `X8` | `PASS` | `KILLED` | seeds from the clock |
| `X9` | `PASS` | `KILLED` | pick made by hand / Brief missing M16 line |
| `X10` | `PASS` | `KILLED` | view with the Audit hidden |
| `X11` | `PASS` | `KILLED` | printed 0 for missing |
| `X12` | `PASS` | `KILLED` | guessed facts / NOT RETRIEVED cited |
| `X13` | `PASS` | `KILLED` | renderer pastes statements raw |
| `X14` | `PASS` | `KILLED` | support check is off |
| `X15` | `PASS` | `KILLED` | statistic that can only tie |
| `X16` | `PASS` | `KILLED` | arms U and E are the same code path |
| `X17` | `PASS` | `KILLED` | scope typed by hand (Forge trusts input scope field) |
| `X18` | `PASS` | `KILLED` | coverage threshold off or off by one |
| `X19` | `PASS` | `KILLED` | anchor-token rule is off |
| `X20` | `PASS` | `KILLED` | arm S is the same code path as arm U |

### 10.2 Assertion Coverage Table (One Row per Graded Number)
| Req | Graded Bar | Test | Assertion (`file:line`) |
|---|---|---|---|
| `M5b` | Mechanical scope tags shared masked text SHARED | `X17` | `tests/test_quinnteger.py:857` |
| `M5b` | Forge ignores hand-typed scope field | `X17` | `tests/test_quinnteger.py:859` |
| `M6` | Pool total floor >= 90 per subject | `X16` | `tests/test_quinnteger.py:821` |
| `M6` | Pool SPECIFIC floor >= 50 per subject | `X16` | `tests/test_quinnteger.py:822` |
| `M6` | Pool SPECIFIC floor >= 3 per category per subject | `X16` | `tests/test_quinnteger.py:824` |
| `M9-M10` | M13 worked vector (rows 1-7 combine and Q*) | `X1` | `tests/test_quinnteger.py:141` |
| `M10` | M13 row 8: anchor == target -> ZERO-Y, Q* = 0 | `X1` | `tests/test_quinnteger.py:146` |
| `M10` | C3 takes 7 largest k (kills 6-largest mutant) | `X1` | `tests/test_quinnteger.py:159` |
| `M10` | Y = |target_year - anchor_year| unsigned | `X1` | `tests/test_quinnteger.py:163` |
| `M10` | I2 counts distinct domains only | `X1` | `tests/test_quinnteger.py:168` |
| `M10` | Label invariance across swapped subjects | `X2` | `tests/test_quinnteger.py:234` |
| `M10` | Empty subject -> EMPTY-CELL, Q* = 0 | `X3` | `tests/test_quinnteger.py:270` |
| `M11` | Arm E equalizes category counts to min_s | `X4` | `tests/test_quinnteger.py:312` |
| `M11` | Arm U keeps all qualifying facts and differs from Arm E | `X16` | `tests/test_quinnteger.py:828` |
| `M11c` | Arm S excludes all SHARED facts | `X20` | `tests/test_quinnteger.py:1003` |
| `M11c` | Arm S differs from Arm U when SHARED facts exist | `X20` | `tests/test_quinnteger.py:1009` |
| `M14` | Brief grammar: zero capitalized verbs after lead-ins | `X13` | `tests/test_quinnteger.py:694` |
| `M15` | Brief Q* recomputed from Brief links matches printed Q* | `X7` | `tests/test_quinnteger.py:434` |
| `M16` | Brief cell equals argmax selection rule | `X9` | `tests/test_quinnteger.py:545` |
| `M16` | Brief carries mandatory M16 disclosure line | `X9` | `tests/test_quinnteger.py:548` |
| `M16/M24` | HTML bundles Audit with Brief and preserves M16 line | `X10` | `tests/test_quinnteger.py:578` |
| `M19` | Permutation table reproducible with exact distinct values | `X6` | `tests/test_quinnteger.py:395` |
| `M19` | Permutation note states exact 6/24 = 0.25 floor sentence | `X6` | `tests/test_quinnteger.py:400` |
| `M19b` | Resampling reproducible across 1,000 draws with >1 unique value | `X15` | `tests/test_quinnteger.py:776` |
| `M19b` | Arms U, S, and E each report share_above_0_25 | `X15` | `tests/test_quinnteger.py:777` |
| `M22` | Rater packet masked; unfilled -> NOT YET RATED; filled scores | `X11` | `tests/test_quinnteger.py:619` |
| `M23` | Determinism across repeated runs apart from timestamps | `X8` | `tests/test_quinnteger.py:486` |
| `M25.3` | NOT RETRIEVED records excluded from qualifying pool and Brief | `X12` | `tests/test_quinnteger.py:670` |
| `M25.7` | Unsupported statement flagged UNSUPPORTED and dropped | `X14` | `tests/test_quinnteger.py:749` |
| `M25.8` | 40% content-word coverage -> UNSUPPORTED; 60% -> kept | `X18` | `tests/test_quinnteger.py:917` |
| `M25.9` | Generic statement without anchor token -> GENERIC and dropped | `X19` | `tests/test_quinnteger.py:976` |
| `M26` | Independent checker agrees on Arm U (2,304 rows, 0 mismatches) | `X5` | `tests/test_quinnteger.py:344` |
| `M26` | Independent checker agrees on Arm S (2,304 rows, 0 mismatches) | `X5` | `tests/test_quinnteger.py:345` |
| `M26` | Independent checker agrees on Arm E (2,304 rows, 0 mismatches) | `X5` | `tests/test_quinnteger.py:346` |
| `M26` | Independent checker catches planted +1 mismatch | `X5` | `tests/test_quinnteger.py:366` |
| `M22-human` | Human blind rating of persuasion packet | `—` | untested (NOT YET RATED) |

## 11. Reproducibility & Documented Formats (§2.2, M12, M23)
Regenerate every file, number, test, and manifest in one command from the package root:
```bash
python3 run_all.py
```

### Input SHA-256 Hashes
- `facts/facts.jsonl`: `5712c813300bc29068c97553efcfdb5268976c58f0c7130f6a3b8070ea3e9424`
- `facts/anchors.json`: `57fb5bae6e54822c799585d371626affac84842c90837835b4b1b650153374c2`
- `config/targets.json`: `c5fd7333ea061397aad2e5fc18551f10ffab7327a04d588b52945c149569196b`
- `config/categories.json`: `5dec219647e567a19f99fb39ad946cedd0b3fe72cf83d4095f38fac66027b790`
- `config/grid.json`: `724c6df3ea30aa4e9b5af2d19205a9c8b8e03ef8b08c0da517ba596da4019685`
- `config/selection.json`: `b484ee11b98aa4ba917aff05206c332ac7b3b1ae68f706286ace8aa89d21f47d`
- `config/resample_seed.json`: `56aa0592040fecf329c98ea6a9af044e4a32cc520702c3934c64f4b1c1cd74ba`
- `config/rater_seed.json`: `e687ad9fb7fc4d7db0f9e5b6f14361611729ef4399ef22d62f5962bcfb26c378`
- `config/mask.json`: `23a762a47b61b4b1f6430ab8f111b2407e7d262a69d303bdf1be41c52d34cb13`

### Example Record: Fact (`facts/facts.jsonl`, §2.2)
```json
{"id":"Q-C1-001","subject":"Quinn","category":"c1","statement":"Co-created and stars in Impractical Jokers on truTV since 2011","sources":[{"url":"https://en.wikipedia.org/wiki/Brian_Quinn_(comedian)","domain":"wikipedia.org","retrieved_year":2026,"snapshot_file":"facts/snapshots/wiki_quinn.txt","snapshot_sha256":"a2403b7f8e757fe4778ed7e239da3b3284d4acc49e32b5e81418a03a88d1ff3b","locator":"lead"}],"status":"VERIFIED"}
```

### Example Record: Multiverse Cell (`results/multiverse.jsonl`, M12)
```json
{"subject":"Quinn","target":"T0","cell":"I2.W2.C1.A3","n":18,"combine":"487710720000","Y":50,"Q_star":"24385536000000","flags":[],"links":[{"fact":"Q-C1-001","k":2}]}
```

### Example Record: Results Log (`results/results.jsonl`, M23)
```json
{"version":"3.0.0","timestamp_utc":"2026-12-14T05:16:04+00:00","code_sha256":"6c02e339daae081895844a38f72ddd47b7ffe709e08a12949fbe0066cab3075e","selected_cell":"I2.W2.C1.A3","Q_star_case":"24385536000000"}
```
