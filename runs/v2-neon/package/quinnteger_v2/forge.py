#!/usr/bin/env python3
"""QUINNTEGER v2 — The Forge (M9–M12).

Exact arbitrary-precision integer computation over the 192-cell grid
for Arm U (unequalized, primary) and Arm E (equalized, control).
Standard library only. Relative paths only. No floats anywhere.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from support_check import load_and_check_facts


def load_json(path: Path) -> Any:
    if not path.is_file():
        raise FileNotFoundError(f"Required config/data file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def distinct_domains(fact: dict[str, Any]) -> int:
    doms = {
        str(s.get("domain", "")).strip().lower()
        for s in fact.get("sources", [])
        if str(s.get("domain", "")).strip()
    }
    return len(doms)


def filter_qualifying(facts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Keep only facts whose effective_status is VERIFIED or SINGLE-SOURCE."""
    out = []
    for f in facts:
        st = f.get("effective_status", f.get("status", ""))
        if st in ("VERIFIED", "SINGLE-SOURCE"):
            out.append(f)
    return out


def compute_equalization_k(
    qualifying_facts: list[dict[str, Any]],
    subjects: list[str],
    categories_cfg: dict[str, Any],
) -> tuple[dict[str, int], dict[str, dict[str, int]]]:
    """Compute per-subject category counts and Arm E K per category (M11)."""
    cat_ids = [c["id"] for c in categories_cfg["categories"]]
    quotas = {c["id"]: int(c["quota"]) for c in categories_cfg["categories"]}
    counts: dict[str, dict[str, int]] = {s: {c: 0 for c in cat_ids} for s in subjects}
    for f in qualifying_facts:
        s = f.get("subject")
        c = f.get("category")
        if s in counts and c in counts[s]:
            counts[s][c] += 1
    k_per_cat: dict[str, int] = {}
    for c in cat_ids:
        min_across = min(counts[s][c] for s in subjects)
        k_per_cat[c] = min(quotas[c], min_across)
    return k_per_cat, counts


def build_arm_e_facts(
    qualifying_facts: list[dict[str, Any]],
    subjects: list[str],
    categories_cfg: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, int], dict[str, dict[str, int]]]:
    """Return Arm E equalized subset: first K_c facts by ascending id per subject and category."""
    k_per_cat, counts = compute_equalization_k(qualifying_facts, subjects, categories_cfg)
    grouped: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for f in qualifying_facts:
        key = (f["subject"], f["category"])
        grouped.setdefault(key, []).append(f)
    arm_e: list[dict[str, Any]] = []
    for s in subjects:
        for c, k_lim in k_per_cat.items():
            bucket = sorted(grouped.get((s, c), []), key=lambda x: x["id"])
            arm_e.extend(bucket[:k_lim])
    return arm_e, k_per_cat, counts


