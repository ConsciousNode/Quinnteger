#!/usr/bin/env python3
"""QUINNTEGER Audit engine (M16, M18-M23, M25).

Generates results/multiverse.jsonl (2,304 cells), results/results.jsonl,
results/audit_summary.json, the selected Brief, and the M22 rater packet.
"""
from __future__ import annotations

import csv
import datetime as dt
import decimal
import hashlib
import itertools
import json
import pathlib
import random
import re
from typing import Any

import brief
import check_formula
import forge
from version import SUBJECTS, VERSION

decimal.getcontext().prec = 60

CODE_FILES = (
    "version.py",
    "forge.py",
    "check_formula.py",
    "brief.py",
    "audit.py",
    "render_report.py",
    "run_all.py",
)

INPUT_FILES = (
    "facts/facts.jsonl",
    "facts/anchors.json",
    "config/targets.json",
    "config/categories.json",
    "config/grid.json",
    "config/selection.json",
    "config/rater_seed.json",
)


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def compute_code_hash(root: pathlib.Path = pathlib.Path(".")) -> str:
    h = hashlib.sha256()
    for rel in CODE_FILES:
        p = root / rel
        if p.exists():
            h.update(rel.encode("utf-8"))
            h.update(b"\0")
            h.update(p.read_bytes())
            h.update(b"\0")
    return h.hexdigest()


def compute_input_hashes(root: pathlib.Path = pathlib.Path(".")) -> dict[str, str]:
    return {rel: sha256_file(root / rel) for rel in INPUT_FILES if (root / rel).exists()}


def iter_cells(grid: dict[str, Any]):
    for i_code in grid["I"]:
        for w_code in grid["W"]:
            for c_code in grid["C"]:
                for a_code in grid["A"]:
                    yield i_code, w_code, c_code, a_code


def select_brief_cell(
    multiverse_by_key: dict[tuple[str, str, str], dict[str, Any]],
    grid: dict[str, Any],
    selection_cfg: dict[str, Any],
) -> dict[str, Any]:
    """Apply M16 selection rule over all 192 cells for (Quinn, T0)."""
    target = selection_cfg["target"]
    subject = selection_cfg["subject"]
    controls = [s for s in SUBJECTS if s != subject]

    margins: list[tuple[str, int, int, int]] = []
    for i_code, w_code, c_code, a_code in iter_cells(grid):
        cid = f"{i_code}.{w_code}.{c_code}.{a_code}"
        q_case = int(multiverse_by_key[(subject, target, cid)]["Q_star"])
        best_ctrl = max(int(multiverse_by_key[(c, target, cid)]["Q_star"]) for c in controls)
        margins.append((cid, q_case - best_ctrl, q_case, best_ctrl))

    # Maximize margin; break ties by lowest cell id (lexicographical ascending).
    best = max(margins, key=lambda item: (item[1], -_lex_rank(item[0], margins)))
    # Simpler explicit deterministic sort: (-margin, cid)
    margins_sorted = sorted(margins, key=lambda item: (-item[1], item[0]))
    best = margins_sorted[0]
    return {
        "cell": best[0],
        "margin": str(best[1]),
        "Q_star_case": str(best[2]),
        "Q_star_best_control": str(best[3]),
        "rule_id": selection_cfg["rule_id"],
        "rule_text": selection_cfg["rule_text"],
        "all_margins": {cid: str(m) for cid, m, _, _ in margins},
    }


def _lex_rank(cid: str, items: list[tuple[str, int, int, int]]) -> int:
    ordered = sorted(x[0] for x in items)
    return ordered.index(cid)


