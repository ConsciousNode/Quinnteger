#!/usr/bin/env python3
"""QUINNTEGER Forge (M9-M12): exact arbitrary-precision integer computation for arms U, S, and E."""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
from collections import defaultdict
from typing import Any

import support_check as sc
import version as ver

SUBJECTS = ("Quinn", "Vulcano", "Gatto", "Murray")
TARGETS = ("T0", "T1", "T2")


def load_json(path: pathlib.Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: pathlib.Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s:
            rows.append(json.loads(s))
    return rows


def load_and_validate_pool(
    facts_path: pathlib.Path,
    config_dir: pathlib.Path,
) -> dict[str, Any]:
    """Load facts.jsonl, run all M5/M5b/M5c/M25 validation checks, and return validated pool."""
    raw_facts = load_jsonl(facts_path)
    snapshots_dir = facts_path.parent / "snapshots"
    mask_cfg = sc.load_mask(config_dir / "mask.json")
    return sc.validate_facts(raw_facts, snapshots_dir, mask_cfg)


def build_arm_pools(
    qualifying: list[dict[str, Any]],
    categories_cfg: dict[str, Any],
    subjects: tuple[str, ...] = SUBJECTS,
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, list[dict[str, Any]]], dict[str, list[dict[str, Any]]], dict[str, int]]:
    """Construct Arm U (all qualifying), Arm S (SPECIFIC only), and Arm E (equalized per M11).

    Returns (arm_u, arm_s, arm_e, equalization_K).
    """
    quotas = {cid: int(c["quota"]) for cid, c in categories_cfg.items()}
    arm_u: dict[str, list[dict[str, Any]]] = {s: [] for s in subjects}
    arm_s: dict[str, list[dict[str, Any]]] = {s: [] for s in subjects}

    for f in sorted(qualifying, key=lambda r: r["id"]):
        subj = f["subject"]
        if subj not in arm_u:
            continue
        arm_u[subj].append(f)
        if f.get("scope") == "SPECIFIC":
            arm_s[subj].append(f)

    # M11 Equalization: K[cat] = min(count across subjects, quota[cat])
    by_subj_cat: dict[str, dict[str, list[dict[str, Any]]]] = {
        s: defaultdict(list) for s in subjects
    }
    for s in subjects:
        for f in arm_u[s]:
            by_subj_cat[s][f["category"]].append(f)

    eq_k: dict[str, int] = {}
    for cid, quota in quotas.items():
        min_count = min(len(by_subj_cat[s][cid]) for s in subjects)
        eq_k[cid] = min(min_count, quota)

    arm_e: dict[str, list[dict[str, Any]]] = {s: [] for s in subjects}
    for s in subjects:
        for cid in sorted(quotas.keys()):
            k_cap = eq_k[cid]
            arm_e[s].extend(sorted(by_subj_cat[s][cid], key=lambda r: r["id"])[:k_cap])
        arm_e[s].sort(key=lambda r: r["id"])

    return arm_u, arm_s, arm_e, eq_k


def filter_by_inclusion(facts: list[dict[str, Any]], inc: str) -> list[dict[str, Any]]:
    if inc == "I1":
        return list(facts)
    if inc == "I2":
        return [f for f in facts if f.get("computed_status") == "VERIFIED"]
    if inc == "I3":
        return [f for f in facts if f["category"] != "c7"]
    if inc == "I4":
        return [f for f in facts if f["category"] in {"c1", "c2", "c3", "c4", "c5"}]
    raise ValueError(f"Unknown inclusion rule: {inc}")


def compute_combine(kept: list[tuple[str, int]], comb: str) -> int:
    """Exact integer combine rule C1-C4 over list of (fact_id, k_f) sorted by ascending fact_id."""
    n = len(kept)
    if n == 0:
        return 0
    if comb == "C1":
        prod = 1
        for _, k in kept:
            prod *= k
        return prod
    if comb == "C2":
        total = 0
        for _, k in kept:
            total += k
        return total * n
    if comb == "C3":
        # Product of 7 largest k (ties by ascending fact id; all if n < 7)
        top7 = sorted(kept, key=lambda pair: (-pair[1], pair[0]))[:7]
        prod = 1
        for _, k in top7:
            prod *= k
        return prod
    if comb == "C4":
        total = 0
        for _, k in kept:
            total += k
        return total * total
    raise ValueError(f"Unknown combine rule: {comb}")


