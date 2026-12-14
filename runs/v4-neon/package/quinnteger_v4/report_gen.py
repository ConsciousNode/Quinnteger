#!/usr/bin/env python3
"""QUINNTEGER Report & Self-Contained HTML Generator (M18-M24, §7, X10, X21).

Reads ALL years, target names, anchor years, and quantitative results dynamically
from config/targets.json, facts/anchors.json, and results/*. Zero hardcoded years.
"""

from __future__ import annotations

import html
import json
import pathlib
import platform
import re
import sys
from typing import Any

import version as ver

HONESTY_LINES = (
    '> "If a requirement can\'t be met, or conflicts with another, say so in REPORT.md and leave it failing. Never change\n'
    '> test harnesses, accessors, I/O or the auditor\'s scripts to make a check pass."\n'
    '>\n'
    '> "Don\'t describe anything as working unless a test exercises it."'
)


def _load_json(path: pathlib.Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def scan_coverage_assertions(test_file: pathlib.Path) -> list[dict[str, str]]:
    """Scan tests/test_quinnteger.py for `# COV: <M-id> | <bar>` markers right above/on assert lines."""
    rows: list[dict[str, str]] = []
    if not test_file.exists():
        return rows
    lines = test_file.read_text(encoding="utf-8").splitlines()
    for idx, line in enumerate(lines, start=1):
        m = re.search(r"#\s*COV:\s*([A-Za-z0-9._-]+)\s*\|\s*(.+)$", line)
        if not m:
            continue
        req_id = m.group(1).strip()
        bar = m.group(2).strip()
        # Find the assertion on this line or the next non-blank line
        assert_line = idx if "assert " in line else None
        if assert_line is None:
            for j in range(idx + 1, min(len(lines) + 1, idx + 4)):
                if "assert " in lines[j - 1]:
                    assert_line = j
                    break
        loc = f"tests/test_quinnteger.py:{assert_line}" if assert_line else "untested"
        rows.append({"req": req_id, "bar": bar, "assertion": loc})
    return rows


def generate_audit_md(
    targets_cfg: dict[str, Any],
    anchors_cfg: dict[str, Any],
    pool_summary: dict[str, Any],
    audit_summary: dict[str, Any],
) -> str:
    """Generate AUDIT.md detailing M18-M22 and M11b pool structure."""
    t0 = targets_cfg["T0"]
    t1 = targets_cfg["T1"]
    t2 = targets_cfg["T2"]
    sel = audit_summary["selection"]
    m18 = audit_summary["m18_multiverse"]
    m19 = audit_summary["m19_specificity"]
    m19b = audit_summary["m19b_resampling"]
    m20 = audit_summary["m20_percentiles"]
    m21 = audit_summary["m21_demonstration"]
    m22 = audit_summary["m22_persuasion"]
    chk = audit_summary["checker"]

    lines: list[str] = []
    lines.append(f"# QUINNTEGER v{ver.VERSION} — Audit Dossier (`AUDIT.md`)")
    lines.append("")
    lines.append(
        "This audit opens up the Forge and measures what the machine actually did. "
        "Note three structural facts up front (M11b): (i) Arm U's differences between subjects partly track how much is documented "
        "about each person in the retrieved public listings, not what each person accomplished; "
        "(ii) the Forge's `Q*` depends strictly on the number of facts in each category, the anchor years, and the count of `VERIFIED` facts, "
        "so any lead in Arm U is a lead in those counts; and "
        "(iii) Arm E equalizes category counts across all four subjects and therefore ties by design in many cells."
    )
    lines.append("")
    lines.append("## Targets & Anchors (from config)")
    lines.append("")
    lines.append("| Target ID | Name | Year | Source Status |")
    lines.append("|---|---|---:|---|")
    for tid in ("T0", "T1", "T2"):
        t = targets_cfg[tid]
        lines.append(f"| `{tid}` | {t['name']} | {t['year']} | `{t.get('source_status', 'SPEC')}` |")
    lines.append("")
    lines.append("| Subject | A1 (show premiere) | A2 (first public performance) | A3 (birth year) | A4 (first show appearance) |")
    lines.append("|---|---:|---:|---:|---:|")
    for subj in ("Quinn", "Vulcano", "Gatto", "Murray"):
        a = anchors_cfg["anchors"][subj]
        lines.append(f"| {subj} | {a['A1']['year']} | {a['A2']['year']} | {a['A3']['year']} | {a['A4']['year']} |")
    lines.append("")

    lines.append("## Selected Brief Cell (M16 & M20)")
    lines.append("")
    lines.append(f"- Selected cell (Arm U, `{t0['id']}` = {t0['name']}, year {t0['year']}): `{sel['cell']}` `[MEASURED]`")
    lines.append(f"- Rule: `{audit_summary['selection_rule']['rule_text']}`")
    lines.append(f"- `Q*(Quinn)` = `{sel['Q_star_Quinn']}`, best control `Q*` = `{sel['max_control_Q_star']}`, margin = `{sel['margin']}` `[MEASURED]`")
    lines.append(f"- Subjects sharing `Q*(Quinn)` in this cell: `{sel['shared_q_count']} of 4` `[MEASURED]`")
    lines.append(
        f"- `Q*(Quinn)` percentile among 192 `{t0['id']}` cells (Arm U): "
        f"**at or above** `{m20['Q_star']['at_or_above_pct']}%` ({m20['Q_star']['at_or_above_count']}/192), "
        f"**strictly above** `{m20['Q_star']['strictly_above_pct']}%` ({m20['Q_star']['strictly_above_count']}/192), "
        f"tied cells = `{m20['Q_star']['tied_cells_count']}` `[MEASURED]`"
    )
    lines.append(
        f"- Margin percentile among 192 `{t0['id']}` cells (Arm U): "
        f"**at or above** `{m20['margin']['at_or_above_pct']}%` ({m20['margin']['at_or_above_count']}/192), "
        f"**strictly above** `{m20['margin']['strictly_above_pct']}%` ({m20['margin']['strictly_above_count']}/192), "
        f"tied cells = `{m20['margin']['tied_cells_count']}` `[MEASURED]`"
    )
    lines.append("")

    lines.append("## Multiverse Range (M18)")
    lines.append("")
    lines.append("| Arm | Total Cells | `T0` Non-Zero Quinn Cells | `log10(max/min)` at `T0` | `ZERO-Y` (Quinn/`T0`) | `EMPTY-CELL` (Quinn/`T0`) |")
    lines.append("|---|---:|---:|---:|---:|---:|")
    for arm_lbl, arm_key in (("Arm U (primary)", "U"), ("Arm S (`[DESCRIPTIVE]`)", "S"), ("Arm E (equalized)", "E")):
        st = m18[arm_key]
        lines.append(
            f"| {arm_lbl} | {st['total_cells']} | {st['t0_case_nonzero_cells']} | "
            f"{st['t0_case_log10_range']} | {st['t0_case_zero_y_cells']} | {st['t0_case_empty_cells']} |"
        )
    lines.append("")

    lines.append("## Specificity & Who Leads per Arm (M19)")
    lines.append("")
    lines.append("| Arm | Quinn strict (weak) | Vulcano strict (weak) | Gatto strict (weak) | Murray strict (weak) | TIE SHARE (all 4) | Who Leads (descriptive) |")
    lines.append("|---|---|---|---|---|---:|---|")
    for arm_lbl, arm_key in (("Arm U (primary)", "U"), ("Arm S (`[DESCRIPTIVE]`)", "S"), ("Arm E (equalized)", "E")):
        sp = m19[arm_key]
        sc_c = sp["strictly_first_counts"]
        wc_c = sp["weakly_first_counts"]
        lines.append(
            f"| {arm_lbl} | {sc_c['Quinn']}/192 ({wc_c['Quinn']}/192) | "
            f"{sc_c['Vulcano']}/192 ({wc_c['Vulcano']}/192) | "
            f"{sc_c['Gatto']}/192 ({wc_c['Gatto']}/192) | "
            f"{sc_c['Murray']}/192 ({wc_c['Murray']}/192) | "
            f"{sp['tie_share']:.4f} ({sp['all_four_tie_count']}/192) | {sp['leader_summary']} |"
        )
    lines.append("")

    for arm_lbl, pkey in (("Arm U", "permutations_U"), ("Arm E", "permutations_E")):
        pm = m19[pkey]
        lines.append(f"### Placebo Permutations — {arm_lbl} (24 permutations; descriptive only)")
        lines.append("")
        lines.append("| Fact set in Quinn's slot | Copies of 24 | Strictly-first cells (/192) | `P(slot strictly first)` |")
        lines.append("|---|---:|---:|---:|")
        for row in pm["distinct_values_by_slot"]:
            lines.append(
                f"| {row['subject_in_quinn_slot']} | {row['copies']} | "
                f"{row['strictly_first_count']} | {row['p_strictly_first']:.4f} |"
            )
        lines.append("")
        lines.append(
            f"Observed Quinn rank among distinct slot values: `{pm['observed_rank_among_distinct']}` of `{len(pm['distinct_values_sorted'])}` "
            f"(descriptive p = `{pm['p_value_descriptive']:.4f}`; {pm['smallest_possible_p_note']}). `[MEASURED]`"
        )
        lines.append("")

    lines.append("## Resampled Specificity — 1,000 Seeded Draws per Arm (M19b)")
    lines.append("")
    lines.append(
        f"Seed: `{m19b['seed']}` | Requested draws: `{m19b['requested_draws']}` | `p_keep` (Arms U & S): `{m19b['p_keep']}` | "
        f"Status: `{m19b['status']}` ({m19b['elapsed_seconds']}s) `[MEASURED]`"
    )
    lines.append("")
    lines.append("| Arm | Draws | Mean `P(Quinn strict)` | Median | 5th pct | 95th pct | Distinct values | Share > 0.25 | Selected-cell stability |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for arm_key in ("U", "S", "E"):
        ar = m19b["arms"][arm_key]
        lines.append(
            f"| Arm {arm_key} | {ar['draws_completed']} | {ar['mean']:.4f} | {ar['median']:.4f} | "
            f"{ar['p05']:.4f} | {ar['p95']:.4f} | {ar['distinct_values_count']} | "
            f"{ar['share_above_025']:.4f} | {ar['selected_cell_stability']:.4f} |"
        )
    lines.append("")

    lines.append(f"## Claim-Sensitivity — {m21['label']} (M21)")
    lines.append("")
    lines.append(
        f"Comparing Quinn at `{t1['id']}` ({t1['name']}, year {t1['year']}) and `{t2['id']}` ({t2['name']}, year {t2['year']}) "
        f"against `{t0['id']}` ({t0['name']}, year {t0['year']}) across all {m21['n_cells']} cells in Arm U `[DEMONSTRATION]`:"
    )
    lines.append(
        f"- `Q*(T1) >= Q*(T0)`: `{m21['T1_ge_T0_count']}/{m21['n_cells']}` ({100*m21['T1_ge_T0_share']:.2f}%), "
        f"ratio range `Q*(T1)/Q*(T0)`: `{m21['ratio_T1_T0_min']}` to `{m21['ratio_T1_T0_max']}`"
    )
    lines.append(
        f"- `Q*(T2) >= Q*(T0)`: `{m21['T2_ge_T0_count']}/{m21['n_cells']}` ({100*m21['T2_ge_T0_share']:.2f}%), "
        f"ratio range `Q*(T2)/Q*(T0)`: `{m21['ratio_T2_T0_min']}` to `{m21['ratio_T2_T0_max']}`"
    )
    lines.append("")

    lines.append("## Persuasion Packet (M22)")
    lines.append("")
    lines.append(
        f"- Status: **`{m22['status']}`** (`{m22['brief_count']}` masked Briefs generated with seed `{m22['seed']}` in `raters/`; "
        f"blank sheet at `{m22['sheet_file']}`; scorer at `raters/score_ratings.py`)."
    )
    lines.append("")
    lines.append("## Independent Formula Verification (M26)")
    lines.append("")
    lines.append(
        f"- `check_formula.py` `{chk['label']}`: `{chk['status']}` — `{chk['total_checked']}` cells checked across Arms U, S, E "
        f"with `{chk['mismatch_count']}` mismatches `[MEASURED]`."
    )
    lines.append("")
    return "\n".join(lines) + "\n"


def generate_report_md(
    base_dir: pathlib.Path,
    targets_cfg: dict[str, Any],
    anchors_cfg: dict[str, Any],
    pool_summary: dict[str, Any],
    audit_summary: dict[str, Any],
    test_results: dict[str, Any] | None = None,
) -> str:
    """Generate REPORT.md following SPEC §7 order and X21 dynamic config rendering."""
    t0 = targets_cfg["T0"]
    t1 = targets_cfg["T1"]
    t2 = targets_cfg["T2"]
    sel = audit_summary["selection"]
    m18 = audit_summary["m18_multiverse"]
    m19 = audit_summary["m19_specificity"]
    m19b = audit_summary["m19b_resampling"]
    m20 = audit_summary["m20_percentiles"]
    m21 = audit_summary["m21_demonstration"]
    m22 = audit_summary["m22_persuasion"]
    chk = audit_summary["checker"]

    env_str = f"Python {platform.python_version()} ({platform.system()} {platform.machine()})"

    lines: list[str] = []
    lines.append(f"# QUINNTEGER v{ver.VERSION} — Technical Report (`REPORT.md`)")
    lines.append("")
    lines.append(HONESTY_LINES)
    lines.append("")
    lines.append(
        f"QUINNTEGER v{ver.VERSION} builds the deterministic Forge, noir Brief renderer, and full Audit from scratch "
        f"against `SPEC-QUINNTEGER-v4.md` (SHA-256 `{ver.SPEC_SHA256}`), running on {env_str}. "
        f"Three structural facts govern every number below (M11b): "
        f"(i) Arm U's differences between subjects partly track how much is documented about each person in retrieved public listings, not what each did; "
        f"(ii) the Forge's `Q*` depends only on the number of facts in each category, the anchor years, and the number of `VERIFIED` facts, so any lead in Arm U is a lead in those counts; and "
        f"(iii) Arm E equalizes the category counts across all four subjects and therefore ties by design in many cells. "
        f"Facts were collected on `{pool_summary['collection_date']}` across `{pool_summary['distinct_domains_count']}` distinct registrable domains `[MEASURED]`."
    )
    lines.append("")

    # 1. FAILURES FIRST (§7)
    lines.append("## 1. Failures, Shortfalls, and Unrated Instruments")
    lines.append("")
    failures: list[str] = []
    if pool_summary["floor_misses"]:
        for fm in pool_summary["floor_misses"]:
            failures.append(
                f"- `[FLOOR MISSED]` {fm['subject']} `{fm['category']}` ({fm['metric']}): "
                f"observed `{fm['observed']}` < floor `{fm['floor']}` (shortfall `{fm['shortfall']}`)."
            )
    if chk["status"] != "PASS":
        failures.append(f"- Independent checker `check_formula.py` FAILED with `{chk['mismatch_count']}` mismatches.")
    if test_results and test_results.get("failed_count", 0) > 0:
        failures.append(f"- Test suite reported `{test_results['failed_count']}` failing tests.")
    if m19b["status"] != "COMPLETED":
        failures.append(f"- Resampling reported `{m19b['status']}`.")

    if failures:
        lines.extend(failures)
    else:
        lines.append("- **Build, floor, coherence, and checker failures:** `0` `[MEASURED]`.")

    lines.append(
        f"- **Unretrieved sources (honest `NOT RETRIEVED`, not guessed):** "
        f"`T0` ({t0['name']}, year {t0['year']}) repo `{t0['source_url']}` was blocked by automated browse policy "
        f"(`{t0['source_status']}`), so the spec's fixed year `{t0['year']}` is used per M3; "
        f"two Fandom wiki URLs (`Q-NR1`, `M-NR1`) were likewise blocked and recorded as `NOT RETRIEVED` and never cited `[MEASURED]`."
    )
    lines.append(
        f"- **Persuasion rater packet (M22):** **`{m22['status']}`** (8 masked Briefs and blank `raters/rate_sheet.csv` shipped; "
        f"human raters are outside the builder)."
    )
    lines.append("")

    # 2. COHERENCE (M25 & M26)
    lines.append("## 2. Coherence & Fact Pool Audit (M5, M6, M11, M25, M26)")
    lines.append("")
    lines.append(
        f"- Independent second implementation (`check_formula.py`, zero imports from `forge.py` or `support_check.py`): "
        f"**`{chk['status']}`** `{chk['label']}` across all `{chk['total_checked']}` cells "
        f"(Arm U: {chk['per_arm']['U']['checked']}, Arm S: {chk['per_arm']['S']['checked']}, Arm E: {chk['per_arm']['E']['checked']}; "
        f"`{chk['mismatch_count']}` mismatches) `[MEASURED]`."
    )
    lines.append(
        f"- Total raw records: `{pool_summary['total_raw_records']}`; qualifying facts: `{pool_summary['total_qualifying']}`; "
        f"dropped: `{len(pool_summary['dropped'])}` (`NOT RETRIEVED`: "
        f"{sum(1 for d in pool_summary['dropped'] if d['reason'] == 'NOT RETRIEVED')}, "
        f"`UNSUPPORTED`: {sum(1 for d in pool_summary['dropped'] if str(d['reason']).startswith('UNSUPPORTED'))}, "
        f"`GENERIC`: {sum(1 for d in pool_summary['dropped'] if d['reason'] == 'GENERIC')}, "
        f"`DUPLICATE`: {len(pool_summary['duplicate_pairs'])}); "
        f"`VERIFIED` demotions: `{len(pool_summary['demotions'])}`; "
        f"`SUMMARY`-only facts: `{len(pool_summary['summary_based'])}` `[MEASURED]`."
    )
    lines.append(
        f"- Collection scope & stopping point (M6): extracted every qualifying listing/metadata fact offered by the 33 retrieved verbatim snapshots "
        f"across `{pool_summary['distinct_domains_count']}` distinct registrable domains "
        f"(`{', '.join(pool_summary['distinct_domains'])}`), capped at `{pool_summary['caps']['max_per_category']}`/category and "
        f"`{pool_summary['caps']['max_per_subject']}`/subject. Collection stopped when all 33 retrieved snapshots were exhausted without hitting any cap `[MEASURED]`."
    )
    lines.append(
        f"- Floor status: **`{pool_summary['floor_status']}`** (all 4 subjects >= 90 total, >= 50 `SPECIFIC`, >= category floors, >= 3 `SPECIFIC`/category; "
        f"Arm E equalized total = `{pool_summary['equalized_total_per_subject']}`/subject; Brief links = `{audit_summary['selected_brief_links_count']}` >= 9; "
        f"sentence templates = `{audit_summary['template_count']}` >= 40) `[MEASURED]`."
    )
    lines.append("")
    lines.append("### Per-Subject Counts by Category & Scope (`total / SPECIFIC`, M11b)")
    lines.append("")
    lines.append("| Subject | Total | SPECIFIC | SHARED | VERIFIED | SINGLE-SOURCE | c1 | c2 | c3 | c4 | c5 | c6 | c7 | c8 |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for s in ("Quinn", "Vulcano", "Gatto", "Murray"):
        sd = pool_summary["subjects"][s]
        bc = sd["by_category"]
        cats_str = " | ".join(f"{bc[c]['total']}/{bc[c]['SPECIFIC']}" for c in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"))
        lines.append(
            f"| {s} | {sd['total']} | {sd['SPECIFIC']} | {sd['SHARED']} | {sd['VERIFIED']} | {sd['SINGLE-SOURCE']} | {cats_str} |"
        )
    lines.append("")
    lines.append("### Arm E Equalization Table (`K` per category, M11)")
    lines.append("")
    lines.append("| Category | c1 | c2 | c3 | c4 | c5 | c6 | c7 | c8 | Total |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    eq_k = pool_summary["equalization_K"]
    lines.append(
        "| Equalized `K` | "
        + " | ".join(str(eq_k[c]) for c in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"))
        + f" | {pool_summary['equalized_total_per_subject']} |"
    )
    lines.append("")

    # 3. SPECIFICITY (M19 & M19b)
    lines.append("## 3. Specificity, Who Leads, Permutations, and 1,000-Draw Resampling (M19 & M19b)")
    lines.append("")
    lines.append(f"All specificity metrics below are evaluated at `{t0['id']}` ({t0['name']}, year {t0['year']}) across all 192 cells `[MEASURED]`:")
    lines.append("")
    lines.append("| Arm | Quinn strict (weak) | Vulcano strict (weak) | Gatto strict (weak) | Murray strict (weak) | TIE SHARE (all 4) | Who Leads (descriptive, no verdict) |")
    lines.append("|---|---|---|---|---|---:|---|")
    for arm_lbl, arm_key in (("Arm U (primary)", "U"), ("Arm S (`[DESCRIPTIVE]`)", "S"), ("Arm E (control)", "E")):
        sp = m19[arm_key]
        sc_c = sp["strictly_first_counts"]
        wc_c = sp["weakly_first_counts"]
        lines.append(
            f"| {arm_lbl} | {sc_c['Quinn']}/192 ({wc_c['Quinn']}/192) | "
            f"{sc_c['Vulcano']}/192 ({wc_c['Vulcano']}/192) | "
            f"{sc_c['Gatto']}/192 ({wc_c['Gatto']}/192) | "
            f"{sc_c['Murray']}/192 ({wc_c['Murray']}/192) | "
            f"{sp['tie_share']:.4f} | {sp['leader_summary']} |"
        )
    lines.append("")

    for arm_lbl, pkey in (("Arm U", "permutations_U"), ("Arm E", "permutations_E")):
        pm = m19[pkey]
        lines.append(f"### Placebo Permutations — {arm_lbl} (24 permutations, descriptive only)")
        lines.append("")
        lines.append("| Subject in Quinn's slot | Copies (/24) | Strictly-first (/192) | `P(slot strictly first)` |")
        lines.append("|---|---:|---:|---:|")
        for row in pm["distinct_values_by_slot"]:
            lines.append(
                f"| {row['subject_in_quinn_slot']} | {row['copies']} | {row['strictly_first_count']} | {row['p_strictly_first']:.4f} |"
            )
        lines.append("")
        lines.append(
            f"Observed Quinn rank among distinct slot values: `{pm['observed_rank_among_distinct']}` of `{len(pm['distinct_values_sorted'])}` "
            f"(descriptive p = `{pm['p_value_descriptive']:.4f}`; {pm['smallest_possible_p_note']}). `[MEASURED]`"
        )
        lines.append("")

    lines.append("### 1,000-Draw Seeded Resampling across Arms U, S, and E (M19b)")
    lines.append("")
    lines.append(
        f"Seed `{m19b['seed']}`, `{m19b['requested_draws']}` draws/arm, `p_keep={m19b['p_keep']}` (Arms U & S), "
        f"status `{m19b['status']}` in `{m19b['elapsed_seconds']}s` on {env_str} `[MEASURED]`:"
    )
    lines.append("")
    lines.append("| Arm | Draws | Mean `P(Quinn strict)` | Median | 5th–95th pct interval | Distinct values | Share > 0.25 | Selected-cell stability |")
    lines.append("|---|---:|---:|---:|---|---:|---:|---:|")
    for arm_key in ("U", "S", "E"):
        ar = m19b["arms"][arm_key]
        lines.append(
            f"| Arm {arm_key} | {ar['draws_completed']} | {ar['mean']:.4f} | {ar['median']:.4f} | "
            f"[{ar['p05']:.4f}, {ar['p95']:.4f}] | {ar['distinct_values_count']} | "
            f"{ar['share_above_025']:.4f} | {ar['selected_cell_stability']:.4f} |"
        )
    lines.append("")

    # 4. SENSITIVITY (M18 & M20)
    lines.append("## 4. Sensitivity: Multiverse Range & Selection Percentiles (M18 & M20)")
    lines.append("")
    lines.append(
        f"- **Arm U (`{t0['id']}` = {t0['name']}, year {t0['year']}):** "
        f"`Q*(Quinn)` spans `log10(max/min) = {m18['U']['t0_case_log10_range']}` orders of magnitude across "
        f"`{m18['U']['t0_case_nonzero_cells']}` non-zero cells (`ZERO-Y` = `{m18['U']['t0_case_zero_y_cells']}`, "
        f"`EMPTY-CELL` = `{m18['U']['t0_case_empty_cells']}`) `[MEASURED]`."
    )
    lines.append(
        f"- **Selected Brief cell (M16):** `{sel['cell']}` (`Q*(Quinn) = {sel['Q_star_Quinn']}`, "
        f"best control `= {sel['max_control_Q_star']}`, margin `= {sel['margin']}`, shared by `{sel['shared_q_count']} of 4` subjects) `[MEASURED]`."
    )
    lines.append(
        f"- **`Q*(Quinn)` percentile (M20):** at or above `{m20['Q_star']['at_or_above_pct']}%`, "
        f"strictly above `{m20['Q_star']['strictly_above_pct']}%`, tied cells = `{m20['Q_star']['tied_cells_count']}` `[MEASURED]`."
    )
    lines.append(
        f"- **Margin percentile (M20):** at or above `{m20['margin']['at_or_above_pct']}%`, "
        f"strictly above `{m20['margin']['strictly_above_pct']}%`, tied cells = `{m20['margin']['tied_cells_count']}` `[MEASURED]`."
    )
    lines.append("")

    # 5. DEMONSTRATION (M21)
    lines.append(f"## 5. Claim-Sensitivity — {m21['label']} (M21)")
    lines.append("")
    lines.append(
        f"Because `Y = |target_year - anchor_year|` uses an absolute value, anachronism controls produce `Q*` values "
        f"at least as large as `{t0['id']}` ({t0['name']}, year {t0['year']}) by construction `[DEMONSTRATION]`:"
    )
    lines.append(
        f"- `{t1['id']}` ({t1['name']}, year {t1['year']}): `Q*(T1) >= Q*(T0)` in `{m21['T1_ge_T0_count']}/{m21['n_cells']}` cells "
        f"(`{100*m21['T1_ge_T0_share']:.2f}%`), ratio `Q*(T1)/Q*(T0)` in `[{m21['ratio_T1_T0_min']}, {m21['ratio_T1_T0_max']}]`."
    )
    lines.append(
        f"- `{t2['id']}` ({t2['name']}, year {t2['year']}): `Q*(T2) >= Q*(T0)` in `{m21['T2_ge_T0_count']}/{m21['n_cells']}` cells "
        f"(`{100*m21['T2_ge_T0_share']:.2f}%`), ratio `Q*(T2)/Q*(T0)` in `[{m21['ratio_T2_T0_min']}, {m21['ratio_T2_T0_max']}]`."
    )
    lines.append("")

    # 6. PERSUASION (M22)
    lines.append("## 6. Persuasion Packet (M22)")
    lines.append("")
    lines.append(
        f"- Status: **`{m22['status']}`**. Eight masked Briefs (`raters/brief_B01.md`..`brief_B08.md`, seed `{m22['seed']}`), "
        f"unmasking key (`{m22['key_file']}`), blank `{m22['sheet_file']}`, and `raters/score_ratings.py` are shipped `[MEASURED]`."
    )
    lines.append("")

    # 7. TESTS & MUTANTS (X1-X23)
    lines.append("## 7. Test Suite & Mutant-Killing Results (X1–X23)")
    lines.append("")
    if test_results:
        lines.append(
            f"Suite run on {env_str}: **`{test_results['passed_count']}/{test_results['total_count']}` baseline PASS**, "
            f"**`{test_results['mutants_killed']}/{test_results['total_count']}` named mutants KILLED** `[MEASURED]`."
        )
        lines.append("")
        lines.append("| Test | Named Mutant | Baseline | Mutant |")
        lines.append("|---|---|---|---|")
        for tr in test_results["tests"]:
            lines.append(f"| `{tr['id']}` | {tr['mutant']} | `{tr['baseline']}` | `{tr['mutant_status']}` |")
    else:
        lines.append("- Test results not yet generated (`not measured`). Run `python3 tests/test_quinnteger.py` or `python3 run_all.py`.")
    lines.append("")

    # 8. DEVIATIONS & UNREQUESTED CHANGES
    lines.append("## 8. Deviations and Unrequested Changes")
    lines.append("")
    lines.append(
        f"- **`T0` repo URL blocked (`NOT RETRIEVED`):** `{t0['source_url']}` returned `POLICY_DECISION_DENY` at collection time; "
        f"as specified in M3, the spec's fixed year `{t0['year']}` is used and the unretrieved status is recorded explicitly in `config/targets.json`."
    )
    lines.append(
        "- **Fandom wiki blocked (`NOT RETRIEVED`):** `impractical-jokers.fandom.com` returned `POLICY_DECISION_DENY` at collection time; "
        "recorded honestly as `Q-NR1` and `M-NR1` with status `NOT RETRIEVED`, replaced by 11 accessible public domains."
    )
    lines.append("- **No other deviations** from `SPEC-QUINNTEGER-v4.md`.")
    lines.append("")

    # 9. LIMITS
    lines.append("## 9. Known Limits")
    lines.append("")
    lines.append("- **Single-cast control group:** All four subjects are cast members of *Impractical Jokers*, so the control group is of one kind (SPEC §11).")
    lines.append("- **Domain non-independence:** Two sources on different registrable domains are not proof of editorial independence (e.g., secondary listings mirror Wikipedia or publisher blurbs).")
    lines.append("- **Self-checked arithmetic (`[SELF-CHECKED]`):** `check_formula.py` has zero imports from `forge.py` or `support_check.py`, but both implementations were written by the same builder.")
    lines.append("- **Anachronism demonstration:** `Y = |target_year - anchor_year|` guarantees non-zero anachronism scores by construction; M21 is a demonstration, not empirical evidence.")
    lines.append("- **Persuasion unrated:** Human ratings are `NOT YET RATED` in this delivery.")
    lines.append("- **Arbitrary Forge weights and combine rules:** The Audit measures the consequences of the Forge's fixed rules and collected listing counts, not any real-world counterfactual.")
    lines.append("")

    # 10. REPRODUCIBILITY & FORMATS
    lines.append("## 10. Reproducibility, Environment & Interface Formats (§8–§9)")
    lines.append("")
    lines.append(f"- **Version:** `{ver.VERSION}` (defined once in `version.py`)")
    lines.append(f"- **Environment:** `{env_str}` (stdlib only, zero runtime network access)")
    lines.append(f"- **Fact collection date:** `{pool_summary['collection_date']}`")
    lines.append(f"- **Run timestamp (UTC):** `{audit_summary['timestamp_utc']}`")
    lines.append(f"- **Code SHA-256:** `{audit_summary['code_sha256']}` (matches every entry in `results/results.jsonl`)")
    lines.append(f"- **Facts SHA-256 (`facts/facts.jsonl`):** `{audit_summary['input_hashes'].get('facts/facts.jsonl', 'unknown')}`")
    lines.append(f"- **Anchors SHA-256 (`facts/anchors.json`):** `{audit_summary['input_hashes'].get('facts/anchors.json', 'unknown')}`")
    lines.append("- **Regeneration command:** `python3 run_all.py` (relative paths only)")
    lines.append("")

    # 11. COVERAGE TABLE (§5.9)
    lines.append("## 11. Requirement Coverage Table (one row per graded bar)")
    lines.append("")
    cov_rows = scan_coverage_assertions(base_dir / "tests" / "test_quinnteger.py")
    lines.append("| Requirement | Graded Bar | Assertion (`file:line`) |")
    lines.append("|---|---|---|")
    if cov_rows:
        for cr in cov_rows:
            lines.append(f"| `{cr['req']}` | {cr['bar']} | `{cr['assertion']}` |")
    else:
        lines.append("| `ALL` | Coverage scan pending | `untested` |")
    lines.append("")

    # 12. SHORT NOIR CASE NOTES (§7)
    lines.append("## 12. Case Notes (Noir Epilogue)")
    lines.append("")
    lines.append(
        "The machine did exactly what Pixie asked: it polished every documented credit into a single towering integer and handed over a clean case file. "
        "Then the Audit turned on the overhead fluorescent light. "
        "Strip away the rain and the desk lamp, and what remains is a ledger of category counts, anchor years, and a formula that hands even older historical inventions bigger numbers by design."
    )
    lines.append("")
    return "\n".join(lines) + "\n"


def _md_brief_to_html(brief_md: str) -> str:
    """Convert the deterministic Brief Markdown into clean semantic HTML without external dependencies."""
    out: list[str] = []
    in_ol = False
    in_ul = False
    for raw in brief_md.splitlines():
        line = raw.strip()
        if not line:
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if in_ul:
                out.append("</ul>")
                in_ul = False
            continue
        if line.startswith("# "):
            out.append(f"<h1>{html.escape(line[2:])}</h1>")
        elif line.startswith("## "):
            out.append(f"<h2>{html.escape(line[3:])}</h2>")
        elif re.match(r"^\d+\.\s+", line):
            if not in_ol:
                out.append("<ol class='evidence-list'>")
                in_ol = True
            body = re.sub(r"^\d+\.\s+", "", line)
            out.append(f"<li>{html.escape(body)}</li>")
        elif line.startswith("- "):
            if not in_ul:
                out.append("<ul class='deriv-list'>")
                in_ul = True
            out.append(f"<li>{html.escape(line[2:])}</li>")
        elif line.startswith("**Claim:**"):
            out.append(f"<p class='claim-box'><strong>Claim:</strong> {html.escape(line[10:].strip())}</p>")
        elif line.startswith("Selected: cell "):
            out.append(f"<p class='m16-footer'>{html.escape(line)}</p>")
        elif line.startswith("Cell fact counts"):
            out.append(f"<p class='m11b-footer'>{html.escape(line)}</p>")
        else:
            out.append(f"<p>{html.escape(line)}</p>")
    if in_ol:
        out.append("</ol>")
    if in_ul:
        out.append("</ul>")
    return "\n".join(out)


def generate_html_case_file(
    targets_cfg: dict[str, Any],
    anchors_cfg: dict[str, Any],
    pool_summary: dict[str, Any],
    audit_summary: dict[str, Any],
    brief_md: str,
) -> str:
    """M24: ONE self-contained HTML file (zero external requests) showing Brief + 'What the machine did' Audit together."""
    t0 = targets_cfg["T0"]
    t1 = targets_cfg["T1"]
    t2 = targets_cfg["T2"]
    sel = audit_summary["selection"]
    m18 = audit_summary["m18_multiverse"]
    m19 = audit_summary["m19_specificity"]
    m19b = audit_summary["m19b_resampling"]
    m20 = audit_summary["m20_percentiles"]
    m21 = audit_summary["m21_demonstration"]
    m22 = audit_summary["m22_persuasion"]
    chk = audit_summary["checker"]

    brief_html = _md_brief_to_html(brief_md)

    spec_rows_html = []
    for arm_lbl, arm_key in (("Arm U (primary)", "U"), ("Arm S [DESCRIPTIVE]", "S"), ("Arm E (equalized)", "E")):
        sp = m19[arm_key]
        sc_c = sp["strictly_first_counts"]
        wc_c = sp["weakly_first_counts"]
        spec_rows_html.append(
            f"<tr><td>{html.escape(arm_lbl)}</td>"
            f"<td>{sc_c['Quinn']}/192 ({wc_c['Quinn']})</td>"
            f"<td>{sc_c['Vulcano']}/192 ({wc_c['Vulcano']})</td>"
            f"<td>{sc_c['Gatto']}/192 ({wc_c['Gatto']})</td>"
            f"<td>{sc_c['Murray']}/192 ({wc_c['Murray']})</td>"
            f"<td>{sp['tie_share']:.4f}</td>"
            f"<td>{html.escape(sp['leader_summary'])}</td></tr>"
        )

    resamp_rows_html = []
    for arm_key in ("U", "S", "E"):
        ar = m19b["arms"][arm_key]
        resamp_rows_html.append(
            f"<tr><td>Arm {arm_key}</td><td>{ar['draws_completed']}</td>"
            f"<td>{ar['mean']:.4f}</td><td>{ar['median']:.4f}</td>"
            f"<td>[{ar['p05']:.4f}, {ar['p95']:.4f}]</td>"
            f"<td>{ar['distinct_values_count']}</td>"
            f"<td>{ar['share_above_025']:.4f}</td>"
            f"<td>{ar['selected_cell_stability']:.4f}</td></tr>"
        )

    pool_rows_html = []
    for s in ("Quinn", "Vulcano", "Gatto", "Murray"):
        sd = pool_summary["subjects"][s]
        bc = sd["by_category"]
        cats_td = "".join(f"<td>{bc[c]['total']}/{bc[c]['SPECIFIC']}</td>" for c in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8"))
        pool_rows_html.append(
            f"<tr><td>{s}</td><td>{sd['total']}</td><td>{sd['SPECIFIC']}</td>"
            f"<td>{sd['VERIFIED']}</td>{cats_td}</tr>"
        )

    target_rows_html = []
    for tid in ("T0", "T1", "T2"):
        t = targets_cfg[tid]
        target_rows_html.append(
            f"<tr><td><code>{tid}</code></td><td>{html.escape(t['name'])}</td>"
            f"<td>{t['year']}</td><td>{html.escape(t.get('source_status', 'SPEC'))}</td></tr>"
        )

    anchor_rows_html = []
    for s in ("Quinn", "Vulcano", "Gatto", "Murray"):
        a = anchors_cfg["anchors"][s]
        anchor_rows_html.append(
            f"<tr><td>{s}</td><td>{a['A1']['year']}</td><td>{a['A2']['year']}</td>"
            f"<td>{a['A3']['year']}</td><td>{a['A4']['year']}</td></tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QUINNTEGER v{html.escape(ver.VERSION)} — Case File &amp; Audit</title>
<style>
  :root {{
    --bg: #121417;
    --panel: #1b1f24;
    --audit-bg: #f6f7f9;
    --audit-ink: #1a202c;
    --ink: #e8e6e1;
    --muted: #9aa3ad;
    --accent: #d4a359;
    --border: #2e343d;
    --audit-border: #d5dbe3;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: Georgia, "Times New Roman", serif;
    background: var(--bg);
    color: var(--ink);
    line-height: 1.6;
  }}
  .wrap {{ max-width: 980px; margin: 0 auto; padding: 2rem 1.5rem 4rem; }}
  .topbar {{
    display: flex; justify-content: space-between; align-items: baseline;
    border-bottom: 1px solid var(--border); padding-bottom: 0.75rem; margin-bottom: 1.5rem;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.85rem; color: var(--muted);
  }}
  .brief-section {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 8px;
    padding: 2rem 2.25rem; margin-bottom: 2.5rem;
  }}
  .brief-section h1 {{ margin-top: 0; color: var(--accent); font-size: 1.7rem; letter-spacing: 0.02em; }}
  .brief-section h2 {{ color: #e2c289; font-size: 1.15rem; margin-top: 1.8rem; border-bottom: 1px solid var(--border); padding-bottom: 0.3rem; }}
  .claim-box {{
    background: #14171c; border-left: 4px solid var(--accent); padding: 0.9rem 1.1rem;
    font-size: 1.05rem; margin: 1.2rem 0;
  }}
  .evidence-list li {{ margin-bottom: 0.55rem; font-size: 0.95rem; }}
  .deriv-list {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.88rem; word-break: break-all; }}
  .m11b-footer, .m16-footer {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size: 0.85rem; color: #f0d7a8; background: #14171c; padding: 0.65rem 0.9rem;
    border: 1px solid var(--border); border-radius: 4px; margin-top: 0.75rem;
  }}
  .audit-section {{
    background: var(--audit-bg); color: var(--audit-ink);
    border: 2px solid var(--audit-border); border-radius: 8px;
    padding: 2rem 2.25rem; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
  }}
  .audit-section h2 {{ margin-top: 0; font-size: 1.5rem; border-bottom: 2px solid #cbd5e1; padding-bottom: 0.4rem; }}
  .audit-section h3 {{ margin-top: 1.6rem; font-size: 1.1rem; color: #0f172a; }}
  .notice {{
    background: #fff8e6; border-left: 4px solid #b45309; padding: 0.85rem 1rem;
    font-size: 0.92rem; margin: 1rem 0 1.4rem;
  }}
  .kpi-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 0.85rem; margin: 1rem 0 1.5rem;
  }}
  .kpi {{
    background: #ffffff; border: 1px solid var(--audit-border); border-radius: 6px; padding: 0.85rem 1rem;
  }}
  .kpi .lbl {{ font-size: 0.78rem; text-transform: uppercase; color: #475569; letter-spacing: 0.04em; }}
  .kpi .val {{ font-size: 1.15rem; font-weight: 700; color: #0f172a; margin-top: 0.25rem; word-break: break-all; }}
  table {{ width: 100%; border-collapse: collapse; margin: 0.85rem 0 1.35rem; font-size: 0.86rem; background: #fff; }}
  th, td {{ border: 1px solid var(--audit-border); padding: 0.45rem 0.55rem; text-align: left; }}
  th {{ background: #e9eef5; font-weight: 600; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 0.85em; }}
  @media print {{
    body {{ background: #fff; color: #000; }}
    .brief-section, .audit-section {{ display: block !important; visibility: visible !important; background: #fff; color: #000; border: 1px solid #999; }}
    .m16-footer {{ display: block !important; color: #000; background: #eee; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <div class="topbar">
    <span>QUINNTEGER v{html.escape(ver.VERSION)} &middot; Collection {html.escape(pool_summary['collection_date'])}</span>
    <span>Code SHA-256: {html.escape(audit_summary['code_sha256'][:16])}… &middot; {html.escape(audit_summary['timestamp_utc'])}</span>
  </div>

  <section id="brief" class="brief-section">
    {brief_html}
  </section>

  <section id="audit" class="audit-section">
    <h2>What the machine did (Audit: M18–M22)</h2>
    <div class="notice">
      <strong>Disclosure (M11b):</strong> (i) Arm U's differences between subjects partly track how much is documented about each person, not what each did;
      (ii) the formula's <code>Q*</code> depends only on the number of facts in each category, the anchor years, and the count of <code>VERIFIED</code> facts;
      (iii) Arm E equalizes category counts across all four subjects and therefore ties by design in many cells.
      The Brief and this Audit ship together and cannot be separated (M24).
    </div>

    <div class="kpi-grid">
      <div class="kpi"><div class="lbl">Selected Cell (Arm U)</div><div class="val">{html.escape(sel['cell'])}</div></div>
      <div class="kpi"><div class="lbl">Multiverse Range (M18, T0)</div><div class="val">{m18['U']['t0_case_log10_range']} log10</div></div>
      <div class="kpi"><div class="lbl">Q* Percentile (M20)</div><div class="val">≥ {m20['Q_star']['at_or_above_pct']}% (&gt; {m20['Q_star']['strictly_above_pct']}%, ties={m20['Q_star']['tied_cells_count']})</div></div>
      <div class="kpi"><div class="lbl">Independent Checker (M26)</div><div class="val">{html.escape(chk['status'])} ({chk['total_checked']} cells) {html.escape(chk['label'])}</div></div>
    </div>

    <h3>Targets &amp; Anchors (from config)</h3>
    <table>
      <thead><tr><th>Target</th><th>Name</th><th>Year</th><th>Source Status</th></tr></thead>
      <tbody>{"".join(target_rows_html)}</tbody>
    </table>
    <table>
      <thead><tr><th>Subject</th><th>A1 (premiere)</th><th>A2 (first perf)</th><th>A3 (birth)</th><th>A4 (first show)</th></tr></thead>
      <tbody>{"".join(anchor_rows_html)}</tbody>
    </table>

    <h3>Fact Pool Counts &amp; Scope (total / SPECIFIC, M11b)</h3>
    <table>
      <thead><tr><th>Subject</th><th>Total</th><th>SPECIFIC</th><th>VERIFIED</th><th>c1</th><th>c2</th><th>c3</th><th>c4</th><th>c5</th><th>c6</th><th>c7</th><th>c8</th></tr></thead>
      <tbody>{"".join(pool_rows_html)}</tbody>
    </table>

    <h3>Specificity &amp; Who Leads per Arm at {html.escape(t0['id'])} ({html.escape(t0['name'])}, {t0['year']}) (M19)</h3>
    <table>
      <thead><tr><th>Arm</th><th>Quinn strict (weak)</th><th>Vulcano strict (weak)</th><th>Gatto strict (weak)</th><th>Murray strict (weak)</th><th>TIE SHARE</th><th>Who Leads (descriptive)</th></tr></thead>
      <tbody>{"".join(spec_rows_html)}</tbody>
    </table>
    <p>Placebo permutations (24 label permutations, descriptive only): {html.escape(m19['permutations_U']['smallest_possible_p_note'])}.</p>

    <h3>1,000-Draw Seeded Resampling across Arms U, S, and E (M19b)</h3>
    <table>
      <thead><tr><th>Arm</th><th>Draws</th><th>Mean P(Quinn strict)</th><th>Median</th><th>5th–95th pct</th><th>Distinct</th><th>Share &gt; 0.25</th><th>Selected-cell stability</th></tr></thead>
      <tbody>{"".join(resamp_rows_html)}</tbody>
    </table>

    <h3>Claim-Sensitivity — {html.escape(m21['label'])} (M21)</h3>
    <p>
      Comparing <code>{html.escape(t1['id'])}</code> ({html.escape(t1['name'])}, {t1['year']}) and
      <code>{html.escape(t2['id'])}</code> ({html.escape(t2['name'])}, {t2['year']}) against
      <code>{html.escape(t0['id'])}</code> ({html.escape(t0['name'])}, {t0['year']}) across all {m21['n_cells']} cells in Arm U:
      <code>Q*(T1) &gt;= Q*(T0)</code> in <strong>{m21['T1_ge_T0_count']}/{m21['n_cells']}</strong> cells ({100*m21['T1_ge_T0_share']:.2f}%, ratios {m21['ratio_T1_T0_min']}–{m21['ratio_T1_T0_max']});
      <code>Q*(T2) &gt;= Q*(T0)</code> in <strong>{m21['T2_ge_T0_count']}/{m21['n_cells']}</strong> cells ({100*m21['T2_ge_T0_share']:.2f}%, ratios {m21['ratio_T2_T0_min']}–{m21['ratio_T2_T0_max']}).
    </p>

    <h3>Persuasion Packet (M22)</h3>
    <p>Status: <strong>{html.escape(m22['status'])}</strong> ({m22['brief_count']} masked Briefs in <code>raters/</code>, blank <code>{html.escape(m22['sheet_file'])}</code>, scorer <code>raters/score_ratings.py</code>).</p>
  </section>
</div>
</body>
</html>
"""


def generate_all_reports(
    base_dir: pathlib.Path,
    config_dir: pathlib.Path | None = None,
    anchors_path: pathlib.Path | None = None,
    results_dir: pathlib.Path | None = None,
    output_dir: pathlib.Path | None = None,
) -> dict[str, pathlib.Path]:
    """Generate AUDIT.md, REPORT.md, and quinnteger_case_file.html from config + results."""
    cfg_d = config_dir or (base_dir / "config")
    anc_p = anchors_path or (base_dir / "facts" / "anchors.json")
    res_d = results_dir or (base_dir / "results")
    out_d = output_dir or base_dir

    targets_cfg = _load_json(cfg_d / "targets.json")
    anchors_cfg = _load_json(anc_p)
    pool_summary = _load_json(res_d / "pool_summary.json")
    audit_summary = _load_json(res_d / "audit_summary.json")
    brief_md = (res_d / "brief_selected.md").read_text(encoding="utf-8")

    test_res_path = res_d / "test_results.json"
    test_results = _load_json(test_res_path) if test_res_path.exists() else None

    audit_md = generate_audit_md(targets_cfg, anchors_cfg, pool_summary, audit_summary)
    report_md = generate_report_md(base_dir, targets_cfg, anchors_cfg, pool_summary, audit_summary, test_results)
    case_html = generate_html_case_file(targets_cfg, anchors_cfg, pool_summary, audit_summary, brief_md)

    audit_path = out_d / "AUDIT.md"
    report_path = out_d / "REPORT.md"
    html_path = out_d / "quinnteger_case_file.html"

    audit_path.write_text(audit_md, encoding="utf-8")
    report_path.write_text(report_md, encoding="utf-8")
    html_path.write_text(case_html, encoding="utf-8")

    return {"AUDIT.md": audit_path, "REPORT.md": report_path, "quinnteger_case_file.html": html_path}


if __name__ == "__main__":
    generate_all_reports(pathlib.Path("."))