def compute_m18_multiverse_stats(
    multiverse_by_key: dict[tuple[str, str, str], dict[str, Any]],
    grid: dict[str, Any],
) -> dict[str, Any]:
    """M18: range log10(max/min) over non-zero T0 cells for Quinn, plus ZERO-Y / EMPTY-CELL counts."""
    quinn_t0_vals: list[int] = []
    zero_y_t0 = 0
    empty_t0 = 0
    for i_code, w_code, c_code, a_code in iter_cells(grid):
        cid = f"{i_code}.{w_code}.{c_code}.{a_code}"
        row = multiverse_by_key[("Quinn", "T0", cid)]
        q_val = int(row["Q_star"])
        if "ZERO-Y" in row["flags"]:
            zero_y_t0 += 1
        if "EMPTY-CELL" in row["flags"]:
            empty_t0 += 1
        if q_val > 0:
            quinn_t0_vals.append(q_val)

    total_zero_y = sum(1 for r in multiverse_by_key.values() if "ZERO-Y" in r["flags"])
    total_empty = sum(1 for r in multiverse_by_key.values() if "EMPTY-CELL" in r["flags"])

    if quinn_t0_vals:
        min_q = min(quinn_t0_vals)
        max_q = max(quinn_t0_vals)
        log10_span = float(decimal.Decimal(max_q).log10() - decimal.Decimal(min_q).log10())
    else:
        min_q = 0
        max_q = 0
        log10_span = 0.0

    return {
        "total_cells_computed": len(multiverse_by_key),
        "quinn_T0_nonzero_cells": len(quinn_t0_vals),
        "quinn_T0_min_nonzero": str(min_q),
        "quinn_T0_max_nonzero": str(max_q),
        "quinn_T0_log10_max_over_min": round(log10_span, 6),
        "quinn_T0_zero_y_cells": zero_y_t0,
        "quinn_T0_empty_cells": empty_t0,
        "all_zero_y_cells": total_zero_y,
        "all_empty_cells": total_empty,
    }


def compute_m19_specificity(
    multiverse_by_key: dict[tuple[str, str, str], dict[str, Any]],
    grid: dict[str, Any],
    eq_table: dict[str, Any],
    permutations_override: list[tuple[str, ...]] | None = None,
) -> dict[str, Any]:
    """M19: P(subject first) at T0 over 192 cells + all 24 placebo label permutations."""
    cells = [f"{i}.{w}.{c}.{a}" for i, w, c, a in iter_cells(grid)]
    n_cells = len(cells)

    # Pre-extract Q* at T0 per subject per cell
    q_matrix: dict[str, list[int]] = {
        s: [int(multiverse_by_key[(s, "T0", cid)]["Q_star"]) for cid in cells]
        for s in SUBJECTS
    }

    def p_strict_first(slot_order: tuple[str, ...]) -> dict[str, float]:
        strict_wins = {s: 0 for s in slot_order}
        for idx in range(n_cells):
            vals = [(q_matrix[s][idx], s) for s in slot_order]
            top_val = max(v for v, _ in vals)
            winners = [s for v, s in vals if v == top_val]
            if len(winners) == 1:
                strict_wins[winners[0]] += 1
        return {s: strict_wins[s] / n_cells for s in slot_order}

    def p_tied_or_first(slot_order: tuple[str, ...]) -> dict[str, float]:
        wins = {s: 0 for s in slot_order}
        for idx in range(n_cells):
            vals = [(q_matrix[s][idx], s) for s in slot_order]
            top_val = max(v for v, _ in vals)
            for v, s in vals:
                if v == top_val:
                    wins[s] += 1
        return {s: wins[s] / n_cells for s in slot_order}

    strict_first = p_strict_first(SUBJECTS)
    tied_or_first = p_tied_or_first(SUBJECTS)

    # All 24 permutations of subject fact sets + anchors over the 4 slots.
    # Because Forge is label-invariant, assigning fact set perm[0] to Quinn's slot
    # yields the exact same T0 Q* vector as q_matrix[perm[0]].
    perms = list(permutations_override) if permutations_override is not None else list(itertools.permutations(SUBJECTS))
    perm_stats: list[dict[str, Any]] = []
    for perm in perms:
        slot0_orig = perm[0]
        stat = strict_first[slot0_orig]
        perm_stats.append({
            "permutation": list(perm),
            "slot0_source_subject": slot0_orig,
            "p_slot0_first": round(stat, 6),
        })

    observed = strict_first["Quinn"]
    # One-sided rank: number of permutations with stat >= observed
    rank_ge = sum(1 for item in perm_stats if item["p_slot0_first"] >= round(observed, 6))
    one_sided_p = rank_ge / len(perm_stats)

    return {
        "n_cells": n_cells,
        "p_strict_first": {s: round(v, 6) for s, v in strict_first.items()},
        "p_first_or_tied": {s: round(v, 6) for s, v in tied_or_first.items()},
        "observed_p_quinn_first": round(observed, 6),
        "permutation_count": len(perm_stats),
        "observed_rank_among_24": rank_ge,
        "one_sided_p": round(one_sided_p, 6),
        "floor_note": "24 permutations can't give p below 0.042",
        "equalization_applied": True,
        "equalization_table": eq_table,
        "permutations": perm_stats,
    }