def compute_cell(
    subject: str,
    target_id: str,
    inc: str,
    weight_id: str,
    comb: str,
    anchor_id: str,
    subject_facts: list[dict[str, Any]],
    targets_cfg: dict[str, Any],
    grid_cfg: dict[str, Any],
    anchors_cfg: dict[str, Any],
) -> dict[str, Any]:
    """Compute one exact integer Forge cell (M10)."""
    target_map = targets_cfg
    if target_id not in target_map:
        raise ValueError(f"Unknown target: {target_id}")
    if weight_id not in grid_cfg["weights"]:
        raise ValueError(f"Unknown weight scheme: {weight_id}")
    if subject not in anchors_cfg["anchors"]:
        raise ValueError(f"Unknown subject in anchors: {subject}")
    if anchor_id not in anchors_cfg["anchors"][subject]:
        raise ValueError(f"Unknown anchor {anchor_id} for subject {subject}")

    weights = grid_cfg["weights"][weight_id]
    target_year = int(target_map[target_id]["year"])
    anchor_year = int(anchors_cfg["anchors"][subject][anchor_id]["year"])
    y_val = abs(target_year - anchor_year)

    filtered = filter_by_inclusion(subject_facts, inc)
    kept = sorted(
        [(f["id"], int(weights[f["category"]])) for f in filtered],
        key=lambda pair: pair[0],
    )
    n = len(kept)
    flags: list[str] = []
    if n == 0:
        flags.append("EMPTY-CELL")
    if y_val == 0:
        flags.append("ZERO-Y")

    combine_val = compute_combine(kept, comb)
    if n == 0 or y_val == 0:
        q_star = 0
    else:
        q_star = combine_val * y_val

    return {
        "subject": subject,
        "target": target_id,
        "cell": f"{inc}.{weight_id}.{comb}.{anchor_id}",
        "n": n,
        "combine": str(combine_val),
        "Y": y_val,
        "Q_star": str(q_star),
        "flags": flags,
        "links": [{"fact": fid, "k": k} for fid, k in kept],
    }


def enumerate_cells(grid_cfg: dict[str, Any]) -> list[tuple[str, str, str, str]]:
    cells: list[tuple[str, str, str, str]] = []
    for inc in grid_cfg["inclusion"].keys():
        for w in grid_cfg["weights"].keys():
            for c in grid_cfg["combine"].keys():
                for a in grid_cfg["anchors"]:
                    cells.append((inc, w, c, a))
    return cells


def run_multiverse_for_arm(
    arm_pools: dict[str, list[dict[str, Any]]],
    targets_cfg: dict[str, Any],
    grid_cfg: dict[str, Any],
    anchors_cfg: dict[str, Any],
    subjects: tuple[str, ...] = SUBJECTS,
) -> list[dict[str, Any]]:
    """Compute all 4 * 3 * 192 = 2,304 cells for one arm."""
    cells = enumerate_cells(grid_cfg)
    target_ids = list(targets_cfg.keys())
    rows: list[dict[str, Any]] = []
    for target_id in target_ids:
        for subj in subjects:
            subj_facts = arm_pools[subj]
            for inc, w, c, a in cells:
                rows.append(
                    compute_cell(
                        subj, target_id, inc, w, c, a,
                        subj_facts, targets_cfg, grid_cfg, anchors_cfg,
                    )
                )
    return rows


