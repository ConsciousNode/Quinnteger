#!/usr/bin/env python3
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
