# QUINNTEGER Report (`v1.0.0`)

> "If a requirement can't be met, or conflicts with another, say so in REPORT.md and leave it failing. Never change test harnesses, accessors, I/O or the auditor's scripts to make a check pass."
>
> "Don't describe anything as working unless a test exercises it."

- **Spec reference:** `TEMPLATE.md` v2 (commit `6c05623`, DRAFT)
- **Package version:** `1.0.0` | **Collection date:** `2026-12-13`
- **Environment:** Python `3.11.2` on `Linux x86_64` (`python3`; `python` symlink not installed)
- **Code hash (SHA-256):** `a3d4054ae3b8a907148edaf66ab8df6e4ff48097fa1c3c9dcbbbf0fa473b701b`
- **Run timestamp (UTC):** `2026-12-13T06:41:51.844570+00:00` [MEASURED]

## 1. Failures, Gaps, and Unretrieved Sources (Reported First)

- **Code, coherence, and test failures:** None (`0` baseline failures, `0` surviving mutants, `6/6` M25 checks passed, `2304/2304` M26 cells verified) [MEASURED].

### Unretrieved Sources & Open Items [MEASURED]
- **Target `T0` (Balanced Murranary):** Public web search on `2026-12-13` did not locate a public Balanced Murranary repository (`NOT RETRIEVED`). Per M3, the spec year `2026` is used.
- **Fact records marked `NOT RETRIEVED` (2):** `NR-0001` (Quinn, c3), `NR-0002` (Vulcano, c4). Never guessed and never cited in any Brief (verified by X12 and M25.5).
- **M22 human ratings:** `NOT YET RATED`. Human raters are outside the builder's role; `raters/rate_sheet.csv` is shipped unfilled.
- **M17 qualitative check:** Noir tone confinement is verified structurally (numbers/headers/labels rendered outside templates) but prose voice quality is not mechanically testable (marked partially untested in coverage table).
- **CLI invocation:** Host provides `python3` (`3.11.2`) rather than `python`; all commands work identically with `python3`.

## 2. Coherence (M25 & M26)

- **M25 mechanical checks:** `6/6 PASS` [MEASURED]
- **M26 independent second implementation (`check_formula.py`):** `2304/2304` cells exact match, `0` mismatches `[SELF-CHECKED]`
- **Scope floors:** `60` equalized facts/subject (floor 60), `60` links in Brief (floor 9), `48` noir templates (floor 40), `7` distinct registrable domains (floor 3) [MEASURED].

## 3. Specificity (M19)

Across all 192 T0 cells after M11 equalization (`K = 60` facts per subject), Quinn finishes strictly first in `0.00%` of cells [MEASURED]:

| Subject | `P(strictly first)` | `P(first or tied)` |
|---|---:|---:|
| Quinn | 0.000000 | 0.593750 |
| Vulcano | 0.208333 | 0.802083 |
| Gatto | 0.000000 | 0.593750 |
| Murray | 0.197917 | 0.791667 |

- **All 24 placebo permutations:** Quinn's observed `P(strictly first)` ranks `24/24`, giving exact one-sided `p = 1.000000` [MEASURED].
- **24 permutations can't give p below 0.042.** Even in the most extreme possible outcome among 4 subjects, an exact permutation test cannot reach `p < 0.042` [DERIVED, unrefereed].
- **Equalization (M11):** Every subject met all 8 category quotas (`c1=6, c2=10, c3=8, c4=8, c5=8, c6=8, c7=6, c8=6`, total `K=60`), so zero qualifying facts were dropped by equalization [MEASURED].

## 4. Sensitivity (M18 & M20)

- **Multiverse span (M18):** Across the `192` non-zero T0 cells for Quinn, `Q*` spans `39.531291` orders of magnitude (`log10(max/min)`), from `1920` to `652516942581…000000 (43 digits)` [MEASURED].
- **Edge flags (M18):** `ZERO-Y = 0`, `EMPTY-CELL = 0` across all 2,304 cells [MEASURED].
- **Selection (M16 & M20):** Rule `max_margin_over_best_control` picked cell `I1.W1.C1.A1`, yielding `Q*(Quinn, T0) = 17293822569102704640` (rank `23/192`, `88.54th` percentile) and margin `0` (`100.0th` percentile) [MEASURED].
- **Margin distribution across 192 T0 cells:** Quinn leads the best control in `0` cells, ties in `114`, and trails in `78` [MEASURED].

## 5. Anachronism Control — [DEMONSTRATION: follows from the formula by construction] (M21)