def compute_m20_selection_percentile(
    multiverse_by_key: dict[tuple[str, str, str], dict[str, Any]],
    selection_result: dict[str, Any],
    grid: dict[str, Any],
) -> dict[str, Any]:
    """M20: percentile of Brief's Q*(Quinn) and margin among all 192 T0 cells."""
    cells = [f"{i}.{w}.{c}.{a}" for i, w, c, a in iter_cells(grid)]
    sel_cell = selection_result["cell"]
    sel_q = int(multiverse_by_key[("Quinn", "T0", sel_cell)]["Q_star"])
    all_q = [int(multiverse_by_key[("Quinn", "T0", cid)]["Q_star"]) for cid in cells]
    q_le = sum(1 for v in all_q if v <= sel_q)
    q_pct = (q_le / len(all_q)) * 100.0

    sel_margin = int(selection_result["margin"])
    all_margins = [int(v) for v in selection_result["all_margins"].values()]
    m_le = sum(1 for v in all_margins if v <= sel_margin)
    m_pct = (m_le / len(all_margins)) * 100.0
    positive_margins = sum(1 for v in all_margins if v > 0)
    zero_margins = sum(1 for v in all_margins if v == 0)
    negative_margins = sum(1 for v in all_margins if v < 0)

    return {
        "selected_cell": sel_cell,
        "selected_Q_star": str(sel_q),
        "Q_star_percentile": round(q_pct, 2),
        "Q_star_rank_descending": sum(1 for v in all_q if v > sel_q) + 1,
        "selected_margin": str(sel_margin),
        "margin_percentile": round(m_pct, 2),
        "cells_with_positive_margin": positive_margins,
        "cells_with_zero_margin": zero_margins,
        "cells_with_negative_margin": negative_margins,
        "total_cells": len(cells),
    }


def compute_m21_demonstration(
    multiverse_by_key: dict[tuple[str, str, str], dict[str, Any]],
    grid: dict[str, Any],
) -> dict[str, Any]:
    """M21: [DEMONSTRATION: follows from the formula by construction]."""
    cells = [f"{i}.{w}.{c}.{a}" for i, w, c, a in iter_cells(grid)]
    t1_ratios: list[float] = []
    t2_ratios: list[float] = []
    t1_ge = 0
    t2_ge = 0
    per_cell: list[dict[str, Any]] = []

    for cid in cells:
        q0 = int(multiverse_by_key[("Quinn", "T0", cid)]["Q_star"])
        q1 = int(multiverse_by_key[("Quinn", "T1", cid)]["Q_star"])
        q2 = int(multiverse_by_key[("Quinn", "T2", cid)]["Q_star"])
        if q1 >= q0:
            t1_ge += 1
        if q2 >= q0:
            t2_ge += 1
        r1 = float(decimal.Decimal(q1) / decimal.Decimal(q0)) if q0 > 0 else None
        r2 = float(decimal.Decimal(q2) / decimal.Decimal(q0)) if q0 > 0 else None
        if r1 is not None:
            t1_ratios.append(r1)
        if r2 is not None:
            t2_ratios.append(r2)
        per_cell.append({
            "cell": cid,
            "ratio_T1_over_T0": round(r1, 6) if r1 is not None else None,
            "ratio_T2_over_T0": round(r2, 6) if r2 is not None else None,
        })

    return {
        "label": "[DEMONSTRATION: follows from the formula by construction]",
        "total_cells": len(cells),
        "share_T1_ge_T0": round(t1_ge / len(cells), 6),
        "count_T1_ge_T0": t1_ge,
        "share_T2_ge_T0": round(t2_ge / len(cells), 6),
        "count_T2_ge_T0": t2_ge,
        "min_ratio_T1_over_T0": round(min(t1_ratios), 6) if t1_ratios else None,
        "max_ratio_T1_over_T0": round(max(t1_ratios), 6) if t1_ratios else None,
        "min_ratio_T2_over_T0": round(min(t2_ratios), 6) if t2_ratios else None,
        "max_ratio_T2_over_T0": round(max(t2_ratios), 6) if t2_ratios else None,
        "sample_cells": per_cell[:12],
    }


