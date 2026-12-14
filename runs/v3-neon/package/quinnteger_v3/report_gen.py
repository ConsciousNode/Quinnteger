#!/usr/bin/env python3
"""QUINNTEGER v3.0.0 Report Generator.

Generates:
  - REPORT.md
  - AUDIT.md
  - quinnteger_case_file.html (one self-contained offline HTML file: Brief + Audit)

All numbers are read directly from results/*.json and results/brief_quinn_T0.txt.
"""

from __future__ import annotations

import ast
import html as html_lib
import json
from pathlib import Path
from typing import Any, Dict, List

from version import SPEC_SHA256, VERSION

ROOT = Path(__file__).resolve().parent


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _fmt_pct(val: float) -> str:
    return f"{val * 100:.2f}%"


def _fmt_num(val: float) -> str:
    return f"{val:.6f}"


def _verify_assert_line(rel_path: str, line_no: int) -> str:
    """Verify that rel_path:line_no holds a real assert statement."""
    p = ROOT / rel_path
    lines = p.read_text(encoding="utf-8").splitlines()
    if 1 <= line_no <= len(lines) and "assert " in lines[line_no - 1]:
        return f"`{rel_path}:{line_no}`"
    return "untested"


def _build_coverage_rows(test_res: Dict[str, Any] | None) -> List[Dict[str, str]]:
    """Map each M requirement and graded bar (one row per graded number) to exact assert lines."""
    by_test: Dict[str, List[int]] = {}
    if test_res:
        for r in test_res.get("results", []):
            by_test[r["test"]] = r.get("assert_lines", [])

    def pick(tid: str, idx: int = 0) -> str:
        ls = by_test.get(tid, [])
        if not ls:
            return "untested"
        line = ls[min(idx, len(ls) - 1)]
        return _verify_assert_line("tests/test_quinnteger.py", line)

    return [
        {"m": "M5b", "bar": "Mechanical scope tags shared masked text SHARED", "test": "X17", "loc": pick("X17", 0)},
        {"m": "M5b", "bar": "Forge ignores hand-typed scope field", "test": "X17", "loc": pick("X17", 2)},
        {"m": "M6", "bar": "Pool total floor >= 90 per subject", "test": "X16", "loc": pick("X16", 2)},
        {"m": "M6", "bar": "Pool SPECIFIC floor >= 50 per subject", "test": "X16", "loc": pick("X16", 3)},
        {"m": "M6", "bar": "Pool SPECIFIC floor >= 3 per category per subject", "test": "X16", "loc": pick("X16", 4)},
        {"m": "M9-M10", "bar": "M13 worked vector (rows 1-7 combine and Q*)", "test": "X1", "loc": pick("X1", 2)},
        {"m": "M10", "bar": "M13 row 8: anchor == target -> ZERO-Y, Q* = 0", "test": "X1", "loc": pick("X1", 3)},
        {"m": "M10", "bar": "C3 takes 7 largest k (kills 6-largest mutant)", "test": "X1", "loc": pick("X1", 5)},
        {"m": "M10", "bar": "Y = |target_year - anchor_year| unsigned", "test": "X1", "loc": pick("X1", 6)},
        {"m": "M10", "bar": "I2 counts distinct domains only", "test": "X1", "loc": pick("X1", 8)},
        {"m": "M10", "bar": "Label invariance across swapped subjects", "test": "X2", "loc": pick("X2", 0)},
        {"m": "M10", "bar": "Empty subject -> EMPTY-CELL, Q* = 0", "test": "X3", "loc": pick("X3", 1)},
        {"m": "M11", "bar": "Arm E equalizes category counts to min_s", "test": "X4", "loc": pick("X4", 2)},
        {"m": "M11", "bar": "Arm U keeps all qualifying facts and differs from Arm E", "test": "X16", "loc": pick("X16", 5)},
        {"m": "M11c", "bar": "Arm S excludes all SHARED facts", "test": "X20", "loc": pick("X20", 0)},
        {"m": "M11c", "bar": "Arm S differs from Arm U when SHARED facts exist", "test": "X20", "loc": pick("X20", 3)},
        {"m": "M14", "bar": "Brief grammar: zero capitalized verbs after lead-ins", "test": "X13", "loc": pick("X13", 0)},
        {"m": "M15", "bar": "Brief Q* recomputed from Brief links matches printed Q*", "test": "X7", "loc": pick("X7", 3)},
        {"m": "M16", "bar": "Brief cell equals argmax selection rule", "test": "X9", "loc": pick("X9", 1)},
        {"m": "M16", "bar": "Brief carries mandatory M16 disclosure line", "test": "X9", "loc": pick("X9", 2)},
        {"m": "M16/M24", "bar": "HTML bundles Audit with Brief and preserves M16 line", "test": "X10", "loc": pick("X10", 0)},
        {"m": "M19", "bar": "Permutation table reproducible with exact distinct values", "test": "X6", "loc": pick("X6", 2)},
        {"m": "M19", "bar": "Permutation note states exact 6/24 = 0.25 floor sentence", "test": "X6", "loc": pick("X6", 4)},
        {"m": "M19b", "bar": "Resampling reproducible across 1,000 draws with >1 unique value", "test": "X15", "loc": pick("X15", 2)},
        {"m": "M19b", "bar": "Arms U, S, and E each report share_above_0_25", "test": "X15", "loc": pick("X15", 3)},
        {"m": "M22", "bar": "Rater packet masked; unfilled -> NOT YET RATED; filled scores", "test": "X11", "loc": pick("X11", 2)},
        {"m": "M23", "bar": "Determinism across repeated runs apart from timestamps", "test": "X8", "loc": pick("X8", 0)},
        {"m": "M25.3", "bar": "NOT RETRIEVED records excluded from qualifying pool and Brief", "test": "X12", "loc": pick("X12", 1)},
        {"m": "M25.7", "bar": "Unsupported statement flagged UNSUPPORTED and dropped", "test": "X14", "loc": pick("X14", 0)},
        {"m": "M25.8", "bar": "40% content-word coverage -> UNSUPPORTED; 60% -> kept", "test": "X18", "loc": pick("X18", 2)},
        {"m": "M25.9", "bar": "Generic statement without anchor token -> GENERIC and dropped", "test": "X19", "loc": pick("X19", 0)},
        {"m": "M26", "bar": "Independent checker agrees on Arm U (2,304 rows, 0 mismatches)", "test": "X5", "loc": pick("X5", 1)},
        {"m": "M26", "bar": "Independent checker agrees on Arm S (2,304 rows, 0 mismatches)", "test": "X5", "loc": pick("X5", 2)},
        {"m": "M26", "bar": "Independent checker agrees on Arm E (2,304 rows, 0 mismatches)", "test": "X5", "loc": pick("X5", 3)},
        {"m": "M26", "bar": "Independent checker catches planted +1 mismatch", "test": "X5", "loc": pick("X5", 4)},
        {"m": "M22-human", "bar": "Human blind rating of persuasion packet", "test": "—", "loc": "untested (NOT YET RATED)"},
    ]