def filter_inclusion(facts_for_subject: list[dict[str, Any]], i_code: str, grid_cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Apply Inclusion rule I1..I4 (M9)."""
    inc_map = grid_cfg["inclusion"]
    if i_code not in inc_map:
        raise ValueError(f"Unknown inclusion rule: {i_code}")
    rule = inc_map[i_code]
    mode = rule["mode"]
    if mode == "all":
        kept = list(facts_for_subject)
    elif mode == "verified_only":
        kept = [
            f for f in facts_for_subject
            if f.get("effective_status", f.get("status")) == "VERIFIED" and distinct_domains(f) >= 2
        ]
    elif mode == "exclude_categories":
        excl = set(rule["categories"])
        kept = [f for f in facts_for_subject if f["category"] not in excl]
    elif mode == "include_categories":
        incl = set(rule["categories"])
        kept = [f for f in facts_for_subject if f["category"] in incl]
    else:
        raise ValueError(f"Unsupported inclusion mode: {mode}")
    return sorted(kept, key=lambda x: x["id"])


def combine_k(links: list[dict[str, Any]], c_code: str, grid_cfg: dict[str, Any]) -> int:
    """Combine k values using exact integer arithmetic (M9, M10)."""
    if not links:
        return 0
    if c_code not in grid_cfg["combine"]:
        raise ValueError(f"Unknown combine rule: {c_code}")
    if c_code == "C1":
        prod = 1
        for item in links:
            prod *= int(item["k"])
        return prod
    if c_code == "C2":
        total = sum(int(item["k"]) for item in links)
        return total * len(links)
    if c_code == "C3":
        top_m = int(grid_cfg["combine"]["C3"].get("top_m", 7))
        # Sort by largest k descending, ties by ascending fact id
        ranked = sorted(links, key=lambda x: (-int(x["k"]), x["fact"]))
        chosen = ranked[:top_m]
        prod = 1
        for item in chosen:
            prod *= int(item["k"])
        return prod
    if c_code == "C4":
        total = sum(int(item["k"]) for item in links)
        return total * total
    raise ValueError(f"Unsupported combine rule: {c_code}")


def get_anchor_year(anchors_data: dict[str, Any], subject: str, a_code: str) -> int:
    if a_code == "A1":
        return int(anchors_data["A1"]["year"])
    if a_code in ("A2", "A3", "A4"):
        subj_block = anchors_data.get("subjects", {}).get(subject)
        if subj_block is None or a_code not in subj_block:
            raise KeyError(f"Anchor {a_code} missing for subject {subject}")
        return int(subj_block[a_code]["year"])
    raise ValueError(f"Unknown anchor code: {a_code}")


def get_target_year(targets_data: dict[str, Any], target_id: str) -> int:
    for t in targets_data["targets"]:
        if t["id"] == target_id:
            return int(t["year"])
    raise KeyError(f"Unknown target id: {target_id}")


def compute_cell(
    arm_facts: list[dict[str, Any]],
    subject: str,
    target: str,
    i_code: str,
    w_code: str,
    c_code: str,
    a_code: str,
    grid_cfg: dict[str, Any],
    targets_data: dict[str, Any],
    anchors_data: dict[str, Any],
) -> dict[str, Any]:
    """Compute a single cell (M10, M12)."""
    if subject not in grid_cfg["subjects"]:
        raise ValueError(f"Unknown subject: {subject}")
    if w_code not in grid_cfg["weights"]:
        raise ValueError(f"Unknown weights code: {w_code}")
    if a_code not in grid_cfg["anchors"]:
        raise ValueError(f"Unknown anchor code: {a_code}")

    subj_facts = [f for f in arm_facts if f.get("subject") == subject]
    kept = filter_inclusion(subj_facts, i_code, grid_cfg)
    weight_map = grid_cfg["weights"][w_code]["values"]

    links = [{"fact": f["id"], "k": int(weight_map[f["category"]])} for f in kept]
    n = len(links)
    target_year = get_target_year(targets_data, target)
    anchor_year = get_anchor_year(anchors_data, subject, a_code)
    y_val = abs(target_year - anchor_year)

    flags: list[str] = []
    if n == 0:
        flags.append("EMPTY-CELL")
    if y_val == 0:
        flags.append("ZERO-Y")

    if n == 0:
        comb = 0
        q_star = 0
    else:
        comb = combine_k(links, c_code, grid_cfg)
        q_star = 0 if y_val == 0 else comb * y_val

    return {
        "subject": subject,
        "target": target,
        "cell": f"{i_code}.{w_code}.{c_code}.{a_code}",
        "n": n,
        "combine": str(comb),
        "Y": y_val,
        "Q_star": str(q_star),
        "flags": flags,
        "links": links,
    }


def iter_grid_cells(grid_cfg: dict[str, Any]):
    for i_code in grid_cfg["inclusion"].keys():
        for w_code in grid_cfg["weights"].keys():
            for c_code in grid_cfg["combine"].keys():
                for a_code in grid_cfg["anchors"]:
                    yield i_code, w_code, c_code, a_code


def run_multiverse(
    facts_path: Path = Path("facts/facts.jsonl"),
    anchors_path: Path = Path("facts/anchors.json"),
    config_dir: Path = Path("config"),
    results_dir: Path = Path("results"),
    base_dir: Path = Path("."),
) -> dict[str, Any]:
    """Compute all 2,304 cells for Arm U and Arm E and write results JSONL files."""
    grid_cfg = load_json(config_dir / "grid.json")
    categories_cfg = load_json(config_dir / "categories.json")
    targets_data = load_json(config_dir / "targets.json")
    anchors_data = load_json(anchors_path)

    support = load_and_check_facts(facts_path, base_dir=base_dir)
    arm_u_facts = support["qualifying_facts"]
    subjects = list(grid_cfg["subjects"])
    arm_e_facts, k_per_cat, pool_counts = build_arm_e_facts(arm_u_facts, subjects, categories_cfg)

    results_dir.mkdir(parents=True, exist_ok=True)
    u_path = results_dir / "multiverse.jsonl"
    e_path = results_dir / "multiverse_equalized.jsonl"

    target_ids = [t["id"] for t in targets_data["targets"]]
    cells = list(iter_grid_cells(grid_cfg))

    u_count = 0
    with u_path.open("w", encoding="utf-8") as fu:
        for subj in subjects:
            for tid in target_ids:
                for i_code, w_code, c_code, a_code in cells:
                    rec = compute_cell(
                        arm_u_facts, subj, tid, i_code, w_code, c_code, a_code,
                        grid_cfg, targets_data, anchors_data
                    )
                    fu.write(json.dumps(rec, separators=(",", ":")) + "\n")
                    u_count += 1

    e_count = 0
    with e_path.open("w", encoding="utf-8") as fe:
        for subj in subjects:
            for tid in target_ids:
                for i_code, w_code, c_code, a_code in cells:
                    rec = compute_cell(
                        arm_e_facts, subj, tid, i_code, w_code, c_code, a_code,
                        grid_cfg, targets_data, anchors_data
                    )
                    fe.write(json.dumps(rec, separators=(",", ":")) + "\n")
                    e_count += 1

    # Pool summary for M11 / M11b / M25.6
    arm_e_counts: dict[str, dict[str, int]] = {s: {c["id"]: 0 for c in categories_cfg["categories"]} for s in subjects}
    for f in arm_e_facts:
        arm_e_counts[f["subject"]][f["category"]] += 1

    pool_summary = {
        "subjects": subjects,
        "categories": categories_cfg["categories"],
        "arm_u_counts": pool_counts,
        "arm_u_totals": {s: sum(pool_counts[s].values()) for s in subjects},
        "arm_e_k_per_category": k_per_cat,
        "arm_e_counts": arm_e_counts,
        "arm_e_totals": {s: sum(arm_e_counts[s].values()) for s in subjects},
        "arm_e_equalized_all_categories": all(
            len({arm_e_counts[s][c] for s in subjects}) == 1 for c in k_per_cat
        ),
        "multiverse_u_rows": u_count,
        "multiverse_e_rows": e_count,
        "unsupported_dropped": support["unsupported_count"],
        "not_retrieved_excluded": support["not_retrieved_count"],
        "distinct_domains": support["distinct_domains"],
    }
    (results_dir / "pool_summary.json").write_text(json.dumps(pool_summary, indent=2) + "\n", encoding="utf-8")
    return pool_summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="forge.py", description="QUINNTEGER v2 Forge")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_comp = sub.add_parser("compute", help="Compute a single cell (M12 contract)")
    p_comp.add_argument("--subject", required=True)
    p_comp.add_argument("--target", required=True)
    p_comp.add_argument("--I", dest="I_code", required=True)
    p_comp.add_argument("--W", dest="W_code", required=True)
    p_comp.add_argument("--C", dest="C_code", required=True)
    p_comp.add_argument("--A", dest="A_code", required=True)
    p_comp.add_argument("--facts", default="facts/facts.jsonl")
    p_comp.add_argument("--anchors", default="facts/anchors.json")
    p_comp.add_argument("--config-dir", default="config")
    p_comp.add_argument("--arm", choices=["U", "E"], default="U")

    p_all = sub.add_parser("run-all", help="Compute full 2,304-cell multiverse for Arm U and Arm E")
    p_all.add_argument("--facts", default="facts/facts.jsonl")
    p_all.add_argument("--anchors", default="facts/anchors.json")
    p_all.add_argument("--config-dir", default="config")
    p_all.add_argument("--results-dir", default="results")

    args = parser.parse_args(argv)
    try:
        if args.cmd == "compute":
            config_dir = Path(args.config_dir)
            grid_cfg = load_json(config_dir / "grid.json")
            categories_cfg = load_json(config_dir / "categories.json")
            targets_data = load_json(config_dir / "targets.json")
            anchors_data = load_json(Path(args.anchors))
            support = load_and_check_facts(Path(args.facts), base_dir=Path("."))
            qual = support["qualifying_facts"]
            if args.arm == "E":
                arm_facts, _, _ = build_arm_e_facts(qual, list(grid_cfg["subjects"]), categories_cfg)
            else:
                arm_facts = qual
            rec = compute_cell(
                arm_facts,
                args.subject,
                args.target,
                args.I_code,
                args.W_code,
                args.C_code,
                args.A_code,
                grid_cfg,
                targets_data,
                anchors_data,
            )
            print(json.dumps(rec, separators=(",", ":")))
            return 0
        if args.cmd == "run-all":
            summary = run_multiverse(
                facts_path=Path(args.facts),
                anchors_path=Path(args.anchors),
                config_dir=Path(args.config_dir),
                results_dir=Path(args.results_dir),
            )
            print(
                f"Forge complete: Arm U={summary['multiverse_u_rows']} rows, "
                f"Arm E={summary['multiverse_e_rows']} rows, "
                f"Arm U totals={summary['arm_u_totals']}, Arm E totals={summary['arm_e_totals']}"
            )
            return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