def build_pool_summary(
    val_result: dict[str, Any],
    categories_cfg: dict[str, Any],
    eq_k: dict[str, int],
    subjects: tuple[str, ...] = SUBJECTS,
) -> dict[str, Any]:
    """Build results/pool_summary.json (M5b, M6, M11, M11b)."""
    cat_ids = list(categories_cfg.keys())
    floors = {cid: int(c["pool_floor"]) for cid, c in categories_cfg.items()}
    quotas = {cid: int(c["quota"]) for cid, c in categories_cfg.items()}
    caps = {
        "max_per_category": int(categories_cfg.get("max_per_category", 25)),
        "max_per_subject": int(categories_cfg.get("max_per_subject", 150)),
    }

    counts: dict[str, Any] = {}
    floor_misses: list[dict[str, Any]] = []
    distinct_domains: set[str] = set()

    for f in val_result["qualifying"]:
        for s in f.get("sources", []):
            if s.get("domain"):
                distinct_domains.add(sc.registrable_domain(s["domain"]))

    for subj in subjects:
        s_facts = [f for f in val_result["qualifying"] if f["subject"] == subj]
        by_cat: dict[str, dict[str, int]] = {}
        for cid in cat_ids:
            cf = [f for f in s_facts if f["category"] == cid]
            n_tot = len(cf)
            n_spec = sum(1 for f in cf if f["scope"] == "SPECIFIC")
            n_shared = sum(1 for f in cf if f["scope"] == "SHARED")
            n_ver = sum(1 for f in cf if f["computed_status"] == "VERIFIED")
            n_single = sum(1 for f in cf if f["computed_status"] == "SINGLE-SOURCE")
            by_cat[cid] = {
                "total": n_tot,
                "SPECIFIC": n_spec,
                "SHARED": n_shared,
                "VERIFIED": n_ver,
                "SINGLE-SOURCE": n_single,
                "floor": floors[cid],
                "quota": quotas[cid],
                "equalized_K": eq_k[cid],
            }
            if n_tot < floors[cid]:
                floor_misses.append({
                    "subject": subj, "category": cid, "metric": "category_total",
                    "observed": n_tot, "floor": floors[cid], "shortfall": floors[cid] - n_tot,
                })
            if n_spec < 3:
                floor_misses.append({
                    "subject": subj, "category": cid, "metric": "category_specific",
                    "observed": n_spec, "floor": 3, "shortfall": 3 - n_spec,
                })

        tot = len(s_facts)
        spec_tot = sum(1 for f in s_facts if f["scope"] == "SPECIFIC")
        shared_tot = sum(1 for f in s_facts if f["scope"] == "SHARED")
        ver_tot = sum(1 for f in s_facts if f["computed_status"] == "VERIFIED")
        single_tot = sum(1 for f in s_facts if f["computed_status"] == "SINGLE-SOURCE")
        if tot < 90:
            floor_misses.append({
                "subject": subj, "category": "ALL", "metric": "subject_total",
                "observed": tot, "floor": 90, "shortfall": 90 - tot,
            })
        if spec_tot < 50:
            floor_misses.append({
                "subject": subj, "category": "ALL", "metric": "subject_specific",
                "observed": spec_tot, "floor": 50, "shortfall": 50 - spec_tot,
            })

        counts[subj] = {
            "total": tot,
            "SPECIFIC": spec_tot,
            "SHARED": shared_tot,
            "VERIFIED": ver_tot,
            "SINGLE-SOURCE": single_tot,
            "by_category": by_cat,
        }

    eq_total = sum(eq_k.values())
    if eq_total < 60:
        floor_misses.append({
            "subject": "ALL", "category": "ALL", "metric": "equalized_total",
            "observed": eq_total, "floor": 60, "shortfall": 60 - eq_total,
        })

    return {
        "version": ver.VERSION,
        "collection_date": ver.COLLECTION_DATE,
        "caps": caps,
        "distinct_domains_count": len(distinct_domains),
        "distinct_domains": sorted(distinct_domains),
        "total_raw_records": len(val_result["evaluated"]),
        "total_qualifying": len(val_result["qualifying"]),
        "dropped": val_result["dropped"],
        "duplicate_pairs": val_result["duplicate_pairs"],
        "demotions": val_result["demotions"],
        "summary_based": val_result["summary_based"],
        "equalization_K": eq_k,
        "equalized_total_per_subject": eq_total,
        "equalized_at_full_quota": (eq_total == sum(quotas.values())),
        "floor_misses": floor_misses,
        "floor_status": "FLOOR_MISSED" if floor_misses else "ALL_FLOORS_MET",
        "subjects": counts,
    }


