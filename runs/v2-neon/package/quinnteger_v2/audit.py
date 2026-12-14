#!/usr/bin/env python3
"""QUINNTEGER v2 — The Audit (M18–M23).

Computes:
  - M18: Multiverse range log10(max/min) and ZERO-Y / EMPTY-CELL counts
  - M19: Specificity (strictly/weakly first, TIE SHARE, 24 placebo permutations) for Arm U and Arm E
  - M19b: 1,000 seeded resampled draws for Arm U (p=0.8) and Arm E (60-fact quota) with time budget
  - M20: Selection percentile (at-or-above, strictly-above, tied count) & margin comparison
  - M21: Claim-sensitivity [DEMONSTRATION: follows from the formula by construction]
  - M22: Persuasion packet in raters/ (8 masked Briefs, rate_sheet.csv, score_ratings.py)
  - M23: Results log (results/results.jsonl) with real UTC timestamp, code hash, and input hashes

Standard library only. Relative paths only.
"""

from __future__ import annotations

import csv
import datetime
import decimal
import hashlib
import itertools
import json
import math
import platform
import random
import re
import sys
import time
from pathlib import Path
from typing import Any

from brief import check_brief_grammar, parse_links_and_recompute_q_star, render_brief, select_brief_cell
from forge import compute_cell, get_anchor_year, load_json
from support_check import load_and_check_facts
from version import VERSION

decimal.getcontext().prec = 60


def exact_log10_ratio(num: int, den: int) -> float:
    """Compute log10(num / den) for arbitrarily large positive integers without float overflow."""
    if num <= 0 or den <= 0:
        raise ValueError("Both num and den must be positive")
    # Use Decimal.log10() which supports arbitrary precision integers
    d_num = decimal.Decimal(num)
    d_den = decimal.Decimal(den)
    return float(d_num.log10() - d_den.log10())


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s:
                rows.append(json.loads(s))
    return rows


def compute_m18(rows: list[dict[str, Any]], case_subject: str = "Quinn", target: str = "T0") -> dict[str, Any]:
    """M18: Multiverse range log10(max/min) over non-zero cells + ZERO-Y / EMPTY-CELL counts."""
    t0_case = [r for r in rows if r["subject"] == case_subject and r["target"] == target]
    nonzero = [int(r["Q_star"]) for r in t0_case if int(r["Q_star"]) > 0]
    zero_y_t0 = sum(1 for r in t0_case if "ZERO-Y" in r.get("flags", []))
    empty_t0 = sum(1 for r in t0_case if "EMPTY-CELL" in r.get("flags", []))
    zero_y_all = sum(1 for r in rows if "ZERO-Y" in r.get("flags", []))
    empty_all = sum(1 for r in rows if "EMPTY-CELL" in r.get("flags", []))

    min_q = min(nonzero) if nonzero else 0
    max_q = max(nonzero) if nonzero else 0
    log10_span = exact_log10_ratio(max_q, min_q) if (min_q > 0 and max_q > 0) else None
    return {
        "target": target,
        "case_subject": case_subject,
        "total_cells_t0_case": len(t0_case),
        "nonzero_cells_t0_case": len(nonzero),
        "min_nonzero_Q_star": str(min_q),
        "max_nonzero_Q_star": str(max_q),
        "log10_max_over_min": round(log10_span, 6) if log10_span is not None else None,
        "zero_y_cells_t0_case": zero_y_t0,
        "empty_cells_t0_case": empty_t0,
        "zero_y_cells_all_2304": zero_y_all,
        "empty_cells_all_2304": empty_all,
    }


