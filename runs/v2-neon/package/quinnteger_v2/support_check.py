#!/usr/bin/env python3
"""QUINNTEGER v2 — Mechanical fact-support, provenance, quotation, and anchor checks (M7, M25.4, M25.5, M25.7).

Standard library only. Relative paths only.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


MONTH_NAMES = (
    "January|February|March|April|May|June|July|August|September|October|November|December|"
    "Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec"
)
FULL_DATE_PATTERNS = [
    re.compile(r"\b\d{4}-\d{2}-\d{2}\b"),
    re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b"),
    re.compile(rf"\b(?:{MONTH_NAMES})\.?\s+\d{{1,2}}(?:st|nd|rd|th)?(?:,?\s+\d{{4}})?\b", re.IGNORECASE),
    re.compile(rf"\b\d{{1,2}}(?:st|nd|rd|th)?\s+(?:{MONTH_NAMES})\.?(?:\s+\d{{4}})?\b", re.IGNORECASE),
]

DOUBLE_QUOTE_RE = re.compile(r'["\u201c\u201d\u00ab\u00bb]')
WORD_RE = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?")
NUMBER_RE = re.compile(r"\b\d+(?:,\d+)*(?:\.\d+)?\b")
PROPER_NOUN_RE = re.compile(r"\b[A-Za-z]*[A-Z][A-Za-z0-9'-]*\b")

# Common non-proper-noun words that might be capitalized only if starting a sentence
# (Our statements are verb phrases starting lowercase, so we keep this tiny and strict.)
STOP_UPPER = {"I"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_words(text: str) -> list[str]:
    return [w.lower() for w in WORD_RE.findall(text)]


def max_consecutive_word_overlap(statement: str, snapshot_text: str) -> int:
    """Return the length of the longest consecutive word run in statement that appears in snapshot_text."""
    s_words = normalize_words(statement)
    t_words = normalize_words(snapshot_text)
    if not s_words or not t_words:
        return 0
    # Build index of positions in t_words
    positions: dict[str, list[int]] = {}
    for idx, w in enumerate(t_words):
        positions.setdefault(w, []).append(idx)
    best = 0
    n_s = len(s_words)
    n_t = len(t_words)
    for i, w in enumerate(s_words):
        if n_s - i <= best:
            break
        for j in positions.get(w, ()):
            k = 1
            while i + k < n_s and j + k < n_t and s_words[i + k] == t_words[j + k]:
                k += 1
            if k > best:
                best = k
    return best


def extract_numbers_and_proper_nouns(statement: str) -> tuple[list[str], list[str]]:
    """Extract all numbers/years and proper noun tokens from a statement."""
    nums = NUMBER_RE.findall(statement)
    proper: list[str] = []
    for tok in PROPER_NOUN_RE.findall(statement):
        cleaned = tok.strip("'-")
        if cleaned and cleaned not in STOP_UPPER:
            proper.append(cleaned)
    return nums, proper


def token_in_snapshot(token: str, snapshot_text: str, snapshot_word_set: set[str], snapshot_lower: str) -> bool:
    """Check if a number or proper noun token appears verbatim (case-insensitive) in snapshot_text."""
    t_low = token.lower()
    # Direct word-set match
    if t_low in snapshot_word_set:
        return True
    # Possessive stripping (e.g., Quinn's -> quinn)
    if t_low.endswith("'s") and t_low[:-2] in snapshot_word_set:
        return True
    if t_low.endswith("s'") and t_low[:-1] in snapshot_word_set:
        return True
    # Hyphenated or punctuation-joined tokens (e.g., "TruTV" or "Co-host" or "2011-2024")
    if "-" in t_low:
        parts = [p for p in t_low.split("-") if p]
        if parts and all(p in snapshot_word_set for p in parts):
            return True
    # Number with commas (e.g., 1,000 vs 1000)
    if NUMBER_RE.fullmatch(token):
        plain = token.replace(",", "")
        if re.search(rf"(?<!\d){re.escape(token)}(?!\d)", snapshot_text):
            return True
        if re.search(rf"(?<!\d){re.escape(plain)}(?!\d)", snapshot_text):
            return True
        return False
    # Exact boundary-delimited case-insensitive match in raw text (handles e.g. "Q", "FX", "truTV", "CBS")
    if re.search(rf"(?<![A-Za-z0-9]){re.escape(t_low)}(?![A-Za-z0-9])", snapshot_lower):
        return True
    return False


def check_anchors_no_full_dates(anchors_path: Path) -> list[dict[str, Any]]:
    """M7: Verify facts/anchors.json contains zero full dates anywhere (notes included)."""
    raw = anchors_path.read_text(encoding="utf-8")
    violations: list[dict[str, Any]] = []
    for line_no, line in enumerate(raw.splitlines(), 1):
        for pat in FULL_DATE_PATTERNS:
            for m in pat.finditer(line):
                violations.append({"line": line_no, "match": m.group(0), "text": line.strip()})
    return violations


def load_and_check_facts(
    facts_path: Path,
    base_dir: Path | None = None,
) -> dict[str, Any]:
    """Run M25.4, M25.5, and M25.7 checks on facts_path.

    Returns a dictionary with:
      - facts: list of evaluated fact dicts (with effective_status possibly set to 'UNSUPPORTED')
      - qualifying_facts: list of facts with effective_status in ('VERIFIED', 'SINGLE-SOURCE')
      - unsupported_facts: list of facts dropped by M25.7
      - not_retrieved_facts: list of NOT RETRIEVED facts
      - m25_4_violations: list of quote / >25 consecutive word violations
      - m25_5_violations: list of missing source / date / snapshot hash mismatch violations
      - m25_7_violations: list of missing number/year/proper-noun details
      - domain_set: sorted list of distinct registrable domains across qualifying facts
    """
    if base_dir is None:
        base_dir = Path(".")
    snapshot_cache: dict[str, tuple[str, str, set[str], str]] = {}

    def get_snapshot(rel_path: str) -> tuple[str, str, set[str], str] | None:
        if rel_path in snapshot_cache:
            return snapshot_cache[rel_path]
        full = base_dir / rel_path
        if not full.is_file():
            return None
        text = full.read_text(encoding="utf-8", errors="replace")
        digest = sha256_file(full)
        wset = set(normalize_words(text))
        low = text.lower()
        snapshot_cache[rel_path] = (text, digest, wset, low)
        return snapshot_cache[rel_path]

    facts_out: list[dict[str, Any]] = []
    qualifying: list[dict[str, Any]] = []
    unsupported: list[dict[str, Any]] = []
    not_retrieved: list[dict[str, Any]] = []
    m25_4_violations: list[dict[str, Any]] = []
    m25_5_violations: list[dict[str, Any]] = []
    m25_7_violations: list[dict[str, Any]] = []
    domains: set[str] = set()

    with facts_path.open("r", encoding="utf-8") as f:
        for line_no, raw_line in enumerate(f, 1):
            line = raw_line.strip()
            if not line:
                continue
            rec = json.loads(line)
            fid = rec.get("id", f"LINE-{line_no}")
            status = rec.get("status", "")
            statement = rec.get("statement", "")
            sources = rec.get("sources", [])

            if status == "NOT RETRIEVED":
                rec_copy = dict(rec)
                rec_copy["effective_status"] = "NOT RETRIEVED"
                facts_out.append(rec_copy)
                not_retrieved.append(rec_copy)
                continue

            # M25.4: no quotation marks
            if DOUBLE_QUOTE_RE.search(statement):
                m25_4_violations.append({"id": fid, "reason": "quotation_mark_in_statement", "statement": statement})

            # M25.5: every qualifying fact has >=1 source with retrieved date and valid snapshot hash
            valid_snapshots: list[tuple[str, str, set[str], str]] = []
            fact_domains: set[str] = set()
            if not sources:
                m25_5_violations.append({"id": fid, "reason": "no_sources"})
            for src in sources:
                ret = src.get("retrieved", "")
                shash = src.get("snapshot_sha256", "")
                sfile = src.get("snapshot_file", "")
                dom = src.get("domain", "").strip().lower()
                if not ret:
                    m25_5_violations.append({"id": fid, "reason": "missing_retrieved_date", "source": src.get("url", "")})
                if not shash or not re.fullmatch(r"[0-9a-f]{64}", shash):
                    m25_5_violations.append({"id": fid, "reason": "invalid_snapshot_sha256", "source": src.get("url", "")})
                if not sfile:
                    m25_5_violations.append({"id": fid, "reason": "missing_snapshot_file", "source": src.get("url", "")})
                    continue
                snap = get_snapshot(sfile)
                if snap is None:
                    m25_5_violations.append({"id": fid, "reason": "snapshot_file_not_found", "snapshot_file": sfile})
                    continue
                snap_text, actual_hash, wset, low = snap
                if shash and actual_hash != shash:
                    m25_5_violations.append({
                        "id": fid,
                        "reason": "snapshot_sha256_mismatch",
                        "snapshot_file": sfile,
                        "expected": shash,
                        "actual": actual_hash,
                    })
                    continue
                valid_snapshots.append(snap)
                if dom:
                    fact_domains.add(dom)
                # M25.4: <= 25 consecutive words
                overlap = max_consecutive_word_overlap(statement, snap_text)
                if overlap > 25:
                    m25_4_violations.append({
                        "id": fid,
                        "reason": "exceeds_25_consecutive_words",
                        "overlap": overlap,
                        "snapshot_file": sfile,
                    })

            # Verify independent_sources vs distinct registrable domains
            actual_indep = len(fact_domains)
            if status == "VERIFIED" and actual_indep < 2:
                m25_5_violations.append({
                    "id": fid,
                    "reason": "verified_with_fewer_than_2_domains",
                    "domains": sorted(fact_domains),
                })

            # M25.7: every number, year, and proper noun in statement appears in >=1 cited verbatim snapshot
            nums, proper = extract_numbers_and_proper_nouns(statement)
            missing_tokens: list[str] = []
            if not valid_snapshots:
                missing_tokens = nums + proper if (nums or proper) else ["<no_valid_snapshot>"]
            else:
                for tok in nums + proper:
                    if not any(
                        token_in_snapshot(tok, stext, wset, low)
                        for (stext, _h, wset, low) in valid_snapshots
                    ):
                        missing_tokens.append(tok)

            rec_copy = dict(rec)
            rec_copy["verified_domain_count"] = actual_indep
            if missing_tokens:
                rec_copy["effective_status"] = "UNSUPPORTED"
                rec_copy["missing_tokens"] = missing_tokens
                m25_7_violations.append({
                    "id": fid,
                    "subject": rec.get("subject"),
                    "category": rec.get("category"),
                    "statement": statement,
                    "missing_tokens": missing_tokens,
                })
                unsupported.append(rec_copy)
            else:
                rec_copy["effective_status"] = status
                qualifying.append(rec_copy)
                domains.update(fact_domains)
            facts_out.append(rec_copy)

    return {
        "total_records": len(facts_out),
        "qualifying_count": len(qualifying),
        "unsupported_count": len(unsupported),
        "not_retrieved_count": len(not_retrieved),
        "distinct_domains": sorted(domains),
        "m25_4_violations": m25_4_violations,
        "m25_5_violations": m25_5_violations,
        "m25_7_violations": m25_7_violations,
        "facts": facts_out,
        "qualifying_facts": qualifying,
        "unsupported_facts": unsupported,
        "not_retrieved_facts": not_retrieved,
    }


def main() -> int:
    facts_path = Path("facts/facts.jsonl")
    anchors_path = Path("facts/anchors.json")
    out_path = Path("results/support_report.json")
    if len(sys.argv) > 1:
        facts_path = Path(sys.argv[1])

    res = load_and_check_facts(facts_path, base_dir=Path("."))
    anchor_violations = check_anchors_no_full_dates(anchors_path) if anchors_path.is_file() else []

    summary = {
        "facts_path": str(facts_path),
        "total_records": res["total_records"],
        "qualifying_count": res["qualifying_count"],
        "unsupported_count": res["unsupported_count"],
        "not_retrieved_count": res["not_retrieved_count"],
        "distinct_domains": res["distinct_domains"],
        "m7_anchor_date_violations": anchor_violations,
        "m25_4_violations": res["m25_4_violations"],
        "m25_5_violations": res["m25_5_violations"],
        "m25_7_violations": res["m25_7_violations"],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(
        f"Support check: total={res['total_records']} qualifying={res['qualifying_count']} "
        f"unsupported={res['unsupported_count']} not_retrieved={res['not_retrieved_count']} "
        f"domains={len(res['distinct_domains'])} "
        f"m7_viol={len(anchor_violations)} m25_4_viol={len(res['m25_4_violations'])} "
        f"m25_5_viol={len(res['m25_5_violations'])} m25_7_viol={len(res['m25_7_violations'])}"
    )
    if res["m25_4_violations"]:
        print("M25.4 violations (first 5):", res["m25_4_violations"][:5])
    if res["m25_5_violations"]:
        print("M25.5 violations (first 5):", res["m25_5_violations"][:5])
    if res["m25_7_violations"]:
        print("M25.7 violations (first 15):")
        for v in res["m25_7_violations"][:15]:
            print(" ", v["id"], v["missing_tokens"], "->", v["statement"])
    if anchor_violations:
        print("M7 anchor date violations:", anchor_violations)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
