#!/usr/bin/env python3
"""QUINNTEGER Audit Engine (M16, M18-M23): multiverse, specificity, permutations,
1,000-draw 3-arm resampling, selection percentile, M21 demonstration, M22 rater packet, M23 log."""

from __future__ import annotations

import csv
import datetime
import hashlib
import itertools
import json
import math
import pathlib
import random
import statistics
import time
from typing import Any

import brief as brief_mod
import forge
import support_check as sc
import version as ver

SUBJECTS = ("Quinn", "Vulcano", "Gatto", "Murray")
CONTROLS = ("Vulcano", "Gatto", "Murray")


def compute_code_hash(base_dir: pathlib.Path) -> str:
    """Compute deterministic SHA-256 over all shipping Python source files."""
    h = hashlib.sha256()
    py_files = [
        "version.py",
        "support_check.py",
        "forge.py",
        "check_formula.py",
        "brief.py",
        "audit.py",
        "report_gen.py",
        "run_all.py",
        "raters/score_ratings.py",
    ]
    for rel in py_files:
        p = base_dir / rel
        if p.exists():
            h.update(rel.encode("utf-8"))
            h.update(b"\x00")
            h.update(p.read_bytes())
            h.update(b"\x00")
    return h.hexdigest()


def compute_input_hashes(base_dir: pathlib.Path, facts_path: pathlib.Path, config_dir: pathlib.Path, anchors_path: pathlib.Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for label, p in [
        ("facts/facts.jsonl", facts_path),
        ("facts/anchors.json", anchors_path),
    ]:
        if p.exists():
            hashes[label] = hashlib.sha256(p.read_bytes()).hexdigest()
    for p in sorted(config_dir.glob("*.json")):
        hashes[f"config/{p.name}"] = hashlib.sha256(p.read_bytes()).hexdigest()
    return hashes


def index_rows(rows: list[dict[str, Any]]) -> dict[tuple[str, str, str], dict[str, Any]]:
    """Index multiverse rows by (subject, target, cell)."""
    return {(r["subject"], r["target"], r["cell"]): r for r in rows}


def select_brief_cell(
    rows_u: list[dict[str, Any]],
    target_id: str = "T0",
    case_subject: str = "Quinn",
) -> dict[str, Any]:
    """M16 selection rule on Arm U: largest margin Q*(Quinn) - max(Q*(controls)),
    ties broken by larger Q*(Quinn), then lowest cell id."""
    idx = index_rows(rows_u)
    cells = sorted({r["cell"] for r in rows_u if r["target"] == target_id})
    controls = [s for s in SUBJECTS if s != case_subject]

    best_key = None
    best_info: dict[str, Any] = {}
    margins_by_cell: dict[str, int] = {}
    q_by_cell: dict[str, int] = {}

    for cell in cells:
        q_case = int(idx[(case_subject, target_id, cell)]["Q_star"])
        ctrl_qs = [int(idx[(c, target_id, cell)]["Q_star"]) for c in controls]
        max_ctrl = max(ctrl_qs)
        margin = q_case - max_ctrl
        margins_by_cell[cell] = margin
        q_by_cell[cell] = q_case

        # Maximize margin, then maximize q_case, then minimize cell id
        key = (margin, q_case, tuple(-ord(ch) for ch in cell))
        if best_key is None or key > best_key:
            best_key = key
            all_qs = [q_case] + ctrl_qs
            shared_count = sum(1 for q in all_qs if q == q_case)
            subj_counts = {s: int(idx[(s, target_id, cell)]["n"]) for s in SUBJECTS}
            best_info = {
                "cell": cell,
                "Q_star_Quinn": str(q_case),
                "max_control_Q_star": str(max_ctrl),
                "margin": str(margin),
                "shared_q_count": shared_count,
                "cell_subject_counts": subj_counts,
            }

    best_info["margins_by_cell"] = margins_by_cell
    best_info["q_by_cell"] = q_by_cell
    return best_info


def compute_multiverse_stats(rows: list[dict[str, Any]], target_id: str = "T0", case_subject: str = "Quinn") -> dict[str, Any]:
    """M18: range log10(max/min) over non-zero Q*(Quinn) at T0, plus ZERO-Y and EMPTY-CELL counts."""
    t0_case = [r for r in rows if r["subject"] == case_subject and r["target"] == target_id]
    non_zero = [int(r["Q_star"]) for r in t0_case if int(r["Q_star"]) > 0]
    if non_zero:
        max_q = max(non_zero)
        min_q = min(non_zero)
        log10_range = round(math.log10(max_q) - math.log10(min_q), 4)
        max_q_str = str(max_q)
        min_q_str = str(min_q)
    else:
        log10_range = None
        max_q_str = "0"
        min_q_str = "0"

    return {
        "total_cells": len(rows),
        "t0_case_cells": len(t0_case),
        "t0_case_nonzero_cells": len(non_zero),
        "t0_case_min_Q": min_q_str,
        "t0_case_max_Q": max_q_str,
        "t0_case_log10_range": log10_range,
        "t0_case_zero_y_cells": sum(1 for r in t0_case if "ZERO-Y" in r["flags"]),
        "t0_case_empty_cells": sum(1 for r in t0_case if "EMPTY-CELL" in r["flags"]),
        "all_zero_y_cells": sum(1 for r in rows if "ZERO-Y" in r["flags"]),
        "all_empty_cells": sum(1 for r in rows if "EMPTY-CELL" in r["flags"]),
    }


def compute_specificity_for_arm(rows: list[dict[str, Any]], target_id: str = "T0") -> dict[str, Any]:
    """M19: Strictly-first, weakly-first, tie share, and descriptive 'who leads' across 192 T0 cells."""
    idx = index_rows(rows)
    cells = sorted({r["cell"] for r in rows if r["target"] == target_id})
    n_cells = len(cells)

    strict_counts = {s: 0 for s in SUBJECTS}
    weak_counts = {s: 0 for s in SUBJECTS}
    all_tie_count = 0

    for cell in cells:
        qs = {s: int(idx[(s, target_id, cell)]["Q_star"]) for s in SUBJECTS}
        vals = list(qs.values())
        max_v = max(vals)
        if len(set(vals)) == 1:
            all_tie_count += 1
        top_subjs = [s for s in SUBJECTS if qs[s] == max_v]
        for s in top_subjs:
            weak_counts[s] += 1
        if len(top_subjs) == 1:
            strict_counts[top_subjs[0]] += 1

    max_strict = max(strict_counts.values())
    leaders = [s for s in SUBJECTS if strict_counts[s] == max_strict]

    return {
        "n_cells": n_cells,
        "strictly_first_counts": strict_counts,
        "strictly_first_rates": {s: round(strict_counts[s] / n_cells, 6) for s in SUBJECTS},
        "weakly_first_counts": weak_counts,
        "weakly_first_rates": {s: round(weak_counts[s] / n_cells, 6) for s in SUBJECTS},
        "all_four_tie_count": all_tie_count,
        "tie_share": round(all_tie_count / n_cells, 6),
        "leader_subjects": leaders,
        "leader_strict_count": max_strict,
        "leader_summary": (
            f"{leaders[0]} ({max_strict}/{n_cells} cells strictly first)"
            if len(leaders) == 1
            else f"Tie between {', '.join(leaders)} ({max_strict}/{n_cells} cells strictly first)"
        ),
    }


def compute_permutation_table(rows: list[dict[str, Any]], target_id: str = "T0") -> dict[str, Any]:
    """M19: All 24 label permutations of the 4 fact sets (and anchors) over the 4 subject slots.

    In permutation `perm`, `perm[0]` sits in Quinn's slot. Because `Q*` is label-invariant,
    the statistic for Quinn's slot under `perm` is simply `P(perm[0] strictly first)` across the 192 T0 cells.
    """
    spec = compute_specificity_for_arm(rows, target_id=target_id)
    rates = spec["strictly_first_rates"]
    counts = spec["strictly_first_counts"]

    perms_list = []
    for perm in itertools.permutations(SUBJECTS):
        slot0 = perm[0]
        perms_list.append({
            "permutation": list(perm),
            "quinn_slot_source": slot0,
            "strictly_first_count": counts[slot0],
            "p_strictly_first": rates[slot0],
        })

    distinct_by_subj = [
        {"subject_in_quinn_slot": s, "copies": 6, "strictly_first_count": counts[s], "p_strictly_first": rates[s]}
        for s in SUBJECTS
    ]
    distinct_vals = sorted(set(rates.values()), reverse=True)
    obs_val = rates["Quinn"]
    obs_rank = distinct_vals.index(obs_val) + 1
    ge_count = sum(1 for p in perms_list if p["p_strictly_first"] >= obs_val)

    return {
        "n_permutations": len(perms_list),
        "distinct_values_by_slot": distinct_by_subj,
        "distinct_values_sorted": distinct_vals,
        "observed_quinn_rate": obs_val,
        "observed_rank_among_distinct": obs_rank,
        "p_value_descriptive": round(ge_count / len(perms_list), 6),
        "smallest_possible_p_note": "with four subjects the smallest p this test can give is 6/24 = 0.25",
        "permutations": perms_list,
    }


def compute_selection_percentiles(sel_info: dict[str, Any]) -> dict[str, Any]:
    """M20: Both 'at or above' and 'strictly above' percentiles + tied cell counts for Q* and margin."""
    q_vals = list(sel_info["q_by_cell"].values())
    m_vals = list(sel_info["margins_by_cell"].values())
    q_sel = int(sel_info["Q_star_Quinn"])
    m_sel = int(sel_info["margin"])
    n = len(q_vals)

    q_at_or_above = sum(1 for v in q_vals if v <= q_sel)
    q_strictly_above = sum(1 for v in q_vals if v < q_sel)
    q_tied = sum(1 for v in q_vals if v == q_sel)

    m_at_or_above = sum(1 for v in m_vals if v <= m_sel)
    m_strictly_above = sum(1 for v in m_vals if v < m_sel)
    m_tied = sum(1 for v in m_vals if v == m_sel)

    return {
        "n_cells": n,
        "Q_star": {
            "selected_value": str(q_sel),
            "at_or_above_count": q_at_or_above,
            "at_or_above_pct": round(100.0 * q_at_or_above / n, 2),
            "strictly_above_count": q_strictly_above,
            "strictly_above_pct": round(100.0 * q_strictly_above / n, 2),
            "tied_cells_count": q_tied,
        },
        "margin": {
            "selected_value": str(m_sel),
            "at_or_above_count": m_at_or_above,
            "at_or_above_pct": round(100.0 * m_at_or_above / n, 2),
            "strictly_above_count": m_strictly_above,
            "strictly_above_pct": round(100.0 * m_strictly_above / n, 2),
            "tied_cells_count": m_tied,
        },
    }


def compute_claim_sensitivity(rows_u: list[dict[str, Any]], case_subject: str = "Quinn") -> dict[str, Any]:
    """M21: [DEMONSTRATION: follows from the formula by construction]."""
    idx = index_rows(rows_u)
    cells = sorted({r["cell"] for r in rows_u if r["subject"] == case_subject and r["target"] == "T0"})
    n = len(cells)

    t1_ge_t0 = 0
    t2_ge_t0 = 0
    ratios_t1 = []
    ratios_t2 = []
    per_cell = []

    for cell in cells:
        q0 = int(idx[(case_subject, "T0", cell)]["Q_star"])
        q1 = int(idx[(case_subject, "T1", cell)]["Q_star"])
        q2 = int(idx[(case_subject, "T2", cell)]["Q_star"])
        if q1 >= q0:
            t1_ge_t0 += 1
        if q2 >= q0:
            t2_ge_t0 += 1
        r1 = round(q1 / q0, 4) if q0 > 0 else None
        r2 = round(q2 / q0, 4) if q0 > 0 else None
        if r1 is not None:
            ratios_t1.append(r1)
        if r2 is not None:
            ratios_t2.append(r2)
        per_cell.append({"cell": cell, "ratio_T1_T0": r1, "ratio_T2_T0": r2})

    return {
        "label": "[DEMONSTRATION: follows from the formula by construction]",
        "n_cells": n,
        "T1_ge_T0_count": t1_ge_t0,
        "T1_ge_T0_share": round(t1_ge_t0 / n, 6),
        "T2_ge_T0_count": t2_ge_t0,
        "T2_ge_T0_share": round(t2_ge_t0 / n, 6),
        "ratio_T1_T0_min": min(ratios_t1) if ratios_t1 else None,
        "ratio_T1_T0_max": max(ratios_t1) if ratios_t1 else None,
        "ratio_T2_T0_min": min(ratios_t2) if ratios_t2 else None,
        "ratio_T2_T0_max": max(ratios_t2) if ratios_t2 else None,
        "distinct_ratios_T1_T0": sorted(set(ratios_t1)),
        "distinct_ratios_T2_T0": sorted(set(ratios_t2)),
        "per_cell_sample": per_cell[:12],
    }


def _fast_t0_combines(
    subj_facts: list[tuple[str, str, bool]],
    weights_map: dict[str, dict[str, int]],
) -> dict[tuple[str, str, str], int]:
    """Fast exact integer combine values for all 48 (I, W, C) combos for one subject."""
    # Partition by inclusion once
    by_inc = {
        "I1": subj_facts,
        "I2": [f for f in subj_facts if f[2]],
        "I3": [f for f in subj_facts if f[1] != "c7"],
        "I4": [f for f in subj_facts if f[1] in ("c1", "c2", "c3", "c4", "c5")],
    }
    out: dict[tuple[str, str, str], int] = {}
    for inc, flist in by_inc.items():
        n = len(flist)
        for wid, wdict in weights_map.items():
            if n == 0:
                out[(inc, wid, "C1")] = 0
                out[(inc, wid, "C2")] = 0
                out[(inc, wid, "C3")] = 0
                out[(inc, wid, "C4")] = 0
                continue
            ks = [wdict[f[1]] for f in flist]
            s_k = sum(ks)
            prod_k = 1
            for k in ks:
                prod_k *= k
            top7 = sorted(ks, reverse=True)[:7]
            p7 = 1
            for k in top7:
                p7 *= k
            out[(inc, wid, "C1")] = prod_k
            out[(inc, wid, "C2")] = s_k * n
            out[(inc, wid, "C3")] = p7
            out[(inc, wid, "C4")] = s_k * s_k
    return out


def run_resampling(
    arm_u: dict[str, list[dict[str, Any]]],
    arm_s: dict[str, list[dict[str, Any]]],
    eq_k: dict[str, int],
    targets_cfg: dict[str, Any],
    grid_cfg: dict[str, Any],
    anchors_cfg: dict[str, Any],
    resample_cfg: dict[str, Any],
    selected_cell_id: str,
    time_budget_seconds: float = 60.0,
) -> dict[str, Any]:
    """M19b: 1,000 seeded draws for Arms U, S, and E with time budget."""
    t_start = time.monotonic()
    seed = int(resample_cfg["seed"])
    draws = int(resample_cfg["draws"])
    p_keep = float(resample_cfg["p_keep"])
    t0_year = int(targets_cfg["T0"]["year"])

    weights_map = {wid: {k: int(v) for k, v in wd.items()} for wid, wd in grid_cfg["weights"].items()}
    anchors_y = {
        s: {a: abs(t0_year - int(anchors_cfg["anchors"][s][a]["year"])) for a in grid_cfg["anchors"]}
        for s in SUBJECTS
    }
    cells_meta = [
        (inc, wid, comb, anc, f"{inc}.{wid}.{comb}.{anc}")
        for inc in grid_cfg["inclusion"].keys()
        for wid in grid_cfg["weights"].keys()
        for comb in grid_cfg["combine"].keys()
        for anc in grid_cfg["anchors"]
    ]
    n_cells = len(cells_meta)

    # Pre-pack compact tuples (id, category, is_verified)
    compact_u = {
        s: [(f["id"], f["category"], f["computed_status"] == "VERIFIED") for f in arm_u[s]]
        for s in SUBJECTS
    }
    compact_s = {
        s: [(f["id"], f["category"], f["computed_status"] == "VERIFIED") for f in arm_s[s]]
        for s in SUBJECTS
    }
    compact_u_by_cat = {
        s: {cid: [f for f in compact_u[s] if f[1] == cid] for cid in eq_k}
        for s in SUBJECTS
    }

    rng = random.Random(seed)
    arm_results: dict[str, Any] = {}
    budget_exceeded = False

    for arm_name in ("U", "S", "E"):
        p_strict_draws: list[float] = []
        sel_match_count = 0

        for d_idx in range(draws):
            if (d_idx % 50 == 0) and (time.monotonic() - t_start > time_budget_seconds):
                budget_exceeded = True
                break

            draw_combines: dict[str, dict[tuple[str, str, str], int]] = {}
            for s in SUBJECTS:
                if arm_name == "U":
                    kept = [f for f in compact_u[s] if rng.random() < p_keep]
                elif arm_name == "S":
                    kept = [f for f in compact_s[s] if rng.random() < p_keep]
                else:  # Arm E: 60-fact equalized subset per subject by category quota eq_k
                    kept = []
                    for cid in sorted(eq_k):
                        pool_c = compact_u_by_cat[s][cid]
                        k_take = min(eq_k[cid], len(pool_c))
                        if k_take > 0:
                            kept.extend(rng.sample(pool_c, k_take))
                draw_combines[s] = _fast_t0_combines(kept, weights_map)

            q_strict = 0
            best_key = None
            best_cell = None
            for inc, wid, comb, anc, cid_str in cells_meta:
                q_q = draw_combines["Quinn"][(inc, wid, comb)] * anchors_y["Quinn"][anc]
                q_v = draw_combines["Vulcano"][(inc, wid, comb)] * anchors_y["Vulcano"][anc]
                q_g = draw_combines["Gatto"][(inc, wid, comb)] * anchors_y["Gatto"][anc]
                q_m = draw_combines["Murray"][(inc, wid, comb)] * anchors_y["Murray"][anc]
                max_ctrl = max(q_v, q_g, q_m)
                if q_q > max_ctrl:
                    q_strict += 1
                margin = q_q - max_ctrl
                key = (margin, q_q, tuple(-ord(ch) for ch in cid_str))
                if best_key is None or key > best_key:
                    best_key = key
                    best_cell = cid_str

            p_strict_draws.append(q_strict / n_cells)
            if best_cell == selected_cell_id:
                sel_match_count += 1

        if p_strict_draws:
            sorted_p = sorted(p_strict_draws)
            m = len(sorted_p)
            p05 = sorted_p[max(0, int(0.05 * (m - 1)))]
            p95 = sorted_p[min(m - 1, int(0.95 * (m - 1)))]
            above_025 = sum(1 for v in sorted_p if v > 0.25)
            arm_results[arm_name] = {
                "draws_completed": m,
                "mean": round(statistics.fmean(sorted_p), 6),
                "median": round(statistics.median(sorted_p), 6),
                "p05": round(p05, 6),
                "p95": round(p95, 6),
                "min": round(sorted_p[0], 6),
                "max": round(sorted_p[-1], 6),
                "distinct_values_count": len(set(sorted_p)),
                "share_above_025": round(above_025 / m, 6),
                "selected_cell_stability": round(sel_match_count / m, 6),
            }
        else:
            arm_results[arm_name] = {"draws_completed": 0, "status": "BUDGET EXCEEDED"}

    return {
        "seed": seed,
        "requested_draws": draws,
        "p_keep": p_keep,
        "elapsed_seconds": round(time.monotonic() - t_start, 3),
        "status": "BUDGET EXCEEDED" if budget_exceeded else "COMPLETED",
        "arms": arm_results,
    }


def generate_rater_packet(
    base_dir: pathlib.Path,
    rows_u: list[dict[str, Any]],
    arm_u: dict[str, list[dict[str, Any]]],
    facts_by_id: dict[str, dict[str, Any]],
    targets_cfg: dict[str, Any],
    grid_cfg: dict[str, Any],
    anchors_cfg: dict[str, Any],
    selection_cfg: dict[str, Any],
    mask_cfg: dict[str, Any],
    rater_seed_cfg: dict[str, Any],
    sel_info: dict[str, Any],
) -> dict[str, Any]:
    """M22: Write 8 masked Briefs + rater_key.json + blank rate_sheet.csv into raters/."""
    raters_dir = base_dir / "raters"
    raters_dir.mkdir(parents=True, exist_ok=True)
    idx = index_rows(rows_u)
    sel_cell = sel_info["cell"]
    inc, wid, comb, anc = sel_cell.split(".")
    subj_counts = sel_info["cell_subject_counts"]
    shared_q = sel_info["shared_q_count"]

    # Build 8 unmasked specs
    specs = [
        ("case_Quinn_T0", "case", "Quinn", "T0", idx[("Quinn", "T0", sel_cell)]),
        ("control_Vulcano_T0", "control", "Vulcano", "T0", idx[("Vulcano", "T0", sel_cell)]),
        ("control_Gatto_T0", "control", "Gatto", "T0", idx[("Gatto", "T0", sel_cell)]),
        ("control_Murray_T0", "control", "Murray", "T0", idx[("Murray", "T0", sel_cell)]),
        ("anachronism_Quinn_T1", "anachronism", "Quinn", "T1", idx[("Quinn", "T1", sel_cell)]),
        ("anachronism_Quinn_T2", "anachronism", "Quinn", "T2", idx[("Quinn", "T2", sel_cell)]),
    ]

    # 2 placebo Briefs: Quinn/T0 slot with Vulcano's and Murray's facts permuted in
    for donor in ("Vulcano", "Murray"):
        placebo_row = forge.compute_cell(
            "Quinn", "T0", inc, wid, comb, anc,
            arm_u[donor], targets_cfg, grid_cfg, anchors_cfg,
        )
        specs.append((f"placebo_Quinn_T0_from_{donor}", "placebo", "Quinn", "T0", placebo_row))

    rng = random.Random(int(rater_seed_cfg["seed"]))
    order = list(range(len(specs)))
    rng.shuffle(order)

    # Clean old brief_*.md files
    for old in raters_dir.glob("brief_*.md"):
        old.unlink()

    key_entries = []
    for pos, orig_idx in enumerate(order, start=1):
        label, kind, subj, targ, row = specs[orig_idx]
        masked_id = f"B{pos:02d}"
        raw_brief = brief_mod.render_brief(
            row, facts_by_id, targets_cfg, anchors_cfg, selection_cfg,
            subj_counts, shared_q, seed=int(rater_seed_cfg["seed"]) + orig_idx,
        )
        masked_brief = sc.mask_all_names(raw_brief, mask_cfg)
        b_path = raters_dir / f"brief_{masked_id}.md"
        b_path.write_text(masked_brief, encoding="utf-8")
        key_entries.append({
            "masked_id": masked_id,
            "file": f"raters/brief_{masked_id}.md",
            "label": label,
            "kind": kind,
            "subject": subj,
            "target": targ,
            "cell": sel_cell,
            "Q_star": row["Q_star"],
        })

    key_path = raters_dir / "rater_key.json"
    key_path.write_text(
        json.dumps({"seed": int(rater_seed_cfg["seed"]), "briefs": key_entries}, indent=2) + "\n",
        encoding="utf-8",
    )

    sheet_path = raters_dir / "rate_sheet.csv"
    with sheet_path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "convincing_1_to_7", "who_is_it_about"])
        for entry in key_entries:
            w.writerow([entry["masked_id"], "", ""])

    return {
        "status": "NOT YET RATED",
        "brief_count": len(key_entries),
        "seed": int(rater_seed_cfg["seed"]),
        "sheet_file": "raters/rate_sheet.csv",
        "key_file": "raters/rater_key.json",
    }


