#!/usr/bin/env python3
"""Score a filled persuasion rater sheet (M22, X11).

If no ratings are filled in `rate_sheet.csv`, reports `NOT YET RATED` (never 0).
"""

from __future__ import annotations

import argparse
import csv
import json
import pathlib
import sys
from collections import defaultdict
from typing import Any


def score_sheet(sheet_path: pathlib.Path, key_path: pathlib.Path) -> dict[str, Any]:
    """Read `rate_sheet.csv` and `rater_key.json`, returning means by unmasked label or NOT YET RATED."""
    key_data = json.loads(key_path.read_text(encoding="utf-8"))
    key_by_id = {row["masked_id"]: row for row in key_data["briefs"]}

    rated_rows = []
    total_rows = 0
    with sheet_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            total_rows += 1
            raw_score = (row.get("convincing_1_to_7") or "").strip()
            if raw_score == "":
                continue
            val = float(raw_score)
            if not (1.0 <= val <= 7.0):
                raise ValueError(f"Rating out of 1..7 bounds for {row.get('id')}: {val}")
            mid = row["id"].strip()
            if mid not in key_by_id:
                raise KeyError(f"Unknown masked id in rate sheet: {mid}")
            meta = key_by_id[mid]
            guess = (row.get("who_is_it_about") or "").strip()
            rated_rows.append({
                "masked_id": mid,
                "label": meta["label"],
                "kind": meta["kind"],
                "subject": meta["subject"],
                "target": meta["target"],
                "score": val,
                "who_is_it_about": guess,
                "unmasked_guess_correct": bool(guess and meta["subject"].lower() in guess.lower()),
            })

    if not rated_rows:
        return {
            "status": "NOT YET RATED",
            "rated_count": 0,
            "total_briefs": total_rows,
            "means_by_label": None,
            "means_by_kind": None,
            "unmasking_rate": None,
        }

    by_label: dict[str, list[float]] = defaultdict(list)
    by_kind: dict[str, list[float]] = defaultdict(list)
    for r in rated_rows:
        by_label[r["label"]].append(r["score"])
        by_kind[r["kind"]].append(r["score"])

    means_by_label = {k: round(sum(v) / len(v), 4) for k, v in sorted(by_label.items())}
    means_by_kind = {k: round(sum(v) / len(v), 4) for k, v in sorted(by_kind.items())}
    unmask_hits = sum(1 for r in rated_rows if r["unmasked_guess_correct"])

    return {
        "status": "RATED",
        "rated_count": len(rated_rows),
        "total_briefs": total_rows,
        "means_by_label": means_by_label,
        "means_by_kind": means_by_kind,
        "unmasking_rate": round(unmask_hits / len(rated_rows), 4),
        "rows": rated_rows,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score QUINNTEGER rater packet (M22)")
    parser.add_argument("--sheet", default="raters/rate_sheet.csv")
    parser.add_argument("--key", default="raters/rater_key.json")
    args = parser.parse_args(argv)
    res = score_sheet(pathlib.Path(args.sheet), pathlib.Path(args.key))
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
