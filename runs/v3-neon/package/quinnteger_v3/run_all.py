#!/usr/bin/env python3
"""QUINNTEGER v3.0.0 — One-Command Regeneration Pipeline.

Runs the full pipeline end-to-end using sys.executable and relative paths only:
  1. support_check.py
  2. forge.py run-all
  3. check_formula.py
  4. audit.py
  5. report_gen.py (initial pass so quinnteger_case_file.html exists for X10)
  6. tests/test_quinnteger.py (X1-X20 baseline + mutants)
  7. report_gen.py (final pass embedding 20/20 test results and assert lines)
  8. LIFTS.md (verified snapshot provenance and licence table)
  9. MANIFEST.md (relative path, byte size, SHA-256 of every delivered file)
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from version import SPEC_SHA256, VERSION

ROOT = Path(__file__).resolve().parent


def _run(cmd: list[str]) -> None:
    print(f"+ {' '.join(cmd)}")
    subprocess.run(cmd, cwd=ROOT, check=True)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def write_lifts_md() -> None:
    """Write LIFTS.md documenting zero code lifts and full provenance/licence of all snapshots."""
    facts_path = ROOT / "facts" / "facts.jsonl"
    snap_urls: dict[str, set[str]] = {}
    snap_domains: dict[str, set[str]] = {}
    with facts_path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            for s in rec.get("sources", []):
                sf = s.get("snapshot_file")
                if sf:
                    snap_urls.setdefault(sf, set()).add(s.get("url", ""))
                    snap_domains.setdefault(sf, set()).add(s.get("domain", ""))

    licence_notes = {
        "wikipedia.org": "CC BY-SA 4.0 (factual metadata extracted; no verbatim prose copied into statements)",
        "fandom.com": "CC BY-SA 3.0 / 4.0 (factual metadata extracted; no verbatim prose copied into statements)",
        "apple.com": "Public Apple Podcasts directory metadata (factual episode/show titles & dates)",
        "rottentomatoes.com": "Public Rotten Tomatoes filmography/credits metadata",
        "jamesmurrayofficial.com": "Public official biography/bibliography metadata",
        "kycolonels.org": "Public Kentucky Colonels directory listing",
        "tubitv.com": "Public Tubi title listing metadata",
        "ticketmaster.com": "Public Ticketmaster artist/tour listing metadata",
    }

    rows = []
    for p in sorted((ROOT / "facts" / "snapshots").glob("*.txt")):
        rel = p.relative_to(ROOT).as_posix()
        h = _sha256(p)
        doms = sorted(snap_domains.get(rel, set()))
        dom_str = ", ".join(doms) if doms else "snapshot"
        urls = sorted(snap_urls.get(rel, set()))
        url_str = urls[0] if urls else "—"
        lic = licence_notes.get(doms[0], "Public web metadata") if doms else "Public web metadata"
        rows.append(f"| `{rel}` | `{dom_str}` | `{h}` | {url_str} | {lic} |")

    content = f"""# QUINNTEGER v{VERSION} — Lifts & Source Provenance (`LIFTS.md`)

## Code Lifts
**None.** All Python modules (`version.py`, `support_check.py`, `forge.py`, `check_formula.py`, `brief.py`, `audit.py`, `report_gen.py`, `run_all.py`, `tests/test_quinnteger.py`, and `raters/score_ratings.py`) were written fresh for QUINNTEGER v{VERSION} using the Python 3.11 standard library only, under the MIT Licence (`LICENSE`).

## Snapshot Provenance & Licence Notes (§1, §10)
Licence is not provenance: every verbatim local snapshot used to verify facts in `facts/facts.jsonl` is listed below with its registrable domain, SHA-256 hash, source URL, and applicable licence/usage note. All statements in `facts/facts.jsonl` are original verb-phrase summaries (no quotations; checked for ≤7 consecutive word overlap under M25.5).

| Snapshot File | Domain | SHA-256 | Primary Source URL | Licence / Provenance Note |
|---|---|---|---|---|
{chr(10).join(rows)}
"""
    (ROOT / "LIFTS.md").write_text(content, encoding="utf-8")


def write_manifest_md() -> None:
    """Write MANIFEST.md with relative path, byte size, and SHA-256 for every file."""
    entries = []
    for p in sorted(ROOT.rglob("*")):
        if p.is_dir():
            continue
        rel = p.relative_to(ROOT).as_posix()
        if "__pycache__" in p.parts or rel == "MANIFEST.md" or rel.endswith(".pyc"):
            continue
        entries.append((rel, p.stat().st_size, _sha256(p)))

    lines = [
        f"# QUINNTEGER v{VERSION} — Package Manifest (`MANIFEST.md`)",
        "",
        f"- **Version:** `{VERSION}`",
        f"- **Spec SHA-256:** `{SPEC_SHA256}`",
        f"- **Total Files (excluding `MANIFEST.md`):** `{len(entries)}`",
        "",
        "| Relative Path | Bytes | SHA-256 |",
        "|---|---:|---|",
    ]
    for rel, sz, h in entries:
        lines.append(f"| `{rel}` | {sz} | `{h}` |")
    lines.append("")
    (ROOT / "MANIFEST.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    py = sys.executable
    _run([py, "support_check.py"])
    _run([py, "forge.py", "run-all"])
    _run([py, "check_formula.py"])
    _run([py, "audit.py"])
    _run([py, "report_gen.py"])
    _run([py, "tests/test_quinnteger.py"])
    _run([py, "report_gen.py"])
    write_lifts_md()
    write_manifest_md()
    print(f"QUINNTEGER v{VERSION} full regeneration complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