def compute_specificity_for_t0(
    rows: list[dict[str, Any]],
    subjects: list[str],
    target: str = "T0",
    permutation_mode: str = "all_24",
) -> dict[str, Any]:
    """M19: Strictly first, weakly first, TIE SHARE, and 24 placebo label+anchor permutations."""
    by_cell: dict[str, dict[str, int]] = {}
    for r in rows:
        if r["target"] != target:
            continue
        by_cell.setdefault(r["cell"], {})[r["subject"]] = int(r["Q_star"])

    cells = sorted(by_cell.keys())
    n_cells = len(cells)

    strict_counts = {s: 0 for s in subjects}
    weak_counts = {s: 0 for s in subjects}
    all_four_tie = 0

    for cid in cells:
        vals = by_cell[cid]
        max_v = max(vals[s] for s in subjects)
        winners = [s for s in subjects if vals[s] == max_v]
        if len(set(vals[s] for s in subjects)) == 1:
            all_four_tie += 1
        for w in winners:
            weak_counts[w] += 1
        if len(winners) == 1:
            strict_counts[winners[0]] += 1

    # 24 placebo permutations of the labels of the four fact sets (and their anchors) over the 4 slots.
    # For each permutation perm, slot i receives subject perm[i]'s (facts, anchors), so slot 0 (Quinn's slot)
    # gets perm[0]'s Q* in every cell, while slots 1..3 get perm[1..3].
    perms = list(itertools.permutations(subjects))
    if permutation_mode == "identity_only":
        perms = [tuple(subjects)] * 24

    perm_strict_stats: list[float] = []
    perm_weak_stats: list[float] = []
    for perm in perms:
        slot0 = perm[0]
        others = perm[1:]
        s_cnt = 0
        w_cnt = 0
        for cid in cells:
            vals = by_cell[cid]
            v0 = vals[slot0]
            max_other = max(vals[o] for o in others)
            if v0 > max_other:
                s_cnt += 1
            if v0 >= max_other:
                w_cnt += 1
        perm_strict_stats.append(s_cnt / n_cells)
        perm_weak_stats.append(w_cnt / n_cells)

    obs_strict = strict_counts["Quinn"] / n_cells
    obs_weak = weak_counts["Quinn"] / n_cells
    # Rank (1-indexed): number of permutations with stat >= observed (one-sided p = rank / 24)
    rank_strict = sum(1 for v in perm_strict_stats if v >= obs_strict)
    rank_weak = sum(1 for v in perm_weak_stats if v >= obs_weak)

    return {
        "n_cells": n_cells,
        "p_strictly_first": {s: round(strict_counts[s] / n_cells, 6) for s in subjects},
        "strictly_first_counts": strict_counts,
        "p_weakly_first": {s: round(weak_counts[s] / n_cells, 6) for s in subjects},
        "weakly_first_counts": weak_counts,
        "tie_share_all_four": round(all_four_tie / n_cells, 6),
        "tie_count_all_four": all_four_tie,
        "permutations": {
            "count": len(perms),
            "observed_p_quinn_strict": round(obs_strict, 6),
            "rank_strict_of_24": rank_strict,
            "p_value_strict": round(rank_strict / len(perms), 6),
            "observed_p_quinn_weak": round(obs_weak, 6),
            "rank_weak_of_24": rank_weak,
            "p_value_weak": round(rank_weak / len(perms), 6),
            "min_possible_p_note": "24 permutations can't give p below 0.042",
            "distribution_strict": [round(x, 6) for x in perm_strict_stats],
        },
    }


