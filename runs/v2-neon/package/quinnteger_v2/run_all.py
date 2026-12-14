#!/usr/bin/env python3
"""QUINNTEGER v2 — One-Command Regeneration Pipeline (§1, §3, §8).

Regenerates every output cleanly from facts/ and config/ using relative paths
and sys.executable (no network access at runtime, stdlib only).
"""

from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

from version import VERSION


def run_step(args: list[str]) -> None:
    print(f"==> {' '.join(args)}")
    proc = subprocess.run([sys.executable] + args, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"Step failed (exit {proc.returncode}): {' '.join(args)}")


def write_manifest(base_dir: Path = Path(".")) -> int:
    """Write MANIFEST.md with relative path, byte size, and SHA-256 of every file."""
    rows: list[tuple[str, int, str]] = []
    for p in sorted(base_dir.rglob("*")):
        if not p.is_file():
            continue
        if "__pycache__" in p.parts or p.name == "MANIFEST.md":
            continue
        rel = p.relative_to(base_dir).as_posix()
        data = p.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        rows.append((rel, len(data), digest))

    lines = [
        f"# QUINNTEGER v{VERSION} — File Manifest",
        "",
        f"Total files (excluding `MANIFEST.md` itself): **{len(rows)}**",
        "",
        "| Path | Bytes | SHA-256 |",
        "|---|---:|---|",
    ]
    for rel, size, digest in rows:
        lines.append(f"| `{rel}` | {size} | `{digest}` |")
    (base_dir / "MANIFEST.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(rows)


def main() -> int:
    # 1. Mechanical support & provenance check (M7, M25.4, M25.5, M25.7)
    run_step(["support_check.py"])
    # 2. Forge: Arm U & Arm E full 2,304-cell multiverses (M9-M12)
    run_step(["forge.py", "run-all"])
    # 3. Independent formula checker (M26)
    run_step(["check_formula.py"])
    # 4. Audit: M16 selection, Brief, M18-M23, rater packet
    run_step(["audit.py"])
    # 5. Initial report/HTML pass so X10 can verify the real generated HTML
    #    (First run tests to produce test_results.json, then regenerate report+HTML, then re-run tests to verify X10!)
    run_step(["tests/test_quinnteger.py"]) if Path("quinnteger_case_file.html").is_file() else None
    if not Path("results/test_results.json").is_file():
        # Bootstrap placeholder only if first run before HTML exists; immediately overwritten below
        subprocess.run([sys.executable, "tests/test_quinnteger.py"], check=False)
    run_step(["report_gen.py"])
    # 6. Full test suite verification on final generated HTML + artifacts (must pass 16/16!)
    run_step(["tests/test_quinnteger.py"])
    # 7. Final report & HTML generation with final 16/16 test_results.json
    run_step(["report_gen.py"])
    # 8. Write MANIFEST.md covering every delivered file
    count = write_manifest(Path("."))
    print(f"MANIFEST.md written ({count} files). QUINNTEGER v{VERSION} build complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
