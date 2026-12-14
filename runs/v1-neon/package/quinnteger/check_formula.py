#!/usr/bin/env python3
"""Independent second implementation of the M10 formula (M26).

Does NOT import forge.py or reuse its parser or helper functions.
Recomputes all 2,304 (subject, target, cell) values directly from config/ and facts/
and verifies exact agreement with results/multiverse.jsonl.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys

SUBJECT_LIST = ("Quinn", "Vulcano", "Gatto", "Murray")


def _read_json(p: pathlib.Path):
    with p.open("r", encoding="utf-8") as handle:
        return json.loads(handle.read())


def _read_jsonl(p: pathlib.Path) -> list[dict]:
    items = []
    with p.open("r", encoding="utf-8") as handle:
        for raw in handle:
            s = raw.strip()
            if s:
                rec = json.loads(s)
                if not rec.get("example", False):
                    items.append(rec)
    return items


def _distinct_domains(record: dict) -> int:
    seen = set()
    for entry in record.get("sources", []):
        h = entry.get("snapshot_sha256")
        d = entry.get("domain")
        if isinstance(h, str) and len(h) == 64 and isinstance(d, str) and d.strip():
            norm = d.strip().lower()
            if norm.startswith("www."):
                norm = norm[4:]
            seen.add(norm)
    return len(seen)


def _independent_equalize(records: list[dict], cats: dict) -> dict[str, list[dict]]:
    buckets = {subj: {cid: [] for cid in cats} for subj in SUBJECT_LIST}
    for rec in records:
        s = rec.get("subject")
        c = rec.get("category")
        st = rec.get("status")
        if s in buckets and c in cats and st in ("VERIFIED", "SINGLE-SOURCE"):
            if _distinct_domains(rec) >= 1:
                buckets[s][c].append(rec)
    for s in SUBJECT_LIST:
        for c in cats:
            buckets[s][c].sort(key=lambda r: r["id"])
    out = {s: [] for s in SUBJECT_LIST}
    for c, info in cats.items():
        q = int(info["quota"])
        k_min = min(q, *(len(buckets[s][c]) for s in SUBJECT_LIST))
        for s in SUBJECT_LIST:
            out[s].extend(buckets[s][c][:k_min])
    for s in SUBJECT_LIST:
        out[s].sort(key=lambda r: r["id"])
    return out


def _independent_cell(
    subj: str,
    targ: str,
    i_code: str,
    w_code: str,
    c_code: str,
    a_code: str,
    eq_map: dict[str, list[dict]],
    anchors: dict,
    targets: dict,
    grid: dict,
) -> dict:
    pool = eq_map[subj]
    if i_code == "I1":
        kept = list(pool)
    elif i_code == "I2":
        kept = [r for r in pool if r.get("status") == "VERIFIED" and _distinct_domains(r) >= 2]
    elif i_code == "I3":
        kept = [r for r in pool if r.get("category") != "c7"]
    elif i_code == "I4":
        kept = [r for r in pool if r.get("category") in ("c1", "c2", "c3", "c4", "c5")]
    else:
        raise ValueError(f"Bad inclusion: {i_code}")

    kept.sort(key=lambda r: r["id"])
    w_table = grid["W"][w_code]
    pairs = [(r["id"], int(w_table[r["category"]])) for r in kept]
    n = len(pairs)

    t_yr = int(targets[targ]["year"])
    a_yr = int(anchors[subj][a_code]["year"])
    diff = t_yr - a_yr
    y_abs = -diff if diff < 0 else diff

    flags = []
    if n == 0:
        flags.append("EMPTY-CELL")
    if y_abs == 0:
        flags.append("ZERO-Y")

    if n == 0:
        comb = 0
    elif c_code == "C1":
        comb = 1
        for _, kv in pairs:
            comb *= kv
    elif c_code == "C2":
        total = 0
        for _, kv in pairs:
            total += kv
        comb = total * n
    elif c_code == "C3":
        ordered = sorted(pairs, key=lambda pair: (-pair[1], pair[0]))
        comb = 1
        for _, kv in ordered[:7]:
            comb *= kv
    elif c_code == "C4":
        total = 0
        for _, kv in pairs:
            total += kv
        comb = total * total
    else:
        raise ValueError(f"Bad combine: {c_code}")

    q_val = 0 if (n == 0 or y_abs == 0) else comb * y_abs
    return {
        "subject": subj,
        "target": targ,
        "cell": f"{i_code}.{w_code}.{c_code}.{a_code}",
        "n": n,
        "combine": str(comb),
        "Y": y_abs,
        "Q_star": str(q_val),
        "flags": flags,
    }


def verify_multiverse(
    multiverse_path: pathlib.Path,
    facts_path: pathlib.Path = pathlib.Path("facts/facts.jsonl"),
    anchors_path: pathlib.Path = pathlib.Path("facts/anchors.json"),
    targets_path: pathlib.Path = pathlib.Path("config/targets.json"),
    categories_path: pathlib.Path = pathlib.Path("config/categories.json"),
    grid_path: pathlib.Path = pathlib.Path("config/grid.json"),
) -> dict:
    facts = _read_jsonl(facts_path)
    anchors = _read_json(anchors_path)
    targets = _read_json(targets_path)
    cats = _read_json(categories_path)
    grid = _read_json(grid_path)

    eq_map = _independent_equalize(facts, cats)
    expected: dict[tuple[str, str, str], dict] = {}
    for subj in SUBJECT_LIST:
        for targ in targets:
            for i_code in grid["I"]:
                for w_code in grid["W"]:
                    for c_code in grid["C"]:
                        for a_code in grid["A"]:
                            res = _independent_cell(
                                subj, targ, i_code, w_code, c_code, a_code,
                                eq_map, anchors, targets, grid,
                            )
                            expected[(subj, targ, res["cell"])] = res

    observed_rows = _read_jsonl(multiverse_path)
    mismatches = []
    seen_keys = set()
    for row in observed_rows:
        key = (row["subject"], row["target"], row["cell"])
        seen_keys.add(key)
        if key not in expected:
            mismatches.append({"key": key, "reason": "unexpected_key"})
            continue
        exp = expected[key]
        for field in ("n", "combine", "Y", "Q_star", "flags"):
            if row.get(field) != exp.get(field):
                mismatches.append({
                    "key": key,
                    "field": field,
                    "observed": row.get(field),
                    "expected": exp.get(field),
                })

    missing = sorted(set(expected.keys()) - seen_keys)
    for k in missing:
        mismatches.append({"key": k, "reason": "missing_key"})

    return {
        "total_expected": len(expected),
        "total_observed": len(observed_rows),
        "mismatch_count": len(mismatches),
        "mismatches": mismatches[:20],
        "passed": len(mismatches) == 0 and len(observed_rows) == len(expected),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Independent formula verifier (M26)")
    parser.add_argument("--multiverse", default="results/multiverse.jsonl")
    parser.add_argument("--facts", default="facts/facts.jsonl")
    parser.add_argument("--anchors", default="facts/anchors.json")
    parser.add_argument("--targets", default="config/targets.json")
    parser.add_argument("--categories", default="config/categories.json")
    parser.add_argument("--grid", default="config/grid.json")
    args = parser.parse_args(argv)
    report = verify_multiverse(
        multiverse_path=pathlib.Path(args.multiverse),
        facts_path=pathlib.Path(args.facts),
        anchors_path=pathlib.Path(args.anchors),
        targets_path=pathlib.Path(args.targets),
        categories_path=pathlib.Path(args.categories),
        grid_path=pathlib.Path(args.grid),
    )
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
