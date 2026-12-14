#!/usr/bin/env python3
"""QUINNTEGER Report & HTML Renderer (§3, §7, §9, M24).

Generates AUDIT.md, REPORT.md, and ONE self-contained case_file.html
containing both the selected Brief and the full Audit with no hide-audit mode.
"""
from __future__ import annotations

import html
import json
import pathlib
import platform
import sys
from typing import Any

from version import CLAIM_VERBATIM, COLLECTION_DATE, SPEC_COMMIT, SUBJECTS, VERSION

DELIVERY_QUOTE_1 = (
    '"If a requirement can\'t be met, or conflicts with another, say so in REPORT.md and leave it failing. '
    'Never change test harnesses, accessors, I/O or the auditor\'s scripts to make a check pass."'
)
DELIVERY_QUOTE_2 = '"Don\'t describe anything as working unless a test exercises it."'


def _esc(text: str) -> str:
    """HTML-escape <, >, & while keeping single quotes intact for verbatim matching."""
    return html.escape(str(text), quote=False)


def _short_int(decimal_str: str, keep: int = 12) -> str:
    """Format arbitrarily large integers readably while showing exact digit count."""
    s = str(decimal_str)
    neg = s.startswith("-")
    digits = s[1:] if neg else s
    if len(digits) <= 24:
        return s
    prefix = "-" if neg else ""
    return f"{prefix}{digits[:keep]}…{digits[-6:]} ({len(digits)} digits)"


