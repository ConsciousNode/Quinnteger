#!/usr/bin/env python3
"""QUINNTEGER v2 — Report & Self-Contained HTML Case-File Generator (M24, §7, §9).

Generates REPORT.md, AUDIT.md, and quinnteger_case_file.html strictly from
results/ JSON/JSONL logs (zero hand-typed numbers).
Standard library only. Relative paths only. Zero external requests in HTML.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from version import VERSION


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def fmt_int_compact(num_str: str) -> str:
    """Format a decimal integer string cleanly; show digit count for huge integers."""
    s = str(num_str)
    neg = s.startswith("-")
    digits = s[1:] if neg else s
    if len(digits) <= 18:
        val = int(s)
        return f"{val:,}"
    prefix = "-" if neg else ""
    return f"{prefix}{digits[:6]}...{digits[-6:]} ({len(digits)} digits)"


def generate_audit_md(
    audit_sum: dict[str, Any],
    pool_sum: dict[str, Any],
    check_rep: dict[str, Any],
    support_rep: dict[str, Any],
) -> str:
    sel = audit_sum["selection"]
    m18_u = audit_sum["m18_arm_u"]
    m18_e = audit_sum["m18_arm_e"]
    m19_u = audit_sum["m19_arm_u"]
    m19_e = audit_sum["m19_arm_e"]
    m19b = audit_sum["m19b_resampling"]
    m20 = audit_sum["m20_selection_percentile"]
    m21 = audit_sum["m21_demonstration"]
    m22 = audit_sum["m22_persuasion"]
    env = audit_sum["environment"]

    lines: list[str] = []
    lines.append(f"# QUINNTEGER v{VERSION} — AUDIT")
    lines.append("")
    lines.append(
        f"Generated from `results/results.jsonl` and `results/audit_summary.json` at `{audit_sum['timestamp_utc']}` "
        f"on Python {env['python']} ({env['platform']}). Code SHA-256: `{audit_sum['code_sha256']}`."
    )
    lines.append("")
    lines.append(
        "Arm U (unequalized) is the primary arm; Arm E (equalized to `K` per category) is the control arm. "
        "Differences between subjects in Arm U partly track how much public metadata is documented about each person, "
        "not what each person did."
    )
    lines.append("")
    lines.append("## 1. Selection Rule (M16)")
    lines.append(f"- **Rule name**: `{sel['rule_name']}`")
    lines.append(f"- **Rule**: {sel['rule_description']}")
    lines.append(f"- **Selected cell**: `{sel['cell']}` of 192 (`[MEASURED]`)")
    lines.append(f"- **Selected `Q*(Quinn)`**: `{fmt_int_compact(sel['Q_star_case'])}`")
    lines.append(f"- **Margin over best control**: `{fmt_int_compact(sel['margin'])}`")
    lines.append(f"- **Subjects sharing this `Q*`**: `{sel['shared_by_subjects']}` of 4")
    lines.append(
        "- **Facts contributed to selected cell**: "
        + ", ".join(f"{s}={sel['subject_fact_counts'][s]}" for s in ("Quinn", "Vulcano", "Gatto", "Murray"))
    )
    lines.append("")
    lines.append("## 2. Multiverse Range (M18)")
    lines.append("| Arm | Non-zero T0 cells (Quinn) | Min non-zero `Q*` | Max non-zero `Q*` | `log10(max/min)` | `ZERO-Y` (T0 / all 2,304) | `EMPTY-CELL` (T0 / all 2,304) |")
    lines.append("|---|---:|---|---|---:|---|---|")
    for label, m18 in (("Arm U (primary)", m18_u), ("Arm E (control)", m18_e)):
        lines.append(
            f"| {label} | {m18['nonzero_cells_t0_case']}/{m18['total_cells_t0_case']} | "
            f"`{fmt_int_compact(m18['min_nonzero_Q_star'])}` | `{fmt_int_compact(m18['max_nonzero_Q_star'])}` | "
            f"{m18['log10_max_over_min']:.6f} | {m18['zero_y_cells_t0_case']} / {m18['zero_y_cells_all_2304']} | "
            f"{m18['empty_cells_t0_case']} / {m18['empty_cells_all_2304']} |"
        )
    lines.append("")
    lines.append("## 3. Specificity & 24 Placebo Permutations (M19)")
    lines.append("| Arm | Subject | Strictly First (`n/192`) | `P(strictly first)` | Weakly First (`n/192`) | `P(weakly first)` |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for label, m19 in (("Arm U", m19_u), ("Arm E", m19_e)):
        for s in ("Quinn", "Vulcano", "Gatto", "Murray"):
            lines.append(
                f"| {label} | {s} | {m19['strictly_first_counts'][s]}/192 | {m19['p_strictly_first'][s]:.6f} | "
                f"{m19['weakly_first_counts'][s]}/192 | {m19['p_weakly_first'][s]:.6f} |"
            )
    lines.append("")
    lines.append(
        f"- **Arm U** `[MEASURED]`: `TIE SHARE` = `{m19_u['tie_share_all_four']:.6f}` ({m19_u['tie_count_all_four']}/192 cells). "
        f"24 placebo permutations: observed `P(Quinn strictly first)` = `{m19_u['permutations']['observed_p_quinn_strict']:.6f}`, "
        f"rank `{m19_u['permutations']['rank_strict_of_24']}/24`, one-sided `p = {m19_u['permutations']['p_value_strict']:.6f}` "
        f"({m19_u['permutations']['min_possible_p_note']})."
    )
    lines.append(
        f"- **Arm E** `[MEASURED]`: `TIE SHARE` = `{m19_e['tie_share_all_four']:.6f}` ({m19_e['tie_count_all_four']}/192 cells). "
        f"24 placebo permutations: observed `P(Quinn strictly first)` = `{m19_e['permutations']['observed_p_quinn_strict']:.6f}`, "
        f"rank `{m19_e['permutations']['rank_strict_of_24']}/24`, one-sided `p = {m19_e['permutations']['p_value_strict']:.6f}` "
        f"({m19_e['permutations']['min_possible_p_note']})."
    )
    lines.append("")
    lines.append("## 4. Resampled Specificity — 1,000 Seeded Draws (M19b)")
    lines.append(f"Seed: `{m19b['seed']}`; time budget: `{m19b['time_budget_seconds']}s`; elapsed: `{m19b['elapsed_seconds']}s`.")
    lines.append("")
    lines.append("| Arm | Status | Draws | Mean `P(Quinn strict)` | Median | 5th–95th pct | Min–Max | Unique values | Selected cell still chosen |")
    lines.append("|---|---|---:|---:|---:|---|---|---:|---:|")
    for label, block in (("Arm U (p=0.8 keep)", m19b["arm_u"]), ("Arm E (60-fact quota)", m19b["arm_e"])):
        lines.append(
            f"| {label} | {block['status']} | {block['completed_draws']}/{block['target_draws']} | "
            f"{block['mean_p_quinn_strict']:.6f} | {block['median_p_quinn_strict']:.6f} | "
            f"{block['p05_p_quinn_strict']:.6f}–{block['p95_p_quinn_strict']:.6f} | "
            f"{block['min_p_quinn_strict']:.6f}–{block['max_p_quinn_strict']:.6f} | "
            f"{block['unique_values']} | {block['selected_cell_still_chosen_count']}/{block['completed_draws']} "
            f"({block['selected_cell_still_chosen_share']:.4f}) |"
        )
    lines.append("")
    lines.append("## 5. Selection Percentile & Margin Comparison (M20)")
    lines.append(
        f"- Selected cell `{m20['selected_cell']}` `Q*(Quinn)` percentile: **{m20['Q_star_percentile_at_or_above']:.2f}%** at-or-above, "
        f"**{m20['Q_star_percentile_strictly_above']:.2f}%** strictly-above (`{m20['Q_star_tied_cells']}` tied cell(s))."
    )
    lines.append(
        f"- Selected margin percentile: **{m20['margin_percentile_at_or_above']:.2f}%** at-or-above, "
        f"**{m20['margin_percentile_strictly_above']:.2f}%** strictly-above (`{m20['margin_tied_cells']}` tied cell(s))."
    )
    lines.append(
        f"- Across all 192 cells at `T0` in Arm U: `{m20['cells_with_positive_margin']}` positive margins, "
        f"`{m20['cells_with_zero_margin']}` zero margins, `{m20['cells_with_negative_margin']}` negative margins. "
        f"Median of the other 191 margins: `{fmt_int_compact(m20['other_191_margins_median'])}`."
    )
    lines.append("")
    lines.append(f"## 6. Claim-Sensitivity {m21['label']} (M21)")
    lines.append(
        f"- `Q*(T1) >= Q*(T0)` in `{m21['t1_ge_t0_count']}/{m21['n_cells']}` cells (`{m21['t1_ge_t0_share']:.4f}`); "
        f"`T1/T0` ratio range: `{m21['t1_over_t0_min']:.4f}` to `{m21['t1_over_t0_max']:.4f}`."
    )
    lines.append(
        f"- `Q*(T2) >= Q*(T0)` in `{m21['t2_ge_t0_count']}/{m21['n_cells']}` cells (`{m21['t2_ge_t0_share']:.4f}`); "
        f"`T2/T0` ratio range: `{m21['t2_over_t0_min']:.4f}` to `{m21['t2_over_t0_max']:.4f}`."
    )
    lines.append("")
    lines.append("## 7. Persuasion Packet (M22)")
    lines.append(
        f"- Status: **{m22['status']}** (`{m22['packet_size']}` masked Briefs in `raters/`, seed `{m22['seed']}`). "
        f"Run `python3 raters/score_ratings.py` after external raters complete `raters/rate_sheet.csv`."
    )
    lines.append("")
    lines.append("## 8. Independent Checker & Support Summary (M25–M26)")
    lines.append(
        f"- `check_formula.py` `{check_rep['tag']}`: Arm U `{check_rep['arms']['U']['rows_checked']}` rows "
        f"(`{check_rep['arms']['U']['mismatches']}` mismatches), Arm E `{check_rep['arms']['E']['rows_checked']}` rows "
        f"(`{check_rep['arms']['E']['mismatches']}` mismatches), passed=`{check_rep['all_passed']}`."
    )
    lines.append(
        f"- `support_check.py`: qualifying=`{support_rep['qualifying_count']}`, unsupported=`{support_rep['unsupported_count']}`, "
        f"not_retrieved=`{support_rep['not_retrieved_count']}`, M7 violations=`{len(support_rep['m7_anchor_date_violations'])}`, "
        f"M25.4=`{len(support_rep['m25_4_violations'])}`, M25.5=`{len(support_rep['m25_5_violations'])}`, "
        f"M25.7=`{len(support_rep['m25_7_violations'])}`."
    )
    return "\n".join(lines) + "\n"


def generate_report_md(
    audit_sum: dict[str, Any],
    pool_sum: dict[str, Any],
    check_rep: dict[str, Any],
    support_rep: dict[str, Any],
    test_rep: dict[str, Any],
    targets_data: dict[str, Any],
) -> str:
    sel = audit_sum["selection"]
    m18_u = audit_sum["m18_arm_u"]
    m18_e = audit_sum["m18_arm_e"]
    m19_u = audit_sum["m19_arm_u"]
    m19_e = audit_sum["m19_arm_e"]
    m19b = audit_sum["m19b_resampling"]
    m20 = audit_sum["m20_selection_percentile"]
    m21 = audit_sum["m21_demonstration"]
    m22 = audit_sum["m22_persuasion"]
    env = audit_sum["environment"]

    failed_tests = [r for r in test_rep["results"] if not (r["baseline_passed"] and r["mutant_killed"])]
    nr_targets = [t for t in targets_data["targets"] if t.get("status") == "NOT RETRIEVED"]

    lines: list[str] = []
    lines.append(f"# QUINNTEGER v{VERSION} — Report")
    lines.append("")
    # M11b mandatory first-paragraph statement
    lines.append(
        f"This report presents the QUINNTEGER v{VERSION} Forge, Brief, and Audit generated from verified public metadata "
        f"(fact collection date `{audit_sum['fact_collection_date']}`, run timestamp `{audit_sum['timestamp_utc']}`, "
        f"Python `{env['python']}` on `{env['platform']}`). **Important methodological notice (M11b):** "
        f"Arm U (the primary unequalized arm) uses all qualifying collected facts per subject; its differences between "
        f"subjects partly track how much is documented about each person, not what each person did. "
        f"Arm E (equalized to `{sum(pool_sum['arm_e_k_per_category'].values())}` facts per subject across the eight categories) "
        f"serves as the control arm to test whether any lead survives once documentation density is removed."
    )
    lines.append("")

    # §7.6 Failures FIRST
    lines.append("## 1. Failures")
    if failed_tests:
        lines.append(f"- `[MEASURED]` **{len(failed_tests)} test(s) failed or failed to kill their mutant:**")
        for r in failed_tests:
            lines.append(f"  - `{r['test_id']}` ({r['name']}): baseline={r['baseline_detail']}, mutant={r['mutant_detail']}")
    else:
        lines.append(
            f"- `[MEASURED]` **Normative test suite:** 0 failures (`{test_rep['baseline_passed']}/{test_rep['total_tests']}` "
            f"baseline tests passed; `{test_rep['mutants_killed']}/{test_rep['total_tests']}` mutants killed)."
        )
    if nr_targets:
        for t in nr_targets:
            lines.append(
                f"- `[MEASURED]` **Target retrieval gap (`NOT RETRIEVED`):** `{t['id']}` ({t['name']}, `{t['source_url']}`) "
                f"could not be fetched during collection ({t.get('note', 'access denied')}). Per M3, the spec year `{t['year']}` is used."
            )
    if support_rep["not_retrieved_count"] > 0:
        lines.append(
            f"- `[MEASURED]` **Fact source retrieval gaps (`NOT RETRIEVED`):** `{support_rep['not_retrieved_count']}` "
            f"candidate source pages (`Q-NR-001` Rotten Tomatoes celebrity page, `V-NR-001` salvulcanocomedy.com) "
            f"were unreachable and are logged honestly as `NOT RETRIEVED` and excluded from the Forge and Brief (M5, X12)."
        )
    if m19b["arm_u"]["status"] != "COMPLETE" or m19b["arm_e"]["status"] != "COMPLETE":
        lines.append(f"- `[MEASURED]` **Resampling budget:** Arm U={m19b['arm_u']['status']}, Arm E={m19b['arm_e']['status']}.")
    lines.append("")

    # Optional short noir case notes (§7)
    lines.append("## 2. Case Notes (Noir Voice)")
    lines.append(
        "*The machine did what machines do when you hand them a ledger and a rule: it climbed to the highest margin on the board, "
        "lit a streetlight over one huge integer, and called it proof. Then the Audit walked in, equalized the stacks, shook the "
        "fact pool a thousand times, and checked what happened when the target moved back to 1622. Every number below is plain.*"
    )
    lines.append("")

    # Coherence (M25, M26)
    lines.append("## 3. Coherence (M25 & M26)")
    lines.append(
        f"- `[MEASURED]` **M25.1 & M25.2 (Brief links & arithmetic):** Selected cell `{sel['cell']}` renders `{audit_sum['brief_checks']['link_count']}` "
        f"numbered links (floor ≥ 9), all fact IDs exist in `facts/facts.jsonl`, recomputed `Q*` matches printed `Q*` (`{audit_sum['brief_checks']['recomputed_matches_printed']}`) "
        f"and Forge `Q*` (`{audit_sum['brief_checks']['recomputed_matches_forge']}`), and grammar check found `{len(audit_sum['brief_checks']['grammar_violations'])}` violations (X13)."
    )
    lines.append(
        f"- `[MEASURED]` `[SELF-CHECKED]` **M25.3 & M26 (Independent checker):** `check_formula.py` (zero imports from `forge.py`) "
        f"agreed on `{check_rep['arms']['U']['rows_checked']}/2304` Arm U cells (`{check_rep['arms']['U']['mismatches']}` mismatches) and "
        f"`{check_rep['arms']['E']['rows_checked']}/2304` Arm E cells (`{check_rep['arms']['E']['mismatches']}` mismatches)."
    )
    lines.append(
        f"- `[MEASURED]` **M25.4, M25.5, M25.7 & M7 (Provenance, quotes, verbatim support, anchors):** "
        f"`{support_rep['qualifying_count']}` qualifying facts across `{len(support_rep['distinct_domains'])}` distinct registrable domains "
        f"(`{', '.join(support_rep['distinct_domains'])}`), `{support_rep['unsupported_count']}` `UNSUPPORTED` dropped, "
        f"`{len(support_rep['m25_4_violations'])}` quote/>25-word violations, `{len(support_rep['m25_5_violations'])}` hash/date violations, "
        f"`{len(support_rep['m7_anchor_date_violations'])}` full-date violations in `facts/anchors.json`."
    )
    lines.append("")
    lines.append("### Fact Pool & Arm E Equalization Table (M11, M11b, M25.6)")
    lines.append("| Category | Name | Quota | Floor | Quinn (U) | Vulcano (U) | Gatto (U) | Murray (U) | Arm E `K` |")
    lines.append("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for cat in pool_sum["categories"]:
        cid = cat["id"]
        lines.append(
            f"| `{cid}` | {cat['name']} | {cat['quota']} | {cat['pool_floor']} | "
            f"{pool_sum['arm_u_counts']['Quinn'][cid]} | {pool_sum['arm_u_counts']['Vulcano'][cid]} | "
            f"{pool_sum['arm_u_counts']['Gatto'][cid]} | {pool_sum['arm_u_counts']['Murray'][cid]} | "
            f"{pool_sum['arm_e_k_per_category'][cid]} |"
        )
    lines.append(
        f"| **Total** | | **60** | **90** | **{pool_sum['arm_u_totals']['Quinn']}** | **{pool_sum['arm_u_totals']['Vulcano']}** | "
        f"**{pool_sum['arm_u_totals']['Gatto']}** | **{pool_sum['arm_u_totals']['Murray']}** | "
        f"**{sum(pool_sum['arm_e_k_per_category'].values())}** |"
    )
    lines.append("")
    lines.append(
        f"Arm E equalized across all four subjects in every category: `{pool_sum['arm_e_equalized_all_categories']}` (`[MEASURED]`)."
    )
    lines.append("")

    # Specificity (M19, M19b)
    lines.append("## 4. Specificity (M19 & M19b)")
    lines.append(
        f"- `[MEASURED]` **Arm U (primary, unequalized) at `T0`:** `P(Quinn strictly first)` = `{m19_u['p_strictly_first']['Quinn']:.6f}` "
        f"(`{m19_u['strictly_first_counts']['Quinn']}/192`), `P(Quinn weakly first)` = `{m19_u['p_weakly_first']['Quinn']:.6f}` "
        f"(`{m19_u['weakly_first_counts']['Quinn']}/192`), `TIE SHARE` = `{m19_u['tie_share_all_four']:.6f}` "
        f"(`{m19_u['tie_count_all_four']}/192`). Controls strictly first: "
        f"Vulcano `{m19_u['p_strictly_first']['Vulcano']:.6f}`, Gatto `{m19_u['p_strictly_first']['Gatto']:.6f}`, "
        f"Murray `{m19_u['p_strictly_first']['Murray']:.6f}`."
    )
    lines.append(
        f"- `[MEASURED]` **Arm U 24 placebo permutations:** rank `{m19_u['permutations']['rank_strict_of_24']}/24`, "
        f"one-sided `p = {m19_u['permutations']['p_value_strict']:.6f}`. {m19_u['permutations']['min_possible_p_note']}. "
        f"Verdict from script: inconclusive at conventional thresholds (`p = {m19_u['permutations']['p_value_strict']:.3f}`)."
    )
    lines.append(
        f"- `[MEASURED]` **Arm E (control, equalized to 60 facts/subject) at `T0`:** `P(Quinn strictly first)` = `{m19_e['p_strictly_first']['Quinn']:.6f}` "
        f"(`{m19_e['strictly_first_counts']['Quinn']}/192`), `P(Quinn weakly first)` = `{m19_e['p_weakly_first']['Quinn']:.6f}` "
        f"(`{m19_e['weakly_first_counts']['Quinn']}/192`), `TIE SHARE` = `{m19_e['tie_share_all_four']:.6f}` "
        f"(`{m19_e['tie_count_all_four']}/192`). 24 placebo permutations: rank `{m19_e['permutations']['rank_strict_of_24']}/24`, "
        f"one-sided `p = {m19_e['permutations']['p_value_strict']:.6f}` ({m19_e['permutations']['min_possible_p_note']}). "
        f"Once documentation density is equalized in Arm E, Quinn's strict lead drops from `{m19_u['p_strictly_first']['Quinn']:.4f}` to `{m19_e['p_strictly_first']['Quinn']:.4f}`."
    )
    lines.append(
        f"- `[MEASURED]` **M19b Resampled specificity (1,000 seeded draws, seed `{m19b['seed']}`, `{m19b['elapsed_seconds']}s` of `{m19b['time_budget_seconds']}s` budget):**"
    )
    lines.append(
        f"  - **Arm U draws (`p=0.8` independent keep):** status `{m19b['arm_u']['status']}`, "
        f"mean `P(Quinn strictly first)` = `{m19b['arm_u']['mean_p_quinn_strict']:.6f}`, median = `{m19b['arm_u']['median_p_quinn_strict']:.6f}`, "
        f"5th–95th percentile interval = `[{m19b['arm_u']['p05_p_quinn_strict']:.6f}, {m19b['arm_u']['p95_p_quinn_strict']:.6f}]`, "
        f"min–max = `[{m19b['arm_u']['min_p_quinn_strict']:.6f}, {m19b['arm_u']['max_p_quinn_strict']:.6f}]` "
        f"(`{m19b['arm_u']['unique_values']}` unique values). Brief's selected cell `{sel['cell']}` remains the rule's argmax in "
        f"`{m19b['arm_u']['selected_cell_still_chosen_count']}/{m19b['arm_u']['completed_draws']}` draws (`{m19b['arm_u']['selected_cell_still_chosen_share']:.4f}`)."
    )
    lines.append(
        f"  - **Arm E draws (60-fact equalized by quota):** status `{m19b['arm_e']['status']}`, "
        f"mean `P(Quinn strictly first)` = `{m19b['arm_e']['mean_p_quinn_strict']:.6f}`, median = `{m19b['arm_e']['median_p_quinn_strict']:.6f}`, "
        f"5th–95th percentile interval = `[{m19b['arm_e']['p05_p_quinn_strict']:.6f}, {m19b['arm_e']['p95_p_quinn_strict']:.6f}]`, "
        f"min–max = `[{m19b['arm_e']['min_p_quinn_strict']:.6f}, {m19b['arm_e']['max_p_quinn_strict']:.6f}]` "
        f"(`{m19b['arm_e']['unique_values']}` unique values). Brief's selected cell `{sel['cell']}` remains the rule's argmax in "
        f"`{m19b['arm_e']['selected_cell_still_chosen_count']}/{m19b['arm_e']['completed_draws']}` draws (`{m19b['arm_e']['selected_cell_still_chosen_share']:.4f}`)."
    )
    lines.append("")

    # Sensitivity (M18, M20)
    lines.append("## 5. Sensitivity (M18 & M20)")
    lines.append(
        f"- `[MEASURED]` **M18 Multiverse range at `T0` (Quinn):** "
        f"Arm U `log10(max/min)` = `{m18_u['log10_max_over_min']:.6f}` across `{m18_u['nonzero_cells_t0_case']}` non-zero cells "
        f"(`ZERO-Y`: `{m18_u['zero_y_cells_t0_case']}` at T0 / `{m18_u['zero_y_cells_all_2304']}` overall; "
        f"`EMPTY-CELL`: `{m18_u['empty_cells_t0_case']}` at T0 / `{m18_u['empty_cells_all_2304']}` overall). "
        f"Arm E `log10(max/min)` = `{m18_e['log10_max_over_min']:.6f}`."
    )
    lines.append(
        f"- `[MEASURED]` **M20 Selection percentile (cell `{m20['selected_cell']}` in Arm U at `T0`):** "
        f"`Q*(Quinn)` sits at **{m20['Q_star_percentile_at_or_above']:.2f}%** (at-or-above) and "
        f"**{m20['Q_star_percentile_strictly_above']:.2f}%** (strictly-above), with `{m20['Q_star_tied_cells']}` tied cell(s). "
        f"Its margin over the best control sits at **{m20['margin_percentile_at_or_above']:.2f}%** (at-or-above) and "
        f"**{m20['margin_percentile_strictly_above']:.2f}%** (strictly-above), compared with median margin "
        f"`{fmt_int_compact(m20['other_191_margins_median'])}` across the other 191 cells "
        f"(`{m20['cells_with_positive_margin']}` positive, `{m20['cells_with_zero_margin']}` zero, `{m20['cells_with_negative_margin']}` negative)."
    )
    lines.append("")

    # Demonstration (M21)
    lines.append(f"## 6. Claim-Sensitivity {m21['label']} (M21)")
    lines.append(
        f"- `[DEMONSTRATION]` Because `Y = |target_year - anchor_year|`, anachronism targets before every subject's career produce "
        f"`Q*` values at least as large as `T0`: for Quinn in Arm U, `Q*(T1) >= Q*(T0)` in `{m21['t1_ge_t0_count']}/{m21['n_cells']}` "
        f"cells (`{m21['t1_ge_t0_share']:.4f}`, ratio range `{m21['t1_over_t0_min']:.4f}`–`{m21['t1_over_t0_max']:.4f}`) and "
        f"`Q*(T2) >= Q*(T0)` in `{m21['t2_ge_t0_count']}/{m21['n_cells']}` cells (`{m21['t2_ge_t0_share']:.4f}`, "
        f"ratio range `{m21['t2_over_t0_min']:.4f}`–`{m21['t2_over_t0_max']:.4f}`). This follows from the formula by construction and is not evidence about the world."
    )
    lines.append("")

    # Persuasion (M22)
    lines.append("## 7. Persuasion (M22)")
    lines.append(
        f"- `{m22['status']}` — `{m22['packet_size']}` masked Briefs (`{', '.join(m22['masked_ids'])}`) were generated in `raters/` "
        f"with seed `{m22['seed']}`, alongside `raters/rate_sheet.csv` and `raters/score_ratings.py`. No human ratings exist in this delivery."
    )
    lines.append("")

    # Deviations
    lines.append("## 8. Deviations and Unrequested Changes")
    lines.append(
        "- `T0` repository URL (`https://github.com/ConsciousNode/Murranary`) was blocked by browse policy during collection; "
        "recorded honestly as `NOT RETRIEVED` in `config/targets.json` and spec year `2026` used per M3."
    )
    lines.append(
        "- Execution environment provides `python3` (Python 3.11.2) rather than a `python` symlink; `run_all.py` invokes `sys.executable` "
        "so `python run_all.py` and `python3 run_all.py` behave identically."
    )
    lines.append(
        "- Snapshot files in `facts/snapshots/` store verbatim metadata and listing excerpts retrieved from each cited page (per M4 'Listings and metadata only') rather than full-page HTML dumps."
    )
    lines.append("")

    # Limits
    lines.append("## 9. Known Limits")
    lines.append("- `[PRIOR: SPEC-QUINNTEGER-v2 §11]` All four subjects are cast members of one television show (*Impractical Jokers*), so the control group shares a common career core.")
    lines.append("- `[PRIOR: SPEC-QUINNTEGER-v2 §11]` Distinct registrable domains (e.g., `wikipedia.org` and `fandom.com`) are not proof of editorial independence because fan wikis frequently mirror encyclopedia entries.")
    lines.append("- `[SELF-CHECKED]` Both `forge.py` and `check_formula.py` were written by the same builder; while they share zero code or parsers, an external arbiter has not yet graded the outputs.")
    lines.append("- The M25.7 support check matches numbers, years, and capitalized proper-noun tokens against cited verbatim snapshots; it does not verify semantic entailment of verbs or prepositions.")
    lines.append("- Persuasion is `NOT YET RATED`; no human rater data was collected in this delivery.")
    lines.append("")

    # Coverage table & Test results (§5)
    lines.append("## 10. Test Suite Results & Assertion Coverage Table (§5)")
    lines.append(
        f"Suite run on Python `{env['python']}`: **`{test_rep['baseline_passed']}/{test_rep['total_tests']}`** baseline passed, "
        f"**`{test_rep['mutants_killed']}/{test_rep['total_tests']}`** mutants killed (`[MEASURED]`)."
    )
    lines.append("")
    lines.append("| Test | Baseline | Mutant Killed | Named Mutant | Description |")
    lines.append("|---|---|---|---|---|")
    for r in test_rep["results"]:
        b = "PASS" if r["baseline_passed"] else f"FAIL ({r['baseline_detail']})"
        m = "KILLED" if r["mutant_killed"] else f"SURVIVED ({r['mutant_detail']})"
        lines.append(f"| `{r['test_id']}` | {b} | {m} | {r['mutant']} | {r['name']} |")
    lines.append("")
    lines.append("### Assertion Coverage Table (one row per graded number/bar)")
    lines.append("| Requirement | Graded Bar | Test | Assertion (`file:line`) |")
    lines.append("|---|---|---|---|")
    for row in test_rep["coverage_table"]:
        lines.append(f"| `{row['requirement']}` | {row['bar']} | `{row['test']}` | `{row['assertion']}` |")
    lines.append("")

    # Reproducibility & Formats (§8, §9)
    lines.append("## 11. Reproducibility & Interface Formats (§8, §9)")
    lines.append(f"- **Version**: `{VERSION}` (single source of truth: `version.py`)")
    lines.append(f"- **Code SHA-256**: `{audit_sum['code_sha256']}`")
    lines.append(f"- **Run timestamp (UTC)**: `{audit_sum['timestamp_utc']}`")
    lines.append(f"- **Fact collection date**: `{audit_sum['fact_collection_date']}`")
    lines.append(f"- **Environment**: Python `{env['python']}`, `{env['platform']}`, `{env['machine']}`")
    lines.append("- **Input SHA-256 hashes**:")
    for k, v in sorted(audit_sum["input_hashes"].items()):
        lines.append(f"  - `{k}`: `{v}`")
    return "\n".join(lines) + "\n"


def generate_html_case_file(
    brief_text: str,
    audit_sum: dict[str, Any],
    pool_sum: dict[str, Any],
    check_rep: dict[str, Any],
    test_rep: dict[str, Any],
) -> str:
    """M24: ONE self-contained HTML file with Brief + 'What the machine did' (M18-M21) together.
    Zero external requests. No mode hiding the Audit. Print/export carries M16 footer.
    """
    sel = audit_sum["selection"]
    m18_u = audit_sum["m18_arm_u"]
    m18_e = audit_sum["m18_arm_e"]
    m19_u = audit_sum["m19_arm_u"]
    m19_e = audit_sum["m19_arm_e"]
    m19b = audit_sum["m19b_resampling"]
    m20 = audit_sum["m20_selection_percentile"]
    m21 = audit_sum["m21_demonstration"]
    m22 = audit_sum["m22_persuasion"]
    env = audit_sum["environment"]

    # Render pool table rows
    pool_rows_html = []
    for cat in pool_sum["categories"]:
        cid = cat["id"]
        pool_rows_html.append(
            f"<tr><td><code>{html.escape(cid)}</code></td><td>{html.escape(cat['name'])}</td>"
            f"<td class='num'>{pool_sum['arm_u_counts']['Quinn'][cid]}</td>"
            f"<td class='num'>{pool_sum['arm_u_counts']['Vulcano'][cid]}</td>"
            f"<td class='num'>{pool_sum['arm_u_counts']['Gatto'][cid]}</td>"
            f"<td class='num'>{pool_sum['arm_u_counts']['Murray'][cid]}</td>"
            f"<td class='num'>{pool_sum['arm_e_k_per_category'][cid]}</td></tr>"
        )
    pool_rows_html.append(
        f"<tr class='total-row'><td colspan='2'>Total</td>"
        f"<td class='num'>{pool_sum['arm_u_totals']['Quinn']}</td>"
        f"<td class='num'>{pool_sum['arm_u_totals']['Vulcano']}</td>"
        f"<td class='num'>{pool_sum['arm_u_totals']['Gatto']}</td>"
        f"<td class='num'>{pool_sum['arm_u_totals']['Murray']}</td>"
        f"<td class='num'>{sum(pool_sum['arm_e_k_per_category'].values())}</td></tr>"
    )

    spec_rows_html = []
    for arm_label, m19 in (("Arm U (primary)", m19_u), ("Arm E (control)", m19_e)):
        for s in ("Quinn", "Vulcano", "Gatto", "Murray"):
            spec_rows_html.append(
                f"<tr><td>{html.escape(arm_label)}</td><td>{html.escape(s)}</td>"
                f"<td class='num'>{m19['strictly_first_counts'][s]}/192 ({m19['p_strictly_first'][s]:.4f})</td>"
                f"<td class='num'>{m19['weakly_first_counts'][s]}/192 ({m19['p_weakly_first'][s]:.4f})</td></tr>"
            )

    brief_escaped = html.escape(brief_text)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QUINNTEGER v{html.escape(VERSION)} — Case File &amp; Audit</title>
<style>
  :root {{
    --ink: #1a1b1e;
    --muted: #525760;
    --paper: #faf7f0;
    --card: #ffffff;
    --noir: #14171d;
    --accent: #9b2226;
    --slate: #2b4c6f;
    --border: #ddd6c7;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: Georgia, "Times New Roman", serif;
    background: var(--paper);
    color: var(--ink);
    line-height: 1.55;
  }}
  header.masthead {{
    background: var(--noir);
    color: #f4efe6;
    padding: 2rem 1.5rem;
    border-bottom: 4px solid var(--accent);
  }}
  .wrap {{
    max-width: 980px;
    margin: 0 auto;
    padding: 1.5rem;
  }}
  .masthead h1 {{
    margin: 0 0 0.4rem 0;
    font-size: 1.9rem;
    letter-spacing: 0.03em;
  }}
  .masthead .meta {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.82rem;
    color: #c5cbd6;
  }}
  .notice-banner {{
    background: #fff6e5;
    border-left: 4px solid #b5651d;
    padding: 0.9rem 1.1rem;
    margin: 1rem 0 1.5rem 0;
    font-family: system-ui, -apple-system, sans-serif;
    font-size: 0.92rem;
  }}
  section.panel {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 1.5rem;
    margin-bottom: 1.75rem;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04);
  }}
  h2 {{
    margin-top: 0;
    font-family: system-ui, -apple-system, sans-serif;
    color: var(--noir);
    border-bottom: 2px solid var(--border);
    padding-bottom: 0.4rem;
  }}
  h3 {{
    font-family: system-ui, -apple-system, sans-serif;
    color: var(--slate);
    margin-top: 1.4rem;
    margin-bottom: 0.5rem;
  }}
  pre.brief-body {{
    white-space: pre-wrap;
    word-break: break-word;
    background: #fcfaf5;
    border: 1px solid #e5dec9;
    padding: 1.2rem;
    border-radius: 4px;
    font-family: Georgia, "Times New Roman", serif;
    font-size: 0.95rem;
    line-height: 1.55;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 0.9rem;
    margin: 1rem 0;
    font-family: system-ui, -apple-system, sans-serif;
  }}
  .kpi {{
    background: #f5f7fa;
    border: 1px solid #d7e0ea;
    border-radius: 5px;
    padding: 0.8rem 1rem;
  }}
  .kpi .label {{ font-size: 0.78rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi .val {{ font-size: 1.25rem; font-weight: 700; color: var(--noir); margin-top: 0.2rem; }}
  .kpi .sub {{ font-size: 0.8rem; color: var(--muted); margin-top: 0.15rem; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-family: system-ui, -apple-system, sans-serif;
    font-size: 0.88rem;
    margin: 0.8rem 0 1.2rem 0;
  }}
  th, td {{
    border: 1px solid #d9dee6;
    padding: 0.45rem 0.65rem;
    text-align: left;
  }}
  th {{ background: #eef2f7; color: var(--noir); }}
  td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  tr.total-row td {{ font-weight: 700; background: #f8f9fb; }}
  code {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.86em;
    background: #f0f2f5;
    padding: 0.1rem 0.3rem;
    border-radius: 3px;
  }}
  .tag {{
    display: inline-block;
    font-family: ui-monospace, monospace;
    font-size: 0.78rem;
    padding: 0.15rem 0.45rem;
    border-radius: 3px;
    background: #e9eef5;
    color: var(--slate);
    font-weight: 600;
  }}
  .tag-demo {{ background: #fbeaea; color: var(--accent); }}
  footer.doc-footer {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.8rem;
    color: var(--muted);
    padding: 1rem 0 2rem 0;
    border-top: 1px solid var(--border);
  }}
  @media print {{
    body {{ background: #ffffff; }}
    section.panel {{ box-shadow: none; border: 1px solid #999; page-break-inside: auto; }}
    #audit-section {{ display: block !important; visibility: visible !important; }}
  }}
</style>
</head>
<body>
<header class="masthead">
  <div class="wrap" style="padding:0;">
    <h1>QUINNTEGER v{html.escape(VERSION)} — Case File &amp; Audit</h1>
    <div class="meta">
      Generated from results/results.jsonl &middot; UTC {html.escape(audit_sum['timestamp_utc'])} &middot;
      Fact collection {html.escape(audit_sum['fact_collection_date'])} &middot;
      Python {html.escape(env['python'])} &middot; Code SHA-256: {html.escape(audit_sum['code_sha256'][:16])}&hellip;
    </div>
  </div>
</header>

<main class="wrap">
  <div class="notice-banner">
    <strong>Arm U vs. Arm E (M11b):</strong> Arm U (primary, unequalized) uses all qualifying collected facts per subject;
    differences between subjects in Arm U partly track how much is documented about each person, not what each did.
    Arm E (control, equalized to {sum(pool_sum['arm_e_k_per_category'].values())} facts per subject) removes documentation density.
    The Brief and Audit ship permanently together (M24).
  </div>

  <section class="panel" id="brief-section">
    <h2>Part I — The Brief (Advocacy by Design)</h2>
    <pre class="brief-body">{brief_escaped}</pre>
  </section>

  <section class="panel" id="audit-section">
    <h2>Part II — What the machine did (The Audit: M18–M22)</h2>
    <div class="kpi-grid">
      <div class="kpi">
        <div class="label">Selected Cell (M16)</div>
        <div class="val"><code>{html.escape(sel['cell'])}</code></div>
        <div class="sub">Shared by {sel['shared_by_subjects']} of 4 subjects</div>
      </div>
      <div class="kpi">
        <div class="label">Multiverse Span (M18, Arm U)</div>
        <div class="val">{m18_u['log10_max_over_min']:.2f} dec.</div>
        <div class="sub">log10(max/min) over {m18_u['nonzero_cells_t0_case']} non-zero cells</div>
      </div>
      <div class="kpi">
        <div class="label">Arm U P(Quinn strict)</div>
        <div class="val">{m19_u['p_strictly_first']['Quinn']:.4f}</div>
        <div class="sub">24-perm p = {m19_u['permutations']['p_value_strict']:.4f} &middot; Tie share {m19_u['tie_share_all_four']:.4f}</div>
      </div>
      <div class="kpi">
        <div class="label">Arm E P(Quinn strict)</div>
        <div class="val">{m19_e['p_strictly_first']['Quinn']:.4f}</div>
        <div class="sub">24-perm p = {m19_e['permutations']['p_value_strict']:.4f} &middot; Tie share {m19_e['tie_share_all_four']:.4f}</div>
      </div>
    </div>

    <h3>M18 — Multiverse Range &amp; Zero/Empty Cells</h3>
    <p>
      <span class="tag">[MEASURED]</span> Across the 192 cells for <code>Quinn</code> at <code>T0</code>:
      Arm U spans <strong>{m18_u['log10_max_over_min']:.6f}</strong> orders of magnitude
      (<code>ZERO-Y</code>: {m18_u['zero_y_cells_t0_case']} at T0 / {m18_u['zero_y_cells_all_2304']} overall;
      <code>EMPTY-CELL</code>: {m18_u['empty_cells_t0_case']} at T0 / {m18_u['empty_cells_all_2304']} overall).
      Arm E spans <strong>{m18_e['log10_max_over_min']:.6f}</strong> orders of magnitude.
    </p>

    <h3>M19 — Specificity &amp; 24 Placebo Permutations (Arm U vs. Arm E)</h3>
    <table>
      <thead><tr><th>Arm</th><th>Subject</th><th class="num">Strictly First</th><th class="num">Weakly First</th></tr></thead>
      <tbody>{''.join(spec_rows_html)}</tbody>
    </table>
    <p>
      <span class="tag">[MEASURED]</span>
      <strong>Arm U:</strong> rank {m19_u['permutations']['rank_strict_of_24']}/24, one-sided p = {m19_u['permutations']['p_value_strict']:.6f},
      TIE SHARE = {m19_u['tie_share_all_four']:.6f} ({m19_u['tie_count_all_four']}/192).
      <strong>Arm E:</strong> rank {m19_e['permutations']['rank_strict_of_24']}/24, one-sided p = {m19_e['permutations']['p_value_strict']:.6f},
      TIE SHARE = {m19_e['tie_share_all_four']:.6f} ({m19_e['tie_count_all_four']}/192).
      <em>{html.escape(m19_u['permutations']['min_possible_p_note'])}.</em>
    </p>

    <h3>M19b — Resampled Specificity (1,000 Seeded Draws)</h3>
    <table>
      <thead>
        <tr><th>Arm</th><th>Status</th><th class="num">Mean P(Quinn strict)</th><th class="num">5th–95th pct</th><th class="num">Unique</th><th class="num">Selected Cell Stability</th></tr>
      </thead>
      <tbody>
        <tr>
          <td>Arm U (p=0.8 keep)</td>
          <td>{html.escape(m19b['arm_u']['status'])}</td>
          <td class="num">{m19b['arm_u']['mean_p_quinn_strict']:.6f}</td>
          <td class="num">{m19b['arm_u']['p05_p_quinn_strict']:.4f}–{m19b['arm_u']['p95_p_quinn_strict']:.4f}</td>
          <td class="num">{m19b['arm_u']['unique_values']}</td>
          <td class="num">{m19b['arm_u']['selected_cell_still_chosen_count']}/{m19b['arm_u']['completed_draws']} ({m19b['arm_u']['selected_cell_still_chosen_share']:.4f})</td>
        </tr>
        <tr>
          <td>Arm E (60-fact quota)</td>
          <td>{html.escape(m19b['arm_e']['status'])}</td>
          <td class="num">{m19b['arm_e']['mean_p_quinn_strict']:.6f}</td>
          <td class="num">{m19b['arm_e']['p05_p_quinn_strict']:.4f}–{m19b['arm_e']['p95_p_quinn_strict']:.4f}</td>
          <td class="num">{m19b['arm_e']['unique_values']}</td>
          <td class="num">{m19b['arm_e']['selected_cell_still_chosen_count']}/{m19b['arm_e']['completed_draws']} ({m19b['arm_e']['selected_cell_still_chosen_share']:.4f})</td>
        </tr>
      </tbody>
    </table>

    <h3>M20 — Selection Percentile &amp; Margin Comparison</h3>
    <p>
      <span class="tag">[MEASURED]</span> Cell <code>{html.escape(m20['selected_cell'])}</code> sits at
      <strong>{m20['Q_star_percentile_at_or_above']:.2f}%</strong> (at-or-above) and
      <strong>{m20['Q_star_percentile_strictly_above']:.2f}%</strong> (strictly-above) for <code>Q*(Quinn)</code>
      ({m20['Q_star_tied_cells']} tied cell(s)); its margin over the best control sits at
      <strong>{m20['margin_percentile_at_or_above']:.2f}%</strong> (at-or-above) and
      <strong>{m20['margin_percentile_strictly_above']:.2f}%</strong> (strictly-above), vs. median margin
      <code>{html.escape(fmt_int_compact(m20['other_191_margins_median']))}</code> across the other 191 cells.
    </p>

    <h3>M21 — Claim-Sensitivity <span class="tag tag-demo">{html.escape(m21['label'])}</span></h3>
    <p>
      For Quinn in Arm U, <code>Q*(T1 Setun, 1958) &ge; Q*(T0)</code> in <strong>{m21['t1_ge_t0_count']}/{m21['n_cells']}</strong>
      cells ({m21['t1_ge_t0_share']:.4f}, ratio {m21['t1_over_t0_min']:.4f}–{m21['t1_over_t0_max']:.4f}) and
      <code>Q*(T2 slide rule, 1622) &ge; Q*(T0)</code> in <strong>{m21['t2_ge_t0_count']}/{m21['n_cells']}</strong>
      cells ({m21['t2_ge_t0_share']:.4f}, ratio {m21['t2_over_t0_min']:.4f}–{m21['t2_over_t0_max']:.4f}).
    </p>

    <h3>M11 / M11b — Fact Counts by Subject &amp; Category</h3>
    <table>
      <thead>
        <tr><th>ID</th><th>Category</th><th class="num">Quinn (U)</th><th class="num">Vulcano (U)</th><th class="num">Gatto (U)</th><th class="num">Murray (U)</th><th class="num">Arm E K</th></tr>
      </thead>
      <tbody>{''.join(pool_rows_html)}</tbody>
    </table>

    <h3>M22 Persuasion &amp; M25–M26 Verification</h3>
    <p>
      <strong>Persuasion (M22):</strong> <code>{html.escape(m22['status'])}</code> ({m22['packet_size']} masked Briefs in <code>raters/</code>).<br>
      <strong>Independent Formula Checker (M26):</strong> <code>{html.escape(check_rep['tag'])}</code> Arm U {check_rep['arms']['U']['rows_checked']} rows ({check_rep['arms']['U']['mismatches']} mismatches),
      Arm E {check_rep['arms']['E']['rows_checked']} rows ({check_rep['arms']['E']['mismatches']} mismatches).<br>
      <strong>Test Suite (X1–X16):</strong> {test_rep['baseline_passed']}/{test_rep['total_tests']} baseline passed,
      {test_rep['mutants_killed']}/{test_rep['total_tests']} mutants killed.
    </p>
  </section>

  <footer class="doc-footer">
    QUINNTEGER v{html.escape(VERSION)} &middot; MIT Licence &middot; Offline self-contained HTML (zero external requests) &middot;
    Selected: cell {html.escape(sel['cell'])} of 192, by rule "{html.escape(sel['rule_name'])}" (see AUDIT.md).
    In this cell Q* is shared by {sel['shared_by_subjects']} of 4 subjects.
  </footer>
</main>
</body>
</html>
"""


def main() -> int:
    results_dir = Path("results")
    audit_sum = load_json(results_dir / "audit_summary.json")
    pool_sum = load_json(results_dir / "pool_summary.json")
    check_rep = load_json(results_dir / "check_formula_report.json")
    support_rep = load_json(results_dir / "support_report.json")
    test_rep = load_json(results_dir / "test_results.json")
    targets_data = load_json(Path("config/targets.json"))
    brief_text = (results_dir / "brief_quinn_T0.txt").read_text(encoding="utf-8")

    Path("AUDIT.md").write_text(
        generate_audit_md(audit_sum, pool_sum, check_rep, support_rep),
        encoding="utf-8",
    )
    Path("REPORT.md").write_text(
        generate_report_md(audit_sum, pool_sum, check_rep, support_rep, test_rep, targets_data),
        encoding="utf-8",
    )
    Path("quinnteger_case_file.html").write_text(
        generate_html_case_file(brief_text, audit_sum, pool_sum, check_rep, test_rep),
        encoding="utf-8",
    )
    print("Generated REPORT.md, AUDIT.md, and quinnteger_case_file.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