def compute_m20_selection_percentile(
    selection_info: dict[str, Any],
) -> dict[str, Any]:
    """M20: Percentile of Brief's Q*(Quinn) and margin among all 192 T0 cells (with ties)."""
    sel_cell = selection_info["cell"]
    q_map = {k: int(v) for k, v in selection_info["all_cell_q_case"].items()}
    m_map = {k: int(v) for k, v in selection_info["all_cell_margins"].items()}

    sel_q = q_map[sel_cell]
    sel_m = m_map[sel_cell]
    n = len(q_map)

    q_le = sum(1 for v in q_map.values() if v <= sel_q)
    q_lt = sum(1 for v in q_map.values() if v < sel_q)
    q_eq = sum(1 for v in q_map.values() if v == sel_q)

    m_le = sum(1 for v in m_map.values() if v <= sel_m)
    m_lt = sum(1 for v in m_map.values() if v < sel_m)
    m_eq = sum(1 for v in m_map.values() if v == sel_m)

    other_margins = sorted(v for cid, v in m_map.items() if cid != sel_cell)
    median_other_margin = other_margins[len(other_margins) // 2]
    pos_margins = sum(1 for v in m_map.values() if v > 0)
    zero_margins = sum(1 for v in m_map.values() if v == 0)
    neg_margins = sum(1 for v in m_map.values() if v < 0)

    return {
        "selected_cell": sel_cell,
        "selected_Q_star": str(sel_q),
        "Q_star_percentile_at_or_above": round(100.0 * q_le / n, 4),
        "Q_star_percentile_strictly_above": round(100.0 * q_lt / n, 4),
        "Q_star_tied_cells": q_eq,
        "selected_margin": str(sel_m),
        "margin_percentile_at_or_above": round(100.0 * m_le / n, 4),
        "margin_percentile_strictly_above": round(100.0 * m_lt / n, 4),
        "margin_tied_cells": m_eq,
        "other_191_margins_median": str(median_other_margin),
        "other_191_margins_min": str(min(other_margins)),
        "other_191_margins_max": str(max(other_margins)),
        "cells_with_positive_margin": pos_margins,
        "cells_with_zero_margin": zero_margins,
        "cells_with_negative_margin": neg_margins,
    }


def compute_m21_demonstration(
    rows: list[dict[str, Any]],
    case_subject: str = "Quinn",
) -> dict[str, Any]:
    """M21: Claim-sensitivity [DEMONSTRATION: follows from the formula by construction]."""
    by_t: dict[str, dict[str, int]] = {"T0": {}, "T1": {}, "T2": {}}
    for r in rows:
        if r["subject"] == case_subject and r["target"] in by_t:
            by_t[r["target"]][r["cell"]] = int(r["Q_star"])

    cells = sorted(by_t["T0"].keys())
    t1_ge = 0
    t2_ge = 0
    ratios_t1: list[float] = []
    ratios_t2: list[float] = []
    per_cell: list[dict[str, Any]] = []

    for cid in cells:
        q0 = by_t["T0"][cid]
        q1 = by_t["T1"][cid]
        q2 = by_t["T2"][cid]
        if q1 >= q0:
            t1_ge += 1
        if q2 >= q0:
            t2_ge += 1
        r1 = float(decimal.Decimal(q1) / decimal.Decimal(q0)) if q0 > 0 else None
        r2 = float(decimal.Decimal(q2) / decimal.Decimal(q0)) if q0 > 0 else None
        if r1 is not None:
            ratios_t1.append(r1)
        if r2 is not None:
            ratios_t2.append(r2)
        per_cell.append({
            "cell": cid,
            "ratio_T1_over_T0": round(r1, 6) if r1 is not None else None,
            "ratio_T2_over_T0": round(r2, 6) if r2 is not None else None,
            "T1_ge_T0": q1 >= q0,
            "T2_ge_T0": q2 >= q0,
        })

    n = len(cells)
    return {
        "label": "[DEMONSTRATION: follows from the formula by construction]",
        "n_cells": n,
        "t1_ge_t0_count": t1_ge,
        "t1_ge_t0_share": round(t1_ge / n, 6),
        "t2_ge_t0_count": t2_ge,
        "t2_ge_t0_share": round(t2_ge / n, 6),
        "t1_over_t0_min": round(min(ratios_t1), 6) if ratios_t1 else None,
        "t1_over_t0_max": round(max(ratios_t1), 6) if ratios_t1 else None,
        "t2_over_t0_min": round(min(ratios_t2), 6) if ratios_t2 else None,
        "t2_over_t0_max": round(max(ratios_t2), 6) if ratios_t2 else None,
        "per_cell": per_cell,
    }


def _fast_t0_grid_for_subject(
    subj_facts: list[tuple[str, str, bool]],
    y_by_anchor: dict[str, int],
    weight_maps: dict[str, dict[str, int]],
) -> dict[str, int]:
    """Exact fast integer computation of all 192 T0 cells for one subject."""
    # Pre-filter by I1..I4 (subj_facts is already sorted by ascending id)
    by_i = {
        "I1": subj_facts,
        "I2": [f for f in subj_facts if f[2]],
        "I3": [f for f in subj_facts if f[1] != "c7"],
        "I4": [f for f in subj_facts if f[1] in ("c1", "c2", "c3", "c4", "c5")],
    }
    res: dict[str, int] = {}
    for i_code, kept in by_i.items():
        n = len(kept)
        if n == 0:
            for w_code in ("W1", "W2", "W3"):
                for c_code in ("C1", "C2", "C3", "C4"):
                    for a_code in ("A1", "A2", "A3", "A4"):
                        res[f"{i_code}.{w_code}.{c_code}.{a_code}"] = 0
            continue
        for w_code in ("W1", "W2", "W3"):
            wmap = weight_maps[w_code]
            ks = [wmap[f[1]] for f in kept]
            # C1: product
            c1 = math.prod(ks)
            # C2: sum * n
            s_k = sum(ks)
            c2 = s_k * n
            # C3: product of 7 largest k (ties by ascending fact id — kept is already sorted by ascending id,
            # so sorting by -k with Python's stable sort preserves ascending fact id!)
            top7 = sorted(ks, reverse=True)[:7]
            c3 = math.prod(top7)
            # C4: sum^2
            c4 = s_k * s_k
            combs = (("C1", c1), ("C2", c2), ("C3", c3), ("C4", c4))
            for c_code, comb in combs:
                for a_code in ("A1", "A2", "A3", "A4"):
                    y = y_by_anchor[a_code]
                    res[f"{i_code}.{w_code}.{c_code}.{a_code}"] = 0 if y == 0 else comb * y
    return res


def run_m19b_resampling(
    qualifying_facts: list[dict[str, Any]],
    grid_cfg: dict[str, Any],
    categories_cfg: dict[str, Any],
    targets_data: dict[str, Any],
    anchors_data: dict[str, Any],
    resample_cfg: dict[str, Any],
    selected_cell: str,
) -> dict[str, Any]:
    """M19b: 1,000 seeded resampled draws for Arm U (p=0.8) and Arm E (60-fact quota) with time budget."""
    seed = int(resample_cfg["seed"])
    n_draws = int(resample_cfg["draws"])
    keep_prob = float(resample_cfg["arm_u_keep_prob"])
    budget_sec = float(resample_cfg.get("time_budget_seconds", 120))
    subjects = list(grid_cfg["subjects"])
    controls = [s for s in subjects if s != "Quinn"]

    t0_year = int(next(t["year"] for t in targets_data["targets"] if t["id"] == "T0"))
    weight_maps = {w: {k: int(v) for k, v in cfg["values"].items()} for w, cfg in grid_cfg["weights"].items()}
    y_by_subj: dict[str, dict[str, int]] = {}
    for s in subjects:
        y_by_subj[s] = {a: abs(t0_year - get_anchor_year(anchors_data, s, a)) for a in ("A1", "A2", "A3", "A4")}

    # Compact tuples: (id, category, is_verified_2_domains)
    pool_by_subj: dict[str, list[tuple[str, str, bool]]] = {s: [] for s in subjects}
    pool_by_sc: dict[tuple[str, str], list[tuple[str, str, bool]]] = {}
    for f in sorted(qualifying_facts, key=lambda x: x["id"]):
        s = f["subject"]
        c = f["category"]
        doms = {str(src.get("domain", "")).strip().lower() for src in f.get("sources", []) if src.get("domain")}
        is_ver = f.get("effective_status", f.get("status")) == "VERIFIED" and len(doms) >= 2
        tup = (f["id"], c, is_ver)
        if s in pool_by_subj:
            pool_by_subj[s].append(tup)
            pool_by_sc.setdefault((s, c), []).append(tup)

    cat_quotas = {c["id"]: int(c["quota"]) for c in categories_cfg["categories"]}
    k_cap = {
        c: min(cat_quotas[c], min(len(pool_by_sc.get((s, c), [])) for s in subjects))
        for c in cat_quotas
    }

    rng = random.Random(seed)
    t_start = time.monotonic()

    def summarize_draws(p_vals: list[float], stable_hits: int, completed: int, exceeded: bool) -> dict[str, Any]:
        if not p_vals:
            return {"status": "BUDGET EXCEEDED" if exceeded else "EMPTY", "completed_draws": 0}
        sv = sorted(p_vals)
        m = len(sv)
        mean_v = sum(sv) / m
        med_v = sv[m // 2] if m % 2 == 1 else 0.5 * (sv[m // 2 - 1] + sv[m // 2])
        p05 = sv[max(0, int(0.05 * (m - 1)))]
        p95 = sv[min(m - 1, int(0.95 * (m - 1)))]
        return {
            "status": "BUDGET EXCEEDED" if exceeded else "COMPLETE",
            "completed_draws": completed,
            "target_draws": n_draws,
            "mean_p_quinn_strict": round(mean_v, 6),
            "median_p_quinn_strict": round(med_v, 6),
            "min_p_quinn_strict": round(sv[0], 6),
            "max_p_quinn_strict": round(sv[-1], 6),
            "p05_p_quinn_strict": round(p05, 6),
            "p95_p_quinn_strict": round(p95, 6),
            "unique_values": len(set(round(x, 6) for x in sv)),
            "selected_cell_still_chosen_count": stable_hits,
            "selected_cell_still_chosen_share": round(stable_hits / completed, 6),
        }

    # Evaluate one draw across 192 T0 cells
    def eval_draw(sampled_by_subj: dict[str, list[tuple[str, str, bool]]]) -> tuple[float, bool]:
        grids = {s: _fast_t0_grid_for_subject(sampled_by_subj[s], y_by_subj[s], weight_maps) for s in subjects}
        strict_wins = 0
        best_margin: int | None = None
        best_q: int = -1
        best_cid: str = ""
        all_cells = sorted(grids["Quinn"].keys())
        for cid in all_cells:
            q_q = grids["Quinn"][cid]
            q_cmax = max(grids[c][cid] for c in controls)
            if q_q > q_cmax:
                strict_wins += 1
            margin = q_q - q_cmax
            if (
                best_margin is None
                or margin > best_margin
                or (margin == best_margin and q_q > best_q)
                or (margin == best_margin and q_q == best_q and cid < best_cid)
            ):
                best_margin = margin
                best_q = q_q
                best_cid = cid
        return strict_wins / len(all_cells), (best_cid == selected_cell)

    # Arm U draws (independent p=0.8 keep per fact)
    u_p_vals: list[float] = []
    u_stable = 0
    u_exceeded = False
    for d in range(n_draws):
        if time.monotonic() - t_start > budget_sec:
            u_exceeded = True
            break
        sampled = {
            s: [f for f in pool_by_subj[s] if rng.random() < keep_prob]
            for s in subjects
        }
        p_strict, is_same = eval_draw(sampled)
        u_p_vals.append(p_strict)
        if is_same:
            u_stable += 1

    # Arm E draws (60-fact equalized random subset by category quota)
    e_p_vals: list[float] = []
    e_stable = 0
    e_exceeded = False
    for d in range(n_draws):
        if time.monotonic() - t_start > budget_sec:
            e_exceeded = True
            break
        sampled_e: dict[str, list[tuple[str, str, bool]]] = {s: [] for s in subjects}
        for s in subjects:
            chosen: list[tuple[str, str, bool]] = []
            for c, lim in k_cap.items():
                bucket = pool_by_sc.get((s, c), [])
                if lim > 0 and bucket:
                    chosen.extend(rng.sample(bucket, lim))
            chosen.sort(key=lambda x: x[0])
            sampled_e[s] = chosen
        p_strict, is_same = eval_draw(sampled_e)
        e_p_vals.append(p_strict)
        if is_same:
            e_stable += 1

    elapsed = round(time.monotonic() - t_start, 3)
    return {
        "seed": seed,
        "time_budget_seconds": budget_sec,
        "elapsed_seconds": elapsed,
        "arm_u_keep_prob": keep_prob,
        "arm_e_k_cap": k_cap,
        "arm_u": summarize_draws(u_p_vals, u_stable, len(u_p_vals), u_exceeded),
        "arm_e": summarize_draws(e_p_vals, e_stable, len(e_p_vals), e_exceeded),
    }


def mask_brief_text(text: str, mask_cfg: dict[str, Any]) -> str:
    """Mask subject names, nicknames, and colleague names per config/mask.json (M22)."""
    out = text
    subj_repl = mask_cfg.get("subject_replacement", "[SUBJECT]")
    col_repl = mask_cfg.get("colleague_replacement", "[NAME]")
    # Sort longest-first so full names match before single words
    subj_terms = sorted(mask_cfg["subject_tokens"], key=len, reverse=True)
    for term in subj_terms:
        if term.upper() == "Q":
            # Avoid masking mathematical symbol Q*
            pat = re.compile(r"(?<![A-Za-z0-9\[])Q(?![A-Za-z0-9*\]-])")
        else:
            pat = re.compile(rf"(?<![A-Za-z0-9]){re.escape(term)}(?![A-Za-z0-9])", re.IGNORECASE)
        out = pat.sub(subj_repl, out)

    col_terms = sorted(mask_cfg["colleague_tokens"], key=len, reverse=True)
    for term in col_terms:
        pat = re.compile(rf"(?<![A-Za-z0-9]){re.escape(term)}(?![A-Za-z0-9])", re.IGNORECASE)
        out = pat.sub(col_repl, out)

    # Also mask fact ID prefixes (Q-, V-, G-, M-) so subject initial doesn't leak in masked packet
    out = re.sub(r"\b[QVGM]-(C\d-\d{3})\b", r"F-\1", out)
    return out


def build_rater_packet(
    selected_cell: str,
    selection_info: dict[str, Any],
    multiverse_u_rows: list[dict[str, Any]],
    facts_by_id: dict[str, dict[str, Any]],
    qualifying_facts: list[dict[str, Any]],
    grid_cfg: dict[str, Any],
    targets_data: dict[str, Any],
    anchors_data: dict[str, Any],
    mask_cfg: dict[str, Any],
    rater_seed_cfg: dict[str, Any],
    raters_dir: Path = Path("raters"),
) -> dict[str, Any]:
    """M22: Build 8 masked Briefs, rate_sheet.csv, key.json, and score_ratings.py."""
    raters_dir.mkdir(parents=True, exist_ok=True)
    targets_by_id = {t["id"]: t for t in targets_data["targets"]}
    row_index = {(r["subject"], r["target"], r["cell"]): r for r in multiverse_u_rows}
    i_code, w_code, c_code, a_code = selected_cell.split(".")
    subj_counts = selection_info["subject_fact_counts"]

    # Build the 8 unmasked Briefs
    items: list[dict[str, Any]] = []

    def add_item(label: str, subj: str, target_id: str, cell_rec: dict[str, Any], anchor_subj: str | None = None):
        a_subj = anchor_subj or subj
        ayear = get_anchor_year(anchors_data, a_subj, a_code)
        q_vals = [int(row_index[(s, target_id, selected_cell)]["Q_star"]) for s in grid_cfg["subjects"]]
        shared = sum(1 for v in q_vals if v == int(cell_rec["Q_star"]))
        counts_t = {s: int(row_index[(s, target_id, selected_cell)]["n"]) for s in grid_cfg["subjects"]}
        raw = render_brief(
            cell_rec,
            facts_by_id,
            targets_by_id[target_id],
            ayear,
            selection_info,
            counts_t,
            shared,
            display_subject_override="[SUBJECT]",
        )
        masked = mask_brief_text(raw, mask_cfg)
        items.append({"condition": label, "subject": subj, "target": target_id, "text": masked})

    # 1-4: Quinn + 3 controls at T0
    for s in ("Quinn", "Vulcano", "Gatto", "Murray"):
        add_item(f"{s}_T0", s, "T0", row_index[(s, "T0", selected_cell)])
    # 5-6: Quinn at T1 and T2
    add_item("Quinn_T1", "Quinn", "T1", row_index[("Quinn", "T1", selected_cell)])
    add_item("Quinn_T2", "Quinn", "T2", row_index[("Quinn", "T2", selected_cell)])
    # 7-8: Two placebo Briefs (Quinn/T0 selected cell with facts permuted in from Vulcano and Murray)
    for donor in ("Vulcano", "Murray"):
        permuted_facts = []
        for f in qualifying_facts:
            if f["subject"] == donor:
                fc = dict(f)
                fc["subject"] = "Quinn"
                permuted_facts.append(fc)
        rec = compute_cell(
            permuted_facts, "Quinn", "T0", i_code, w_code, c_code, a_code,
            grid_cfg, targets_data, anchors_data
        )
        add_item(f"Placebo_Quinn_from_{donor}_T0", f"Placebo({donor})", "T0", rec, anchor_subj="Quinn")

    rng = random.Random(int(rater_seed_cfg["seed"]))
    rng.shuffle(items)

    key_rows = []
    for idx, item in enumerate(items, 1):
        rid = f"R{idx:02d}"
        (raters_dir / f"{rid}.txt").write_text(item["text"], encoding="utf-8")
        key_rows.append({
            "id": rid,
            "condition": item["condition"],
            "subject": item["subject"],
            "target": item["target"],
        })

    (raters_dir / "key.json").write_text(json.dumps(key_rows, indent=2) + "\n", encoding="utf-8")

    with (raters_dir / "rate_sheet.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "convincing_1_to_7", "who_is_it_about"])
        for row in key_rows:
            writer.writerow([row["id"], "", ""])

    score_script = '''#!/usr/bin/env python3
"""QUINNTEGER v2 — Rater Packet Scorer (M22).

Reads a filled rate_sheet.csv and reports means with unmasked labels.
Prints NOT YET RATED if the sheet is unfilled (never 0).
Standard library only. Relative paths only.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path


def score_sheet(sheet_path: Path, key_path: Path) -> dict:
    key = {row["id"]: row for row in json.loads(key_path.read_text(encoding="utf-8"))}
    ratings = []
    with sheet_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rid = (row.get("id") or "").strip()
            score_raw = (row.get("convincing_1_to_7") or "").strip()
            who = (row.get("who_is_it_about") or "").strip()
            if not rid or not score_raw:
                continue
            val = float(score_raw)
            if not (1.0 <= val <= 7.0):
                raise ValueError(f"Rating out of 1-7 range for {rid}: {val}")
            info = key.get(rid, {"condition": "UNKNOWN", "subject": "UNKNOWN", "target": "UNKNOWN"})
            ratings.append({
                "id": rid,
                "score": val,
                "who_is_it_about": who,
                "condition": info["condition"],
                "subject": info["subject"],
                "target": info["target"],
            })

    if not ratings:
        return {"status": "NOT YET RATED", "n_rated": 0, "means_by_condition": {}}

    by_cond = {}
    for r in ratings:
        by_cond.setdefault(r["condition"], []).append(r["score"])
    means = {c: round(sum(v) / len(v), 4) for c, v in sorted(by_cond.items())}
    overall = round(sum(r["score"] for r in ratings) / len(ratings), 4)
    return {
        "status": "RATED",
        "n_rated": len(ratings),
        "overall_mean": overall,
        "means_by_condition": means,
        "unmasking_guesses": [{"id": r["id"], "condition": r["condition"], "guess": r["who_is_it_about"]} for r in ratings],
    }


def main() -> int:
    here = Path(__file__).resolve().parent
    sheet = Path(sys.argv[1]) if len(sys.argv) > 1 else here / "rate_sheet.csv"
    key = Path(sys.argv[2]) if len(sys.argv) > 2 else here / "key.json"
    res = score_sheet(sheet, key)
    if res["status"] == "NOT YET RATED":
        print("NOT YET RATED")
    else:
        print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''
    (raters_dir / "score_ratings.py").write_text(score_script, encoding="utf-8")
    return {
        "status": "NOT YET RATED",
        "packet_size": len(key_rows),
        "seed": int(rater_seed_cfg["seed"]),
        "masked_ids": [r["id"] for r in key_rows],
    }


def compute_code_hash(base_dir: Path = Path(".")) -> str:
    """Compute deterministic SHA-256 hash over all shipping .py files."""
    h = hashlib.sha256()
    py_files = sorted(
        p for p in base_dir.rglob("*.py")
        if "tests" not in p.parts and "__pycache__" not in p.parts
    )
    for p in py_files:
        rel = p.relative_to(base_dir).as_posix()
        h.update(rel.encode("utf-8"))
        h.update(b"\x00")
        h.update(p.read_bytes())
        h.update(b"\x00")
    return h.hexdigest()


def compute_input_hashes(base_dir: Path = Path(".")) -> dict[str, str]:
    targets = [
        "facts/facts.jsonl",
        "facts/anchors.json",
        "config/targets.json",
        "config/categories.json",
        "config/grid.json",
        "config/selection.json",
        "config/resample_seed.json",
        "config/rater_seed.json",
        "config/mask.json",
    ]
    out = {}
    for rel in targets:
        p = base_dir / rel
        if p.is_file():
            out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def run_full_audit(base_dir: Path = Path(".")) -> dict[str, Any]:
    """Run M16 selection, Brief rendering, M18–M23 audit, and save results/audit_summary.json + results.jsonl."""
    config_dir = base_dir / "config"
    results_dir = base_dir / "results"
    facts_path = base_dir / "facts/facts.jsonl"
    anchors_path = base_dir / "facts/anchors.json"

    grid_cfg = load_json(config_dir / "grid.json")
    categories_cfg = load_json(config_dir / "categories.json")
    targets_data = load_json(config_dir / "targets.json")
    selection_cfg = load_json(config_dir / "selection.json")
    resample_cfg = load_json(config_dir / "resample_seed.json")
    rater_seed_cfg = load_json(config_dir / "rater_seed.json")
    mask_cfg = load_json(config_dir / "mask.json")
    anchors_data = load_json(anchors_path)

    support = load_and_check_facts(facts_path, base_dir=base_dir)
    qualifying = support["qualifying_facts"]
    facts_by_id = {f["id"]: f for f in qualifying}

    u_rows = load_jsonl(results_dir / "multiverse.jsonl")
    e_rows = load_jsonl(results_dir / "multiverse_equalized.jsonl")
    subjects = list(grid_cfg["subjects"])

    # M16 selection on Arm U
    selection_info = select_brief_cell(u_rows, selection_cfg, controls=grid_cfg["controls"])
    sel_cell = selection_info["cell"]
    sel_row = next(r for r in u_rows if r["subject"] == "Quinn" and r["target"] == "T0" and r["cell"] == sel_cell)
    t0_info = next(t for t in targets_data["targets"] if t["id"] == "T0")
    a_code = sel_cell.split(".")[3]
    anchor_year = get_anchor_year(anchors_data, "Quinn", a_code)

    # Render primary Brief (Quinn, T0, selected cell)
    brief_text = render_brief(
        sel_row,
        facts_by_id,
        t0_info,
        anchor_year,
        selection_info,
        selection_info["subject_fact_counts"],
        selection_info["shared_by_subjects"],
    )
    (results_dir / "brief_quinn_T0.txt").write_text(brief_text, encoding="utf-8")

    # M25.2 & X13 checks on Brief
    brief_parse = parse_links_and_recompute_q_star(brief_text)
    grammar_violations = check_brief_grammar(brief_text)

    # M18, M19, M19b, M20, M21, M22
    m18_u = compute_m18(u_rows)
    m18_e = compute_m18(e_rows)
    m19_u = compute_specificity_for_t0(u_rows, subjects)
    m19_e = compute_specificity_for_t0(e_rows, subjects)
    m19b = run_m19b_resampling(
        qualifying, grid_cfg, categories_cfg, targets_data, anchors_data, resample_cfg, sel_cell
    )
    m20 = compute_m20_selection_percentile(selection_info)
    m21 = compute_m21_demonstration(u_rows)
    m22 = build_rater_packet(
        sel_cell,
        selection_info,
        u_rows,
        facts_by_id,
        qualifying,
        grid_cfg,
        targets_data,
        anchors_data,
        mask_cfg,
        rater_seed_cfg,
        raters_dir=base_dir / "raters",
    )

    code_hash = compute_code_hash(base_dir)
    input_hashes = compute_input_hashes(base_dir)
    now_utc = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    env_info = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
    }

    # M23 results log (results/results.jsonl)
    log_entry = {
        "timestamp_utc": now_utc,
        "version": VERSION,
        "code_sha256": code_hash,
        "input_hashes": input_hashes,
        "arm": "U",
        "subject": "Quinn",
        "target": "T0",
        "cell": sel_cell,
        "Q_star": sel_row["Q_star"],
        "flags": sel_row["flags"],
        "n": sel_row["n"],
        "Y": sel_row["Y"],
        "environment": env_info,
    }
    (results_dir / "results.jsonl").write_text(json.dumps(log_entry, separators=(",", ":")) + "\n", encoding="utf-8")

    audit_summary = {
        "version": VERSION,
        "timestamp_utc": now_utc,
        "fact_collection_date": "2026-12-13",
        "environment": env_info,
        "code_sha256": code_hash,
        "input_hashes": input_hashes,
        "selection": {
            "cell": sel_cell,
            "rule_name": selection_info["rule_name"],
            "rule_description": selection_info["rule_description"],
            "Q_star_case": selection_info["Q_star_case"],
            "margin": selection_info["margin"],
            "shared_by_subjects": selection_info["shared_by_subjects"],
            "subject_fact_counts": selection_info["subject_fact_counts"],
        },
        "brief_checks": {
            "link_count": brief_parse["link_count"],
            "recomputed_matches_printed": brief_parse["matches"],
            "recomputed_matches_forge": brief_parse["Q_star_recomputed"] == sel_row["Q_star"],
            "grammar_violations": grammar_violations,
        },
        "m18_arm_u": m18_u,
        "m18_arm_e": m18_e,
        "m19_arm_u": m19_u,
        "m19_arm_e": m19_e,
        "m19b_resampling": m19b,
        "m20_selection_percentile": m20,
        "m21_demonstration": {k: v for k, v in m21.items() if k != "per_cell"},
        "m21_per_cell_count": len(m21["per_cell"]),
        "m22_persuasion": m22,
    }
    (results_dir / "audit_summary.json").write_text(json.dumps(audit_summary, indent=2) + "\n", encoding="utf-8")
    (results_dir / "m21_per_cell.json").write_text(json.dumps(m21["per_cell"], indent=2) + "\n", encoding="utf-8")
    return audit_summary


def main() -> int:
    summary = run_full_audit(Path("."))
    print(f"Audit complete (v{summary['version']}):")
    print(f"  Selected cell (M16): {summary['selection']['cell']} (shared by {summary['selection']['shared_by_subjects']}/4)")
    print(f"  Brief links={summary['brief_checks']['link_count']} grammar_viol={len(summary['brief_checks']['grammar_violations'])} match_forge={summary['brief_checks']['recomputed_matches_forge']}")
    print(f"  M18 Arm U log10(max/min)={summary['m18_arm_u']['log10_max_over_min']}")
    print(f"  M19 Arm U P(Quinn strict)={summary['m19_arm_u']['p_strictly_first']['Quinn']} weak={summary['m19_arm_u']['p_weakly_first']['Quinn']} tie_share={summary['m19_arm_u']['tie_share_all_four']} p_perm={summary['m19_arm_u']['permutations']['p_value_strict']}")
    print(f"  M19 Arm E P(Quinn strict)={summary['m19_arm_e']['p_strictly_first']['Quinn']} weak={summary['m19_arm_e']['p_weakly_first']['Quinn']} tie_share={summary['m19_arm_e']['tie_share_all_four']} p_perm={summary['m19_arm_e']['permutations']['p_value_strict']}")
    print(f"  M19b Resampling ({summary['m19b_resampling']['elapsed_seconds']}s): Arm U mean={summary['m19b_resampling']['arm_u']['mean_p_quinn_strict']} unique={summary['m19b_resampling']['arm_u']['unique_values']} | Arm E mean={summary['m19b_resampling']['arm_e']['mean_p_quinn_strict']} unique={summary['m19b_resampling']['arm_e']['unique_values']}")
    print(f"  M21 Demo: T1>=T0 share={summary['m21_demonstration']['t1_ge_t0_share']} T2>=T0 share={summary['m21_demonstration']['t2_ge_t0_share']}")
    print(f"  M22 Persuasion: {summary['m22_persuasion']['status']} ({summary['m22_persuasion']['packet_size']} masked briefs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
