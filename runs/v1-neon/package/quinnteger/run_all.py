#!/usr/bin/env python3
"""Single-command full regeneration for QUINNTEGER (§1, §3, §9).

Usage:
    python3 run_all.py [--budget-seconds 120]

Regenerates all computed outputs, verifies M26, renders reports and HTML,
executes the full X1-X12 test & mutation suite, re-renders reports with final
test results, and writes MANIFEST.md with SHA-256 hashes of every file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import audit
import render_report
from tests import test_suite
from version import VERSION


def _sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def write_manifest(root: pathlib.Path) -> int:
    files = sorted(
        p for p in root.rglob("*")
        if p.is_file()
        and "__pycache__" not in p.parts
        and p.name != "MANIFEST.md"
        and not p.name.endswith(".pyc")
    )
    lines = [
        f"# MANIFEST.md — QUINNTEGER v{VERSION}",
        "",
        "SHA-256 checksums for every file in the package (relative paths).",
        "",
        "| File | Bytes | SHA-256 |",
        "|---|---:|---|",
    ]
    for p in files:
        rel = p.relative_to(root).as_posix()
        lines.append(f"| `{rel}` | {p.stat().st_size} | `{_sha256(p)}` |")
    (root / "MANIFEST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Regenerate all QUINNTEGER outputs.")
    parser.add_argument("--budget-seconds", type=float, default=120.0)
    args = parser.parse_args(argv)

    t0 = time.monotonic()

    # 1. Full multiverse, M26 verification, Brief, rater packet, M18-M25 audit
    summary = audit.run_full_audit(ROOT)

    # 2. First render pass so case_file.html exists before X10 tests it
    render_report.render_all(ROOT, test_results=None)

    # 3. Full test & mutation suite (X1-X12)
    test_results = test_suite.run_all_tests()

    # 4. Final render pass embedding test, mutant, and coverage results
    render_report.render_all(ROOT, test_results=test_results)

    # 5. Manifest with SHA-256 of every file
    manifest_count = write_manifest(ROOT)

    elapsed = time.monotonic() - t0
    budget_exceeded = elapsed > args.budget_seconds
    if budget_exceeded:
        print(f"BUDGET EXCEEDED: {elapsed:.2f}s > {args.budget_seconds:.2f}s", file=sys.stderr)

    status = {
        "version": VERSION,
        "elapsed_seconds": round(elapsed, 3),
        "budget_exceeded": budget_exceeded,
        "selected_cell": summary["selection"]["cell"],
        "Q_star_case": summary["selection"]["Q_star_case"],
        "m25_all_passed": summary["m25_coherence"]["all_passed"],
        "m26_passed": summary["m26_checker"]["passed"],
        "tests_passed": f"{test_results['tests_passed']}/{test_results['tests_total']}",
        "mutants_killed": f"{test_results['mutants_killed']}/{test_results['mutants_total']}",
        "manifest_files": manifest_count,
    }
    print(json.dumps(status, indent=2))

    ok = (
        not budget_exceeded
        and summary["m25_coherence"]["all_passed"]
        and summary["m26_checker"]["passed"]
        and test_results["all_baselines_passed"]
        and test_results["mutants_killed"] == test_results["mutants_total"]
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