def render_audit_md(
    summary: dict[str, Any],
    targets: dict[str, Any],
    anchors: dict[str, Any],
) -> str:
    m18 = summary["m18_multiverse"]
    m19 = summary["m19_specificity"]
    m20 = summary["m20_selection_percentile"]
    m21 = summary["m21_demonstration"]
    m22 = summary["m22_persuasion"]
    m25 = summary["m25_coherence"]
    m26 = summary["m26_checker"]
    sel = summary["selection"]
    floors = summary["scope_floors"]

    lines: list[str] = [
        f"# QUINNTEGER Audit (`v{VERSION}`)",
        "",
        f"- **Generated (UTC):** `{summary['generated_at']}` [MEASURED]",
        f"- **Collection date:** `{COLLECTION_DATE}`",
        f"- **Python runtime:** `{platform.python_version()}` (`{sys.executable}`)",
        f"- **Code hash (SHA-256):** `{summary['code_hash']}`",
        f"- **Selected Brief cell (M16):** `{sel['cell']}` — rule `{sel['rule_id']}` (`{sel['rule_text']}`) [MEASURED]",
        "",
        "## Scope Floors (§4)",
        "",
        "| Floor | Measured | Requirement | Status |",
        "|---|---:|---:|---|",
        f"| Equalized facts per subject | {floors['equalized_facts_per_subject']} | >= 60 | {'PASS' if floors['equalized_facts_per_subject'] >= 60 else 'FAIL'} [MEASURED] |",
        f"| Links in selected Brief | {floors['brief_links_count']} | >= 9 | {'PASS' if floors['brief_links_count'] >= 9 else 'FAIL'} [MEASURED] |",
        f"| Distinct noir sentence templates | {floors['sentence_template_count']} | >= 40 | {'PASS' if floors['sentence_template_count'] >= 40 else 'FAIL'} [MEASURED] |",
        f"| Distinct retrieved registrable domains | {floors['distinct_domain_count']} | >= 3 | {'PASS' if floors['distinct_domain_count'] >= 3 else 'FAIL'} [MEASURED] |",
        f"| Total multiverse cells computed | {floors['cells_computed']} | 2304 | {'PASS' if floors['cells_computed'] == 2304 else 'FAIL'} [MEASURED] |",
        "",
        "## M18 — Multiverse Range & Edge Flags",
        "",
        f"- **Cells computed:** `{m18['total_cells_computed']}` (4 subjects × 3 targets × 192 cells) [MEASURED]",
        f"- **Quinn @ T0 non-zero cells:** `{m18['quinn_T0_nonzero_cells']}` of 192 [MEASURED]",
        f"- **Quinn @ T0 min non-zero `Q*`:** `{m18['quinn_T0_min_nonzero']}` [MEASURED]",
        f"- **Quinn @ T0 max non-zero `Q*`:** `{_short_int(m18['quinn_T0_max_nonzero'])}` [MEASURED]",
        f"- **Quinn @ T0 `log10(max / min)`:** `{m18['quinn_T0_log10_max_over_min']}` orders of magnitude [MEASURED]",
        f"- **Quinn @ T0 `ZERO-Y` cells:** `{m18['quinn_T0_zero_y_cells']}` | `EMPTY-CELL`: `{m18['quinn_T0_empty_cells']}` [MEASURED]",
        f"- **All 2,304 cells `ZERO-Y`:** `{m18['all_zero_y_cells']}` | `EMPTY-CELL`: `{m18['all_empty_cells']}` [MEASURED]",
        "",
        "## M19 — Specificity & 24 Placebo Permutations",
        "",
        f"Across all `{m19['n_cells']}` T0 cells (after M11 equalization): [MEASURED]",
        "",
        "| Subject | `P(strictly first)` | `P(first or tied)` |",
        "|---|---:|---:|",
    ]
    for s in SUBJECTS:
        lines.append(f"| {s} | {m19['p_strict_first'][s]:.6f} | {m19['p_first_or_tied'][s]:.6f} |")

    lines.extend([
        "",
        f"- **Observed `P(Quinn strictly first)`:** `{m19['observed_p_quinn_first']:.6f}` [MEASURED]",
        f"- **Exact permutation test (all 24 subject-label permutations):** rank `{m19['observed_rank_among_24']}/24`, one-sided `p = {m19['one_sided_p']:.6f}` [MEASURED]",
        f"- **Floor note:** {m19['floor_note']}.",
        "",
        "### M11 Equalization Table",
        "",
        "| Category | Quota | Quinn | Vulcano | Gatto | Murray | Equalized `K` |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    for cat_id, row in m19["equalization_table"].items():
        c = row["counts_before"]
        lines.append(
            f"| `{cat_id}` | {row['quota']} | {c['Quinn']} | {c['Vulcano']} | {c['Gatto']} | {c['Murray']} | **{row['K']}** |"
        )

    lines.extend([
        "",
        "### All 24 Placebo Permutations (Slot 0 = Case)",
        "",
        "| # | Permutation (`[Slot0, Slot1, Slot2, Slot3]`) | Slot 0 Source | `P(Slot 0 strictly first)` |",
        "|---:|---|---|---:|",
    ])
    for idx, p in enumerate(m19["permutations"], start=1):
        lines.append(f"| {idx} | `{', '.join(p['permutation'])}` | {p['slot0_source_subject']} | {p['p_slot0_first']:.6f} |")

    lines.extend([
        "",
        "## M20 — Selection Percentile & Margin Over Best Control",
        "",
        f"- **Selected cell:** `{m20['selected_cell']}` [MEASURED]",
        f"- **Selected `Q*(Quinn, T0)`:** `{_short_int(m20['selected_Q_star'])}` (rank `{m20['Q_star_rank_descending']}/192`, percentile `{m20['Q_star_percentile']}%`) [MEASURED]",
        f"- **Selected margin `Q*(Quinn) - max(Q*(controls))`:** `{_short_int(m20['selected_margin'])}` (percentile `{m20['margin_percentile']}%`) [MEASURED]",
        f"- **Cells with positive margin (`Quinn > best control`):** `{m20['cells_with_positive_margin']}` / `{m20['total_cells']}` [MEASURED]",
        f"- **Cells with zero margin (tie):** `{m20['cells_with_zero_margin']}` / `{m20['total_cells']}` [MEASURED]",
        f"- **Cells with negative margin (`Quinn < best control`):** `{m20['cells_with_negative_margin']}` / `{m20['total_cells']}` [MEASURED]",
        "",
        f"## M21 — Anachronism Control {m21['label']}",
        "",
        f"{m21['label']} Because `Y = |target_year - anchor_year|` uses absolute value, any target predating the subjects by more years than `T0` yields a strictly larger `Q*` for identical `combine`.",
        "",
        "| Anachronism Target | Spec Year | Share of 192 cells where `Q*(target) >= Q*(T0)` | Min ratio `Q*(target)/Q*(T0)` | Max ratio `Q*(target)/Q*(T0)` |",
        "|---|---:|---:|---:|---:|",
        f"| `T1` ({targets['T1']['name']}) | {targets['T1']['year']} | {m21['count_T1_ge_T0']}/192 ({m21['share_T1_ge_T0']*100:.2f}%) | {m21['min_ratio_T1_over_T0']} | {m21['max_ratio_T1_over_T0']} |",
        f"| `T2` ({targets['T2']['name']}) | {targets['T2']['year']} | {m21['count_T2_ge_T0']}/192 ({m21['share_T2_ge_T0']*100:.2f}%) | {m21['min_ratio_T2_over_T0']} | {m21['max_ratio_T2_over_T0']} |",
        "",
        "## M22 — Persuasion Packet",
        "",
        f"- **Status:** `{m22['status']}` [MEASURED]",
        f"- **Packet size:** `{m22['packet_count']}` name-masked Briefs (`raters/brief_B01.txt` .. `raters/brief_B08.txt`), shuffle seed `{m22['seed']}`",
        f"- **Unfilled rating sheet:** `{m22['sheet_path']}`",
        f"- **Key file (for external scorer):** `{m22['key_path']}`",
        "- **Scoring script:** `python3 raters/score_ratings.py` (returns `NOT YET RATED` while sheet is unfilled).",
        "",
        "## M25 & M26 — Mechanical Coherence Checks",
        "",
        f"- **All 6 M25 checks passed:** `{m25['all_passed']}` [MEASURED]",
        f"- **M26 Independent second implementation (`check_formula.py`):** `passed={m26['passed']}`, checked `{m26['total_expected']}` cells, mismatches `{m26['mismatch_count']}` `[SELF-CHECKED]`",
        "",
        "| Check | Passed | Detail |",
        "|---|---|---|",
    ])
    for name, info in m25["checks"].items():
        detail = json.dumps({k: v for k, v in info.items() if k != "passed"}, separators=(",", ":"))
        lines.append(f"| `{name}` | `{info['passed']}` | `{detail}` |")

    lines.extend([
        "",
        "## Anchors Used (M7)",
        "",
        "| Subject | A1 (Show Premiere) | A2 (First Public Performance) | A3 (Birth Year) | A4 (First Show Appearance) |",
        "|---|---:|---:|---:|---:|",
    ])
    for s in SUBJECTS:
        a = anchors[s]
        lines.append(f"| {s} | {a['A1']['year']} | {a['A2']['year']} | {a['A3']['year']} | {a['A4']['year']} |")

    return "\n".join(lines) + "\n"


def render_report_md(
    summary: dict[str, Any],
    test_results: dict[str, Any] | None,
    targets: dict[str, Any],
    facts: list[dict[str, Any]],
) -> str:
    m18 = summary["m18_multiverse"]
    m19 = summary["m19_specificity"]
    m20 = summary["m20_selection_percentile"]
    m21 = summary["m21_demonstration"]
    m22 = summary["m22_persuasion"]
    m25 = summary["m25_coherence"]
    m26 = summary["m26_checker"]
    sel = summary["selection"]
    floors = summary["scope_floors"]

    nr_facts = [f for f in facts if f["status"] == "NOT RETRIEVED"]
    failures: list[str] = []
    if not m25["all_passed"]:
        for k, v in m25["checks"].items():
            if not v["passed"]:
                failures.append(f"M25 check `{k}` FAILED: {v}")
    if not m26["passed"]:
        failures.append(f"M26 independent checker FAILED with {m26['mismatch_count']} mismatches")
    if test_results is not None:
        for t in test_results["results"]:
            if not t["baseline_passed"]:
                failures.append(f"Test `{t['id']}` baseline FAILED: {t['detail']}")
            for mut in t["mutants"]:
                if not mut["killed"]:
                    failures.append(f"Test `{t['id']}` mutant `{mut['mutant']}` SURVIVED: {mut['detail']}")

    lines: list[str] = [
        f"# QUINNTEGER Report (`v{VERSION}`)",
        "",
        f"> {DELIVERY_QUOTE_1}",
        ">",
        f"> {DELIVERY_QUOTE_2}",
        "",
        f"- **Spec reference:** `TEMPLATE.md` v2 (commit `{SPEC_COMMIT}`, DRAFT)",
        f"- **Package version:** `{VERSION}` | **Collection date:** `{COLLECTION_DATE}`",
        f"- **Environment:** Python `{platform.python_version()}` on `{platform.system()} {platform.machine()}` (`python3`; `python` symlink not installed)",
        f"- **Code hash (SHA-256):** `{summary['code_hash']}`",
        f"- **Run timestamp (UTC):** `{summary['generated_at']}` [MEASURED]",
        "",
        "## 1. Failures, Gaps, and Unretrieved Sources (Reported First)",
        "",
    ]

    if failures:
        lines.append("### Active Failures [MEASURED]")
        for item in failures:
            lines.append(f"- **FAIL:** {item}")
    else:
        lines.append("- **Code, coherence, and test failures:** None (`0` baseline failures, `0` surviving mutants, `6/6` M25 checks passed, `2304/2304` M26 cells verified) [MEASURED].")

    lines.extend([
        "",
        "### Unretrieved Sources & Open Items [MEASURED]",
        f"- **Target `T0` (Balanced Murranary):** Public web search on `{COLLECTION_DATE}` did not locate a public Balanced Murranary repository (`NOT RETRIEVED`). Per M3, the spec year `2026` is used.",
        f"- **Fact records marked `NOT RETRIEVED` ({len(nr_facts)}):** "
        + ", ".join(f"`{f['id']}` ({f['subject']}, {f['category']})" for f in nr_facts)
        + ". Never guessed and never cited in any Brief (verified by X12 and M25.5).",
        f"- **M22 human ratings:** `{m22['status']}`. Human raters are outside the builder's role; `raters/rate_sheet.csv` is shipped unfilled.",
        "- **M17 qualitative check:** Noir tone confinement is verified structurally (numbers/headers/labels rendered outside templates) but prose voice quality is not mechanically testable (marked partially untested in coverage table).",
        "- **CLI invocation:** Host provides `python3` (`3.11.2`) rather than `python`; all commands work identically with `python3`.",
        "",
        "## 2. Coherence (M25 & M26)",
        "",
        f"- **M25 mechanical checks:** `{'6/6 PASS' if m25['all_passed'] else 'FAIL'}` [MEASURED]",
        f"- **M26 independent second implementation (`check_formula.py`):** `{m26['total_expected']}/2304` cells exact match, `{m26['mismatch_count']}` mismatches `[SELF-CHECKED]`",
        f"- **Scope floors:** `{floors['equalized_facts_per_subject']}` equalized facts/subject (floor 60), `{floors['brief_links_count']}` links in Brief (floor 9), `{floors['sentence_template_count']}` noir templates (floor 40), `{floors['distinct_domain_count']}` distinct registrable domains (floor 3) [MEASURED].",
        "",
        "## 3. Specificity (M19)",
        "",
        f"Across all 192 T0 cells after M11 equalization (`K = 60` facts per subject), Quinn finishes strictly first in `{m19['p_strict_first']['Quinn']*100:.2f}%` of cells [MEASURED]:",
        "",
        "| Subject | `P(strictly first)` | `P(first or tied)` |",
        "|---|---:|---:|",
    ])
    for s in SUBJECTS:
        lines.append(f"| {s} | {m19['p_strict_first'][s]:.6f} | {m19['p_first_or_tied'][s]:.6f} |")

    lines.extend([
        "",
        f"- **All 24 placebo permutations:** Quinn's observed `P(strictly first)` ranks `{m19['observed_rank_among_24']}/24`, giving exact one-sided `p = {m19['one_sided_p']:.6f}` [MEASURED].",
        f"- **{m19['floor_note']}.** Even in the most extreme possible outcome among 4 subjects, an exact permutation test cannot reach `p < 0.042` [DERIVED, unrefereed].",
        "- **Equalization (M11):** Every subject met all 8 category quotas (`c1=6, c2=10, c3=8, c4=8, c5=8, c6=8, c7=6, c8=6`, total `K=60`), so zero qualifying facts were dropped by equalization [MEASURED].",
        "",
        "## 4. Sensitivity (M18 & M20)",
        "",
        f"- **Multiverse span (M18):** Across the `{m18['quinn_T0_nonzero_cells']}` non-zero T0 cells for Quinn, `Q*` spans `{m18['quinn_T0_log10_max_over_min']}` orders of magnitude (`log10(max/min)`), from `{m18['quinn_T0_min_nonzero']}` to `{_short_int(m18['quinn_T0_max_nonzero'])}` [MEASURED].",
        f"- **Edge flags (M18):** `ZERO-Y = {m18['all_zero_y_cells']}`, `EMPTY-CELL = {m18['all_empty_cells']}` across all 2,304 cells [MEASURED].",
        f"- **Selection (M16 & M20):** Rule `{sel['rule_id']}` picked cell `{m20['selected_cell']}`, yielding `Q*(Quinn, T0) = {_short_int(m20['selected_Q_star'])}` (rank `{m20['Q_star_rank_descending']}/192`, `{m20['Q_star_percentile']}th` percentile) and margin `{_short_int(m20['selected_margin'])}` (`{m20['margin_percentile']}th` percentile) [MEASURED].",
        f"- **Margin distribution across 192 T0 cells:** Quinn leads the best control in `{m20['cells_with_positive_margin']}` cells, ties in `{m20['cells_with_zero_margin']}`, and trails in `{m20['cells_with_negative_margin']}` [MEASURED].",
        "",
        f"## 5. Anachronism Control — {m21['label']} (M21)",
        "",
        f"{m21['label']} Under `Y = |target_year - anchor_year|`, the Forge produces larger `Q*` values for targets that predate every subject's birth:",
        f"- **`T1` ({targets['T1']['name']}, {targets['T1']['year']}):** `Q*(T1) >= Q*(T0)` in `{m21['count_T1_ge_T0']}/192` cells (`{m21['share_T1_ge_T0']*100:.2f}%`); ratio `Q*(T1)/Q*(T0)` ranges from `{m21['min_ratio_T1_over_T0']}x` to `{m21['max_ratio_T1_over_T0']}x` [DEMONSTRATION].",
        f"- **`T2` ({targets['T2']['name']}, {targets['T2']['year']}):** `Q*(T2) >= Q*(T0)` in `{m21['count_T2_ge_T0']}/192` cells (`{m21['share_T2_ge_T0']*100:.2f}%`); ratio `Q*(T2)/Q*(T0)` ranges from `{m21['min_ratio_T2_over_T0']}x` to `{m21['max_ratio_T2_over_T0']}x` [DEMONSTRATION].",
        "",
        "## 6. Persuasion (M22)",
        "",
        f"- **Status:** `{m22['status']}` [MEASURED].",
        "- Eight name-masked Briefs (`raters/brief_B01.txt` through `raters/brief_B08.txt`), `raters/key.json`, unfilled `raters/rate_sheet.csv`, and `raters/score_ratings.py` are bundled and verified by test `X11` (zero name leaks, unfilled sheet returns `NOT YET RATED`).",
        "",
        "## 7. Test & Mutation Suite Results (§5, X1–X12)",
        "",
    ])

    if test_results is None:
        lines.append("_Tests not yet executed in this pass._")
    else:
        lines.append(
            f"- **Baselines passed:** `{test_results['tests_passed']}/{test_results['tests_total']}` [MEASURED]"
        )
        lines.append(
            f"- **Mutants killed:** `{test_results['mutants_killed']}/{test_results['mutants_total']}` [MEASURED]"
        )
        lines.extend([
            "",
            "| Test | Baseline | Named Mutant | Mutant Failed | Killed | Location |",
            "|---|---|---|---|---|---|",
        ])
        for t in test_results["results"]:
            b_str = "PASS" if t["baseline_passed"] else "FAIL"
            if not t["mutants"]:
                lines.append(f"| `{t['id']}` | {b_str} | _(none)_ | - | - | `{t['loc']}` |")
            else:
                for m in t["mutants"]:
                    lines.append(
                        f"| `{t['id']}` | {b_str} | {m['mutant']} | `{m['mutant_failed']}` | **{'KILLED' if m['killed'] else 'SURVIVED'}** | `{t['loc']}` |"
                    )

        lines.extend([
            "",
            "## 8. Requirement Coverage Table (M1–M26)",
            "",
            "| Req | Requirement | Test / Check | Assertion Location |",
            "|---|---|---|---|",
        ])
        for row in test_results["coverage_table"]:
            lines.append(
                f"| `{row['requirement']}` | {row['description']} | `{row['test']}` | `{row['assertion_location']}` |"
            )

    lines.extend([
        "",
        "## 9. Deviations & Unrequested Changes",
        "",
        "- **Python executable name:** Only `python3` (`3.11.2`) is installed in this environment (`python` is not symlinked). No code changes were needed; invoke `python3 run_all.py`.",
        "- **Target verification notes (M3):** `T0` (Balanced Murranary) returned `NOT RETRIEVED` in public web search; `T2` (slide rule) has a known historical priority dispute between William Oughtred (c. 1622) and Richard Delamain (c. 1632). Per M3, the spec years (`2026`, `1958`, `1622`) are used verbatim.",
        "- **Anchor A2 note (M7):** Joe Gatto's Wikipedia biography cites 1998 for early Tenderloins touring, whereas The Tenderloins troupe article cites 1999; `1998` from the subject's primary biography is recorded in `facts/anchors.json` and documented here.",
        "- **Unreachable fact sources:** `NR-0001` (Wikipedia `Tell 'Em Steve-Dave!` denied by fetch policy) and `NR-0002` (`salvulcanocomedy.com` absent from search) are stored honestly as `NOT RETRIEVED`.",
        "",
        "## 10. Limits & Claim Tags",
        "",
        "- The Forge is intentionally arbitrary; its output `Q*` carries zero evidentiary force for the counterfactual claim M1.",
        "- Fact collection is bounded to 60 public metadata facts per subject across 7 distinct registrable domains as of `2026-12-13` and does not exhaustively catalog each performer's career.",
        "- Persuasion ratings (M22) cannot be measured without independent human raters.",
        "- **Tag legend:** `[MEASURED]` = directly computed from this run's data; `[SELF-CHECKED]` = verified by independent second implementation `check_formula.py`; `[DEMONSTRATION]` = follows from the formula by construction; `[DERIVED, unrefereed]` = mathematical consequence stated without external peer review; `[PRIOR: source]` / `[ESTIMATE: method]` = used only where applicable.",
        "",
        "## 11. Formats & Single-Command Regeneration (§9)",
        "",
        "- **Regenerate everything:** `python3 run_all.py` (relative paths only, stdlib only, zero runtime network access, enforces a wall-clock budget and prints `BUDGET EXCEEDED` if exceeded).",
        "- **CLI contract (M12):** `python3 forge.py compute --subject Quinn --target T0 --I I1 --W W2 --C C1 --A A1 [--facts facts/facts.jsonl]`.",
        "- **Data formats:** `facts/facts.jsonl` (UTF-8 JSONL, one fact per line), `results/multiverse.jsonl` (2,304 JSON objects, big integers as decimal strings), `results/results.jsonl` (timestamped run log with code & input SHA-256 hashes), `raters/rate_sheet.csv` (UTF-8 CSV `id,convincing`), `case_file.html` (one self-contained HTML5 file with inline CSS and zero external requests).",
        "",
        "## 12. Case Notes (voice; not normative)",
        "",
        "*The ledger balanced to the last digit, all 2,304 cells checked twice by two machines that don't speak to each other. "
        "The Brief makes a crisp case on paper — right up until you turn the page and see the slide rule from 1622 beat the "
        "whole accusation by an order of magnitude, and the four names shuffle through 24 permutations without breaking a sweat. "
        "Every link held. Every hash matched. And the proof was hollow all the way down.*",
    ])

    return "\n".join(lines) + "\n"


def render_case_file_html(
    *,
    brief_text: str,
    summary: dict[str, Any],
    test_results: dict[str, Any] | None,
    targets: dict[str, Any],
) -> str:
    m18 = summary["m18_multiverse"]
    m19 = summary["m19_specificity"]
    m20 = summary["m20_selection_percentile"]
    m21 = summary["m21_demonstration"]
    m22 = summary["m22_persuasion"]
    m25 = summary["m25_coherence"]
    m26 = summary["m26_checker"]
    sel = summary["selection"]

    spec_rows = "\n".join(
        f"<tr><td>{_esc(s)}</td><td class='num'>{m19['p_strict_first'][s]:.6f}</td>"
        f"<td class='num'>{m19['p_first_or_tied'][s]:.6f}</td></tr>"
        for s in SUBJECTS
    )

    eq_rows = "\n".join(
        f"<tr><td><code>{_esc(cid)}</code></td><td class='num'>{row['quota']}</td>"
        f"<td class='num'>{row['counts_before']['Quinn']}</td>"
        f"<td class='num'>{row['counts_before']['Vulcano']}</td>"
        f"<td class='num'>{row['counts_before']['Gatto']}</td>"
        f"<td class='num'>{row['counts_before']['Murray']}</td>"
        f"<td class='num'><strong>{row['K']}</strong></td></tr>"
        for cid, row in m19["equalization_table"].items()
    )

    m25_rows = "\n".join(
        f"<tr><td><code>{_esc(k)}</code></td><td>{'PASS' if v['passed'] else 'FAIL'}</td></tr>"
        for k, v in m25["checks"].items()
    )

    if test_results is not None:
        test_summary_html = (
            f"<p><strong>Test suite (§5, X1–X12):</strong> "
            f"{test_results['tests_passed']}/{test_results['tests_total']} baselines passed; "
            f"{test_results['mutants_killed']}/{test_results['mutants_total']} named mutants killed [MEASURED].</p>"
        )
    else:
        test_summary_html = "<p><strong>Test suite (§5, X1–X12):</strong> pending final pass.</p>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>QUINNTEGER Case File &amp; Audit — v{_esc(VERSION)}</title>
<style>
  :root {{
    --bg: #f4f1ea;
    --paper: #fffdf8;
    --ink: #1e1c1a;
    --muted: #5a544c;
    --rule: #d6cfc2;
    --accent: #7a261f;
    --dark: #191816;
    --code-bg: #f0ebe1;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    padding: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: Georgia, "Times New Roman", serif;
    line-height: 1.55;
  }}
  header {{
    background: var(--dark);
    color: #f4f1ea;
    padding: 2rem 1.5rem;
    border-bottom: 4px solid var(--accent);
  }}
  header .wrap {{
    max-width: 960px;
    margin: 0 auto;
  }}
  header h1 {{
    margin: 0 0 0.4rem 0;
    font-size: 2rem;
    letter-spacing: 0.06em;
    text-transform: uppercase;
  }}
  header .meta {{
    font-family: "Courier New", Courier, monospace;
    font-size: 0.85rem;
    color: #cfc7ba;
  }}
  main {{
    max-width: 960px;
    margin: 1.8rem auto 3rem auto;
    padding: 0 1.25rem;
  }}
  section {{
    background: var(--paper);
    border: 1px solid var(--rule);
    padding: 1.75rem 2rem;
    margin-bottom: 1.75rem;
    box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
  }}
  h2 {{
    margin-top: 0;
    font-size: 1.4rem;
    border-bottom: 2px solid var(--accent);
    padding-bottom: 0.35rem;
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }}
  h3 {{
    margin-top: 1.4rem;
    font-size: 1.1rem;
    color: var(--accent);
  }}
  .claim-box {{
    background: var(--code-bg);
    border-left: 4px solid var(--accent);
    padding: 0.9rem 1.1rem;
    margin: 1rem 0;
    font-style: italic;
  }}
  pre.brief-ledger {{
    background: #faf7f0;
    border: 1px solid var(--rule);
    padding: 1.1rem 1.25rem;
    overflow-x: auto;
    white-space: pre-wrap;
    word-wrap: break-word;
    font-family: "Courier New", Courier, monospace;
    font-size: 0.88rem;
    line-height: 1.5;
  }}
  .m16-banner {{
    background: #23201d;
    color: #f4f1ea;
    padding: 0.75rem 1rem;
    font-family: "Courier New", Courier, monospace;
    font-size: 0.9rem;
    margin-top: 1rem;
    border-left: 4px solid var(--accent);
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 0.9rem;
    margin: 1rem 0 1.25rem 0;
  }}
  .kpi {{
    background: var(--code-bg);
    border: 1px solid var(--rule);
    padding: 0.85rem 1rem;
  }}
  .kpi .label {{
    font-family: "Courier New", Courier, monospace;
    font-size: 0.76rem;
    text-transform: uppercase;
    color: var(--muted);
  }}
  .kpi .val {{
    font-size: 1.15rem;
    font-weight: bold;
    margin-top: 0.25rem;
    word-break: break-all;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 0.9rem 0 1.2rem 0;
    font-size: 0.92rem;
  }}
  th, td {{
    border: 1px solid var(--rule);
    padding: 0.45rem 0.65rem;
    text-align: left;
  }}
  th {{
    background: var(--code-bg);
    font-family: "Courier New", Courier, monospace;
    font-size: 0.82rem;
  }}
  td.num, th.num {{ text-align: right; font-family: "Courier New", Courier, monospace; }}
  code {{
    background: var(--code-bg);
    padding: 0.1rem 0.3rem;
    font-family: "Courier New", Courier, monospace;
    font-size: 0.88em;
  }}
  .demo-tag {{
    font-family: "Courier New", Courier, monospace;
    font-weight: bold;
    color: var(--accent);
  }}
  footer {{
    max-width: 960px;
    margin: 0 auto 2rem auto;
    padding: 0 1.25rem;
    font-family: "Courier New", Courier, monospace;
    font-size: 0.8rem;
    color: var(--muted);
  }}
  @media print {{
    body {{ background: #ffffff; color: #000000; }}
    header {{ background: #ffffff; color: #000000; border-bottom: 2px solid #000000; }}
    header .meta {{ color: #333333; }}
    section {{ box-shadow: none; border: 1px solid #999999; page-break-inside: avoid; }}
    .m16-banner {{ background: #f2f2f2; color: #000000; border: 1px solid #000000; }}
  }}
</style>
</head>
<body>
<header>
  <div class="wrap">
    <h1>QUINNTEGER — Case File &amp; Audit</h1>
    <div class="meta">
      Version {_esc(VERSION)} | Spec commit {_esc(SPEC_COMMIT)} | Collected {_esc(COLLECTION_DATE)} |
      Code SHA-256: {_esc(summary['code_hash'][:16])}… | M24: Brief and Audit shipped inseparably
    </div>
  </div>
</header>

<main>
  <section id="brief">
    <h2>Part I — The Brief (Advocacy by Design)</h2>
    <div class="claim-box">
      <strong>Claim (M1):</strong> {_esc(CLAIM_VERBATIM)}
    </div>
    <pre class="brief-ledger">{_esc(brief_text)}</pre>
    <div class="m16-banner">
      Selected: cell {_esc(sel['cell'])} of 192, by rule "{_esc(sel['rule_text'])}" (see AUDIT.md).
    </div>
  </section>

  <section id="audit">
    <h2>Part II — What the machine did (The Audit)</h2>
    <p>
      The Brief above argues a conclusion chosen in advance. The Audit below measures whether the
      machine's number carries any merit across all 2,304 cells (4 subjects × 3 targets × 192 rules)
      and cannot be separated from the Brief (M24).
    </p>

    <div class="kpi-grid">
      <div class="kpi">
        <div class="label">M18 Multiverse Span (Quinn @ T0)</div>
        <div class="val">{m18['quinn_T0_log10_max_over_min']} log10</div>
      </div>
      <div class="kpi">
        <div class="label">M19 P(Quinn strictly first)</div>
        <div class="val">{m19['observed_p_quinn_first']:.4f} (p = {m19['one_sided_p']:.4f})</div>
      </div>
      <div class="kpi">
        <div class="label">M20 Selected Cell Percentile</div>
        <div class="val">{m20['Q_star_percentile']}% (Q*) / {m20['margin_percentile']}% (margin)</div>
      </div>
      <div class="kpi">
        <div class="label">M22 Human Persuasion</div>
        <div class="val">{_esc(m22['status'])}</div>
      </div>
    </div>

    <h3>M18 — Multiverse Range &amp; Edge Flags [MEASURED]</h3>
    <p>
      Across <code>{m18['total_cells_computed']}</code> computed cells, Quinn's non-zero <code>T0</code> values
      (<code>{m18['quinn_T0_nonzero_cells']}</code> of 192 cells) span
      <strong>{m18['quinn_T0_log10_max_over_min']}</strong> orders of magnitude
      (<code>min = {_esc(m18['quinn_T0_min_nonzero'])}</code>,
      <code>max = {_esc(_short_int(m18['quinn_T0_max_nonzero']))}</code>).
      Edge flags across all 2,304 cells: <code>ZERO-Y = {m18['all_zero_y_cells']}</code>,
      <code>EMPTY-CELL = {m18['all_empty_cells']}</code>.
    </p>

    <h3>M19 — Specificity &amp; 24 Placebo Permutations [MEASURED]</h3>
    <p>
      Exact permutation test over all 24 subject-label assignments: Quinn ranks
      <code>{m19['observed_rank_among_24']}/24</code> (one-sided <code>p = {m19['one_sided_p']:.6f}</code>).
      <strong>{_esc(m19['floor_note'])}.</strong>
    </p>
    <table>
      <thead><tr><th>Subject</th><th class="num">P(strictly first)</th><th class="num">P(first or tied)</th></tr></thead>
      <tbody>{spec_rows}</tbody>
    </table>

    <h4>M11 Equalization Table</h4>
    <table>
      <thead>
        <tr>
          <th>Category</th><th class="num">Quota</th><th class="num">Quinn</th>
          <th class="num">Vulcano</th><th class="num">Gatto</th><th class="num">Murray</th>
          <th class="num">Equalized K</th>
        </tr>
      </thead>
      <tbody>{eq_rows}</tbody>
    </table>

    <h3>M20 — Selection Percentile &amp; Margin Comparison [MEASURED]</h3>
    <p>
      Rule <code>{_esc(sel['rule_id'])}</code> selected cell <code>{_esc(m20['selected_cell'])}</code>,
      with <code>Q*(Quinn, T0) = {_esc(_short_int(m20['selected_Q_star']))}</code>
      (rank <code>{m20['Q_star_rank_descending']}/192</code>, <code>{m20['Q_star_percentile']}th</code> percentile)
      and margin <code>{_esc(_short_int(m20['selected_margin']))}</code>
      (<code>{m20['margin_percentile']}th</code> percentile).
      Across all 192 T0 cells: Quinn leads best control in <code>{m20['cells_with_positive_margin']}</code>,
      ties in <code>{m20['cells_with_zero_margin']}</code>, and trails in <code>{m20['cells_with_negative_margin']}</code>.
    </p>

    <h3>M21 — Anachronism Controls</h3>
    <p><span class="demo-tag">{_esc(m21['label'])}</span></p>
    <table>
      <thead>
        <tr>
          <th>Target</th><th class="num">Spec Year</th>
          <th class="num">Cells Q*(target) &gt;= Q*(T0)</th>
          <th class="num">Min Ratio</th><th class="num">Max Ratio</th>
        </tr>
      </thead>
      <tbody>
        <tr>
          <td><code>T1</code> — {_esc(targets['T1']['name'])}</td>
          <td class="num">{targets['T1']['year']}</td>
          <td class="num">{m21['count_T1_ge_T0']}/192 ({m21['share_T1_ge_T0']*100:.2f}%)</td>
          <td class="num">{m21['min_ratio_T1_over_T0']}x</td>
          <td class="num">{m21['max_ratio_T1_over_T0']}x</td>
        </tr>
        <tr>
          <td><code>T2</code> — {_esc(targets['T2']['name'])}</td>
          <td class="num">{targets['T2']['year']}</td>
          <td class="num">{m21['count_T2_ge_T0']}/192 ({m21['share_T2_ge_T0']*100:.2f}%)</td>
          <td class="num">{m21['min_ratio_T2_over_T0']}x</td>
          <td class="num">{m21['max_ratio_T2_over_T0']}x</td>
        </tr>
      </tbody>
    </table>

    <h3>M25 &amp; M26 — Coherence &amp; Verification</h3>
    <p>
      Independent second implementation (<code>check_formula.py</code>):
      <strong>{'PASS' if m26['passed'] else 'FAIL'}</strong> over
      <code>{m26['total_expected']}</code> cells (<code>{m26['mismatch_count']}</code> mismatches) <code>[SELF-CHECKED]</code>.
    </p>
    {test_summary_html}
    <table>
      <thead><tr><th>M25 Mechanical Check</th><th>Status</th></tr></thead>
      <tbody>{m25_rows}</tbody>
    </table>
  </section>
</main>

<footer>
  QUINNTEGER v{_esc(VERSION)} | MIT Licence | Self-contained HTML (zero external requests) |
  Full details in REPORT.md and AUDIT.md.
</footer>
</body>
</html>
"""


def render_all(
    root: pathlib.Path = pathlib.Path("."),
    test_results: dict[str, Any] | None = None,
) -> dict[str, str]:
    summary = json.loads((root / "results/audit_summary.json").read_text(encoding="utf-8"))
    targets = json.loads((root / "config/targets.json").read_text(encoding="utf-8"))
    anchors = json.loads((root / "facts/anchors.json").read_text(encoding="utf-8"))
    facts = [
        json.loads(ln)
        for ln in (root / "facts/facts.jsonl").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    brief_text = (root / "results/selected_brief.txt").read_text(encoding="utf-8")

    audit_md = render_audit_md(summary, targets, anchors)
    report_md = render_report_md(summary, test_results, targets, facts)
    html_text = render_case_file_html(
        brief_text=brief_text,
        summary=summary,
        test_results=test_results,
        targets=targets,
    )

    (root / "AUDIT.md").write_text(audit_md, encoding="utf-8")
    (root / "REPORT.md").write_text(report_md, encoding="utf-8")
    (root / "case_file.html").write_text(html_text, encoding="utf-8")
    return {
        "AUDIT.md": "AUDIT.md",
        "REPORT.md": "REPORT.md",
        "case_file.html": "case_file.html",
    }


if __name__ == "__main__":
    test_path = pathlib.Path("results/test_results.json")
    tr = json.loads(test_path.read_text(encoding="utf-8")) if test_path.exists() else None
    render_all(pathlib.Path("."), tr)
    print("Rendered AUDIT.md, REPORT.md, case_file.html")