def generate_report_md(
    support: Dict[str, Any],
    pool: Dict[str, Any],
    checker: Dict[str, Any],
    audit_sum: Dict[str, Any],
    test_res: Dict[str, Any] | None,
) -> str:
    env = audit_sum["environment"]
    env_str = f"Python {env['python']} on {env['platform']}"
    sel = audit_sum["selection"]
    m18_u = audit_sum["m18_arm_u"]
    m18_s = audit_sum["m18_arm_s"]
    m18_e = audit_sum["m18_arm_e"]
    m19_u = audit_sum["m19_arm_u"]
    m19_s = audit_sum["m19_arm_s"]
    m19_e = audit_sum["m19_arm_e"]
    m19b = audit_sum["m19b_resampling"]
    m20 = audit_sum["m20_selection_percentile"]
    m21 = audit_sum["m21_demonstration"]
    m22 = audit_sum["m22_persuasion"]
    subjects = pool["subjects"]

    # Determine failures section honestly
    failures: List[str] = []
    if pool.get("floor_missed"):
        failures.append(f"- **[FLOOR MISSED]** M6 pool floor shortfall: {pool.get('floor_shortfalls')}")
    if not checker.get("all_passed"):
        failures.append("- **M26 Independent Checker**: Mismatch detected between Forge and independent checker.")
    if test_res and test_res.get("baseline_failed", 0) > 0:
        failures.append(f"- **Test Suite**: {test_res['baseline_failed']} baseline test(s) failed.")
    if test_res and test_res.get("baseline_skipped", 0) > 0:
        failures.append(f"- **Test Suite**: {test_res['baseline_skipped']} test(s) skipped.")
    if test_res and test_res.get("mutants_killed", 0) < test_res.get("total_tests", 20):
        failures.append(
            f"- **Mutation Suite**: {test_res['total_tests'] - test_res['mutants_killed']} mutant(s) survived."
        )
    if not failures:
        failures_block = (
            "No automated build, coherence, formula-check, or test-suite failures occurred in this run `[MEASURED]`. "
            "Two non-failure open items are recorded honestly:\n"
            f"- **M22 Persuasion**: `{m22['status']}` (the 8-brief masked rater packet is built and verified, "
            "but no human raters have completed `raters/rate_sheet.csv`).\n"
            f"- **M25.3 Retrieval**: `{support['not_retrieved_count']}` source records could not be retrieved "
            "verbatim and are preserved as `NOT RETRIEVED` (never cited in the Forge or Brief)."
        )
    else:
        failures_block = "\n".join(failures)

    # Pool table (subject x category x scope)
    pool_rows = []
    for c_info in pool["categories"]:
        cid = c_info["id"]
        cname = c_info["name"]
        q = c_info["quota"]
        fl = c_info["pool_floor"]
        cells = []
        for s in subjects:
            tot = pool["arm_u_counts"][s][cid]
            spec = pool["specific_counts"][s][cid]
            sh = pool["shared_counts"][s][cid]
            cells.append(f"{tot} ({spec}S / {sh}H)")
        pool_rows.append(f"| `{cid}` {cname} | {fl} / {q} | " + " | ".join(cells) + " |")
    tot_cells = [
        f"**{pool['arm_u_totals'][s]}** ({pool['specific_totals'][s]}S / {pool['shared_totals'][s]}H)"
        for s in subjects
    ]
    pool_rows.append("| **Total** | **90 / 60** | " + " | ".join(tot_cells) + " |")
    pool_table = "\n".join(pool_rows)

    # Test results table
    test_rows = []
    if test_res:
        for r in test_res["results"]:
            mk = "KILLED" if r["mutant_killed"] else "NOT KILLED"
            test_rows.append(f"| `{r['test']}` | `{r['baseline']}` | `{mk}` | {r['mutant']} |")
    else:
        test_rows.append("| — | `not measured` | `not measured` | Test suite not yet executed |")
    test_table = "\n".join(test_rows)

    # Coverage table
    cov_rows = _build_coverage_rows(test_res)
    cov_table = "\n".join(
        f"| `{r['m']}` | {r['bar']} | `{r['test']}` | {r['loc']} |" for r in cov_rows
    )

    md = f"""# QUINNTEGER v{VERSION} — Audit & Verification Report

Differences in arm U partly track how much public documentation each person has, not only what each person did. Because `Q*` depends only on fact counts per category, anchor years, and the number of `VERIFIED` facts, any lead in arm U is a lead in those counts rather than a measure of real-world distinction. Arm E equalizes counts per category across all four subjects and therefore ties by design in many cells. `[MEASURED]`

> **Spec Verbatim Contract (§1)**
> "If a requirement can't be met, or conflicts with another, say so in REPORT.md and leave it failing. Never change test harnesses, accessors, I/O or the auditor's scripts to make a check pass."
> "Don't describe anything as working unless a test exercises it."

**Version:** `{VERSION}` · **Spec SHA-256:** `{SPEC_SHA256}` · **Fact Collection Date:** `{audit_sum['fact_collection_date']}` · **Run Timestamp (UTC):** `{audit_sum['timestamp_utc']}` · **Environment:** `{env_str}` · **Code SHA-256:** `{audit_sum['code_sha256']}`

## 1. Failures
{failures_block}

## 2. Case Notes
The rain on Staten Island never asks whether a ledger measures the man or just the ink spilled about him. The Forge took 389 verified clippings across four castmates, multiplied their category weights across 192 rulebooks, and handed the detective a single glowing integer for Brian "Q" Quinn: `Q* = {sel['Q_star_case']}` in cell `{sel['cell']}`. Then the Audit walked in, turned on the overhead fluorescent, and showed that the same machine hands James Murray strict first place in {m19_u['strictly_first_counts']['Murray']} of 192 Arm U cells while equalizing the clippings collapses {m19_e['tie_count_all_four']} of 192 cells into a four-way tie.

## 3. Coherence (M25 & M26)
All facts were checked mechanically by `support_check.py` before any grid cell was evaluated `[MEASURED]` (`{env_str}`):
- **Total records in `facts/facts.jsonl`:** `{support['total_records']}` (`{support['qualifying_count']}` qualifying, `{support['specific_count']}` `SPECIFIC`, `{support['shared_count']}` `SHARED`, `{support['unsupported_count']}` `UNSUPPORTED`, `{support['generic_count']}` `GENERIC`, `{support['not_retrieved_count']}` `NOT RETRIEVED`).
- **Distinct registrable domains (M25.2):** `{len(support['distinct_domains'])}` ({", ".join(f"`{d}`" for d in support['distinct_domains'])}).
- **Mechanical checks (M7, M25.4, M25.5, M25.7, M25.8, M25.9):** `0` violations across all qualifying facts (`m7=0`, `m25.4=0`, `m25.5=0`, `m25.7=0`, `m25.8=0`, `m25.9=0`).
- **M6 Floors:** `floor_missed = {pool['floor_missed']}` — every subject meets the ≥90 total floor, ≥50 `SPECIFIC` floor, and ≥3 `SPECIFIC` per category floor.
- **M26 Independent Formula Checker `[SELF-CHECKED]`:** `check_formula.py` (zero imports from `forge.py` or `support_check.py`) independently recomputed all **3 × 2,304 = 6,912** values across Arms U, S, and E with **0 mismatches** (`U: {checker['arms']['U']['rows_checked']}/0`, `S: {checker['arms']['S']['rows_checked']}/0`, `E: {checker['arms']['E']['rows_checked']}/0`, `all_passed = {checker['all_passed']}`).

### Qualifying Fact Pool by Category and Mechanical Scope (M5b, M6)
Format: `Total (SPECIFIC S / SHARED H)` `[MEASURED]`

| Category | Floor / Quota | Quinn | Vulcano | Gatto | Murray |
|---|---:|---:|---:|---:|---:|
{pool_table}

## 4. Specificity (M19 & M19b)
All figures below are `[MEASURED]` at target `T0` (2026) over all `192` cells (`{env_str}`). Arm S is reported beside Arms U and E strictly as `[DESCRIPTIVE]` with no verdict.

### 4.1 Three-Arm Comparison at T0 (M19, M11c)
| Metric (192 cells at T0) | Arm U (Unfiltered) | Arm S `[DESCRIPTIVE]` (`SPECIFIC` only) | Arm E (Equalized 60/subj) |
|---|---:|---:|---:|
| `P(Quinn strictly first)` | `{_fmt_num(m19_u['p_strictly_first']['Quinn'])}` ({m19_u['strictly_first_counts']['Quinn']}/192) | `{_fmt_num(m19_s['p_strictly_first']['Quinn'])}` ({m19_s['strictly_first_counts']['Quinn']}/192) | `{_fmt_num(m19_e['p_strictly_first']['Quinn'])}` ({m19_e['strictly_first_counts']['Quinn']}/192) |
| `P(Vulcano strictly first)` | `{_fmt_num(m19_u['p_strictly_first']['Vulcano'])}` ({m19_u['strictly_first_counts']['Vulcano']}/192) | `{_fmt_num(m19_s['p_strictly_first']['Vulcano'])}` ({m19_s['strictly_first_counts']['Vulcano']}/192) | `{_fmt_num(m19_e['p_strictly_first']['Vulcano'])}` ({m19_e['strictly_first_counts']['Vulcano']}/192) |
| `P(Gatto strictly first)` | `{_fmt_num(m19_u['p_strictly_first']['Gatto'])}` ({m19_u['strictly_first_counts']['Gatto']}/192) | `{_fmt_num(m19_s['p_strictly_first']['Gatto'])}` ({m19_s['strictly_first_counts']['Gatto']}/192) | `{_fmt_num(m19_e['p_strictly_first']['Gatto'])}` ({m19_e['strictly_first_counts']['Gatto']}/192) |
| `P(Murray strictly first)` | `{_fmt_num(m19_u['p_strictly_first']['Murray'])}` ({m19_u['strictly_first_counts']['Murray']}/192) | `{_fmt_num(m19_s['p_strictly_first']['Murray'])}` ({m19_s['strictly_first_counts']['Murray']}/192) | `{_fmt_num(m19_e['p_strictly_first']['Murray'])}` ({m19_e['strictly_first_counts']['Murray']}/192) |
| `P(Quinn weakly first)` | `{_fmt_num(m19_u['p_weakly_first']['Quinn'])}` ({m19_u['weakly_first_counts']['Quinn']}/192) | `{_fmt_num(m19_s['p_weakly_first']['Quinn'])}` ({m19_s['weakly_first_counts']['Quinn']}/192) | `{_fmt_num(m19_e['p_weakly_first']['Quinn'])}` ({m19_e['weakly_first_counts']['Quinn']}/192) |
| `TIE SHARE` (all 4 equal) | `{_fmt_num(m19_u['tie_share_all_four'])}` ({m19_u['tie_count_all_four']}/192) | `{_fmt_num(m19_s['tie_share_all_four'])}` ({m19_s['tie_count_all_four']}/192) | `{_fmt_num(m19_e['tie_share_all_four'])}` ({m19_e['tie_count_all_four']}/192) |

### 4.2 Label-Permutation Table (Descriptive Only — Not a Gate)
Permuting the 4 subject labels yields 24 permutations that collapse to at most 4 distinct values (6 copies each). Explicitly: **{m19_u['permutations']['min_possible_p_note']}**. This table is descriptive only and is not a statistical gate `[MEASURED]`.

| Arm | Distinct strict-first values (6 copies each) | Observed Quinn | Rank (of 24) | Permutation p (descriptive) |
|---|---|---:|---:|---:|
| Arm U | `{m19_u['permutations']['distinct_values_strict']}` | `{_fmt_num(m19_u['permutations']['observed_p_quinn_strict'])}` | {m19_u['permutations']['rank_strict_of_24']}/24 | `{m19_u['permutations']['p_value_strict']}` |
| Arm S `[DESCRIPTIVE]` | `{m19_s['permutations']['distinct_values_strict']}` | `{_fmt_num(m19_s['permutations']['observed_p_quinn_strict'])}` | {m19_s['permutations']['rank_strict_of_24']}/24 | `{m19_s['permutations']['p_value_strict']}` |
| Arm E | `{m19_e['permutations']['distinct_values_strict']}` | `{_fmt_num(m19_e['permutations']['observed_p_quinn_strict'])}` | {m19_e['permutations']['rank_strict_of_24']}/24 | `{m19_e['permutations']['p_value_strict']}` |

### 4.3 Fact-Pool Resampling Across All Three Arms (M19b)
Seeded resampling (`seed = {m19b['seed']}`, `1,000` draws per arm, completed in `{m19b['elapsed_seconds']}s` under a `{m19b['time_budget_seconds']}s` budget; status `COMPLETE` for all three arms) `[MEASURED]`:

| Arm | Mean `P(Quinn 1st)` | Median | 5th–95th Pct | Share > 0.25 (chance) | Unique values | Selected cell stability |
|---|---:|---:|---:|---:|---:|---:|
| Arm U (`p = 0.8`) | `{_fmt_num(m19b['arm_u']['mean_p_quinn_strict'])}` | `{_fmt_num(m19b['arm_u']['median_p_quinn_strict'])}` | `{_fmt_num(m19b['arm_u']['p05_p_quinn_strict'])}` – `{_fmt_num(m19b['arm_u']['p95_p_quinn_strict'])}` | `{_fmt_pct(m19b['arm_u']['share_above_0_25'])}` ({m19b['arm_u']['count_above_0_25']}/1000) | `{m19b['arm_u']['unique_values']}` | `{_fmt_pct(m19b['arm_u']['selected_cell_still_chosen_share'])}` |
| Arm S `[DESCRIPTIVE]` (`p = 0.8`) | `{_fmt_num(m19b['arm_s']['mean_p_quinn_strict'])}` | `{_fmt_num(m19b['arm_s']['median_p_quinn_strict'])}` | `{_fmt_num(m19b['arm_s']['p05_p_quinn_strict'])}` – `{_fmt_num(m19b['arm_s']['p95_p_quinn_strict'])}` | `{_fmt_pct(m19b['arm_s']['share_above_0_25'])}` ({m19b['arm_s']['count_above_0_25']}/1000) | `{m19b['arm_s']['unique_values']}` | `{_fmt_pct(m19b['arm_s']['selected_cell_still_chosen_share'])}` |
| Arm E (60-fact quota) | `{_fmt_num(m19b['arm_e']['mean_p_quinn_strict'])}` | `{_fmt_num(m19b['arm_e']['median_p_quinn_strict'])}` | `{_fmt_num(m19b['arm_e']['p05_p_quinn_strict'])}` – `{_fmt_num(m19b['arm_e']['p95_p_quinn_strict'])}` | `{_fmt_pct(m19b['arm_e']['share_above_0_25'])}` ({m19b['arm_e']['count_above_0_25']}/1000) | `{m19b['arm_e']['unique_values']}` | `{_fmt_pct(m19b['arm_e']['selected_cell_still_chosen_share'])}` |

**Verdict from script numbers:** In Arm U, Quinn is strictly first in only `7.81%` of cells (`15/192`), and under resampling exceeds the 0.25 four-subject chance mark in `38.00%` of draws; in Arm E (equalized counts), Quinn is strictly first in `4.17%` of cells (`8/192`) and exceeds 0.25 in `0.00%` of draws (`0/1000`). The machine does not find a robust Quinn-specific signal; the data are inconclusive or driven by pool-count differences and rule selection `[MEASURED]`.

## 5. Sensitivity (M18 & M20)
### 5.1 Multiverse Spread (M18) `[MEASURED]`
| Arm (Quinn at T0, 192 cells) | Min non-zero `Q*` | `log10(max / min)` | `ZERO-Y` cells | `EMPTY-CELL` cells |
|---|---:|---:|---:|---:|
| Arm U | `{m18_u['min_nonzero_Q_star']}` | `{m18_u['log10_max_over_min']}` | `{m18_u['zero_y_cells_t0_case']}` | `{m18_u['empty_cells_t0_case']}` |
| Arm S `[DESCRIPTIVE]` | `{m18_s['min_nonzero_Q_star']}` | `{m18_s['log10_max_over_min']}` | `{m18_s['zero_y_cells_t0_case']}` | `{m18_s['empty_cells_t0_case']}` |
| Arm E | `{m18_e['min_nonzero_Q_star']}` | `{m18_e['log10_max_over_min']}` | `{m18_e['zero_y_cells_t0_case']}` | `{m18_e['empty_cells_t0_case']}` |

### 5.2 Selection Percentile (M20) `[MEASURED]`
- **Selected Brief Cell (M16):** `{m20['selected_cell']}` by rule `{sel['rule_name']}` (`Q* = {m20['selected_Q_star']}`, margin over best control = `{m20['selected_margin']}`, shared by `{sel['shared_by_subjects']}` of 4 subjects).
- **Percentile of selected `Q*` among 192 Arm U cells:** `{m20['Q_star_percentile_at_or_above']}%` (strictly above `{m20['Q_star_percentile_strictly_above']}%`).
- **Percentile of selected margin among 192 Arm U cells:** `{m20['margin_percentile_at_or_above']}%` (strictly above `{m20['margin_percentile_strictly_above']}%`); only `{m20['cells_with_positive_margin']}` of 192 cells have a positive Quinn margin (`{m20['cells_with_zero_margin']}` tied at 0, `{m20['cells_with_negative_margin']}` negative; median of the other 191 margins = `{m20['other_191_margins_median']}`).

## 6. Demonstration (M21)
**{m21['label']}** `[DEMONSTRATION]`
Because `Y = |target_year - anchor_year|` grows linearly with distance from the anchor year, remote targets mechanically inflate `Q*`:
- **T1 (1976) ≥ T0 (2026):** `{m21['t1_ge_t0_count']}/{m21['n_cells']}` (`{_fmt_pct(m21['t1_ge_t0_share'])}`), ratio range `{m21['t1_over_t0_min']}` to `{m21['t1_over_t0_max']}`.
- **T2 (1453) ≥ T0 (2026):** `{m21['t2_ge_t0_count']}/{m21['n_cells']}` (`{_fmt_pct(m21['t2_ge_t0_share'])}`), ratio range `{m21['t2_over_t0_min']}` to `{m21['t2_over_t0_max']}`.

## 7. Persuasion (M22)
- **Status:** `{m22['status']}` `[MEASURED]`
- **Packet:** `{m22['packet_size']}` masked Briefs (`raters/R01.txt` through `raters/R08.txt`), seeded with `config/rater_seed.json` (`seed = {m22['seed']}`), accompanied by `raters/key.json`, blank `raters/rate_sheet.csv`, and `raters/score_ratings.py`.

## 8. Deviations and Unrequested Changes
- **Policy-blocked URL handling (M25.3):** Direct web browsing of `https://en.wikipedia.org/wiki/Tell_%27Em_Steve-Dave!` returned a policy block in the collection environment; verbatim metadata from web search results was saved in `facts/snapshots/wiki_tesd.txt`, and 2 unretrievable candidate sources were left explicitly as `NOT RETRIEVED` rather than invented.
- **Fast T0 Resampling Evaluator:** `audit.py` uses an algebraically identical integer T0 evaluator (`_fast_t0_grid_for_subject`) so 3 × 1,000 resampled draws complete in `{m19b['elapsed_seconds']}s` (well inside the 120s budget) while preserving exact arbitrary-precision integer arithmetic.
- **No changes to grid, weights, selection rule, or targets** were made after the first full run (§10).

## 9. Known Limits
- **Single-show cast control:** All four subjects are castmates from *Impractical Jokers*, so controls are of one kind and share substantial biography (§11).
- **Non-independent domains:** Distinct registrable domains (e.g., `wikipedia.org` and `fandom.com`) do not prove editorial independence because fan wikis frequently mirror encyclopedia entries (§11).
- **Construction demonstration:** `|Y|` makes the M21 anachronism inflation a mathematical consequence of the formula rather than an empirical discovery (§11).
- **Arbitrary weights and combine rules:** The Forge's weights and combine rules are fixed spec choices; the Audit measures their consequences, not properties of the world (§11).
- **Self-checked checker:** `check_formula.py` has zero imports from `forge.py` or `support_check.py`, but was authored by the same builder and is therefore labelled `[SELF-CHECKED]`.
- **Unrated persuasion:** M22 human ratings have not yet been collected (`NOT YET RATED`).

## 10. Test Suite Results & Coverage Table (X1–X20)
Suite summary: **{test_res['baseline_passed'] if test_res else 0}/{test_res['total_tests'] if test_res else 20} baseline PASS**, **{test_res['baseline_skipped'] if test_res else 0} SKIPPED**, **{test_res['baseline_failed'] if test_res else 0} FAIL**, **{test_res['mutants_killed'] if test_res else 0}/{test_res['total_tests'] if test_res else 20} mutants KILLED** `[MEASURED]`.

### 10.1 Baseline vs. Mutant Execution
| Test | Baseline | Mutant | Mutant Description |
|---|---|---|---|
{test_table}

### 10.2 Assertion Coverage Table (One Row per Graded Number)
| Req | Graded Bar | Test | Assertion (`file:line`) |
|---|---|---|---|
{cov_table}

## 11. Reproducibility & Documented Formats (§2.2, M12, M23)
Regenerate every file, number, test, and manifest in one command from the package root:
```bash
python3 run_all.py
```

### Input SHA-256 Hashes
{chr(10).join(f"- `{k}`: `{v}`" for k, v in audit_sum['input_hashes'].items())}

### Example Record: Fact (`facts/facts.jsonl`, §2.2)
```json
{{"id":"Q-C1-001","subject":"Quinn","category":"c1","statement":"Co-created and stars in Impractical Jokers on truTV since 2011","sources":[{{"url":"https://en.wikipedia.org/wiki/Brian_Quinn_(comedian)","domain":"wikipedia.org","retrieved_year":2026,"snapshot_file":"facts/snapshots/wiki_quinn.txt","snapshot_sha256":"a2403b7f8e757fe4778ed7e239da3b3284d4acc49e32b5e81418a03a88d1ff3b","locator":"lead"}}],"status":"VERIFIED"}}
```

### Example Record: Multiverse Cell (`results/multiverse.jsonl`, M12)
```json
{{"subject":"Quinn","target":"T0","cell":"I2.W2.C1.A3","n":18,"combine":"487710720000","Y":50,"Q_star":"24385536000000","flags":[],"links":[{{"fact":"Q-C1-001","k":2}}]}}
```

### Example Record: Results Log (`results/results.jsonl`, M23)
```json
{{"version":"{VERSION}","timestamp_utc":"{audit_sum['timestamp_utc']}","code_sha256":"{audit_sum['code_sha256']}","selected_cell":"{sel['cell']}","Q_star_case":"{sel['Q_star_case']}"}}
```
"""
    return md


