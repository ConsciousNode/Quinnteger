#!/usr/bin/env python3
"""QUINNTEGER v3 — Mechanical fact-support, coverage, anchor-token, scope, and provenance checks.

Implements:
  - M5b: Mechanical SPECIFIC / SHARED scope tagging (computed at runtime, never read from input)
  - M7:  Zero full dates anywhere in facts/anchors.json
  - M25.4: Zero quotations and <= 25 consecutive words of any snapshot
  - M25.5: Retrieval date, valid snapshot SHA-256, distinct registrable domains
  - M25.7: Every number, year, and proper noun in statement appears in >= 1 cited verbatim snapshot
  - M25.8: >= 60% of statement content words occur as substrings of lower-cased cited snapshots
  - M25.9: Statement contains >= 1 digit or >= 1 capitalized word not part of a name in config/mask.json

Standard library only. Relative paths only.
"""

from __future__ import annotations

import hashlib
import json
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
CAP_WORD_RE = re.compile(r"\b[A-Z][A-Za-z0-9'-]*\b")
CONTENT_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9'\u2019\-]*")

# Exact M25.8 stoplist from SPEC-QUINNTEGER-v3.md
M25_8_STOPLIST = frozenset(
    "the a an of in on at for to and with as by from that was were his he is are who "
    "their it its this these those into over after before during across when while".split()
)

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
    s_words = normalize_words(statement)
    t_words = normalize_words(snapshot_text)
    if not s_words or not t_words:
        return 0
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
    nums = NUMBER_RE.findall(statement)
    proper: list[str] = []
    for tok in PROPER_NOUN_RE.findall(statement):
        cleaned = tok.strip("'-")
        if cleaned and cleaned not in STOP_UPPER:
            proper.append(cleaned)
    return nums, proper


def token_in_snapshot(token: str, snapshot_text: str, snapshot_word_set: set[str], snapshot_lower: str) -> bool:
    t_low = token.lower()
    if t_low in snapshot_word_set:
        return True
    if t_low.endswith("'s") and t_low[:-2] in snapshot_word_set:
        return True
    if t_low.endswith("s'") and t_low[:-1] in snapshot_word_set:
        return True
    if "-" in t_low:
        parts = [p for p in t_low.split("-") if p]
        if parts and all(p in snapshot_word_set for p in parts):
            return True
    if NUMBER_RE.fullmatch(token):
        plain = token.replace(",", "")
        if re.search(rf"(?<!\d){re.escape(token)}(?!\d)", snapshot_text):
            return True
        if re.search(rf"(?<!\d){re.escape(plain)}(?!\d)", snapshot_text):
            return True
        return False
    if re.search(rf"(?<![A-Za-z0-9]){re.escape(t_low)}(?![A-Za-z0-9])", snapshot_lower):
        return True
    return False


def compute_content_word_coverage(statement: str, combined_snapshot_lower: str) -> tuple[int, int, float]:
    """M25.8: Content words (len > 2, not in stoplist) occurring as substrings of lower-cased snapshots."""
    tokens = [
        t for t in CONTENT_TOKEN_RE.findall(statement.lower())
        if len(t) > 2 and t not in M25_8_STOPLIST
    ]
    if not tokens:
        return 0, 0, 0.0
    matched = sum(1 for t in tokens if t in combined_snapshot_lower)
    return matched, len(tokens), matched / len(tokens)


def build_mask_word_set(mask_cfg: dict[str, Any]) -> set[str]:
    """Collect all word tokens appearing inside names in config/mask.json (for M25.9)."""
    words: set[str] = set()
    for key in ("subject_tokens", "colleague_tokens"):
        for phrase in mask_cfg.get(key, []):
            for w in re.findall(r"[A-Za-z0-9]+", phrase):
                words.add(w.lower())
    return words


def has_anchor_token(statement: str, mask_words_lower: set[str]) -> bool:
    """M25.9: Statement contains >= 1 digit OR >= 1 capitalized word not part of a name in config/mask.json."""
    if re.search(r"\d", statement):
        return True
    for tok in CAP_WORD_RE.findall(statement):
        cleaned = tok.strip("'-")
        if cleaned.endswith("'s"):
            cleaned = cleaned[:-2]
        elif cleaned.endswith("s'"):
            cleaned = cleaned[:-1]
        if cleaned and cleaned.lower() not in mask_words_lower:
            return True
    return False