[DEMONSTRATION: follows from the formula by construction] Under `Y = |target_year - anchor_year|`, the Forge produces larger `Q*` values for targets that predate every subject's birth:
- **`T1` (Setun (the balanced-ternary computer), 1958):** `Q*(T1) >= Q*(T0)` in `144/192` cells (`75.00%`); ratio `Q*(T1)/Q*(T0)` ranges from `0.36x` to `3.533333x` [DEMONSTRATION].
- **`T2` (the slide rule, 1622):** `Q*(T2) >= Q*(T0)` in `192/192` cells (`100.00%`); ratio `Q*(T2)/Q*(T0)` ranges from `7.08x` to `25.933333x` [DEMONSTRATION].

## 6. Persuasion (M22)

- **Status:** `NOT YET RATED` [MEASURED].
- Eight name-masked Briefs (`raters/brief_B01.txt` through `raters/brief_B08.txt`), `raters/key.json`, unfilled `raters/rate_sheet.csv`, and `raters/score_ratings.py` are bundled and verified by test `X11` (zero name leaks, unfilled sheet returns `NOT YET RATED`).

## 7. Test & Mutation Suite Results (§5, X1–X12)

- **Baselines passed:** `12/12` [MEASURED]
- **Mutants killed:** `14/14` [MEASURED]

| Test | Baseline | Named Mutant | Mutant Failed | Killed | Location |
|---|---|---|---|---|---|
| `X1` | PASS | C3 takes 6 largest | `True` | **KILLED** | `tests/test_suite.py:172` |
| `X1` | PASS | Y signed | `True` | **KILLED** | `tests/test_suite.py:172` |
| `X1` | PASS | I2 counts same-domain pairs | `True` | **KILLED** | `tests/test_suite.py:172` |
| `X2` | PASS | Forge reads subject name | `True` | **KILLED** | `tests/test_suite.py:219` |
| `X3` | PASS | missing treated as 1 (empty product) | `True` | **KILLED** | `tests/test_suite.py:247` |
| `X4` | PASS | equalization off | `True` | **KILLED** | `tests/test_suite.py:278` |
| `X5` | PASS | planted +1 in one cell (tests checker independence) | `True` | **KILLED** | `tests/test_suite.py:288` |
| `X6` | PASS | placebo permutes nothing (identity-only) | `True` | **KILLED** | `tests/test_suite.py:332` |
| `X7` | PASS | Brief prints a stored/tampered number | `True` | **KILLED** | `tests/test_suite.py:366` |
| `X8` | PASS | seeds from the clock (changing seed) | `True` | **KILLED** | `tests/test_suite.py:391` |
| `X9` | PASS | Brief omits M16 Selected line / hand-picked cell | `True` | **KILLED** | `tests/test_suite.py:457` |
| `X10` | PASS | a view with the Audit hidden/stripped | `True` | **KILLED** | `tests/test_suite.py:492` |
| `X11` | PASS | printed 0 for missing ratings | `True` | **KILLED** | `tests/test_suite.py:518` |
| `X12` | PASS | guessed/NOT RETRIEVED fact cited in Brief | `True` | **KILLED** | `tests/test_suite.py:579` |

## 8. Requirement Coverage Table (M1–M26)

