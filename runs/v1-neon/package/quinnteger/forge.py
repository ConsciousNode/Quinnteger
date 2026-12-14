#!/usr/bin/env python3
"""QUINNTEGER Forge: deterministic arbitrary-precision integer proof generator (M9-M12).

Zero floats anywhere in this module. All arithmetic uses Python arbitrary-precision int.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

from version import SUBJECTS, VERSION

QUALIFYING_STATUSES = frozenset({"VERIFIED", "SINGLE-SOURCE"})
I4_CATEGORIES = frozenset({"c1", "c2", "c3", "c4", "c5"})


def registrable_domain(domain: str) -> str:
    """Normalize a registrable domain string to lowercase without leading www."""
    d = domain.strip().lower()
    if d.startswith("www."):
        d = d[4:]
    return d


def count_independent_domains(fact: dict[str, Any]) -> int:
    """Count distinct registrable domains among retrieved sources with a snapshot hash."""
    domains: set[str] = set()
    for src in fact.get("sources", []):
        sha = src.get("snapshot_sha256")
        dom = src.get("domain")
        if sha and isinstance(sha, str) and len(sha) == 64 and dom:
            domains.add(registrable_domain(dom))
    return len(domains)


def is_verified_fact(fact: dict[str, Any]) -> bool:
    """A fact is VERIFIED iff status is VERIFIED and >= 2 distinct registrable domains exist."""
    if fact.get("status") != "VERIFIED":
        return False
    return count_independent_domains(fact) >= 2


def load_json(path: pathlib.Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def load_facts(path: pathlib.Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"Facts file not found: {path}")
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for lineno, line in enumerate(fh, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                obj = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSON in {path} line {lineno}: {exc}") from exc
            if obj.get("example") is True:
                continue
            rows.append(obj)
    return rows


def equalize_facts(
    facts: list[dict[str, Any]],
    categories: dict[str, Any],
    subjects: tuple[str, ...] = SUBJECTS,
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, dict[str, Any]]]:
    """Apply M11 equalization across all four subjects.

    For each category c:
      K[c] = min(quota[c], min(qualifying_count(subj, c) for subj in subjects))
    Keep the first K[c] qualifying facts by ascending fact id for each subject.
    """
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = {
        s: {c: [] for c in categories} for s in subjects
    }
    for f in facts:
        subj = f.get("subject")
        cat = f.get("category")
        status = f.get("status")
        if subj in grouped and cat in categories and status in QUALIFYING_STATUSES:
            # Also require at least one valid retrieved source with snapshot hash
            if count_independent_domains(f) >= 1:
                grouped[subj][cat].append(f)

    for s in subjects:
        for c in categories:
            grouped[s][c].sort(key=lambda item: item["id"])

    eq_table: dict[str, dict[str, Any]] = {}
    kept_by_subject: dict[str, list[dict[str, Any]]] = {s: [] for s in subjects}

    for c, meta in categories.items():
        quota = int(meta["quota"])
        counts = {s: len(grouped[s][c]) for s in subjects}
        min_count = min(counts.values())
        k_cap = min(quota, min_count)
        equalized_trimmed = any(cnt > k_cap for cnt in counts.values())
        shortfall = quota - k_cap
        eq_table[c] = {
            "category": c,
            "name": meta["name"],
            "quota": quota,
            "counts_before": counts,
            "K": k_cap,
            "shortfall": shortfall,
            "trimmed": equalized_trimmed,
        }
        for s in subjects:
            kept_by_subject[s].extend(grouped[s][c][:k_cap])

    for s in subjects:
        kept_by_subject[s].sort(key=lambda item: item["id"])

    return kept_by_subject, eq_table


def filter_by_inclusion(facts: list[dict[str, Any]], inc_rule: str) -> list[dict[str, Any]]:
    """Apply M9 inclusion rule I1..I4 after equalization."""
    if inc_rule == "I1":
        return list(facts)
    if inc_rule == "I2":
        return [f for f in facts if is_verified_fact(f)]
    if inc_rule == "I3":
        return [f for f in facts if f.get("category") != "c7"]
    if inc_rule == "I4":
        return [f for f in facts if f.get("category") in I4_CATEGORIES]
    raise ValueError(f"Unknown inclusion rule: {inc_rule}")


def int_product(values: list[int]) -> int:
    acc = 1
    for v in values:
        acc *= v
    return acc


def compute_combine(links: list[dict[str, Any]], combine_rule: str) -> int:
    """Apply M9 combine rule C1..C4 in exact integer arithmetic."""
    n = len(links)
    if n == 0:
        return 0
    ks = [int(item["k"]) for item in links]
    if combine_rule == "C1":
        return int_product(ks)
    if combine_rule == "C2":
        return sum(ks) * n
    if combine_rule == "C3":
        ranked = sorted(links, key=lambda item: (-int(item["k"]), str(item["fact"])))
        top7 = [int(item["k"]) for item in ranked[:7]]
        return int_product(top7)
    if combine_rule == "C4":
        total = sum(ks)
        return total * total
    raise ValueError(f"Unknown combine rule: {combine_rule}")


def compute_cell(
    *,
    subject: str,
    target: str,
    inc_rule: str,
    weight_rule: str,
    combine_rule: str,
    anchor_rule: str,
    facts: list[dict[str, Any]],
    anchors: dict[str, Any],
    targets: dict[str, Any],
    categories: dict[str, Any],
    grid: dict[str, Any],
    equalized_cache: tuple[dict[str, list[dict[str, Any]]], dict[str, dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    """Compute one (subject, target, I.W.C.A) cell with exact integer arithmetic."""
    if subject not in SUBJECTS:
        raise ValueError(f"Invalid subject '{subject}'; expected one of {SUBJECTS}")
    if target not in targets:
        raise ValueError(f"Invalid target '{target}'; expected one of {tuple(targets.keys())}")
    if inc_rule not in grid["I"]:
        raise ValueError(f"Invalid inclusion rule '{inc_rule}'")
    if weight_rule not in grid["W"]:
        raise ValueError(f"Invalid weight rule '{weight_rule}'")
    if combine_rule not in grid["C"]:
        raise ValueError(f"Invalid combine rule '{combine_rule}'")
    if anchor_rule not in grid["A"]:
        raise ValueError(f"Invalid anchor rule '{anchor_rule}'")

    if equalized_cache is None:
        kept_by_subject, _ = equalize_facts(facts, categories)
    else:
        kept_by_subject, _ = equalized_cache

    subj_facts = kept_by_subject[subject]
    filtered = filter_by_inclusion(subj_facts, inc_rule)
    filtered.sort(key=lambda item: item["id"])

    weights = grid["W"][weight_rule]
    links = [{"fact": f["id"], "k": int(weights[f["category"]])} for f in filtered]
    n = len(links)

    target_year = int(targets[target]["year"])
    anchor_year = int(anchors[subject][anchor_rule]["year"])
    y_val = abs(target_year - anchor_year)

    flags: list[str] = []
    if n == 0:
        flags.append("EMPTY-CELL")
    if y_val == 0:
        flags.append("ZERO-Y")

    combine_val = compute_combine(links, combine_rule)
    q_star = 0 if (n == 0 or y_val == 0) else (combine_val * y_val)

    cell_id = f"{inc_rule}.{weight_rule}.{combine_rule}.{anchor_rule}"
    return {
        "subject": subject,
        "target": target,
        "cell": cell_id,
        "n": n,
        "combine": str(combine_val),
        "Y": y_val,
        "Q_star": str(q_star),
        "flags": flags,
        "links": links,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="forge.py",
        description=f"QUINNTEGER Forge v{VERSION} (M9-M12)",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    comp = sub.add_parser("compute", help="Compute one cell and print JSON to stdout")
    comp.add_argument("--subject", required=True)
    comp.add_argument("--target", required=True)
    comp.add_argument("--I", dest="inc_rule", required=True)
    comp.add_argument("--W", dest="weight_rule", required=True)
    comp.add_argument("--C", dest="combine_rule", required=True)
    comp.add_argument("--A", dest="anchor_rule", required=True)
    comp.add_argument("--facts", default="facts/facts.jsonl")
    comp.add_argument("--anchors", default="facts/anchors.json")
    comp.add_argument("--targets", default="config/targets.json")
    comp.add_argument("--categories", default="config/categories.json")
    comp.add_argument("--grid", default="config/grid.json")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
        if args.command != "compute":
            raise ValueError(f"Unsupported command: {args.command}")
        facts = load_facts(pathlib.Path(args.facts))
        anchors = load_json(pathlib.Path(args.anchors))
        targets = load_json(pathlib.Path(args.targets))
        categories = load_json(pathlib.Path(args.categories))
        grid = load_json(pathlib.Path(args.grid))
        result = compute_cell(
            subject=args.subject,
            target=args.target,
            inc_rule=args.inc_rule,
            weight_rule=args.weight_rule,
            combine_rule=args.combine_rule,
            anchor_rule=args.anchor_rule,
            facts=facts,
            anchors=anchors,
            targets=targets,
            categories=categories,
            grid=grid,
        )
        print(json.dumps(result, separators=(",", ":")))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
