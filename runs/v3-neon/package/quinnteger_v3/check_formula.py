#!/usr/bin/env python3
"""QUINNTEGER v3 — Independent Second Implementation (M26).

Recomputes every Q* in ALL THREE ARMS (U, S, E = 3 x 2,304 = 6,912 values)
directly from facts/facts.jsonl, facts/anchors.json, and config/ WITHOUT
importing forge.py or support_check.py or reusing their parsers.
Standard library only. Relative paths only. No floats anywhere in formula.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path


_NUM_PAT = re.compile(r"\b\d+(?:,\d+)*(?:\.\d+)?\b")
_PROP_PAT = re.compile(r"\b[A-Za-z]*[A-Z][A-Za-z0-9'-]*\b")
_CAP_PAT = re.compile(r"\b[A-Z][A-Za-z0-9'-]*\b")
_WORD_PAT = re.compile(r"[A-Za-z0-9]+(?:'[A-Za-z0-9]+)?")
_COV_PAT = re.compile(r"[a-z0-9][a-z0-9'\u2019\-]*")
_STOP = frozenset(
    "the a an of in on at for to and with as by from that was were his he is are who "
    "their it its this these those into over after before during across when while".split()
)


def _mask_words(mask_cfg: dict) -> set[str]:
    out = set()
    for k in ("subject_tokens", "colleague_tokens"):
        for phrase in mask_cfg.get(k, []):
            for w in re.findall(r"[A-Za-z0-9]+", phrase):
                out.add(w.lower())
    return out


def _mask_subj(stmt: str, mask_cfg: dict) -> str:
    s = stmt
    for tok in sorted(mask_cfg.get("subject_tokens", []), key=len, reverse=True):
        if tok.upper() == "Q":
            p = re.compile(r"(?<![A-Za-z0-9\[])Q(?![A-Za-z0-9*\]-])")
        else:
            p = re.compile(rf"(?<![A-Za-z0-9]){re.escape(tok)}(?![A-Za-z0-9])", re.IGNORECASE)
        s = p.sub("[SUBJECT]", s)
    return re.sub(r"\s+", " ", s).strip()


def _independent_qualifies(fact: dict, root: Path, cache: dict, mask_words: set[str]) -> bool:
    if fact.get("status") not in ("VERIFIED", "SINGLE-SOURCE"):
        return False
    sources = fact.get("sources", [])
    if not sources:
        return False

    stmt = fact.get("statement", "")
    # M25.9 anchor token
    has_anchor = bool(re.search(r"\d", stmt))
    if not has_anchor:
        for tok in _CAP_PAT.findall(stmt):
            c = tok.strip("'-")
            if c.endswith("'s"):
                c = c[:-2]
            elif c.endswith("s'"):
                c = c[:-1]
            if c and c.lower() not in mask_words:
                has_anchor = True
                break
    if not has_anchor:
        return False

    valid_texts = []
    for src in sources:
        rel = src.get("snapshot_file", "")
        expected_sha = src.get("snapshot_sha256", "")
        if not rel or not expected_sha:
            continue
        p = root / rel
        if rel not in cache:
            if not p.is_file():
                cache[rel] = None
            else:
                raw = p.read_bytes()
                digest = hashlib.sha256(raw).hexdigest()
                text = raw.decode("utf-8", errors="replace")
                wset = {w.lower() for w in _WORD_PAT.findall(text)}
                cache[rel] = (text, digest, wset, text.lower())
        entry = cache[rel]
        if entry is not None and entry[1] == expected_sha:
            valid_texts.append(entry)

    if not valid_texts:
        return False

    # M25.7 numbers/years/proper nouns
    tokens = _NUM_PAT.findall(stmt) + [
        t.strip("'-") for t in _PROP_PAT.findall(stmt) if t.strip("'-") not in ("", "I")
    ]
    for tok in tokens:
        tl = tok.lower()
        found = False
        for text, _d, wset, low in valid_texts:
            if tl in wset or (tl.endswith("'s") and tl[:-2] in wset) or (tl.endswith("s'") and tl[:-1] in wset):
                found = True
                break
            if "-" in tl and all(part in wset for part in tl.split("-") if part):
                found = True
                break
            if _NUM_PAT.fullmatch(tok):
                plain = tok.replace(",", "")
                if re.search(rf"(?<!\d){re.escape(tok)}(?!\d)", text) or re.search(rf"(?<!\d){re.escape(plain)}(?!\d)", text):
                    found = True
                    break
            elif re.search(rf"(?<![A-Za-z0-9]){re.escape(tl)}(?![A-Za-z0-9])", low):
                found = True
                break
        if not found:
            return False

    # M25.8 >=60% content-word coverage
    combined_low = "\n".join(e[3] for e in valid_texts)
    cwords = [t for t in _COV_PAT.findall(stmt.lower()) if len(t) > 2 and t not in _STOP]
    if not cwords:
        return False
    hits = sum(1 for t in cwords if t in combined_low)
    if hits * 5 < len(cwords) * 3:
        return False
    return True


def _recompute_arm_values(
    qualifying: list[dict],
    arm: str,
    subjects: list[str],
    categories: list[dict],
    targets: list[dict],
    anchors: dict,
    grid: dict,
) -> dict[tuple[str, str, str], dict]:
    if arm == "E":
        quotas = {c["id"]: int(c["quota"]) for c in categories}
        cat_ids = [c["id"] for c in categories]
        by_sc = {(s, c): [] for s in subjects for c in cat_ids}
        for f in qualifying:
            key = (f["subject"], f["category"])
            if key in by_sc:
                by_sc[key].append(f)
        pool = []
        for c in cat_ids:
            k_cap = min(quotas[c], min(len(by_sc[(s, c)]) for s in subjects))
            for s in subjects:
                pool.extend(sorted(by_sc[(s, c)], key=lambda r: r["id"])[:k_cap])
    elif arm == "S":
        pool = [f for f in qualifying if f["_indep_scope"] == "SPECIFIC"]
    else:
        pool = list(qualifying)

    by_subj = {s: [] for s in subjects}
    for f in pool:
        if f["subject"] in by_subj:
            by_subj[f["subject"]].append(f)

    out = {}
    for subj in subjects:
        sfacts = by_subj[subj]
        for t in targets:
            tid = t["id"]
            tyear = int(t["year"])
            for i_code in ("I1", "I2", "I3", "I4"):
                if i_code == "I1":
                    kept = list(sfacts)
                elif i_code == "I2":
                    kept = [
                        f for f in sfacts
                        if f.get("status") == "VERIFIED"
                        and len({s.get("domain", "").strip().lower() for s in f.get("sources", []) if s.get("domain")}) >= 2
                    ]
                elif i_code == "I3":
                    kept = [f for f in sfacts if f["category"] != "c7"]
                elif i_code == "I4":
                    kept = [f for f in sfacts if f["category"] in ("c1", "c2", "c3", "c4", "c5")]
                kept.sort(key=lambda r: r["id"])

                for w_code in ("W1", "W2", "W3"):
                    wmap = grid["weights"][w_code]["values"]
                    pairs = [(f["id"], int(wmap[f["category"]])) for f in kept]
                    n = len(pairs)
                    for c_code in ("C1", "C2", "C3", "C4"):
                        if n == 0:
                            comb = 0
                        elif c_code == "C1":
                            comb = math.prod(k for _, k in pairs)
                        elif c_code == "C2":
                            comb = sum(k for _, k in pairs) * n
                        elif c_code == "C3":
                            top7 = sorted(pairs, key=lambda p: (-p[1], p[0]))[:7]
                            comb = math.prod(k for _, k in top7)
                        elif c_code == "C4":
                            sv = sum(k for _, k in pairs)
                            comb = sv * sv

                        for a_code in ("A1", "A2", "A3", "A4"):
                            ayear = int(anchors["A1"]["year"]) if a_code == "A1" else int(anchors["subjects"][subj][a_code]["year"])
                            y = abs(tyear - ayear)
                            flags = []
                            if n == 0:
                                flags.append("EMPTY-CELL")
                            if y == 0:
                                flags.append("ZERO-Y")
                            q = 0 if (n == 0 or y == 0) else comb * y
                            out[(subj, tid, f"{i_code}.{w_code}.{c_code}.{a_code}")] = {
                                "n": n, "combine": str(comb), "Y": y, "Q_star": str(q), "flags": flags,
                            }
    return out


def verify_multiverse(
    facts_path: Path = Path("facts/facts.jsonl"),
    anchors_path: Path = Path("facts/anchors.json"),
    config_dir: Path = Path("config"),
    multiverse_u_path: Path = Path("results/multiverse.jsonl"),
    multiverse_s_path: Path = Path("results/multiverse_specific.jsonl"),
    multiverse_e_path: Path = Path("results/multiverse_equalized.jsonl"),
    base_dir: Path = Path("."),
) -> dict:
    grid = json.loads((config_dir / "grid.json").read_text(encoding="utf-8"))
    cats = json.loads((config_dir / "categories.json").read_text(encoding="utf-8"))["categories"]
    targets = json.loads((config_dir / "targets.json").read_text(encoding="utf-8"))["targets"]
    mask_cfg = json.loads((config_dir / "mask.json").read_text(encoding="utf-8"))
    anchors = json.loads(anchors_path.read_text(encoding="utf-8"))
    mask_words = _mask_words(mask_cfg)

    cache = {}
    qualifying = []
    with facts_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            s = line.strip()
            if not s:
                continue
            rec = json.loads(s)
            if _independent_qualifies(rec, base_dir, cache, mask_words):
                qualifying.append(rec)

    # Independent M5b scope tagging
    masked_subjs = {}
    for f in qualifying:
        ms = _mask_subj(f["statement"], mask_cfg)
        f["_indep_ms"] = ms
        masked_subjs.setdefault(ms, set()).add(f["subject"])
    for f in qualifying:
        f["_indep_scope"] = "SHARED" if len(masked_subjs[f["_indep_ms"]]) > 1 else "SPECIFIC"

    subjects = list(grid["subjects"])
    report = {"tag": "[SELF-CHECKED]", "arms": {}, "all_passed": True}

    for arm_name, mpath in (("U", multiverse_u_path), ("S", multiverse_s_path), ("E", multiverse_e_path)):
        expected = _recompute_arm_values(qualifying, arm_name, subjects, cats, targets, anchors, grid)
        observed = {}
        with mpath.open("r", encoding="utf-8") as fm:
            for line in fm:
                s = line.strip()
                if s:
                    row = json.loads(s)
                    observed[(row["subject"], row["target"], row["cell"])] = row

        mismatches = []
        for key, exp in expected.items():
            obs = observed.get(key)
            if obs is None:
                mismatches.append({"key": list(key), "reason": "missing_row"})
                continue
            for field in ("n", "combine", "Y", "Q_star", "flags"):
                if obs.get(field) != exp[field]:
                    mismatches.append({"key": list(key), "field": field, "expected": exp[field], "observed": obs.get(field)})
                    break
        for key in sorted(set(observed.keys()) - set(expected.keys())):
            mismatches.append({"key": list(key), "reason": "extra_row"})

        passed = len(mismatches) == 0 and len(observed) == 2304
        if not passed:
            report["all_passed"] = False
        report["arms"][arm_name] = {
            "rows_checked": len(expected),
            "rows_observed": len(observed),
            "mismatches": len(mismatches),
            "sample_mismatches": mismatches[:10],
            "passed": passed,
        }
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="check_formula.py", description="Independent formula checker v3 (M26: U, S, E)")
    parser.add_argument("--facts", default="facts/facts.jsonl")
    parser.add_argument("--anchors", default="facts/anchors.json")
    parser.add_argument("--config-dir", default="config")
    parser.add_argument("--multiverse-u", default="results/multiverse.jsonl")
    parser.add_argument("--multiverse-s", default="results/multiverse_specific.jsonl")
    parser.add_argument("--multiverse-e", default="results/multiverse_equalized.jsonl")
    parser.add_argument("--out", default="results/check_formula_report.json")
    args = parser.parse_args(argv)

    rep = verify_multiverse(
        facts_path=Path(args.facts),
        anchors_path=Path(args.anchors),
        config_dir=Path(args.config_dir),
        multiverse_u_path=Path(args.multiverse_u),
        multiverse_s_path=Path(args.multiverse_s),
        multiverse_e_path=Path(args.multiverse_e),
    )
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")

    print(
        f"check_formula.py v3 {rep['tag']}: "
        f"U={rep['arms']['U']['rows_checked']}({rep['arms']['U']['mismatches']}), "
        f"S={rep['arms']['S']['rows_checked']}({rep['arms']['S']['mismatches']}), "
        f"E={rep['arms']['E']['rows_checked']}({rep['arms']['E']['mismatches']}), "
        f"passed={rep['all_passed']}"
    )
    return 0 if rep["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
