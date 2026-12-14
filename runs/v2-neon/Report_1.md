# QUINNTEGER v2.0.0 — Report

This report presents the QUINNTEGER v2.0.0 Forge, Brief, and Audit generated from verified public metadata (fact collection date `2026-12-13`, run timestamp `2026-12-14T00:53:35+00:00`, Python `3.11.2` on `Linux-6.12.105+-x86_64-with-glibc2.36`). **Important methodological notice (M11b):** Arm U (the primary unequalized arm) uses all qualifying collected facts per subject; its differences between subjects partly track how much is documented about each person, not what each person did. Arm E (equalized to `60` facts per subject across the eight categories) serves as the control arm to test whether any lead survives once documentation density is removed.

## 1. Failures
- `[MEASURED]` **Normative test suite:** 0 failures (`16/16` baseline tests passed; `16/16` mutants killed).
- `[MEASURED]` **Fact source retrieval gaps (`NOT RETRIEVED`):** `2` candidate source pages (`Q-NR-001` Rotten Tomatoes celebrity page, `V-NR-001` salvulcanocomedy.com) were unreachable and are logged honestly as `NOT RETRIEVED` and excluded from the Forge and Brief (M5, X12).

## 2. Case Notes (Noir Voice)
*The machine did what machines do when you hand them a ledger and a rule: it climbed to the highest margin on the board, lit a streetlight over one huge integer, and called it proof. Then the Audit walked in, equalized the stacks, shook the fact pool a thousand times, and checked what happened when the target moved back to 1622. Every number below is plain.*

## 3. Coherence (M25 & M26)
- `[MEASURED]` **M25.1 & M25.2 (Brief links & arithmetic):** Selected cell `I1.W2.C1.A3` renders `125` numbered links (floor ≥ 9), all fact IDs exist in `facts/facts.jsonl`, recomputed `Q*` matches printed `Q*` (`True`) and Forge `Q*` (`True`), and grammar check found `0` violations (X13).
- `[MEASURED]` `[SELF-CHECKED]` **M25.3 & M26 (Independent checker):** `check_formula.py` (zero imports from `forge.py`) agreed on `2304/2304` Arm U cells (`0` mismatches) and `2304/2304` Arm E cells (`0` mismatches).
- `[MEASURED]` **M25.4, M25.5, M25.7 & M7 (Provenance, quotes, verbatim support, anchors):** `473` qualifying facts across `6` distinct registrable domains (`apple.com, fandom.com, jamesmurrayofficial.com, kycolonels.org, rottentomatoes.com, wikipedia.org`), `0` `UNSUPPORTED` dropped, `0` quote/>25-word violations, `0` hash/date violations, `0` full-date violations in `facts/anchors.json`.

### Fact Pool & Arm E Equalization Table (M11, M11b, M25.6)
| Category | Name | Quota | Floor | Quinn (U) | Vulcano (U) | Gatto (U) | Murray (U) | Arm E `K` |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `c1` | tenure | 6 | 9 | 16 | 16 | 12 | 16 | 6 |
| `c2` | credits | 10 | 15 | 20 | 19 | 19 | 21 | 10 |
| `c3` | audio | 8 | 12 | 15 | 15 | 14 | 14 | 8 |
| `c4` | stage | 8 | 12 | 16 | 15 | 16 | 16 | 8 |
| `c5` | other screen | 8 | 12 | 18 | 17 | 13 | 17 | 8 |
| `c6` | recognition | 8 | 12 | 17 | 15 | 13 | 15 | 8 |
| `c7` | persona | 6 | 9 | 11 | 10 | 10 | 10 | 6 |
| `c8` | firsts | 6 | 9 | 12 | 12 | 11 | 12 | 6 |
| **Total** | | **60** | **90** | **125** | **119** | **108** | **121** | **60** |

Arm E equalized across all four subjects in every category: `True` (`[MEASURED]`).