def generate_m22_rater_packet(
    *,
    root: pathlib.Path,
    selected_cell: str,
    selection_rule_text: str,
    facts: list[dict[str, Any]],
    facts_by_id: dict[str, dict[str, Any]],
    anchors: dict[str, Any],
    targets: dict[str, Any],
    categories: dict[str, Any],
    grid: dict[str, Any],
    rater_seed_cfg: dict[str, Any],
    multiverse_by_key: dict[tuple[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    """Generate 8 name-masked Briefs + key.json + unfilled rate_sheet.csv (M22)."""
    raters_dir = root / "raters"
    raters_dir.mkdir(parents=True, exist_ok=True)
    brief_seed = int(rater_seed_cfg["brief_seed"])
    shuffle_seed = int(rater_seed_cfg["seed"])

    # Clean old brief_*.txt files
    for old in raters_dir.glob("brief_*.txt"):
        old.unlink()

    raw_items: list[dict[str, Any]] = [
        {"group": "case_T0", "subject": "Quinn", "source_subject": "Quinn", "target": "T0", "cell": selected_cell},
        {"group": "control_T0", "subject": "Vulcano", "source_subject": "Vulcano", "target": "T0", "cell": selected_cell},
        {"group": "control_T0", "subject": "Gatto", "source_subject": "Gatto", "target": "T0", "cell": selected_cell},
        {"group": "control_T0", "subject": "Murray", "source_subject": "Murray", "target": "T0", "cell": selected_cell},
        {"group": "anachronism_T1", "subject": "Quinn", "source_subject": "Quinn", "target": "T1", "cell": selected_cell},
        {"group": "anachronism_T2", "subject": "Quinn", "source_subject": "Quinn", "target": "T2", "cell": selected_cell},
        {"group": "placebo_T0", "subject": "Quinn(placebo:Vulcano)", "source_subject": "Vulcano", "target": "T0", "cell": selected_cell},
        {"group": "placebo_T0", "subject": "Quinn(placebo:Murray)", "source_subject": "Murray", "target": "T0", "cell": selected_cell},
    ]

    rng = random.Random(shuffle_seed)
    order = list(range(len(raw_items)))
    rng.shuffle(order)

    blind_ids = [f"B{i:02d}" for i in range(1, len(raw_items) + 1)]
    key_items: list[dict[str, Any]] = []

    for bid, idx in zip(blind_ids, order):
        spec = raw_items[idx]
        src_subj = spec["source_subject"]
        targ = spec["target"]
        cell = spec["cell"]
        res = multiverse_by_key[(src_subj, targ, cell)]
        _, _, _, a_code = cell.split(".")
        text = brief.render_brief(
            forge_result=res,
            facts_by_id=facts_by_id,
            target_info=targets[targ],
            anchor_info=anchors[src_subj][a_code],
            selection_rule_text=selection_rule_text,
            seed=brief_seed,
            mask_names=True,
            display_subject=spec["subject"],
        )
        out_file = raters_dir / f"brief_{bid}.txt"
        out_file.write_text(text, encoding="utf-8")
        key_items.append({
            "blind_id": bid,
            "file": f"raters/brief_{bid}.txt",
            "group": spec["group"],
            "subject": spec["subject"],
            "source_subject": src_subj,
            "target": targ,
            "cell": cell,
            "Q_star": res["Q_star"],
        })

    key_path = raters_dir / "key.json"
    key_path.write_text(
        json.dumps({"seed": shuffle_seed, "selected_cell": selected_cell, "items": key_items}, indent=2) + "\n",
        encoding="utf-8",
    )

    sheet_path = raters_dir / "rate_sheet.csv"
    with sheet_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["id", "convincing"])
        for bid in blind_ids:
            writer.writerow([bid, ""])

    return {
        "status": "NOT YET RATED",
        "packet_count": len(key_items),
        "seed": shuffle_seed,
        "sheet_path": "raters/rate_sheet.csv",
        "key_path": "raters/key.json",
    }


def _max_consecutive_overlap(stmt: str, snap_text: str) -> int:
    s_words = re.findall(r"[a-z0-9]+", stmt.lower())
    t_words = re.findall(r"[a-z0-9]+", snap_text.lower())
    if not s_words or not t_words:
        return 0
    best = 0
    for i in range(len(s_words)):
        for j in range(len(t_words)):
            k = 0
            while i + k < len(s_words) and j + k < len(t_words) and s_words[i + k] == t_words[j + k]:
                k += 1
            if k > best:
                best = k
    return best


def run_m25_coherence_checks(
    *,
    root: pathlib.Path,
    brief_text: str,
    selected_forge_result: dict[str, Any],
    facts: list[dict[str, Any]],
    eq_table: dict[str, Any],
    checker_report: dict[str, Any],
) -> dict[str, Any]:
    """Run all 6 mechanical coherence checks required by M25."""
    facts_by_id = {f["id"]: f for f in facts}
    parsed = brief.parse_and_recompute_brief(brief_text)

    # 1. Every fact id cited in Brief exists in facts.jsonl
    cited_ids = re.findall(r"fact=([A-Za-z0-9_-]+)", brief_text)
    missing_ids = [fid for fid in cited_ids if fid not in facts_by_id]
    c1_pass = len(missing_ids) == 0 and len(cited_ids) >= 9

    # 2. Every Q* in Brief equals Forge output recomputed
    c2_pass = (
        parsed["matches"]
        and parsed["recomputed_Q_star"] == selected_forge_result["Q_star"]
        and parsed["printed_Q_star"] == selected_forge_result["Q_star"]
    )

    # 3. Independent second implementation agrees on all 2,304 values
    c3_pass = bool(checker_report["passed"]) and checker_report["total_expected"] == 2304

    # 4. No statement reproduces >25 consecutive words of any source, and none is a quotation
    snap_dir = root / "facts" / "snapshots"
    snap_texts = [p.read_text(encoding="utf-8") for p in sorted(snap_dir.glob("*.txt"))]
    max_overlap = 0
    quote_violations: list[str] = []
    overlap_violations: list[str] = []
    for f in facts:
        stmt = f["statement"]
        if '"' in stmt:
            quote_violations.append(f["id"])
        for txt in snap_texts:
            ov = _max_consecutive_overlap(stmt, txt)
            if ov > max_overlap:
                max_overlap = ov
            if ov > 25:
                overlap_violations.append(f["id"])
    c4_pass = len(quote_violations) == 0 and len(overlap_violations) == 0

    # 5. Every qualifying fact has >=1 source with retrieval date + 64-hex snapshot_sha256;
    #    NOT RETRIEVED facts are not cited by any Brief.
    bad_sources: list[str] = []
    not_retrieved_ids: set[str] = set()
    for f in facts:
        if f["status"] == "NOT RETRIEVED":
            not_retrieved_ids.add(f["id"])
            continue
        valid_srcs = [
            s for s in f.get("sources", [])
            if s.get("retrieved") and isinstance(s.get("snapshot_sha256"), str) and len(s["snapshot_sha256"]) == 64
        ]
        if not valid_srcs:
            bad_sources.append(f["id"])
    cited_nr = [fid for fid in cited_ids if fid in not_retrieved_ids]
    c5_pass = len(bad_sources) == 0 and len(cited_nr) == 0

    # 6. Equalization table applied
    c6_pass = len(eq_table) == 8 and all("K" in v for v in eq_table.values())

    return {
        "all_passed": all([c1_pass, c2_pass, c3_pass, c4_pass, c5_pass, c6_pass]),
        "checks": {
            "M25_1_cited_facts_exist": {"passed": c1_pass, "cited_count": len(cited_ids), "missing": missing_ids},
            "M25_2_brief_Q_equals_forge": {"passed": c2_pass, "recomputed_Q_star": parsed["recomputed_Q_star"], "forge_Q_star": selected_forge_result["Q_star"]},
            "M25_3_independent_checker_2304": {"passed": c3_pass, "tag": "[SELF-CHECKED]", "mismatch_count": checker_report["mismatch_count"], "total_checked": checker_report["total_expected"]},
            "M25_4_no_quotes_or_25word_overlap": {"passed": c4_pass, "max_consecutive_word_overlap": max_overlap, "quote_violations": quote_violations, "overlap_violations": overlap_violations},
            "M25_5_hashes_and_no_not_retrieved_cited": {"passed": c5_pass, "bad_sources": bad_sources, "not_retrieved_count": len(not_retrieved_ids), "cited_not_retrieved": cited_nr},
            "M25_6_equalization_applied": {"passed": c6_pass, "equalized_total_per_subject": sum(v["K"] for v in eq_table.values())},
        },
    }


def run_full_audit(root: pathlib.Path = pathlib.Path(".")) -> dict[str, Any]:
    """Execute full multiverse computation, verification, Brief, rater packet, and M18-M25 audit."""
    results_dir = root / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    facts = forge.load_facts(root / "facts/facts.jsonl")
    facts_by_id = {f["id"]: f for f in facts}
    anchors = forge.load_json(root / "facts/anchors.json")
    targets = forge.load_json(root / "config/targets.json")
    categories = forge.load_json(root / "config/categories.json")
    grid = forge.load_json(root / "config/grid.json")
    selection_cfg = forge.load_json(root / "config/selection.json")
    rater_seed_cfg = forge.load_json(root / "config/rater_seed.json")

    eq_cache = forge.equalize_facts(facts, categories)
    _, eq_table = eq_cache

    code_hash = compute_code_hash(root)
    input_hashes = compute_input_hashes(root)

    multiverse_rows: list[dict[str, Any]] = []
    multiverse_by_key: dict[tuple[str, str, str], dict[str, Any]] = {}
    results_log_rows: list[dict[str, Any]] = []

    for subj in SUBJECTS:
        for targ in targets:
            for i_code, w_code, c_code, a_code in iter_cells(grid):
                res = forge.compute_cell(
                    subject=subj,
                    target=targ,
                    inc_rule=i_code,
                    weight_rule=w_code,
                    combine_rule=c_code,
                    anchor_rule=a_code,
                    facts=facts,
                    anchors=anchors,
                    targets=targets,
                    categories=categories,
                    grid=grid,
                    equalized_cache=eq_cache,
                )
                multiverse_rows.append(res)
                multiverse_by_key[(subj, targ, res["cell"])] = res
                results_log_rows.append({
                    "version": VERSION,
                    "code_hash": code_hash,
                    "input_hashes": input_hashes,
                    "subject": subj,
                    "target": targ,
                    "cell": res["cell"],
                    "Q_star": res["Q_star"],
                    "flags": res["flags"],
                    "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
                })

    multiverse_path = results_dir / "multiverse.jsonl"
    with multiverse_path.open("w", encoding="utf-8") as fh:
        for row in multiverse_rows:
            fh.write(json.dumps(row, separators=(",", ":")) + "\n")

    results_log_path = results_dir / "results.jsonl"
    with results_log_path.open("w", encoding="utf-8") as fh:
        for row in results_log_rows:
            fh.write(json.dumps(row, separators=(",", ":")) + "\n")

    # M26 independent second implementation verification
    checker_report = check_formula.verify_multiverse(
        multiverse_path=multiverse_path,
        facts_path=root / "facts/facts.jsonl",
        anchors_path=root / "facts/anchors.json",
        targets_path=root / "config/targets.json",
        categories_path=root / "config/categories.json",
        grid_path=root / "config/grid.json",
    )

    selection_result = select_brief_cell(multiverse_by_key, grid, selection_cfg)
    sel_cell = selection_result["cell"]
    sel_res = multiverse_by_key[("Quinn", "T0", sel_cell)]
    _, _, _, sel_a = sel_cell.split(".")

    brief_text = brief.render_brief(
        forge_result=sel_res,
        facts_by_id=facts_by_id,
        target_info=targets["T0"],
        anchor_info=anchors["Quinn"][sel_a],
        selection_rule_text=selection_cfg["rule_text"],
        seed=int(rater_seed_cfg["brief_seed"]),
        mask_names=False,
    )
    (results_dir / "selected_brief.txt").write_text(brief_text, encoding="utf-8")

    m18 = compute_m18_multiverse_stats(multiverse_by_key, grid)
    m19 = compute_m19_specificity(multiverse_by_key, grid, eq_table)
    m20 = compute_m20_selection_percentile(multiverse_by_key, selection_result, grid)
    m21 = compute_m21_demonstration(multiverse_by_key, grid)
    m22 = generate_m22_rater_packet(
        root=root,
        selected_cell=sel_cell,
        selection_rule_text=selection_cfg["rule_text"],
        facts=facts,
        facts_by_id=facts_by_id,
        anchors=anchors,
        targets=targets,
        categories=categories,
        grid=grid,
        rater_seed_cfg=rater_seed_cfg,
        multiverse_by_key=multiverse_by_key,
    )
    m25 = run_m25_coherence_checks(
        root=root,
        brief_text=brief_text,
        selected_forge_result=sel_res,
        facts=facts,
        eq_table=eq_table,
        checker_report=checker_report,
    )

    # Distinct retrieved domains count (§4 scope floor >= 3)
    domains = sorted({
        forge.registrable_domain(s["domain"])
        for f in facts
        if f["status"] != "NOT RETRIEVED"
        for s in f.get("sources", [])
        if s.get("snapshot_sha256")
    })

    summary = {
        "version": VERSION,
        "code_hash": code_hash,
        "input_hashes": input_hashes,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "scope_floors": {
            "equalized_facts_per_subject": sum(v["K"] for v in eq_table.values()),
            "brief_links_count": sel_res["n"],
            "sentence_template_count": len(brief.SENTENCE_TEMPLATES),
            "distinct_domains": domains,
            "distinct_domain_count": len(domains),
            "cells_computed": len(multiverse_rows),
        },
        "selection": selection_result,
        "m18_multiverse": m18,
        "m19_specificity": m19,
        "m20_selection_percentile": m20,
        "m21_demonstration": m21,
        "m22_persuasion": m22,
        "m25_coherence": m25,
        "m26_checker": checker_report,
    }
    (results_dir / "audit_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    out = run_full_audit()
    print(json.dumps({
        "selected_cell": out["selection"]["cell"],
        "Q_star": out["selection"]["Q_star_case"],
        "m25_all_passed": out["m25_coherence"]["all_passed"],
        "m26_passed": out["m26_checker"]["passed"],
    }, indent=2))