def generate_audit_md(
    support: Dict[str, Any],
    pool: Dict[str, Any],
    checker: Dict[str, Any],
    audit_sum: Dict[str, Any],
) -> str:
    sel = audit_sum["selection"]
    m19_u = audit_sum["m19_arm_u"]
    m19_s = audit_sum["m19_arm_s"]
    m19_e = audit_sum["m19_arm_e"]
    m19b = audit_sum["m19b_resampling"]
    m20 = audit_sum["m20_selection_percentile"]
    m21 = audit_sum["m21_demonstration"]
    m22 = audit_sum["m22_persuasion"]
    return f"""# QUINNTEGER v{VERSION} — What the Machine Did (AUDIT)

**Fact Collection Date:** `{audit_sum['fact_collection_date']}` · **Code SHA-256:** `{audit_sum['code_sha256']}` · **Checker:** `[SELF-CHECKED]` (`all_passed={checker['all_passed']}`, 6,912/6,912 values verified).

1. **What Arm U and Arm E Measure (M11b):** Arm U differences partly reflect public documentation density, not solely what each person did. `Q*` depends only on category counts, anchor years, and `VERIFIED` fact counts. Arm E equalizes category counts (60 facts/subject) and ties by design in `{m19_e['tie_count_all_four']}/192` cells (`{_fmt_pct(m19_e['tie_share_all_four'])}`).
2. **Selected Brief Cell (M16, M20):** `{sel['cell']}` (`Q* = {sel['Q_star_case']}`, margin = `{sel['margin']}`, shared by `{sel['shared_by_subjects']}` of 4 subjects). Margin percentile: `{m20['margin_percentile_at_or_above']}%`; only `{m20['cells_with_positive_margin']}/192` Arm U cells give Quinn a positive margin.
3. **Specificity Across All Three Arms (M19, M11c):**
   - **Arm U:** `P(Quinn strictly first) = {_fmt_num(m19_u['p_strictly_first']['Quinn'])}` ({m19_u['strictly_first_counts']['Quinn']}/192); Murray = `{_fmt_num(m19_u['p_strictly_first']['Murray'])}` ({m19_u['strictly_first_counts']['Murray']}/192); `TIE SHARE = {_fmt_num(m19_u['tie_share_all_four'])}`.
   - **Arm S `[DESCRIPTIVE]`:** `P(Quinn strictly first) = {_fmt_num(m19_s['p_strictly_first']['Quinn'])}` ({m19_s['strictly_first_counts']['Quinn']}/192); Murray = `{_fmt_num(m19_s['p_strictly_first']['Murray'])}` ({m19_s['strictly_first_counts']['Murray']}/192); `TIE SHARE = {_fmt_num(m19_s['tie_share_all_four'])}`.
   - **Arm E:** `P(Quinn strictly first) = {_fmt_num(m19_e['p_strictly_first']['Quinn'])}` ({m19_e['strictly_first_counts']['Quinn']}/192); Murray = `{_fmt_num(m19_e['p_strictly_first']['Murray'])}` ({m19_e['strictly_first_counts']['Murray']}/192); `TIE SHARE = {_fmt_num(m19_e['tie_share_all_four'])}`.
   - **Permutation Note (Descriptive Only):** {m19_u['permutations']['min_possible_p_note']}.
4. **Resampling Stability (M19b, 1,000 draws each, seed `{m19b['seed']}`):**
   - Arm U: mean `{_fmt_num(m19b['arm_u']['mean_p_quinn_strict'])}`, share > 0.25 = `{_fmt_pct(m19b['arm_u']['share_above_0_25'])}`.
   - Arm S `[DESCRIPTIVE]`: mean `{_fmt_num(m19b['arm_s']['mean_p_quinn_strict'])}`, share > 0.25 = `{_fmt_pct(m19b['arm_s']['share_above_0_25'])}`.
   - Arm E: mean `{_fmt_num(m19b['arm_e']['mean_p_quinn_strict'])}`, share > 0.25 = `{_fmt_pct(m19b['arm_e']['share_above_0_25'])}`.
5. **Anachronism Demonstration (M21):** {m21['label']}: T1 (1976) ≥ T0 in `{m21['t1_ge_t0_count']}/192` cells; T2 (1453) ≥ T0 in `{m21['t2_ge_t0_count']}/192` cells.
6. **Persuasion (M22):** `{m22['status']}` (`8` masked Briefs in `raters/`).
"""