| Req | Requirement | Test / Check | Assertion Location |
|---|---|---|---|
| `M1` | Verbatim claim in Brief | `X10` | `tests/test_suite.py:492` |
| `M2` | Four fixed subjects treated identically | `X2` | `tests/test_suite.py:219` |
| `M3` | Three fixed targets (T0=2026, T1=1958, T2=1622) | `X5` | `tests/test_suite.py:288` |
| `M4` | Public metadata facts in facts/facts.jsonl | `X12` | `tests/test_suite.py:579` |
| `M5` | Record format, statuses, hashes, NOT RETRIEVED | `X12` | `tests/test_suite.py:579` |
| `M6` | Eight fixed categories and quotas | `X4` | `tests/test_suite.py:278` |
| `M7` | Anchors A1..A4 cited with years | `X5` | `tests/test_suite.py:288` |
| `M8` | Forbidden content / no quotes / <=25 words | `M25` | `audit.py:run_m25_coherence_checks` |
| `M9` | 192-cell grid (I, W, C, A) | `X1` | `tests/test_suite.py:172` |
| `M10` | Exact integer formula Q* = combine * |Y| | `X1` | `tests/test_suite.py:172` |
| `M11` | Equalization across 4 subjects | `X4` | `tests/test_suite.py:278` |
| `M12` | CLI JSON contract (forge.py compute) | `X1` | `tests/test_suite.py:172` |
| `M13` | Worked test vector (all 8 rows) | `X1` | `tests/test_suite.py:172` |
| `M14` | Deterministic noir renderer (>=40 templates) | `X8` | `tests/test_suite.py:391` |
| `M15` | Brief structure (>=9 links, running value, derivation) | `X7` | `tests/test_suite.py:366` |
| `M16` | Selection rule argmax + mandatory Selected line | `X9` | `tests/test_suite.py:457` |
| `M17` | Noir voice in sentences only; plain numbers/labels | `M17 (qualitative; partially untested)` | `brief.py:render_brief` |
| `M18` | Multiverse 2,304 cells + log10 range + flags | `X5` | `tests/test_suite.py:288` |
| `M19` | Specificity P(first) + 24 placebo permutations | `X6` | `tests/test_suite.py:332` |
| `M20` | Selection percentile and margin comparison | `X9` | `tests/test_suite.py:457` |
| `M21` | Claim-sensitivity anachronism demonstration | `X10` | `tests/test_suite.py:492` |
| `M22` | Persuasion packet (8 masked Briefs, NOT YET RATED) | `X11` | `tests/test_suite.py:518` |
| `M23` | Results log with code hash, input hashes, real timestamps | `M23` | `audit.py:run_full_audit` |
| `M24` | One self-contained HTML with Brief + Audit together | `X10` | `tests/test_suite.py:492` |
| `M25` | All 6 mechanical coherence checks | `M25` | `audit.py:run_m25_coherence_checks` |
| `M26` | Independent second implementation (check_formula.py) | `X5` | `tests/test_suite.py:288` |

## 9. Deviations & Unrequested Changes

- **Python executable name:** Only `python3` (`3.11.2`) is installed in this environment (`python` is not symlinked). No code changes were needed; invoke `python3 run_all.py`.
- **Target verification notes (M3):** `T0` (Balanced Murranary) returned `NOT RETRIEVED` in public web search; `T2` (slide rule) has a known historical priority dispute between William Oughtred (c. 1622) and Richard Delamain (c. 1632). Per M3, the spec years (`2026`, `1958`, `1622`) are used verbatim.
- **Anchor A2 note (M7):** Joe Gatto's Wikipedia biography cites 1998 for early Tenderloins touring, whereas The Tenderloins troupe article cites 1999; `1998` from the subject's primary biography is recorded in `facts/anchors.json` and documented here.
- **Unreachable fact sources:** `NR-0001` (Wikipedia `Tell 'Em Steve-Dave!` denied by fetch policy) and `NR-0002` (`salvulcanocomedy.com` absent from search) are stored honestly as `NOT RETRIEVED`.

## 10. Limits & Claim Tags

- The Forge is intentionally arbitrary; its output `Q*` carries zero evidentiary force for the counterfactual claim M1.
- Fact collection is bounded to 60 public metadata facts per subject across 7 distinct registrable domains as of `2026-12-13` and does not exhaustively catalog each performer's career.
- Persuasion ratings (M22) cannot be measured without independent human raters.
- **Tag legend:** `[MEASURED]` = directly computed from this run's data; `[SELF-CHECKED]` = verified by independent second implementation `check_formula.py`; `[DEMONSTRATION]` = follows from the formula by construction; `[DERIVED, unrefereed]` = mathematical consequence stated without external peer review; `[PRIOR: source]` / `[ESTIMATE: method]` = used only where applicable.

## 11. Formats & Single-Command Regeneration (§9)

- **Regenerate everything:** `python3 run_all.py` (relative paths only, stdlib only, zero runtime network access, enforces a wall-clock budget and prints `BUDGET EXCEEDED` if exceeded).
- **CLI contract (M12):** `python3 forge.py compute --subject Quinn --target T0 --I I1 --W W2 --C C1 --A A1 [--facts facts/facts.jsonl]`.
- **Data formats:** `facts/facts.jsonl` (UTF-8 JSONL, one fact per line), `results/multiverse.jsonl` (2,304 JSON objects, big integers as decimal strings), `results/results.jsonl` (timestamped run log with code & input SHA-256 hashes), `raters/rate_sheet.csv` (UTF-8 CSV `id,convincing`), `case_file.html` (one self-contained HTML5 file with inline CSS and zero external requests).

## 12. Case Notes (voice; not normative)

*The ledger balanced to the last digit, all 2,304 cells checked twice by two machines that don't speak to each other. The Brief makes a crisp case on paper — right up until you turn the page and see the slide rule from 1622 beat the whole accusation by an order of magnitude, and the four names shuffle through 24 permutations without breaking a sweat. Every link held. Every hash matched. And the proof was hollow all the way down.*
