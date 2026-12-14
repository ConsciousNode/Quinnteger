#!/usr/bin/env python3
"""Score filled M22 persuasion rater sheets (raters/rate_sheet.csv).

Returns NOT YET RATED (never 0) when the sheet has no ratings.
When filled with 1-7 scores, unmasks labels via raters/key.json and reports means.
"""
from __future__ import annotations

import argparse
import csv
import json
import pathlib
import sys
from typing import Any


def score_ratings(
    sheet_path: pathlib.Path = pathlib.Path("raters/rate_sheet.csv"),
    key_path: pathlib.Path = pathlib.Path("raters/key.json"),
) -> dict[str, Any]:
    if not sheet_path.exists():
        raise FileNotFoundError(f"Rate sheet not found: {sheet_path}")
    if not key_path.exists():
        raise FileNotFoundError(f"Key file not found: {key_path}")

    key_data = json.loads(key_path.read_text(encoding="utf-8"))
    by_id = {row["blind_id"]: row for row in key_data["items"]}

    ratings_by_id: dict[str, list[int]] = {}
    with sheet_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            bid = (row.get("id") or "").strip()
            raw_val = (row.get("convincing") or "").strip()
            if not bid:
                continue
            if raw_val == "":
                continue
            try:
                score = int(raw_val)
            except ValueError as exc:
                raise ValueError(f"Non-integer rating '{raw_val}' for id '{bid}'") from exc
            if score < 1 or score > 7:
                raise ValueError(f"Rating out of 1-7 range for id '{bid}': {score}")
            ratings_by_id.setdefault(bid, []).append(score)

    total_ratings = sum(len(v) for v in ratings_by_id.values())
    if total_ratings == 0:
        return {
            "status": "NOT YET RATED",
            "rated_count": 0,
            "expected_items": len(by_id),
            "means_by_group": None,
            "items": [],
        }

    items_out = []
    by_group: dict[str, list[int]] = {}
    for bid, meta in by_id.items():
        vals = ratings_by_id.get(bid, [])
        mean_val = (sum(vals) / len(vals)) if vals else None
        group = meta["group"]
        if vals:
            by_group.setdefault(group, []).extend(vals)
        items_out.append({
            "blind_id": bid,
            "group": group,
            "subject": meta["subject"],
            "target": meta["target"],
            "cell": meta["cell"],
            "n_ratings": len(vals),
            "mean": round(mean_val, 4) if mean_val is not None else None,
        })

    means_by_group = {
        grp: round(sum(vals) / len(vals), 4)
        for grp, vals in sorted(by_group.items())
    }
    return {
        "status": "RATED",
        "rated_count": total_ratings,
        "expected_items": len(by_id),
        "means_by_group": means_by_group,
        "items": items_out,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score M22 persuasion rater sheet")
    parser.add_argument("--sheet", default="raters/rate_sheet.csv")
    parser.add_argument("--key", default="raters/key.json")
    args = parser.parse_args(argv)
    try:
        res = score_ratings(pathlib.Path(args.sheet), pathlib.Path(args.key))
        print(json.dumps(res, indent=2))
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
