"""Mechanical support, coverage, scope, anchor-token, and duplicate checks (M5, M5b, M5c, M25.4-M25.10)."""

from __future__ import annotations

import hashlib
import json
import pathlib
import re
from typing import Any

STOPLIST = frozenset(
    "the a an of in on at for to and with as by from that was were his he is are "
    "who their it its this these those into over after before during across when while".split()
)

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9'\u2019\-]*")
NUMBER_RE = re.compile(r"\b\d+\b")
CAP_WORD_RE = re.compile(r"\b[A-Z][A-Za-z0-9'\u2019\-]*\b")


def registrable_domain(domain: str) -> str:
    """Normalize a domain to its registrable domain (eTLD+1 approximation for standard TLDs)."""
    d = domain.strip().lower().rstrip(".")
    if d.startswith("www."):
        d = d[4:]
    parts = d.split(".")
    if len(parts) <= 2:
        return d
    # Handle common two-part public suffixes
    if parts[-1] in {"uk", "au", "nz", "jp", "za"} and parts[-2] in {"co", "org", "gov", "ac", "edu"}:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:])


def content_words(text: str) -> list[str]:
    """M25.8 tokenization: lower-case tokens > 2 chars OR all digits, excluding stoplist."""
    tokens = TOKEN_RE.findall(text.lower())
    out = []
    for tok in tokens:
        if tok in STOPLIST:
            continue
        if len(tok) > 2 or tok.isdigit():
            out.append(tok)
    return out


def extract_numbers(text: str) -> list[str]:
    """Extract all whole-number digit tokens."""
    return NUMBER_RE.findall(text)


def has_whole_number(num: str, snapshot_text: str) -> bool:
    """Check whether `num` appears as a whole numeric token in `snapshot_text`."""
    return re.search(rf"(?<![0-9]){re.escape(num)}(?![0-9])", snapshot_text) is not None


def snapshot_coverage(statement: str, snapshot_text: str) -> float:
    """Fraction of M25.8 content words in `statement` occurring as substrings of lower-cased snapshot."""
    words = content_words(statement)
    if not words:
        return 0.0
    snap_lower = snapshot_text.lower()
    hits = sum(1 for w in words if w in snap_lower)
    return hits / len(words)


def source_carries_statement(statement: str, snapshot_text: str, is_summary: bool = False) -> tuple[bool, float, list[str]]:
    """M5 v4 single-source check: >= 60% M25.8 coverage AND every number present as whole token, not SUMMARY."""
    if is_summary or not snapshot_text.strip():
        return False, 0.0, extract_numbers(statement)
    cov = snapshot_coverage(statement, snapshot_text)
    missing_nums = [n for n in extract_numbers(statement) if not has_whole_number(n, snapshot_text)]
    ok = (cov >= 0.60) and (len(missing_nums) == 0)
    return ok, cov, missing_nums


def load_mask(mask_path: pathlib.Path) -> dict[str, Any]:
    return json.loads(mask_path.read_text(encoding="utf-8"))


def all_subject_names(mask_cfg: dict[str, Any]) -> list[str]:
    names: list[str] = []
    for vals in mask_cfg.get("subjects", {}).values():
        names.extend(vals)
    # Longest first so multi-word names match before single tokens
    return sorted(set(names), key=len, reverse=True)


def all_mask_tokens(mask_cfg: dict[str, Any]) -> set[str]:
    tokens: set[str] = set()
    for vals in mask_cfg.get("subjects", {}).values():
        for name in vals:
            for w in re.findall(r"[A-Za-z0-9'\u2019\-]+", name):
                tokens.add(w.lower())
    for name in mask_cfg.get("colleagues", []):
        for w in re.findall(r"[A-Za-z0-9'\u2019\-]+", name):
            tokens.add(w.lower())
    return tokens


def mask_subject_names(statement: str, mask_cfg: dict[str, Any]) -> str:
    """M5b: Replace every subject's name, legal name, and nickname with [SUBJECT]."""
    out = statement
    for name in all_subject_names(mask_cfg):
        pattern = re.compile(rf"(?<!\w){re.escape(name)}(?!\w)", re.IGNORECASE)
        out = pattern.sub("[SUBJECT]", out)
    # Collapse repeated whitespace
    return " ".join(out.split())