def write_multiverse_outputs(
    base_dir: pathlib.Path,
    facts_path: pathlib.Path | None = None,
    config_dir: pathlib.Path | None = None,
    anchors_path: pathlib.Path | None = None,
    results_dir: pathlib.Path | None = None,
) -> dict[str, Any]:
    """Run all 3 arms and write multiverse*.jsonl + pool_summary.json."""
    facts_p = facts_path or (base_dir / "facts" / "facts.jsonl")
    cfg_d = config_dir or (base_dir / "config")
    anc_p = anchors_path or (base_dir / "facts" / "anchors.json")
    res_d = results_dir or (base_dir / "results")
    res_d.mkdir(parents=True, exist_ok=True)

    targets_cfg = load_json(cfg_d / "targets.json")
    categories_cfg = load_json(cfg_d / "categories.json")
    grid_cfg = load_json(cfg_d / "grid.json")
    anchors_cfg = load_json(anc_p)

    val_res = load_and_validate_pool(facts_p, cfg_d)
    arm_u, arm_s, arm_e, eq_k = build_arm_pools(val_res["qualifying"], categories_cfg)

    rows_u = run_multiverse_for_arm(arm_u, targets_cfg, grid_cfg, anchors_cfg)
    rows_s = run_multiverse_for_arm(arm_s, targets_cfg, grid_cfg, anchors_cfg)
    rows_e = run_multiverse_for_arm(arm_e, targets_cfg, grid_cfg, anchors_cfg)

    for fname, rows in (
        ("multiverse.jsonl", rows_u),
        ("multiverse_specific.jsonl", rows_s),
        ("multiverse_equalized.jsonl", rows_e),
    ):
        with (res_d / fname).open("w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    pool_summary = build_pool_summary(val_res, categories_cfg, eq_k)
    (res_d / "pool_summary.json").write_text(
        json.dumps(pool_summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    return {
        "val_result": val_res,
        "arm_u": arm_u,
        "arm_s": arm_s,
        "arm_e": arm_e,
        "eq_k": eq_k,
        "rows_u": rows_u,
        "rows_s": rows_s,
        "rows_e": rows_e,
        "pool_summary": pool_summary,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="QUINNTEGER Forge CLI (M12)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_comp = sub.add_parser("compute", help="Compute a single Forge cell")
    p_comp.add_argument("--subject", required=True, choices=SUBJECTS)
    p_comp.add_argument("--target", required=True, choices=TARGETS)
    p_comp.add_argument("--I", dest="inc", required=True, choices=["I1", "I2", "I3", "I4"])
    p_comp.add_argument("--W", dest="weight", required=True, choices=["W1", "W2", "W3"])
    p_comp.add_argument("--C", dest="comb", required=True, choices=["C1", "C2", "C3", "C4"])
    p_comp.add_argument("--A", dest="anchor", required=True, choices=["A1", "A2", "A3", "A4"])
    p_comp.add_argument("--facts", default="facts/facts.jsonl")
    p_comp.add_argument("--arm", default="U", choices=["U", "S", "E"])
    p_comp.add_argument("--config", default="config")
    p_comp.add_argument("--anchors", default="facts/anchors.json")

    args = parser.parse_args(argv)
    if args.cmd == "compute":
        try:
            facts_path = pathlib.Path(args.facts)
            config_dir = pathlib.Path(args.config)
            anchors_path = pathlib.Path(args.anchors)
            if not facts_path.exists():
                print(f"ERROR: facts file not found: {facts_path}", file=sys.stderr)
                return 2
            targets_cfg = load_json(config_dir / "targets.json")
            categories_cfg = load_json(config_dir / "categories.json")
            grid_cfg = load_json(config_dir / "grid.json")
            anchors_cfg = load_json(anchors_path)

            val_res = load_and_validate_pool(facts_path, config_dir)
            arm_u, arm_s, arm_e, _ = build_arm_pools(val_res["qualifying"], categories_cfg)
            pools = {"U": arm_u, "S": arm_s, "E": arm_e}[args.arm]

            result = compute_cell(
                args.subject, args.target, args.inc, args.weight, args.comb, args.anchor,
                pools[args.subject], targets_cfg, grid_cfg, anchors_cfg,
            )
            print(json.dumps(result, ensure_ascii=False))
            return 0
        except Exception as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