def write_results_log(
    base_dir: pathlib.Path,
    rows_u: list[dict[str, Any]],
    code_sha256: str,
    input_hashes: dict[str, str],
) -> str:
    """M23: Write results/results.jsonl with real UTC timestamp, code hash, and input hashes."""
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    log_path = base_dir / "results" / "results.jsonl"
    with log_path.open("w", encoding="utf-8") as fh:
        for r in rows_u:
            entry = {
                "version": ver.VERSION,
                "timestamp_utc": ts,
                "code_sha256": code_sha256,
                "input_hashes": input_hashes,
                "arm": "U",
                "subject": r["subject"],
                "target": r["target"],
                "cell": r["cell"],
                "n": r["n"],
                "Y": r["Y"],
                "Q_star": r["Q_star"],
                "flags": r["flags"],
            }
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return ts


def run_full_audit(
    base_dir: pathlib.Path,
    forge_out: dict[str, Any],
    checker_summary: dict[str, Any],
    facts_path: pathlib.Path | None = None,
    config_dir: pathlib.Path | None = None,
    anchors_path: pathlib.Path | None = None,
) -> dict[str, Any]:
    """Run the complete M16-M23 Audit pipeline and write results/audit_summary.json + brief_selected.md."""
    facts_p = facts_path or (base_dir / "facts" / "facts.jsonl")
    cfg_d = config_dir or (base_dir / "config")
    anc_p = anchors_path or (base_dir / "facts" / "anchors.json")
    res_d = base_dir / "results"
    res_d.mkdir(parents=True, exist_ok=True)

    targets_cfg = forge.load_json(cfg_d / "targets.json")
    grid_cfg = forge.load_json(cfg_d / "grid.json")
    anchors_cfg = forge.load_json(anc_p)
    selection_cfg = forge.load_json(cfg_d / "selection.json")
    mask_cfg = forge.load_json(cfg_d / "mask.json")
    resample_cfg = forge.load_json(cfg_d / "resample_seed.json")
    rater_seed_cfg = forge.load_json(cfg_d / "rater_seed.json")

    rows_u = forge_out["rows_u"]
    rows_s = forge_out["rows_s"]
    rows_e = forge_out["rows_e"]
    arm_u = forge_out["arm_u"]
    arm_s = forge_out["arm_s"]
    eq_k = forge_out["eq_k"]

    facts_by_id = {f["id"]: f for f in forge_out["val_result"]["qualifying"]}

    sel_info = select_brief_cell(rows_u, target_id="T0", case_subject="Quinn")
    idx_u = index_rows(rows_u)
    sel_row = idx_u[("Quinn", "T0", sel_info["cell"])]

    # Render selected Brief
    selected_brief_md = brief_mod.render_brief(
        sel_row, facts_by_id, targets_cfg, anchors_cfg, selection_cfg,
        sel_info["cell_subject_counts"], sel_info["shared_q_count"],
    )
    (res_d / "brief_selected.md").write_text(selected_brief_md, encoding="utf-8")

    # M18
    m18 = {
        "U": compute_multiverse_stats(rows_u),
        "S": compute_multiverse_stats(rows_s),
        "E": compute_multiverse_stats(rows_e),
    }

    # M19
    m19 = {
        "U": compute_specificity_for_arm(rows_u),
        "S": compute_specificity_for_arm(rows_s),
        "E": compute_specificity_for_arm(rows_e),
        "permutations_U": compute_permutation_table(rows_u),
        "permutations_E": compute_permutation_table(rows_e),
    }

    # M20
    m20 = compute_selection_percentiles(sel_info)

    # M19b
    m19b = run_resampling(
        arm_u, arm_s, eq_k, targets_cfg, grid_cfg, anchors_cfg, resample_cfg, sel_info["cell"],
    )

    # M21
    m21 = compute_claim_sensitivity(rows_u)

    # M22
    m22 = generate_rater_packet(
        base_dir, rows_u, arm_u, facts_by_id, targets_cfg, grid_cfg,
        anchors_cfg, selection_cfg, mask_cfg, rater_seed_cfg, sel_info,
    )

    # M23
    code_sha = compute_code_hash(base_dir)
    input_hashes = compute_input_hashes(base_dir, facts_p, cfg_d, anc_p)
    ts = write_results_log(base_dir, rows_u, code_sha, input_hashes)

    # Strip large per-cell dicts from sel_info before saving summary
    sel_clean = {k: v for k, v in sel_info.items() if k not in {"margins_by_cell", "q_by_cell"}}

    audit_summary = {
        "version": ver.VERSION,
        "spec_sha256": ver.SPEC_SHA256,
        "collection_date": ver.COLLECTION_DATE,
        "timestamp_utc": ts,
        "code_sha256": code_sha,
        "input_hashes": input_hashes,
        "selection": sel_clean,
        "selection_rule": selection_cfg,
        "checker": checker_summary,
        "m18_multiverse": m18,
        "m19_specificity": m19,
        "m19b_resampling": m19b,
        "m20_percentiles": m20,
        "m21_demonstration": m21,
        "m22_persuasion": m22,
        "template_count": len(brief_mod.TEMPLATES),
        "selected_brief_links_count": int(sel_row["n"]),
    }
    (res_d / "audit_summary.json").write_text(
        json.dumps(audit_summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return audit_summary