def mask_all_names(text: str, mask_cfg: dict[str, Any]) -> str:
    """M22: Replace subject names with [SUBJECT] and colleague names with [NAME]."""
    out = mask_subject_names(text, mask_cfg)
    colleagues = sorted(set(mask_cfg.get("colleagues", [])), key=len, reverse=True)
    for name in colleagues:
        pattern = re.compile(rf"(?<!\w){re.escape(name)}(?!\w)", re.IGNORECASE)
        out = pattern.sub("[NAME]", out)
    return out


def has_anchor_token(statement: str, mask_cfg: dict[str, Any]) -> bool:
    """M25.9: Statement must contain at least one digit or a capitalized word not in mask.json."""
    if re.search(r"\d", statement):
        return True
    mask_toks = all_mask_tokens(mask_cfg)
    for m in CAP_WORD_RE.finditer(statement):
        word = m.group(0)
        # Skip sentence-initial capitalized common word if at index 0 unless it's clearly a proper noun
        if m.start() == 0 and word.lower() in {
            "appeared", "worked", "starred", "served", "hosted", "co-hosted", "performed",
            "toured", "wrote", "published", "produced", "directed", "won", "earned", "received",
            "joined", "founded", "co-founded", "attended", "graduated", "studied", "played",
            "created", "voiced", "released", "returned", "competed", "named", "credited",
        }:
            continue
        if word.lower() not in mask_toks:
            return True
    return False


def max_consecutive_overlap(statement: str, snapshot_text: str) -> int:
    """M25.4: Maximum consecutive word overlap between statement and snapshot."""
    s_words = re.findall(r"[a-z0-9]+", statement.lower())
    t_words = re.findall(r"[a-z0-9]+", snapshot_text.lower())
    if not s_words or not t_words:
        return 0
    # Build index of positions in t_words
    pos: dict[str, list[int]] = {}
    for idx, w in enumerate(t_words):
        pos.setdefault(w, []).append(idx)
    best = 0
    for i, w in enumerate(s_words):
        for j in pos.get(w, ()):
            k = 0
            while i + k < len(s_words) and j + k < len(t_words) and s_words[i + k] == t_words[j + k]:
                k += 1
            if k > best:
                best = k
    return best


def is_duplicate_pair(stmt_a: str, stmt_b: str, mask_cfg: dict[str, Any]) -> tuple[bool, float]:
    """M5c / M25.10: Within one subject, after masking names, >= 90% content-word containment of shorter in other,
    EXCEPT facts that differ in a number are NOT duplicates."""
    ma = mask_subject_names(stmt_a, mask_cfg)
    mb = mask_subject_names(stmt_b, mask_cfg)
    nums_a = set(extract_numbers(ma))
    nums_b = set(extract_numbers(mb))
    if nums_a != nums_b:
        return False, 0.0
    wa = set(content_words(ma))
    wb = set(content_words(mb))
    if not wa or not wb:
        return False, 0.0
    shorter = wa if len(wa) <= len(wb) else wb
    longer = wb if len(wa) <= len(wb) else wa
    ratio = len(shorter & longer) / len(shorter)
    return (ratio >= 0.90), ratio


def load_snapshots_by_hash(snapshots_dir: pathlib.Path) -> dict[str, tuple[str, str]]:
    """Return {sha256: (relative_name, text)} for all .txt files in snapshots_dir."""
    out: dict[str, tuple[str, str]] = {}
    if not snapshots_dir.exists():
        return out
    for p in sorted(snapshots_dir.glob("*.txt")):
        raw = p.read_bytes()
        h = hashlib.sha256(raw).hexdigest()
        out[h] = (p.name, raw.decode("utf-8", errors="replace"))
    return out