def mask_subject_names(statement: str, mask_cfg: dict[str, Any]) -> str:
    """M5b: Replace every subject's name, legal name, and nickname with [SUBJECT]."""
    out = statement
    subj_terms = sorted(mask_cfg.get("subject_tokens", []), key=len, reverse=True)
    for term in subj_terms:
        if term.upper() == "Q":
            pat = re.compile(r"(?<![A-Za-z0-9\[])Q(?![A-Za-z0-9*\]-])")
        else:
            pat = re.compile(rf"(?<![A-Za-z0-9]){re.escape(term)}(?![A-Za-z0-9])", re.IGNORECASE)
        out = pat.sub("[SUBJECT]", out)
    return re.sub(r"\s+", " ", out).strip()


def assign_mechanical_scopes(
    qualifying_facts: list[dict[str, Any]],
    mask_cfg: dict[str, Any],
) -> list[dict[str, Any]]:
    """M5b: Mechanically tag every qualifying fact SPECIFIC or SHARED (never reads hand-typed scope)."""
    masked_to_subjects: dict[str, set[str]] = {}
    masked_cache: dict[str, str] = {}
    for f in qualifying_facts:
        ms = mask_subject_names(f.get("statement", ""), mask_cfg)
        masked_cache[f["id"]] = ms
        masked_to_subjects.setdefault(ms, set()).add(f["subject"])

    out: list[dict[str, Any]] = []
    for f in qualifying_facts:
        fc = dict(f)
        ms = masked_cache[f["id"]]
        fc["masked_statement"] = ms
        # Strictly overwrite any pre-existing/hand-typed scope field
        fc["scope"] = "SHARED" if len(masked_to_subjects[ms]) > 1 else "SPECIFIC"
        out.append(fc)
    return out


def check_anchors_no_full_dates(anchors_path: Path) -> list[dict[str, Any]]:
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
    mask_path: Path | None = None,
) -> dict[str, Any]:
    """Run M25.4, M25.5, M25.7, M25.8, M25.9, and M5b mechanical checks."""
    if base_dir is None:
        base_dir = Path(".")
    if mask_path is None:
        mask_path = base_dir / "config/mask.json"
    mask_cfg = json.loads(mask_path.read_text(encoding="utf-8")) if mask_path.is_file() else {
        "subject_tokens": [], "colleague_tokens": []
    }
    mask_words_lower = build_mask_word_set(mask_cfg)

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
    qualifying_raw: list[dict[str, Any]] = []
    unsupported: list[dict[str, Any]] = []
    generic_dropped: list[dict[str, Any]] = []
    not_retrieved: list[dict[str, Any]] = []
    m25_4_violations: list[dict[str, Any]] = []
    m25_5_violations: list[dict[str, Any]] = []
    m25_7_violations: list[dict[str, Any]] = []
    m25_8_violations: list[dict[str, Any]] = []
    m25_9_violations: list[dict[str, Any]] = []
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

            # M25.5: retrieval date + snapshot hash + distinct domains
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
                        "id": fid, "reason": "snapshot_sha256_mismatch",
                        "snapshot_file": sfile, "expected": shash, "actual": actual_hash,
                    })
                    continue
                valid_snapshots.append(snap)
                if dom:
                    fact_domains.add(dom)
                overlap = max_consecutive_word_overlap(statement, snap_text)
                if overlap > 25:
                    m25_4_violations.append({
                        "id": fid, "reason": "exceeds_25_consecutive_words",
                        "overlap": overlap, "snapshot_file": sfile,
                    })

            actual_indep = len(fact_domains)
            if status == "VERIFIED" and actual_indep < 2:
                m25_5_violations.append({
                    "id": fid, "reason": "verified_with_fewer_than_2_domains",
                    "domains": sorted(fact_domains),
                })

            # M25.7: every number, year, and proper noun in >=1 cited verbatim snapshot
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

            # M25.8: >= 60% content-word substring coverage in lower-cased cited snapshots
            combined_low = "\n".join(low for (_t, _h, _w, low) in valid_snapshots)
            cov_matched, cov_total, cov_ratio = compute_content_word_coverage(statement, combined_low)
            cov_ok = cov_total > 0 and (cov_matched * 5 >= cov_total * 3)

            # M25.9: anchor token (digit or capitalized word not in mask.json)
            anchor_ok = has_anchor_token(statement, mask_words_lower)

            rec_copy = dict(rec)
            rec_copy["verified_domain_count"] = actual_indep
            rec_copy["coverage_score"] = round(cov_ratio, 4)
            rec_copy["coverage_fraction"] = f"{cov_matched}/{cov_total}"

            if not anchor_ok:
                rec_copy["effective_status"] = "GENERIC"
                m25_9_violations.append({
                    "id": fid, "subject": rec.get("subject"), "category": rec.get("category"),
                    "statement": statement, "reason": "no_digit_or_non_mask_capitalized_word",
                })
                generic_dropped.append(rec_copy)
            elif missing_tokens or not cov_ok:
                rec_copy["effective_status"] = "UNSUPPORTED"
                if missing_tokens:
                    rec_copy["missing_tokens"] = missing_tokens
                    m25_7_violations.append({
                        "id": fid, "subject": rec.get("subject"), "category": rec.get("category"),
                        "statement": statement, "missing_tokens": missing_tokens,
                    })
                if not cov_ok:
                    m25_8_violations.append({
                        "id": fid, "subject": rec.get("subject"), "category": rec.get("category"),
                        "statement": statement, "coverage": round(cov_ratio, 4),
                        "fraction": f"{cov_matched}/{cov_total}",
                    })
                unsupported.append(rec_copy)
            else:
                rec_copy["effective_status"] = status
                qualifying_raw.append(rec_copy)
                domains.update(fact_domains)
            facts_out.append(rec_copy)

    # M5b: mechanically compute SPECIFIC vs SHARED on qualifying facts
    qualifying_scoped = assign_mechanical_scopes(qualifying_raw, mask_cfg)
    scope_by_id = {f["id"]: f["scope"] for f in qualifying_scoped}
    for rec in facts_out:
        if rec["id"] in scope_by_id:
            rec["scope"] = scope_by_id[rec["id"]]

    return {
        "total_records": len(facts_out),
        "qualifying_count": len(qualifying_scoped),
        "specific_count": sum(1 for f in qualifying_scoped if f["scope"] == "SPECIFIC"),
        "shared_count": sum(1 for f in qualifying_scoped if f["scope"] == "SHARED"),
        "unsupported_count": len(unsupported),
        "generic_count": len(generic_dropped),
        "not_retrieved_count": len(not_retrieved),
        "distinct_domains": sorted(domains),
        "m25_4_violations": m25_4_violations,
        "m25_5_violations": m25_5_violations,
        "m25_7_violations": m25_7_violations,
        "m25_8_violations": m25_8_violations,
        "m25_9_violations": m25_9_violations,
        "facts": facts_out,
        "qualifying_facts": qualifying_scoped,
        "unsupported_facts": unsupported,
        "generic_facts": generic_dropped,
        "not_retrieved_facts": not_retrieved,
    }


