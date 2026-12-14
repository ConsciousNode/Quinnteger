#!/usr/bin/env python3
"""Independent second implementation of QUINNTEGER M10/M11/M26 formula verification.

ZERO imports from forge.py or support_check.py (M26). Reads facts/facts.jsonl,
facts/snapshots/, facts/anchors.json, and config/ directly, recomputes all
3 x 2,304 = 6,912 cells (arms U, S, E), and verifies byte/value agreement
against results/multiverse*.jsonl.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import pathlib
import re
import sys

_STOP = frozenset(
    "the a an of in on at for to and with as by from that was were his he is are "
    "who their it its this these those into over after before during across when while".split()
)
_TOK = re.compile(r"[a-z0-9][a-z0-9'\u2019\-]*")
_NUM = re.compile(r"\b\d+\b")
_CAP = re.compile(r"\b[A-Z][A-Za-z0-9'\u2019\-]*\b")
_SUBJS = ("Quinn", "Vulcano", "Gatto", "Murray")


def _reg_dom(d: str) -> str:
    x = d.strip().lower().rstrip(".")
    if x.startswith("www."):
        x = x[4:]
    p = x.split(".")
    if len(p) <= 2:
        return x
    if p[-1] in {"uk", "au", "nz", "jp", "za"} and p[-2] in {"co", "org", "gov", "ac", "edu"}:
        return ".".join(p[-3:])
    return ".".join(p[-2:])


def _cwords(txt: str) -> list[str]:
    return [t for t in _TOK.findall(txt.lower()) if t not in _STOP and (len(t) > 2 or t.isdigit())]


def _has_num(n: str, hay: str) -> bool:
    return re.search(rf"(?<![0-9]){re.escape(n)}(?![0-9])", hay) is not None


def _carries(stmt: str, snap: str, is_sum: bool) -> bool:
    if is_sum or not snap.strip():
        return False
    ws = _cwords(stmt)
    if not ws:
        return False
    low = snap.lower()
    cov = sum(1 for w in ws if w in low) / len(ws)
    if cov < 0.60:
        return False
    for n in _NUM.findall(stmt):
        if not _has_num(n, snap):
            return False
    return True


def _mask_subj(stmt: str, mask_cfg: dict) -> str:
    names = []
    for arr in mask_cfg.get("subjects", {}).values():
        names.extend(arr)
    out = stmt
    for nm in sorted(set(names), key=len, reverse=True):
        out = re.sub(rf"(?<!\w){re.escape(nm)}(?!\w)", "[SUBJECT]", out, flags=re.IGNORECASE)
    return " ".join(out.split())


def _mask_toks(mask_cfg: dict) -> set[str]:
    toks = set()
    for arr in mask_cfg.get("subjects", {}).values():
        for nm in arr:
            for w in re.findall(r"[A-Za-z0-9'\u2019\-]+", nm):
                toks.add(w.lower())
    for nm in mask_cfg.get("colleagues", []):
        for w in re.findall(r"[A-Za-z0-9'\u2019\-]+", nm):
            toks.add(w.lower())
    return toks


def _has_anchor(stmt: str, mask_cfg: dict) -> bool:
    if re.search(r"\d", stmt):
        return True
    mt = _mask_toks(mask_cfg)
    lead_verbs = {
        "appeared", "worked", "starred", "served", "hosted", "co-hosted", "performed",
        "toured", "wrote", "published", "produced", "directed", "won", "earned", "received",
        "joined", "founded", "co-founded", "attended", "graduated", "studied", "played",
        "created", "voiced", "released", "returned", "competed", "named", "credited",
    }
    for m in _CAP.finditer(stmt):
        w = m.group(0)
        if m.start() == 0 and w.lower() in lead_verbs:
            continue
        if w.lower() not in mt:
            return True
    return False


def _max_overlap(stmt: str, snap: str) -> int:
    sw = re.findall(r"[a-z0-9]+", stmt.lower())
    tw = re.findall(r"[a-z0-9]+", snap.lower())
    if not sw or not tw:
        return 0
    idx = {}
    for j, w in enumerate(tw):
        idx.setdefault(w, []).append(j)
    best = 0
    for i, w in enumerate(sw):
        for j in idx.get(w, ()):
            k = 0
            while i + k < len(sw) and j + k < len(tw) and sw[i + k] == tw[j + k]:
                k += 1
            if k > best:
                best = k
    return best


def _indep_validate(facts_path: pathlib.Path, config_dir: pathlib.Path) -> list[dict]:
    mask_cfg = json.loads((config_dir / "mask.json").read_text(encoding="utf-8"))
    snap_dir = facts_path.parent / "snapshots"
    snaps = {}
    if snap_dir.exists():
        for p in sorted(snap_dir.glob("*.txt")):
            b = p.read_bytes()
            snaps[hashlib.sha256(b).hexdigest()] = b.decode("utf-8", errors="replace")

    raw = [json.loads(l) for l in facts_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    qual = []
    for r in raw:
        stmt = r["statement"]
        if r.get("status") == "NOT RETRIEVED" or not r.get("sources"):
            continue
        loaded = []
        for s in r["sources"]:
            sha = s.get("snapshot_sha256", "")
            if s.get("retrieved") and sha in snaps:
                is_sum = bool(s.get("summary", False)) or s.get("snapshot_type") == "SUMMARY"
                loaded.append((s, snaps[sha], is_sum))
        if not loaded:
            continue
        if '"' in stmt or "\u201c" in stmt or "\u201d" in stmt:
            continue
        if any(_max_overlap(stmt, t) > 25 for _, t, _ in loaded):
            continue
        if not _has_anchor(stmt, mask_cfg):
            continue

        combined = "\n".join(t for _, t, _ in loaded)
        low_comb = combined.lower()
        ws = _cwords(stmt)
        cov = (sum(1 for w in ws if w in low_comb) / len(ws)) if ws else 0.0
        if cov < 0.60:
            continue
        if any(not _has_num(n, combined) for n in _NUM.findall(stmt)):
            continue

        # Proper noun check (M25.7)
        lead_v = {
            "appeared", "worked", "starred", "served", "hosted", "co-hosted", "performed",
            "toured", "wrote", "published", "produced", "directed", "won", "earned", "received",
            "joined", "founded", "co-founded", "attended", "graduated", "studied", "played",
            "created", "voiced", "released", "returned", "competed", "named", "credited",
        }
        prop_ok = True
        for m in _CAP.finditer(stmt):
            w = m.group(0)
            if m.start() == 0 and w.lower() in lead_v:
                continue
            if w.lower() not in low_comb:
                prop_ok = False
                break
        if not prop_ok:
            continue

        # M5 per-source verification
        supp_doms = set()
        for s, txt, is_sum in loaded:
            if _carries(stmt, txt, is_sum):
                supp_doms.add(_reg_dom(s["domain"]))
        non_sum = any(not is_sum for _, _, is_sum in loaded)
        comp_status = "VERIFIED" if (non_sum and len(supp_doms) >= 2) else "SINGLE-SOURCE"

        item = dict(r)
        item["computed_status"] = comp_status
        item["masked"] = _mask_subj(stmt, mask_cfg)
        qual.append(item)

    # M5c deduplication per subject (keep lower id)
    by_s = {}
    for f in qual:
        by_s.setdefault(f["subject"], []).append(f)
    kept_all = []
    for subj, arr in by_s.items():
        arr.sort(key=lambda x: x["id"])
        kept_s = []
        for cand in arr:
            dup = False
            na = set(_NUM.findall(cand["masked"]))
            wa = set(_cwords(cand["masked"]))
            for prev in kept_s:
                nb = set(_NUM.findall(prev["masked"]))
                if na != nb:
                    continue
                wb = set(_cwords(prev["masked"]))
                if not wa or not wb:
                    continue
                sh = wa if len(wa) <= len(wb) else wb
                lg = wb if len(wa) <= len(wb) else wa
                if len(sh & lg) / len(sh) >= 0.90:
                    dup = True
                    break
            if not dup:
                kept_s.append(cand)
        kept_all.extend(kept_s)

    # M5b scope
    masked_to_subjs = {}
    for f in kept_all:
        masked_to_subjs.setdefault(f["masked"].lower(), set()).add(f["subject"])
    for f in kept_all:
        f["scope"] = "SHARED" if len(masked_to_subjs[f["masked"].lower()]) >= 2 else "SPECIFIC"

    return kept_all


def _indep_compute(
    facts_list: list[dict],
    inc: str,
    weights: dict[str, int],
    comb: str,
    target_year: int,
    anchor_year: int,
) -> tuple[int, int, int, int, list[str]]:
    if inc == "I1":
        sel = list(facts_list)
    elif inc == "I2":
        sel = [f for f in facts_list if f["computed_status"] == "VERIFIED"]
    elif inc == "I3":
        sel = [f for f in facts_list if f["category"] != "c7"]
    elif inc == "I4":
        sel = [f for f in facts_list if f["category"] in ("c1", "c2", "c3", "c4", "c5")]
    else:
        raise ValueError(inc)

    pairs = sorted(((f["id"], int(weights[f["category"]])) for f in sel), key=lambda p: p[0])
    n = len(pairs)
    y = abs(target_year - anchor_year)
    flags = []
    if n == 0:
        flags.append("EMPTY-CELL")
    if y == 0:
        flags.append("ZERO-Y")

    if n == 0:
        cval = 0
    elif comb == "C1":
        cval = 1
        for _, k in pairs:
            cval *= k
    elif comb == "C2":
        cval = sum(k for _, k in pairs) * n
    elif comb == "C3":
        top7 = sorted(pairs, key=lambda p: (-p[1], p[0]))[:7]
        cval = 1
        for _, k in top7:
            cval *= k
    elif comb == "C4":
        s = sum(k for _, k in pairs)
        cval = s * s
    else:
        raise ValueError(comb)

    q_star = 0 if (n == 0 or y == 0) else (cval * y)
    return n, cval, y, q_star, flags


def verify_all(base_dir: pathlib.Path) -> dict:
    """Verify all 3 x 2,304 cells independently. Returns summary dict."""
    facts_path = base_dir / "facts" / "facts.jsonl"
    config_dir = base_dir / "config"
    anchors_path = base_dir / "facts" / "anchors.json"
    results_dir = base_dir / "results"

    targets_cfg = json.loads((config_dir / "targets.json").read_text(encoding="utf-8"))
    cats_cfg = json.loads((config_dir / "categories.json").read_text(encoding="utf-8"))
    grid_cfg = json.loads((config_dir / "grid.json").read_text(encoding="utf-8"))
    anchors_cfg = json.loads(anchors_path.read_text(encoding="utf-8"))

    qual = _indep_validate(facts_path, config_dir)

    quotas = {cid: int(c["quota"]) for cid, c in cats_cfg.items()}
    arm_u = {s: sorted([f for f in qual if f["subject"] == s], key=lambda x: x["id"]) for s in _SUBJS}
    arm_s = {s: [f for f in arm_u[s] if f["scope"] == "SPECIFIC"] for s in _SUBJS}

    eq_k = {}
    for cid, q in quotas.items():
        eq_k[cid] = min(min(sum(1 for f in arm_u[s] if f["category"] == cid) for s in _SUBJS), q)
    arm_e = {}
    for s in _SUBJS:
        acc = []
        for cid in sorted(quotas):
            acc.extend([f for f in arm_u[s] if f["category"] == cid][: eq_k[cid]])
        acc.sort(key=lambda x: x["id"])
        arm_e[s] = acc

    tmap = {tid: int(t["year"]) for tid, t in targets_cfg.items()}
    arm_files = [
        ("U", arm_u, results_dir / "multiverse.jsonl"),
        ("S", arm_s, results_dir / "multiverse_specific.jsonl"),
        ("E", arm_e, results_dir / "multiverse_equalized.jsonl"),
    ]

    total_checked = 0
    mismatches = []
    per_arm = {}

    for arm_name, pool, rpath in arm_files:
        if not rpath.exists():
            mismatches.append({"arm": arm_name, "error": f"Missing file: {rpath.name}"})
            per_arm[arm_name] = {"checked": 0, "mismatches": 1}
            continue
        rows = [json.loads(l) for l in rpath.read_text(encoding="utf-8").splitlines() if l.strip()]
        arm_checked = 0
        arm_mis = 0
        expected_count = len(_SUBJS) * len(tmap) * 192
        if len(rows) != expected_count:
            arm_mis += 1
            mismatches.append({"arm": arm_name, "error": f"Row count {len(rows)} != {expected_count}"})
        for row in rows:
            subj = row["subject"]
            targ = row["target"]
            inc, w_id, comb, anc = row["cell"].split(".")
            n, cval, y, q_star, flags = _indep_compute(
                pool[subj],
                inc,
                grid_cfg["weights"][w_id],
                comb,
                tmap[targ],
                int(anchors_cfg["anchors"][subj][anc]["year"]),
            )
            arm_checked += 1
            total_checked += 1
            if (
                int(row["n"]) != n
                or str(row["combine"]) != str(cval)
                or int(row["Y"]) != y
                or str(row["Q_star"]) != str(q_star)
                or list(row["flags"]) != flags
            ):
                arm_mis += 1
                mismatches.append({
                    "arm": arm_name,
                    "subject": subj,
                    "target": targ,
                    "cell": row["cell"],
                    "expected_Q": str(q_star),
                    "observed_Q": str(row["Q_star"]),
                })
        per_arm[arm_name] = {"checked": arm_checked, "mismatches": arm_mis}

    return {
        "status": "PASS" if not mismatches else "FAIL",
        "label": "[SELF-CHECKED]",
        "total_checked": total_checked,
        "mismatch_count": len(mismatches),
        "per_arm": per_arm,
        "mismatches": mismatches[:20],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Independent QUINNTEGER formula checker (M26)")
    parser.add_argument("--base", default=".")
    args = parser.parse_args(argv)
    summary = verify_all(pathlib.Path(args.base))
    print(json.dumps(summary, indent=2))
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