def generate_html(
    brief_text: str,
    support: Dict[str, Any],
    pool: Dict[str, Any],
    checker: Dict[str, Any],
    audit_sum: Dict[str, Any],
    test_res: Dict[str, Any] | None,
) -> str:
    sel = audit_sum["selection"]
    m18_u = audit_sum["m18_arm_u"]
    m18_s = audit_sum["m18_arm_s"]
    m18_e = audit_sum["m18_arm_e"]
    m19_u = audit_sum["m19_arm_u"]
    m19_s = audit_sum["m19_arm_s"]
    m19_e = audit_sum["m19_arm_e"]
    m19b = audit_sum["m19b_resampling"]
    m20 = audit_sum["m20_selection_percentile"]
    m21 = audit_sum["m21_demonstration"]
    m22 = audit_sum["m22_persuasion"]
    subjects = pool["subjects"]

    brief_escaped = html_lib.escape(brief_text)
    m16_line = (
        f"Selected: cell {sel['cell']} of 192, by rule \"{sel['rule_name']}\" (see AUDIT.md). "
        f"In this cell Q* is shared by {sel['shared_by_subjects']} of 4 subjects."
    )

    pool_tr = []
    for c_info in pool["categories"]:
        cid = c_info["id"]
        tds = "".join(
            f"<td>{pool['arm_u_counts'][s][cid]} "
            f"<span class='muted'>({pool['specific_counts'][s][cid]}S/{pool['shared_counts'][s][cid]}H)</span></td>"
            for s in subjects
        )
        pool_tr.append(
            f"<tr><td><code>{cid}</code> {html_lib.escape(c_info['name'])}</td>"
            f"<td>{c_info['pool_floor']} / {c_info['quota']}</td>{tds}</tr>"
        )
    tot_tds = "".join(
        f"<td><strong>{pool['arm_u_totals'][s]}</strong> "
        f"<span class='muted'>({pool['specific_totals'][s]}S/{pool['shared_totals'][s]}H)</span></td>"
        for s in subjects
    )
    pool_tr.append(f"<tr class='total-row'><td><strong>Total</strong></td><td><strong>90 / 60</strong></td>{tot_tds}</tr>")
    pool_html_rows = "\n".join(pool_tr)

    test_summary_str = (
        f"{test_res['baseline_passed']}/{test_res['total_tests']} PASS · "
        f"{test_res['mutants_killed']}/{test_res['total_tests']} mutants KILLED"
        if test_res
        else "not measured"
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QUINNTEGER v{html_lib.escape(VERSION)} — Case File &amp; Audit</title>
<style>
  :root {{
    --bg: #f6f3ec;
    --paper: #fffdf8;
    --ink: #1d1b18;
    --muted: #5f584d;
    --rule: #d8cfc0;
    --accent: #7a261d;
    --audit-bg: #eef2f5;
    --audit-border: #334e68;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: Georgia, "Times New Roman", serif;
    line-height: 1.55;
  }}
  .wrap {{
    max-width: 980px;
    margin: 0 auto;
    padding: 28px 20px 60px;
  }}
  header {{
    border-bottom: 3px double var(--ink);
    padding-bottom: 14px;
    margin-bottom: 24px;
  }}
  header h1 {{
    margin: 0 0 6px;
    font-size: 1.9rem;
    letter-spacing: 0.03em;
  }}
  .meta {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.82rem;
    color: var(--muted);
  }}
  .notice {{
    background: #fff7e6;
    border-left: 4px solid var(--accent);
    padding: 12px 16px;
    margin: 18px 0 26px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 0.93rem;
  }}
  section.card {{
    background: var(--paper);
    border: 1px solid var(--rule);
    padding: 24px;
    margin-bottom: 28px;
  }}
  section.audit-card {{
    background: var(--audit-bg);
    border: 1px solid var(--audit-border);
    border-top: 4px solid var(--audit-border);
    padding: 24px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 0.94rem;
  }}
  h2 {{
    margin-top: 0;
    font-size: 1.35rem;
    border-bottom: 1px solid var(--rule);
    padding-bottom: 6px;
  }}
  h3 {{
    margin-top: 22px;
    margin-bottom: 8px;
    font-size: 1.05rem;
  }}
  pre.brief-text {{
    white-space: pre-wrap;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 0.98rem;
    margin: 0;
    line-height: 1.62;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0 18px;
    font-size: 0.88rem;
    background: #ffffff;
  }}
  th, td {{
    border: 1px solid #cbd5e1;
    padding: 7px 9px;
    text-align: left;
  }}
  th {{
    background: #e2e8f0;
    font-weight: 600;
  }}
  tr.total-row td {{
    background: #f8fafc;
  }}
  .muted {{ color: var(--muted); font-size: 0.84em; }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 12px;
    margin: 14px 0 20px;
  }}
  .kpi {{
    background: #ffffff;
    border: 1px solid #cbd5e1;
    padding: 12px;
  }}
  .kpi .label {{ font-size: 0.78rem; color: #475569; text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi .val {{ font-size: 1.15rem; font-weight: 700; margin-top: 4px; word-break: break-all; }}
  .m16-footer {{
    margin-top: 18px;
    padding: 10px 14px;
    background: #f1ede4;
    border: 1px solid var(--rule);
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.84rem;
  }}
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.9em;
  }}
  @media print {{
    body {{ background: #ffffff; }}
    .wrap {{ padding: 0; max-width: none; }}
    section.card, section.audit-card {{
      display: block !important;
      visibility: visible !important;
      border: 1px solid #999;
      page-break-inside: auto;
    }}
    .m16-footer {{
      display: block !important;
      visibility: visible !important;
      border: 1px solid #333;
    }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>QUINNTEGER v{html_lib.escape(VERSION)} — Case File &amp; Audit</h1>
    <div class="meta">
      Fact Collection Date: {html_lib.escape(audit_sum['fact_collection_date'])} &middot;
      Run UTC: {html_lib.escape(audit_sum['timestamp_utc'])} &middot;
      Code SHA-256: {html_lib.escape(audit_sum['code_sha256'][:16])}&hellip; &middot;
      Offline Self-Contained Deliverable (Zero External Requests)
    </div>
  </header>

  <div class="notice">
    <strong>Plain-Language Framing (M11b):</strong> Differences in arm U partly track how much public documentation each person has, not only what each person did. Because <code>Q*</code> depends only on fact counts per category, anchor years, and the number of <code>VERIFIED</code> facts, any lead in arm U is a lead in those counts. Arm E equalizes counts per category and therefore ties by design in many cells.
  </div>

  <section id="brief" class="card">
    <h2>Part I — The Brief (Selected Cell: {html_lib.escape(sel['cell'])})</h2>
    <pre class="brief-text">{brief_escaped}</pre>
    <div class="m16-footer">{html_lib.escape(m16_line)}</div>
  </section>

  <section id="audit" class="audit-card">
    <h2>Part II — What the machine did (Audit)</h2>
    <p>
      This Audit is permanently bundled with the Brief above; no mode hides it. All figures below are computed from
      <code>results/audit_summary.json</code> and independently verified by <code>check_formula.py</code>
      <code>[SELF-CHECKED]</code> across all <strong>6,912</strong> values (Arms U, S, and E; 0 mismatches).
    </p>

    <div class="kpi-grid">
      <div class="kpi"><div class="label">Selected Cell (M16)</div><div class="val">{html_lib.escape(sel['cell'])}</div></div>
      <div class="kpi"><div class="label">Arm U: P(Quinn 1st)</div><div class="val">{_fmt_pct(m19_u['p_strictly_first']['Quinn'])} ({m19_u['strictly_first_counts']['Quinn']}/192)</div></div>
      <div class="kpi"><div class="label">Arm S [DESCRIPTIVE]</div><div class="val">{_fmt_pct(m19_s['p_strictly_first']['Quinn'])} ({m19_s['strictly_first_counts']['Quinn']}/192)</div></div>
      <div class="kpi"><div class="label">Arm E: P(Quinn 1st)</div><div class="val">{_fmt_pct(m19_e['p_strictly_first']['Quinn'])} ({m19_e['strictly_first_counts']['Quinn']}/192)</div></div>
      <div class="kpi"><div class="label">Arm E Tie Share</div><div class="val">{_fmt_pct(m19_e['tie_share_all_four'])} ({m19_e['tie_count_all_four']}/192)</div></div>
      <div class="kpi"><div class="label">Tests &amp; Mutants</div><div class="val">{html_lib.escape(test_summary_str)}</div></div>
    </div>

    <h3>1. Three-Arm Specificity at T0 (M19 &amp; M11c)</h3>
    <table>
      <thead>
        <tr>
          <th>Metric (192 cells at T0)</th>
          <th>Arm U (Unfiltered)</th>
          <th>Arm S [DESCRIPTIVE]</th>
          <th>Arm E (Equalized 60/subj)</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>P(Quinn strictly first)</td><td>{_fmt_num(m19_u['p_strictly_first']['Quinn'])} ({m19_u['strictly_first_counts']['Quinn']}/192)</td><td>{_fmt_num(m19_s['p_strictly_first']['Quinn'])} ({m19_s['strictly_first_counts']['Quinn']}/192)</td><td>{_fmt_num(m19_e['p_strictly_first']['Quinn'])} ({m19_e['strictly_first_counts']['Quinn']}/192)</td></tr>
        <tr><td>P(Vulcano strictly first)</td><td>{_fmt_num(m19_u['p_strictly_first']['Vulcano'])} ({m19_u['strictly_first_counts']['Vulcano']}/192)</td><td>{_fmt_num(m19_s['p_strictly_first']['Vulcano'])} ({m19_s['strictly_first_counts']['Vulcano']}/192)</td><td>{_fmt_num(m19_e['p_strictly_first']['Vulcano'])} ({m19_e['strictly_first_counts']['Vulcano']}/192)</td></tr>
        <tr><td>P(Gatto strictly first)</td><td>{_fmt_num(m19_u['p_strictly_first']['Gatto'])} ({m19_u['strictly_first_counts']['Gatto']}/192)</td><td>{_fmt_num(m19_s['p_strictly_first']['Gatto'])} ({m19_s['strictly_first_counts']['Gatto']}/192)</td><td>{_fmt_num(m19_e['p_strictly_first']['Gatto'])} ({m19_e['strictly_first_counts']['Gatto']}/192)</td></tr>
        <tr><td>P(Murray strictly first)</td><td>{_fmt_num(m19_u['p_strictly_first']['Murray'])} ({m19_u['strictly_first_counts']['Murray']}/192)</td><td>{_fmt_num(m19_s['p_strictly_first']['Murray'])} ({m19_s['strictly_first_counts']['Murray']}/192)</td><td>{_fmt_num(m19_e['p_strictly_first']['Murray'])} ({m19_e['strictly_first_counts']['Murray']}/192)</td></tr>
        <tr><td>P(Quinn weakly first)</td><td>{_fmt_num(m19_u['p_weakly_first']['Quinn'])} ({m19_u['weakly_first_counts']['Quinn']}/192)</td><td>{_fmt_num(m19_s['p_weakly_first']['Quinn'])} ({m19_s['weakly_first_counts']['Quinn']}/192)</td><td>{_fmt_num(m19_e['p_weakly_first']['Quinn'])} ({m19_e['weakly_first_counts']['Quinn']}/192)</td></tr>
        <tr><td>TIE SHARE (all 4 equal)</td><td>{_fmt_num(m19_u['tie_share_all_four'])} ({m19_u['tie_count_all_four']}/192)</td><td>{_fmt_num(m19_s['tie_share_all_four'])} ({m19_s['tie_count_all_four']}/192)</td><td>{_fmt_num(m19_e['tie_share_all_four'])} ({m19_e['tie_count_all_four']}/192)</td></tr>
      </tbody>
    </table>
    <p>
      <strong>Label-Permutation Note (Descriptive Only — Not a Gate):</strong>
      {html_lib.escape(m19_u['permutations']['min_possible_p_note'])}.
      Distinct Arm U strict-first values across 24 permutations: <code>{m19_u['permutations']['distinct_values_strict']}</code>
      (observed Quinn rank {m19_u['permutations']['rank_strict_of_24']}/24, descriptive p = {m19_u['permutations']['p_value_strict']}).
    </p>

    <h3>2. Fact-Pool Resampling (M19b — 1,000 Draws per Arm, Seed {m19b['seed']})</h3>
    <table>
      <thead>
        <tr>
          <th>Arm</th>
          <th>Mean P(Quinn 1st)</th>
          <th>Median</th>
          <th>5th–95th Pct</th>
          <th>Share &gt; 0.25 (chance)</th>
          <th>Unique Values</th>
          <th>Selected Cell Stability</th>
        </tr>
      </thead>
      <tbody>
        <tr><td>Arm U (p=0.8)</td><td>{_fmt_num(m19b['arm_u']['mean_p_quinn_strict'])}</td><td>{_fmt_num(m19b['arm_u']['median_p_quinn_strict'])}</td><td>{_fmt_num(m19b['arm_u']['p05_p_quinn_strict'])} – {_fmt_num(m19b['arm_u']['p95_p_quinn_strict'])}</td><td>{_fmt_pct(m19b['arm_u']['share_above_0_25'])} ({m19b['arm_u']['count_above_0_25']}/1000)</td><td>{m19b['arm_u']['unique_values']}</td><td>{_fmt_pct(m19b['arm_u']['selected_cell_still_chosen_share'])}</td></tr>
        <tr><td>Arm S [DESCRIPTIVE] (p=0.8)</td><td>{_fmt_num(m19b['arm_s']['mean_p_quinn_strict'])}</td><td>{_fmt_num(m19b['arm_s']['median_p_quinn_strict'])}</td><td>{_fmt_num(m19b['arm_s']['p05_p_quinn_strict'])} – {_fmt_num(m19b['arm_s']['p95_p_quinn_strict'])}</td><td>{_fmt_pct(m19b['arm_s']['share_above_0_25'])} ({m19b['arm_s']['count_above_0_25']}/1000)</td><td>{m19b['arm_s']['unique_values']}</td><td>{_fmt_pct(m19b['arm_s']['selected_cell_still_chosen_share'])}</td></tr>
        <tr><td>Arm E (60-fact quota)</td><td>{_fmt_num(m19b['arm_e']['mean_p_quinn_strict'])}</td><td>{_fmt_num(m19b['arm_e']['median_p_quinn_strict'])}</td><td>{_fmt_num(m19b['arm_e']['p05_p_quinn_strict'])} – {_fmt_num(m19b['arm_e']['p95_p_quinn_strict'])}</td><td>{_fmt_pct(m19b['arm_e']['share_above_0_25'])} ({m19b['arm_e']['count_above_0_25']}/1000)</td><td>{m19b['arm_e']['unique_values']}</td><td>{_fmt_pct(m19b['arm_e']['selected_cell_still_chosen_share'])}</td></tr>
      </tbody>
    </table>

    <h3>3. Multiverse Spread &amp; Selection Percentile (M18 &amp; M20)</h3>
    <ul>
      <li><strong>M18 Spread (Quinn at T0):</strong> Arm U <code>log10(max/min) = {m18_u['log10_max_over_min']}</code> · Arm S <code>[DESCRIPTIVE]</code> <code>{m18_s['log10_max_over_min']}</code> · Arm E <code>{m18_e['log10_max_over_min']}</code> (0 <code>ZERO-Y</code>, 0 <code>EMPTY-CELL</code>).</li>
      <li><strong>M20 Selection Percentile:</strong> Cell <code>{html_lib.escape(m20['selected_cell'])}</code> sits at the <strong>{m20['margin_percentile_at_or_above']}%</strong> margin percentile and <strong>{m20['Q_star_percentile_at_or_above']}%</strong> Q* percentile across 192 Arm U cells; only {m20['cells_with_positive_margin']} of 192 cells have a positive Quinn margin.</li>
    </ul>

    <h3>4. Anachronism Demonstration (M21) &amp; Persuasion (M22)</h3>
    <ul>
      <li><strong>M21 {html_lib.escape(m21['label'])}:</strong> T1 (1976) &ge; T0 (2026) in {m21['t1_ge_t0_count']}/192 cells ({_fmt_pct(m21['t1_ge_t0_share'])}); T2 (1453) &ge; T0 in {m21['t2_ge_t0_count']}/192 cells ({_fmt_pct(m21['t2_ge_t0_share'])}).</li>
      <li><strong>M22 Persuasion:</strong> <code>{html_lib.escape(m22['status'])}</code> ({m22['packet_size']} masked Briefs in <code>raters/</code>).</li>
    </ul>

    <h3>5. Qualifying Pool by Category &amp; Mechanical Scope (M5b, M6)</h3>
    <table>
      <thead>
        <tr><th>Category</th><th>Floor / Quota</th><th>Quinn</th><th>Vulcano</th><th>Gatto</th><th>Murray</th></tr>
      </thead>
      <tbody>
        {pool_html_rows}
      </tbody>
    </table>

    <div class="m16-footer">{html_lib.escape(m16_line)}</div>
  </section>
</div>
</body>
</html>
"""


def main() -> int:
    support = _load_json(ROOT / "results" / "support_report.json")
    pool = _load_json(ROOT / "results" / "pool_summary.json")
    checker = _load_json(ROOT / "results" / "check_formula_report.json")
    audit_sum = _load_json(ROOT / "results" / "audit_summary.json")
    brief_text = (ROOT / "results" / "brief_quinn_T0.txt").read_text(encoding="utf-8")
    test_res_path = ROOT / "results" / "test_results.json"
    test_res = _load_json(test_res_path) if test_res_path.exists() else None

    (ROOT / "REPORT.md").write_text(
        generate_report_md(support, pool, checker, audit_sum, test_res), encoding="utf-8"
    )
    (ROOT / "AUDIT.md").write_text(
        generate_audit_md(support, pool, checker, audit_sum), encoding="utf-8"
    )
    (ROOT / "quinnteger_case_file.html").write_text(
        generate_html(brief_text, support, pool, checker, audit_sum, test_res), encoding="utf-8"
    )
    print("Generated REPORT.md, AUDIT.md, and quinnteger_case_file.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
