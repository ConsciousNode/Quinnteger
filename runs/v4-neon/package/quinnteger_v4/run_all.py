#!/usr/bin/env python3
"""One-command full regeneration of QUINNTEGER v4.0.0 (`python3 run_all.py`).

Regenerates:
  1. results/multiverse.jsonl, multiverse_specific.jsonl, multiverse_equalized.jsonl, pool_summary.json
  2. Independent verification via check_formula.py (3 x 2,304 = 6,912 cells)
  3. results/audit_summary.json, results/brief_selected.md, results/results.jsonl, raters/*
  4. Test suite X1-X23 (baseline + named mutants) -> results/test_results.json
  5. AUDIT.md, REPORT.md, quinnteger_case_file.html
  6. LIFTS.md and MANIFEST.md (SHA-256 and bytes of every shipped file)
"""

from __future__ import annotations

import hashlib
import json
import pathlib
import subprocess
import sys

import audit
import check_formula
import forge
import report_gen
import version as ver


def write_lifts_md(base_dir: pathlib.Path) -> None:
    content = (
        f"# LIFTS.md — QUINNTEGER v{ver.VERSION}\n\n"
        "All code in this package (`version.py`, `support_check.py`, `forge.py`, `check_formula.py`, "
        "`brief.py`, `audit.py`, `report_gen.py`, `run_all.py`, `raters/score_ratings.py`, and "
        "`tests/test_quinnteger.py`) was written fresh from `SPEC-QUINNTEGER-v4.md` "
        f"(SHA-256 `{ver.SPEC_SHA256}`) using only the Python 3.11 standard library.\n\n"
        "## Lifts\n\n"
        "- **Code lifts:** None (`0` files lifted from external repositories or prior versions).\n"
        "- **Verbatim public-source snapshots (`facts/snapshots/*.txt`):** 33 public-page text snapshots "
        "retrieved on `2026-12-14` strictly for factual verification under M4/M5. Each snapshot's source URL, "
        "domain, retrieval date, and SHA-256 hash are recorded in `facts/facts.jsonl` and `MANIFEST.md`.\n"
    )
    (base_dir / "LIFTS.md").write_text(content, encoding="utf-8")


def write_manifest_md(base_dir: pathlib.Path) -> None:
    entries = []
    for p in sorted(base_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(base_dir).as_posix()
        if rel.startswith("__pycache__/") or "/__pycache__/" in rel or rel.endswith(".pyc"):
            continue
        if rel == "MANIFEST.md":
            continue
        raw = p.read_bytes()
        entries.append((rel, len(raw), hashlib.sha256(raw).hexdigest()))

    lines = [
        f"# MANIFEST.md — QUINNTEGER v{ver.VERSION}",
        "",
        f"Total files listed: `{len(entries)}` (relative paths only; `MANIFEST.md` excluded to avoid self-hash cycle).",
        "",
        "| Path | Bytes | SHA-256 |",
        "|---|---:|---|",
    ]
    for rel, size, sha in entries:
        lines.append(f"| `{rel}` | {size} | `{sha}` |")
    lines.append("")
    (base_dir / "MANIFEST.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    base_dir = pathlib.Path(__file__).resolve().parent
    print(f"[1/6] Running Forge across Arms U, S, E (QUINNTEGER v{ver.VERSION})...")
    forge_out = forge.write_multiverse_outputs(base_dir)

    print("[2/6] Running independent formula checker (check_formula.py)...")
    checker_summary = check_formula.verify_all(base_dir)
    if checker_summary["status"] != "PASS":
        print(f"ERROR: Independent checker failed: {checker_summary}", file=sys.stderr)
        return 1
    print(f"      PASS ({checker_summary['total_checked']} cells, 0 mismatches) {checker_summary['label']}")

    print("[3/6] Running full Audit (M16-M23, 1,000-draw 3-arm resampling, M22 rater packet)...")
    audit_summary = audit.run_full_audit(base_dir, forge_out, checker_summary)
    print(f"      Selected cell: {audit_summary['selection']['cell']} | Resampling: {audit_summary['m19b_resampling']['status']} ({audit_summary['m19b_resampling']['elapsed_seconds']}s)")

    print("[4/6] Generating initial reports (AUDIT.md, REPORT.md, quinnteger_case_file.html)...")
    report_gen.generate_all_reports(base_dir)

    test_script = base_dir / "tests" / "test_quinnteger.py"
    if test_script.exists():
        print("[5/6] Running test suite X1-X23 (baseline + named mutants)...")
        proc = subprocess.run(
            [sys.executable, str(test_script), "--json-out", str(base_dir / "results" / "test_results.json")],
            cwd=str(base_dir),
            capture_output=True,
            text=True,
        )
        print(proc.stdout.strip())
        if proc.returncode != 0:
            print(proc.stderr, file=sys.stderr)
            return proc.returncode
        # Re-render REPORT.md so Section 7 and Section 11 carry fresh measured test results
        report_gen.generate_all_reports(base_dir)
    else:
        print("[5/6] tests/test_quinnteger.py not found yet; skipping test execution.")

    print("[6/6] Writing LIFTS.md and MANIFEST.md...")
    write_lifts_md(base_dir)
    write_manifest_md(base_dir)
    print("Done. All outputs regenerated cleanly.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