def validate_facts(
    facts: list[dict[str, Any]],
    snapshots_dir: pathlib.Path,
    mask_cfg: dict[str, Any],
) -> dict[str, Any]:
    """Run all M5, M5b, M5c, M25.4, M25.5, M25.7, M25.8, M25.9, M25.10 checks on a fact list.

    Returns a dictionary with:
      - evaluated: list of fact dicts augmented with computed_status, scope, coverage, flags, drop_reason
      - qualifying: list of qualifying facts (computed_status in {VERIFIED, SINGLE-SOURCE})
      - dropped: list of dropped records with reason (UNSUPPORTED, GENERIC, DUPLICATE, NOT RETRIEVED, QUOTATION)
      - duplicate_pairs: list of {subject, kept_id, dropped_id, overlap}
      - demotions: list of {id, claimed_status, computed_status, reason}
      - summary_based: list of fact ids resting only on SUMMARY snapshots
    """
    snaps = load_snapshots_by_hash(snapshots_dir)
    evaluated: list[dict[str, Any]] = []
    demotions: list[dict[str, Any]] = []
    summary_based: list[str] = []
    dropped: list[dict[str, Any]] = []

    for raw_fact in facts:
        f = dict(raw_fact)
        fid = f["id"]
        stmt = f["statement"]
        claimed_status = f.get("status", "SINGLE-SOURCE")
        sources = f.get("sources", [])
        flags: list[str] = []

        # M25.5: NOT RETRIEVED handling
        if claimed_status == "NOT RETRIEVED" or not sources:
            f["computed_status"] = "NOT RETRIEVED"
            f["coverage"] = 0.0
            f["flags"] = ["NOT_RETRIEVED"]
            f["drop_reason"] = "NOT RETRIEVED"
            evaluated.append(f)
            dropped.append({"id": fid, "subject": f["subject"], "reason": "NOT RETRIEVED"})
            continue

        # Gather cited snapshots
        retrieved_snaps: list[tuple[dict[str, Any], str, bool]] = []
        missing_snapshot = False
        for s in sources:
            sha = s.get("snapshot_sha256", "")
            ret = s.get("retrieved", "")
            if not ret or not sha or sha not in snaps:
                missing_snapshot = True
                continue
            fname, txt = snaps[sha]
            is_sum = bool(s.get("summary", False)) or s.get("snapshot_type") == "SUMMARY"
            retrieved_snaps.append((s, txt, is_sum))

        if not retrieved_snaps:
            f["computed_status"] = "NOT RETRIEVED" if claimed_status == "NOT RETRIEVED" else "UNSUPPORTED"
            f["coverage"] = 0.0
            f["flags"] = ["MISSING_SNAPSHOT"]
            f["drop_reason"] = f["computed_status"]
            evaluated.append(f)
            dropped.append({"id": fid, "subject": f["subject"], "reason": f["drop_reason"]})
            continue

        # M25.4: Check for >25 consecutive words
        max_olap = max(max_consecutive_overlap(stmt, txt) for _, txt, _ in retrieved_snaps)
        if max_olap > 25:
            f["computed_status"] = "UNSUPPORTED"
            f["coverage"] = 0.0
            f["flags"] = [f"CONSECUTIVE_OVERLAP_{max_olap}"]
            f["drop_reason"] = f"OVERLAP>{25}"
            evaluated.append(f)
            dropped.append({"id": fid, "subject": f["subject"], "reason": f["drop_reason"]})
            continue

        # M25.9: Anchor token check
        if not has_anchor_token(stmt, mask_cfg):
            f["computed_status"] = "GENERIC"
            f["coverage"] = 0.0
            f["flags"] = ["GENERIC"]
            f["drop_reason"] = "GENERIC"
            evaluated.append(f)
            dropped.append({"id": fid, "subject": f["subject"], "reason": "GENERIC"})
            continue

        # Combined snapshot text for M25.7 & M25.8
        combined_text = "\n".join(txt for _, txt, _ in retrieved_snaps)
        comb_cov = snapshot_coverage(stmt, combined_text)
        comb_missing_nums = [n for n in extract_numbers(stmt) if not has_whole_number(n, combined_text)]

        # M25.7: Check proper nouns (capitalized words not in mask and not sentence-initial verb)
        mask_toks = all_mask_tokens(mask_cfg)
        comb_lower = combined_text.lower()
        missing_proper: list[str] = []
        for m in CAP_WORD_RE.finditer(stmt):
            w = m.group(0)
            if m.start() == 0:
                continue
            if w.lower() in STOPLIST:
                continue
            if w.lower() not in comb_lower:
                missing_proper.append(w)

        if comb_cov < 0.60 or comb_missing_nums or missing_proper:
            f["computed_status"] = "UNSUPPORTED"
            f["coverage"] = round(comb_cov, 4)
            reason_parts = []
            if comb_cov < 0.60:
                reason_parts.append(f"coverage={comb_cov:.2f}<0.60")
            if comb_missing_nums:
                reason_parts.append(f"missing_nums={comb_missing_nums}")
            if missing_proper:
                reason_parts.append(f"missing_proper={missing_proper}")
            f["flags"] = ["UNSUPPORTED"]
            f["drop_reason"] = "; ".join(reason_parts)
            evaluated.append(f)
            dropped.append({"id": fid, "subject": f["subject"], "reason": f"UNSUPPORTED ({f['drop_reason']})"})
            continue

        # M5 v4: Per-source carrying check for VERIFIED
        carrying_domains: set[str] = set()
        all_summary = all(is_sum for _, _, is_sum in retrieved_snaps)
        for s, txt, is_sum in retrieved_snaps:
            ok, _, _ = source_carries_statement(stmt, txt, is_summary=is_sum)
            if ok:
                carrying_domains.add(registrable_domain(s.get("domain", "")))

        if all_summary:
            flags.append("[SUMMARY-BASED]")
            summary_based.append(fid)

        if len(carrying_domains) >= 2 and not all_summary:
            comp_status = "VERIFIED"
        else:
            comp_status = "SINGLE-SOURCE"
            if claimed_status == "VERIFIED":
                demotions.append({
                    "id": fid,
                    "claimed_status": claimed_status,
                    "computed_status": comp_status,
                    "reason": f"only {len(carrying_domains)} registrable domain(s) individually carry statement",
                })

        f["computed_status"] = comp_status
        f["carrying_domains"] = sorted(carrying_domains)
        f["coverage"] = round(comb_cov, 4)
        f["flags"] = flags
        f["drop_reason"] = None
        evaluated.append(f)

    # M5c / M25.10: Duplicate check within each subject (ordered by ascending id)
    duplicate_pairs: list[dict[str, Any]] = []
    by_subject: dict[str, list[dict[str, Any]]] = {}
    for f in evaluated:
        if f["computed_status"] in {"VERIFIED", "SINGLE-SOURCE"}:
            by_subject.setdefault(f["subject"], []).append(f)

    for subj, sfacts in by_subject.items():
        sfacts.sort(key=lambda x: x["id"])
        kept: list[dict[str, Any]] = []
        for cand in sfacts:
            dup_of = None
            dup_ratio = 0.0
            for prev in kept:
                is_dup, ratio = is_duplicate_pair(prev["statement"], cand["statement"], mask_cfg)
                if is_dup:
                    dup_of = prev["id"]
                    dup_ratio = ratio
                    break
            if dup_of is not None:
                cand["computed_status"] = "DUPLICATE"
                cand["flags"] = list(cand.get("flags", [])) + ["DUPLICATE"]
                cand["drop_reason"] = f"DUPLICATE of {dup_of} (overlap={dup_ratio:.2f})"
                duplicate_pairs.append({
                    "subject": subj,
                    "kept_id": dup_of,
                    "dropped_id": cand["id"],
                    "overlap": round(dup_ratio, 4),
                })
                dropped.append({"id": cand["id"], "subject": subj, "reason": cand["drop_reason"]})
            else:
                kept.append(cand)

    # M5b: Scope (SPECIFIC vs SHARED) computed mechanically across qualifying facts
    qualifying = [f for f in evaluated if f["computed_status"] in {"VERIFIED", "SINGLE-SOURCE"}]
    masked_to_subjects: dict[str, set[str]] = {}
    for f in qualifying:
        m = mask_subject_names(f["statement"], mask_cfg).lower()
        f["_masked"] = m
        masked_to_subjects.setdefault(m, set()).add(f["subject"])

    for f in evaluated:
        if f["computed_status"] in {"VERIFIED", "SINGLE-SOURCE"}:
            m = f["_masked"]
            f["scope"] = "SHARED" if len(masked_to_subjects[m]) > 1 else "SPECIFIC"
            del f["_masked"]
        else:
            f["scope"] = None

    return {
        "evaluated": evaluated,
        "qualifying": qualifying,
        "dropped": dropped,
        "duplicate_pairs": duplicate_pairs,
        "demotions": demotions,
        "summary_based": summary_based,
    }