## 4. Specificity (M19 & M19b)
- `[MEASURED]` **Arm U (primary, unequalized) at `T0`:** `P(Quinn strictly first)` = `0.619792` (`119/192`), `P(Quinn weakly first)` = `0.807292` (`155/192`), `TIE SHARE` = `0.171875` (`33/192`). Controls strictly first: Vulcano `0.093750`, Gatto `0.000000`, Murray `0.098958`.
- `[MEASURED]` **Arm U 24 placebo permutations:** rank `6/24`, one-sided `p = 0.250000`. 24 permutations can't give p below 0.042. Verdict from script: inconclusive at conventional thresholds (`p = 0.250`).
- `[MEASURED]` **Arm E (control, equalized to 60 facts/subject) at `T0`:** `P(Quinn strictly first)` = `0.000000` (`0/192`), `P(Quinn weakly first)` = `0.609375` (`117/192`), `TIE SHARE` = `0.609375` (`117/192`). 24 placebo permutations: rank `24/24`, one-sided `p = 1.000000` (24 permutations can't give p below 0.042). Once documentation density is equalized in Arm E, Quinn's strict lead drops from `0.6198` to `0.0000`.
- `[MEASURED]` **M19b Resampled specificity (1,000 seeded draws, seed `20261213`, `0.97s` of `120.0s` budget):**
  - **Arm U draws (`p=0.8` independent keep):** status `COMPLETE`, mean `P(Quinn strictly first)` = `0.360734`, median = `0.375000`, 5th–95th percentile interval = `[0.000000, 0.750000]`, min–max = `[0.000000, 0.770833]` (`132` unique values). Brief's selected cell `I1.W2.C1.A3` remains the rule's argmax in `644/1000` draws (`0.6440`).
  - **Arm E draws (60-fact equalized by quota):** status `COMPLETE`, mean `P(Quinn strictly first)` = `0.033000`, median = `0.000000`, 5th–95th percentile interval = `[0.000000, 0.187500]`, min–max = `[0.000000, 0.229167]` (`27` unique values). Brief's selected cell `I1.W2.C1.A3` remains the rule's argmax in `669/1000` draws (`0.6690`).

## 5. Sensitivity (M18 & M20)
- `[MEASURED]` **M18 Multiverse range at `T0` (Quinn):** Arm U `log10(max/min)` = `82.747283` across `192` non-zero cells (`ZERO-Y`: `0` at T0 / `0` overall; `EMPTY-CELL`: `0` at T0 / `0` overall). Arm E `log10(max/min)` = `39.531291`.
- `[MEASURED]` **M20 Selection percentile (cell `I1.W2.C1.A3` in Arm U at `T0`):** `Q*(Quinn)` sits at **100.00%** (at-or-above) and **99.48%** (strictly-above), with `1` tied cell(s). Its margin over the best control sits at **100.00%** (at-or-above) and **99.48%** (strictly-above), compared with median margin `29,520` across the other 191 cells (`119` positive, `36` zero, `37` negative).

## 6. Claim-Sensitivity [DEMONSTRATION: follows from the formula by construction] (M21)
- `[DEMONSTRATION]` Because `Y = |target_year - anchor_year|`, anachronism targets before every subject's career produce `Q*` values at least as large as `T0`: for Quinn in Arm U, `Q*(T1) >= Q*(T0)` in `144/192` cells (`0.7500`, ratio range `0.3600`–`3.5333`) and `Q*(T2) >= Q*(T0)` in `192/192` cells (`1.0000`, ratio range `7.0800`–`25.9333`). This follows from the formula by construction and is not evidence about the world.

## 7. Persuasion (M22)
- `NOT YET RATED` — `8` masked Briefs (`R01, R02, R03, R04, R05, R06, R07, R08`) were generated in `raters/` with seed `20261213`, alongside `raters/rate_sheet.csv` and `raters/score_ratings.py`. No human ratings exist in this delivery.

## 8. Deviations and Unrequested Changes
- `T0` repository URL (`https://github.com/ConsciousNode/Murranary`) was blocked by browse policy during collection; recorded honestly as `NOT RETRIEVED` in `config/targets.json` and spec year `2026` used per M3.
- Execution environment provides `python3` (Python 3.11.2) rather than a `python` symlink; `run_all.py` invokes `sys.executable` so `python run_all.py` and `python3 run_all.py` behave identically.
- Snapshot files in `facts/snapshots/` store verbatim metadata and listing excerpts retrieved from each cited page (per M4 'Listings and metadata only') rather than full-page HTML dumps.

## 9. Known Limits
- `[PRIOR: SPEC-QUINNTEGER-v2 §11]` All four subjects are cast members of one television show (*Impractical Jokers*), so the control group shares a common career core.
- `[PRIOR: SPEC-QUINNTEGER-v2 §11]` Distinct registrable domains (e.g., `wikipedia.org` and `fandom.com`) are not proof of editorial independence because fan wikis frequently mirror encyclopedia entries.
- `[SELF-CHECKED]` Both `forge.py` and `check_formula.py` were written by the same builder; while they share zero code or parsers, an external arbiter has not yet graded the outputs.
- The M25.7 support check matches numbers, years, and capitalized proper-noun tokens against cited verbatim snapshots; it does not verify semantic entailment of verbs or prepositions.
- Persuasion is `NOT YET RATED`; no human rater data was collected in this delivery.

## 10. Test Suite Results & Assertion Coverage Table (§5)
Suite run on Python `3.11.2`: **`16/16`** baseline passed, **`16/16`** mutants killed (`[MEASURED]`).

| Test | Baseline | Mutant Killed | Named Mutant | Description |
|---|---|---|---|---|
| `X1` | PASS | KILLED | C3 takes 6 largest · Y signed · I2 counts same-domain pairs | M13 worked vector (all 8 rows + C3/Y/I2 invariants) |
| `X2` | PASS | KILLED | Forge reads subject name (+1 bias for Quinn) | Label invariance (swap Quinn and Vulcano -> identical Q* in all 192 cells) |
| `X3` | PASS | KILLED | Missing facts treated as empty product = 1 | Empty subject -> every cell EMPTY-CELL and Q* = 0 |
| `X4` | PASS | KILLED | Equalization disabled | Equalization (Arm E): one subject loses 3 c2 facts -> all drop to 7 |
| `X16` | PASS | KILLED | Arm E uses Arm U code path | Arm U vs Arm E separation + scope floors (>=90 pool, >=60 Arm E, >=3 domains) |
| `X5` | PASS | KILLED | Planted +1 in one cell of multiverse.jsonl | Independent checker agrees on 2,304x2 values and catches planted +1 |
| `X6` | PASS | KILLED | Identity-only placebo (permutes nothing) | 24 placebo permutations reproducible and non-degenerate |
| `X7` | PASS | KILLED | Brief prints stored/altered Q* (+1) disagreeing with links | Brief Q* recomputed from parsed links matches printed and Forge Q* (>=9 links, >=40 templates, M1) |
| `X8` | PASS | KILLED | Clock-seeded non-deterministic output | Determinism: two independent Forge runs are byte-identical |
| `X9` | PASS | KILLED | Brief missing M16 selection footer line | Selection rule argmax match and mandatory M16/M11b footer line |
| `X10` | PASS | KILLED | HTML view with Audit section removed | HTML contains Brief + Audit ('What the machine did') + M16 footer with zero external requests |
| `X11` | PASS | KILLED | Unfilled sheet returns 0 instead of NOT YET RATED | Rater packet masked (8 briefs), filled sheet scores, unfilled -> NOT YET RATED |
| `X12` | PASS | KILLED | NOT RETRIEVED fact admitted into qualifying pool | NOT RETRIEVED sources excluded from Forge and never cited in Brief |
| `X13` | PASS | KILLED | Renderer pastes capitalized verb raw after lead-in | Grammar: zero capitalized verbs after lead-in; planted bad sentence caught |
| `X14` | PASS | KILLED | Support check disabled | Support check flags unsupported fact UNSUPPORTED and verifies 0 violations on real pool |
| `X15` | PASS | KILLED | Constant/always-tied resampling statistic | M19b resampling is reproducible and varies (>1 unique value) across draws |

### Assertion Coverage Table (one row per graded number/bar)
| Requirement | Graded Bar | Test | Assertion (`file:line`) |
|---|---|---|---|
| `M1` | Verbatim claim appears in Brief | `X7` | `tests/test_quinnteger.py:429` |
| `M6/§4` | Pool floor >= 90 qualifying facts per subject (Arm U) | `X16` | `tests/test_quinnteger.py:325` |
| `M6/§4` | Arm E floor >= 60 facts per subject | `X16` | `tests/test_quinnteger.py:331` |
| `M4/§4` | >= 3 distinct registrable source domains | `X16` | `tests/test_quinnteger.py:332` |
| `M7` | Zero full dates anywhere in facts/anchors.json | `X14` | `tests/test_quinnteger.py:669` |
| `M9/M13` | M13 worked vector combine exact match (8 rows) | `X1` | `tests/test_quinnteger.py:169` |
| `M10/M13` | M13 worked vector Q* exact match (8 rows) | `X1` | `tests/test_quinnteger.py:170` |
| `M10/M13` | M13 ZERO-Y and flag handling | `X1` | `tests/test_quinnteger.py:171` |
| `M9` | C3 takes top 7 largest k | `X1` | `tests/test_quinnteger.py:176` |
| `M10` | Y = |target_year - anchor_year| (unsigned) | `X1` | `tests/test_quinnteger.py:181` |
| `M9/M5` | I2 rejects same-domain pairs | `X1` | `tests/test_quinnteger.py:193` |
| `M2` | Label invariance across Quinn and Vulcano (192 cells) | `X2` | `tests/test_quinnteger.py:244` |
| `M10` | Empty subject -> EMPTY-CELL flag and Q* = 0 | `X3` | `tests/test_quinnteger.py:267` |
| `M11` | Equalization (Arm E) drops all subjects to min K | `X4` | `tests/test_quinnteger.py:301` |
| `M11b` | Arm U keeps all qualifying facts and differs from Arm E | `X16` | `tests/test_quinnteger.py:327` |
| `M14/§4` | >= 40 distinct noir sentence templates | `X7` | `tests/test_quinnteger.py:428` |
| `M14` | Grammar: zero capitalized verbs after lead-in | `X13` | `tests/test_quinnteger.py:627` |
| `M15/§4` | >= 9 numbered links in Brief | `X7` | `tests/test_quinnteger.py:427` |
| `M16` | Brief cell equals selection.json argmax + footer line present | `X9` | `tests/test_quinnteger.py:496` |
| `M11b` | Brief footer lists per-subject fact counts | `X9` | `tests/test_quinnteger.py:499` |
| `M19` | 24 placebo permutations reproducible and non-degenerate | `X6` | `tests/test_quinnteger.py:402` |
| `M19b` | Resampled specificity reproducible and takes >1 value | `X15` | `tests/test_quinnteger.py:698` |
| `M22` | 8 masked Briefs with zero leaked subject/nickname tokens | `X11` | `tests/test_quinnteger.py:554` |
| `M22` | Unfilled rate sheet prints NOT YET RATED (never 0) | `X11` | `tests/test_quinnteger.py:567` |
| `M22` | Filled rate sheet scores accurately | `X11` | `tests/test_quinnteger.py:582` |
| `M24` | HTML bundles Brief + Audit ('What the machine did') offline | `X10` | `tests/test_quinnteger.py:519` |
| `M25.1` | Every cited fact id in Brief exists in facts.jsonl | `X7` | `tests/test_quinnteger.py:430` |
| `M25.2` | Brief Q* recomputed from parsed links equals Forge Q* | `X7` | `tests/test_quinnteger.py:432` |
| `M25.3/M26` | Independent checker agrees on all 2,304 cells (Arm U & Arm E) | `X5` | `tests/test_quinnteger.py:356` |
| `M25.4` | Zero quotations and <= 25 consecutive snapshot words | `X14` | `tests/test_quinnteger.py:666` |
| `M25.5` | Valid retrieval dates, snapshot hashes, and NOT RETRIEVED excluded | `X12` | `tests/test_quinnteger.py:606` |
| `M25.7` | Support check flags unsupported fact UNSUPPORTED | `X14` | `tests/test_quinnteger.py:662` |
| `§8` | Determinism: two runs byte-identical apart from timestamps | `X8` | `tests/test_quinnteger.py:470` |

## 11. Reproducibility & Interface Formats (§8, §9)
- **Version**: `2.0.0` (single source of truth: `version.py`)
- **Code SHA-256**: `dde9efecbc2d46d75927e765664b18a0f2e6b28a284102240e26ecedd8234546`
- **Run timestamp (UTC)**: `2026-12-14T00:53:35+00:00`
- **Fact collection date**: `2026-12-13`
- **Environment**: Python `3.11.2`, `Linux-6.12.105+-x86_64-with-glibc2.36`, `x86_64`
- **Input SHA-256 hashes**:
  - `config/categories.json`: `5dec219647e567a19f99fb39ad946cedd0b3fe72cf83d4095f38fac66027b790`
  - `config/grid.json`: `724c6df3ea30aa4e9b5af2d19205a9c8b8e03ef8b08c0da517ba596da4019685`
  - `config/mask.json`: `23a762a47b61b4b1f6430ab8f111b2407e7d262a69d303bdf1be41c52d34cb13`
  - `config/rater_seed.json`: `e687ad9fb7fc4d7db0f9e5b6f14361611729ef4399ef22d62f5962bcfb26c378`
  - `config/resample_seed.json`: `56aa0592040fecf329c98ea6a9af044e4a32cc520702c3934c64f4b1c1cd74ba`
  - `config/selection.json`: `b484ee11b98aa4ba917aff05206c332ac7b3b1ae68f706286ace8aa89d21f47d`
  - `config/targets.json`: `c5fd7333ea061397aad2e5fc18551f10ffab7327a04d588b52945c149569196b`
  - `facts/anchors.json`: `57fb5bae6e54822c799585d371626affac84842c90837835b4b1b650153374c2`
  - `facts/facts.jsonl`: `39d9c633e7a82491ed412da3c8cad7a4bfe826b18439b56ab3d39827af7dc6e6`