def main() -> int:
    facts_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("facts/facts.jsonl")
    anchors_path = Path("facts/anchors.json")
    out_path = Path("results/support_report.json")

    res = load_and_check_facts(facts_path, base_dir=Path("."))
    anchor_violations = check_anchors_no_full_dates(anchors_path) if anchors_path.is_file() else []

    summary = {
        "facts_path": str(facts_path),
        "total_records": res["total_records"],
        "qualifying_count": res["qualifying_count"],
        "specific_count": res["specific_count"],
        "shared_count": res["shared_count"],
        "unsupported_count": res["unsupported_count"],
        "generic_count": res["generic_count"],
        "not_retrieved_count": res["not_retrieved_count"],
        "distinct_domains": res["distinct_domains"],
        "m7_anchor_date_violations": anchor_violations,
        "m25_4_violations": res["m25_4_violations"],
        "m25_5_violations": res["m25_5_violations"],
        "m25_7_violations": res["m25_7_violations"],
        "m25_8_violations": res["m25_8_violations"],
        "m25_9_violations": res["m25_9_violations"],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(
        f"Support check v3: total={res['total_records']} qualifying={res['qualifying_count']} "
        f"(SPECIFIC={res['specific_count']}, SHARED={res['shared_count']}) "
        f"unsupported={res['unsupported_count']} generic={res['generic_count']} "
        f"not_retrieved={res['not_retrieved_count']} domains={len(res['distinct_domains'])} "
        f"m7={len(anchor_violations)} m25.4={len(res['m25_4_violations'])} "
        f"m25.5={len(res['m25_5_violations'])} m25.7={len(res['m25_7_violations'])} "
        f"m25.8={len(res['m25_8_violations'])} m25.9={len(res['m25_9_violations'])}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
