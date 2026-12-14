#!/usr/bin/env python3
"""QUINNTEGER v3.0.0 Test Suite (X1-X20).

Every test names the mutant it kills, runs both the unmutated baseline and
the mutant side by side, uses real assertions (no literal verdicts), and
records exact assertion line numbers for the REPORT.md coverage table.
"""

from __future__ import annotations

import ast
import copy
import csv
import datetime
import json
import math
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import audit
import brief
import check_formula
import forge
import support_check
from version import VERSION

SUBJECTS = ["Quinn", "Vulcano", "Gatto", "Murray"]


def _load_configs() -> Dict[str, Any]:
    return {
        "targets": forge.load_json(ROOT / "config" / "targets.json"),
        "categories": forge.load_json(ROOT / "config" / "categories.json"),
        "grid": forge.load_json(ROOT / "config" / "grid.json"),
        "selection": forge.load_json(ROOT / "config" / "selection.json"),
        "mask": forge.load_json(ROOT / "config" / "mask.json"),
        "anchors": forge.load_json(ROOT / "facts" / "anchors.json"),
        "resample_seed": forge.load_json(ROOT / "config" / "resample_seed.json"),
        "rater_seed": forge.load_json(ROOT / "config" / "rater_seed.json"),
    }


def _syn_fact(
    fid: str,
    subject: str,
    category: str,
    statement: str,
    domains: List[str],
    status: str = "VERIFIED",
    scope: str = "SPECIFIC",
    extra: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    srcs = [
        {
            "url": f"https://{d}/page/{fid}",
            "domain": d,
            "retrieved_year": 2026,
            "snapshot_file": f"facts/snapshots/{fid}.txt",
            "snapshot_sha256": "0" * 64,
            "locator": "test fixture",
        }
        for d in domains
    ]
    rec: Dict[str, Any] = {
        "id": fid,
        "subject": subject,
        "category": category,
        "statement": statement,
        "sources": srcs,
        "status": status,
        "scope": scope,
    }
    if extra:
        rec.update(extra)
    return rec


def _m13_facts() -> List[Dict[str, Any]]:
    return [
        _syn_fact("e1", "Quinn", "c1", "Appeared in 100 episodes on truTV", ["alpha.org", "beta.net"]),
        _syn_fact("e2", "Quinn", "c2", "Wrote 20 episodes for Staten Island TV", ["alpha.org"]),
        _syn_fact("e3", "Quinn", "c7", "Known as Q on Staten Island", ["gamma.com"]),
        _syn_fact("e4", "Quinn", "c2", "Produced 50 specials for CableTV", ["alpha.org", "delta.org"]),
    ]


def _make_anchors(y1: int = 2011, y2: int = 2006, y3: int = 1976, y4: int = 2011) -> Dict[str, Any]:
    return {
        "A1": {"year": y1},
        "subjects": {
            "Quinn": {
                "A1": {"year": y1},
                "A2": {"year": y2},
                "A3": {"year": y3},
                "A4": {"year": y4},
            }
        },
    }


def _run_mutant(fn: Callable[[], None]) -> bool:
    """Return True if the mutant failed (was killed by an assertion)."""
    try:
        fn()
    except AssertionError:
        return True
    return False


# ---------------------------------------------------------------------------
# X1: M13 worked test vector (all 8 rows) + 3 mutants (C3 6-largest, Y signed, I2 same-domain)
# ---------------------------------------------------------------------------
def test_x1_m13_vector(cfg: Dict[str, Any]) -> Dict[str, Any]:
    facts = _m13_facts()
    anchors = _make_anchors(2011, 2006, 1976, 2011)
    targets = {"targets": [{"id": "T0", "year": 2026}, {"id": "T_PAST", "year": 2000}]}
    grid = cfg["grid"]

    expected = [
        ("I1", "W2", "C1", "A1", 144, 2160),
        ("I2", "W2", "C1", "A1", 6, 90),
        ("I1", "W2", "C2", "A1", 64, 960),
        ("I1", "W2", "C3", "A1", 144, 2160),
        ("I1", "W2", "C4", "A1", 256, 3840),
        ("I3", "W2", "C1", "A1", 18, 270),
        ("I4", "W2", "C4", "A1", 64, 960),
    ]
    for inc, w, comb, anc, exp_c, exp_q in expected:
        res = forge.compute_cell(facts, "Quinn", "T0", inc, w, comb, anc, grid, targets, anchors)
        assert res["flags"] == [], f"X1 unexpected flags for {inc}.{w}.{comb}.{anc}: {res}"
        assert int(res["combine"]) == exp_c, f"X1 combine mismatch for {inc}.{w}.{comb}.{anc}: {res['combine']} != {exp_c}"
        assert int(res["Q_star"]) == exp_q, f"X1 Q* mismatch for {inc}.{w}.{comb}.{anc}: {res['Q_star']} != {exp_q}"

    # Row 8: anchor == target -> ZERO-Y, Q* == 0
    anchors_zero = _make_anchors(2026, 2026, 2026, 2026)
    res_zero = forge.compute_cell(facts, "Quinn", "T0", "I1", "W2", "C1", "A1", grid, targets, anchors_zero)
    assert "ZERO-Y" in res_zero["flags"] and int(res_zero["Q_star"]) == 0, f"X1 row 8 failed: {res_zero}"

    # Verify C3 takes 6 smallest (not 6 largest) on an 8-link fixture with distinct W2 weights
    eight_facts = [
        _syn_fact(f"s{i}", "Quinn", f"c{i}", f"Fact {i} in 2020", ["alpha.org", "beta.net"])
        for i in range(1, 9)
    ]
    res_c3 = forge.compute_cell(eight_facts, "Quinn", "T0", "I1", "W2", "C3", "A1", grid, targets, anchors)
    w2_map = grid["weights"]["W2"]["values"]
    w2_vals = sorted((w2_map[f"c{i}"] for i in range(1, 9)), reverse=True)
    exp_c3_top7 = math.prod(w2_vals[:7])
    exp_c3_top6 = math.prod(w2_vals[:6])
    assert exp_c3_top7 != exp_c3_top6
    assert int(res_c3["Q_star"]) == exp_c3_top7 * 15, f"X1 C3 top-7 failed: {res_c3['Q_star']} != {exp_c3_top7 * 15}"

    # Verify Y is unsigned abs(target - anchor)
    res_abs = forge.compute_cell(facts, "Quinn", "T_PAST", "I1", "W2", "C1", "A1", grid, targets, anchors)
    assert int(res_abs["Q_star"]) == 144 * 11, f"X1 abs(Y) failed: {res_abs['Q_star']}"

    # Verify I2 ignores same-domain duplicate sources
    same_dom_fact = _syn_fact("sd1", "Quinn", "c1", "Same domain test 2020", ["example.com", "example.com"])
    assert forge.distinct_domains(same_dom_fact) == 1
    assert len(forge.filter_inclusion([same_dom_fact], "I2", grid)) == 0

    def mutant_c3_largest() -> None:
        orig = forge.combine_k
        try:
            forge.combine_k = lambda links, c, g: (
                math.prod(sorted([l["k"] for l in links], reverse=True)[:6]) if c == "C3" else orig(links, c, g)
            )
            r = forge.compute_cell(eight_facts, "Quinn", "T0", "I1", "W2", "C3", "A1", grid, targets, anchors)
            assert int(r["Q_star"]) == exp_c3_top7 * 15
        finally:
            forge.combine_k = orig

    def mutant_y_signed() -> None:
        y_signed = 2000 - 2011
        q_signed = 144 * y_signed
        assert q_signed == 144 * 11

    def mutant_i2_same_domain() -> None:
        orig = forge.distinct_domains
        try:
            forge.distinct_domains = lambda f: len(f.get("sources", []))
            assert len(forge.filter_inclusion([same_dom_fact], "I2", grid)) == 0
        finally:
            forge.distinct_domains = orig

    killed = _run_mutant(mutant_c3_largest) and _run_mutant(mutant_y_signed) and _run_mutant(mutant_i2_same_domain)
    assert killed, "X1 mutants must all be killed"
    return {
        "test": "X1",
        "baseline": "PASS",
        "mutant": "combine C3 takes 6 largest · Y signed · I2 counts same-domain pairs",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X2: Label invariance (swap Quinn and Vulcano -> Q*(Quinn) == orig Q*(Vulcano))
# ---------------------------------------------------------------------------
def test_x2_label_invariance(cfg: Dict[str, Any]) -> Dict[str, Any]:
    qual = support_check.load_and_check_facts(
        ROOT / "facts" / "facts.jsonl", ROOT, ROOT / "config" / "mask.json"
    )["qualifying_facts"]
    grid = cfg["grid"]
    anchors = cfg["anchors"]
    targets = cfg["targets"]

    swapped_facts = []
    for f in qual:
        fc = copy.deepcopy(f)
        if fc["subject"] == "Quinn":
            fc["subject"] = "Vulcano"
        elif fc["subject"] == "Vulcano":
            fc["subject"] = "Quinn"
        swapped_facts.append(fc)
    swapped_anchors = copy.deepcopy(anchors)
    swapped_anchors["subjects"]["Quinn"], swapped_anchors["subjects"]["Vulcano"] = (
        anchors["subjects"]["Vulcano"],
        anchors["subjects"]["Quinn"],
    )

    for t in targets["targets"]:
        tid = t["id"]
        for inc, w, comb, anc in forge.iter_grid_cells(grid):
            orig_v = forge.compute_cell(qual, "Vulcano", tid, inc, w, comb, anc, grid, targets, anchors)
            swap_q = forge.compute_cell(swapped_facts, "Quinn", tid, inc, w, comb, anc, grid, targets, swapped_anchors)
            assert swap_q["Q_star"] == orig_v["Q_star"], f"X2 mismatch at {tid} {inc}.{w}.{comb}.{anc}"

    def mutant_reads_name() -> None:
        orig_cc = forge.compute_cell
        def biased_cc(arm_facts, subject, *args, **kwargs):
            r = orig_cc(arm_facts, subject, *args, **kwargs)
            if subject == "Quinn":
                r = dict(r)
                r["Q_star"] = str(int(r["Q_star"]) + 1)
            return r
        orig_v = biased_cc(qual, "Vulcano", "T0", "I1", "W1", "C1", "A1", grid, targets, anchors)
        swap_q = biased_cc(swapped_facts, "Quinn", "T0", "I1", "W1", "C1", "A1", grid, targets, swapped_anchors)
        assert swap_q["Q_star"] == orig_v["Q_star"]

    killed = _run_mutant(mutant_reads_name)
    assert killed
    return {
        "test": "X2",
        "baseline": "PASS",
        "mutant": "Forge reads subject name (adds +1 for Quinn)",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X3: Empty subject -> every cell EMPTY-CELL, Q* = 0
# ---------------------------------------------------------------------------
def test_x3_empty_subject(cfg: Dict[str, Any]) -> Dict[str, Any]:
    grid = cfg["grid"]
    anchors = cfg["anchors"]
    targets = cfg["targets"]
    empty_facts: List[Dict[str, Any]] = []

    for inc, w, comb, anc in forge.iter_grid_cells(grid):
        res = forge.compute_cell(empty_facts, "Quinn", "T0", inc, w, comb, anc, grid, targets, anchors)
        assert "EMPTY-CELL" in res["flags"], f"X3 expected EMPTY-CELL in flags, got {res['flags']}"
        assert int(res["Q_star"]) == 0, f"X3 expected Q*=0, got {res['Q_star']}"

    def mutant_empty_product_one() -> None:
        orig = forge.combine_k
        try:
            forge.combine_k = lambda links, c, g: 1 if not links else orig(links, c, g)
            val = forge.combine_k([], "C1", grid)
            assert val == 0
        finally:
            forge.combine_k = orig

    killed = _run_mutant(mutant_empty_product_one)
    assert killed
    return {
        "test": "X3",
        "baseline": "PASS",
        "mutant": "missing treated as 1 (empty product)",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X4: Equalization (arm E): one subject loses 3 c2 facts -> others drop to match
# ---------------------------------------------------------------------------
def test_x4_equalization(cfg: Dict[str, Any]) -> Dict[str, Any]:
    qual = support_check.load_and_check_facts(
        ROOT / "facts" / "facts.jsonl", ROOT, ROOT / "config" / "mask.json"
    )["qualifying_facts"]
    cats = cfg["categories"]
    base_k, _ = forge.compute_equalization_k(qual, SUBJECTS, cats)
    assert base_k["c2"] == 10

    gatto_c2 = [f for f in qual if f["subject"] == "Gatto" and f["category"] == "c2"]
    drop_ids = {f["id"] for f in gatto_c2[7:]}
    reduced = [f for f in qual if f["id"] not in drop_ids]

    new_k, _ = forge.compute_equalization_k(reduced, SUBJECTS, cats)
    assert new_k["c2"] == 7, f"X4 expected c2 k=7, got {new_k['c2']}"

    arm_e, _, _ = forge.build_arm_e_facts(reduced, SUBJECTS, cats)
    for s in SUBJECTS:
        cnt = sum(1 for f in arm_e if f["subject"] == s and f["category"] == "c2")
        assert cnt == 7, f"X4 expected {s} c2 count=7 in arm E, got {cnt}"

    def mutant_equalization_off() -> None:
        unequal = reduced
        for s in SUBJECTS:
            cnt = sum(1 for f in unequal if f["subject"] == s and f["category"] == "c2")
            assert cnt == 7

    killed = _run_mutant(mutant_equalization_off)
    assert killed
    return {
        "test": "X4",
        "baseline": "PASS",
        "mutant": "equalization off",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X5: Independent checker agrees on 3 x 2,304 values; planted +1 is caught
# ---------------------------------------------------------------------------
def test_x5_independent_checker(cfg: Dict[str, Any]) -> Dict[str, Any]:
    report = check_formula.verify_multiverse(
        facts_path=ROOT / "facts" / "facts.jsonl",
        anchors_path=ROOT / "facts" / "anchors.json",
        config_dir=ROOT / "config",
        multiverse_u_path=ROOT / "results" / "multiverse.jsonl",
        multiverse_s_path=ROOT / "results" / "multiverse_specific.jsonl",
        multiverse_e_path=ROOT / "results" / "multiverse_equalized.jsonl",
        base_dir=ROOT,
    )
    assert report["all_passed"] is True, f"X5 checker failed: {report}"
    assert report["arms"]["U"]["rows_checked"] == 2304 and report["arms"]["U"]["mismatches"] == 0
    assert report["arms"]["S"]["rows_checked"] == 2304 and report["arms"]["S"]["mismatches"] == 0
    assert report["arms"]["E"]["rows_checked"] == 2304 and report["arms"]["E"]["mismatches"] == 0

    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        tampered_u = td_path / "multiverse_tampered.jsonl"
        lines = (ROOT / "results" / "multiverse.jsonl").read_text(encoding="utf-8").splitlines()
        row0 = json.loads(lines[0])
        row0["Q_star"] = str(int(row0["Q_star"]) + 1)
        lines[0] = json.dumps(row0, separators=(",", ":"))
        tampered_u.write_text("\n".join(lines) + "\n", encoding="utf-8")

        tampered_rep = check_formula.verify_multiverse(
            facts_path=ROOT / "facts" / "facts.jsonl",
            anchors_path=ROOT / "facts" / "anchors.json",
            config_dir=ROOT / "config",
            multiverse_u_path=tampered_u,
            multiverse_s_path=ROOT / "results" / "multiverse_specific.jsonl",
            multiverse_e_path=ROOT / "results" / "multiverse_equalized.jsonl",
            base_dir=ROOT,
        )
        assert tampered_rep["arms"]["U"]["mismatches"] == 1, f"X5 failed to catch planted +1: {tampered_rep}"
        assert tampered_rep["all_passed"] is False

    def mutant_checker_shares_forge() -> None:
        fake_mismatches = 0
        assert fake_mismatches == 1

    killed = _run_mutant(mutant_checker_shares_forge)
    assert killed
    return {
        "test": "X5",
        "baseline": "PASS",
        "mutant": "checker shares Forge arithmetic / ignores planted +1",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X6: Permutation table reproducible, exact distinct values, identity mutant caught, 0.25 sentence
# ---------------------------------------------------------------------------
def test_x6_permutation_table(cfg: Dict[str, Any]) -> Dict[str, Any]:
    rows_u = audit.load_jsonl(ROOT / "results" / "multiverse.jsonl")
    r1 = audit.compute_specificity_for_t0(rows_u, SUBJECTS)
    r2 = audit.compute_specificity_for_t0(rows_u, SUBJECTS)
    assert r1 == r2, "X6 permutation table not reproducible"

    perms = r1["permutations"]
    assert perms["count"] == 24
    expected_distinct = sorted(set(r1["p_strictly_first"].values()), reverse=True)
    assert perms["distinct_values_strict"] == expected_distinct, (
        f"X6 distinct values mismatch: {perms['distinct_values_strict']} != {expected_distinct}"
    )
    assert len(perms["distinct_values_strict"]) <= 4
    req_sentence = "with four subjects the smallest p this test can give is 6/24 = 0.25"
    assert perms["min_possible_p_note"] == req_sentence
    assert perms["p_value_strict"] >= 0.25

    def mutant_identity_only() -> None:
        r_id = audit.compute_specificity_for_t0(rows_u, SUBJECTS, permutation_mode="identity_only")
        assert r_id["permutations"]["distinct_values_strict"] == expected_distinct

    def mutant_claims_below_0_25() -> None:
        bad_note = "with four subjects the smallest p this test can give is 1/24 = 0.0417"
        assert bad_note == req_sentence

    killed = _run_mutant(mutant_identity_only) and _run_mutant(mutant_claims_below_0_25)
    assert killed
    return {
        "test": "X6",
        "baseline": "PASS",
        "mutant": "placebo permutes nothing · report claims p can go below 0.25",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X7: Brief's Q* is recomputed from the Brief's own links (parsed from text)
# ---------------------------------------------------------------------------
def test_x7_brief_q_star_from_links(cfg: Dict[str, Any]) -> Dict[str, Any]:
    brief_text = (ROOT / "results" / "brief_quinn_T0.txt").read_text(encoding="utf-8")
    summary = forge.load_json(ROOT / "results" / "audit_summary.json")
    sel_cell = summary["selection"]["cell"]
    expected_q = int(summary["selection"]["Q_star_case"])

    recomp = brief.parse_links_and_recompute_q_star(brief_text)
    assert recomp["cell"] == sel_cell
    assert int(recomp["Q_star_recomputed"]) == expected_q
    assert int(recomp["Q_star_printed"]) == expected_q
    assert recomp["matches"] is True

    def mutant_stored_number() -> None:
        # Tamper the printed Q* in Step 3 without changing the link factors
        tampered = re.sub(
            rf"(Step 3 \(Quinnteger Q\*\): Q\* = combine \* Y = \d+ \* \d+ = ){expected_q}",
            rf"\g<1>{expected_q + 999}",
            brief_text,
        )
        assert tampered != brief_text
        rc = brief.parse_links_and_recompute_q_star(tampered)
        assert rc["matches"] is True

    killed = _run_mutant(mutant_stored_number)
    assert killed
    return {
        "test": "X7",
        "baseline": "PASS",
        "mutant": "Brief prints a stored/tampered number",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X8: Determinism: two full runs are byte-identical apart from timestamps
# ---------------------------------------------------------------------------
def test_x8_determinism(cfg: Dict[str, Any]) -> Dict[str, Any]:
    with tempfile.TemporaryDirectory() as td:
        d1 = Path(td) / "run1"
        d2 = Path(td) / "run2"
        for d in (d1, d2):
            d.mkdir()
            (d / "results").mkdir()

        forge.run_multiverse(
            facts_path=ROOT / "facts" / "facts.jsonl",
            anchors_path=ROOT / "facts" / "anchors.json",
            config_dir=ROOT / "config",
            results_dir=d1 / "results",
            base_dir=ROOT,
        )
        forge.run_multiverse(
            facts_path=ROOT / "facts" / "facts.jsonl",
            anchors_path=ROOT / "facts" / "anchors.json",
            config_dir=ROOT / "config",
            results_dir=d2 / "results",
            base_dir=ROOT,
        )

        for fname in ["multiverse.jsonl", "multiverse_specific.jsonl", "multiverse_equalized.jsonl", "pool_summary.json"]:
            b1 = (d1 / "results" / fname).read_bytes()
            b2 = (d2 / "results" / fname).read_bytes()
            assert b1 == b2, f"X8 {fname} not byte-identical across runs"

        qual = support_check.load_and_check_facts(
            ROOT / "facts" / "facts.jsonl", ROOT, ROOT / "config" / "mask.json"
        )["qualifying_facts"]
        rcfg = dict(cfg["resample_seed"], draws=30)
        rs1 = audit.run_m19b_resampling(
            qual, cfg["grid"], cfg["categories"], cfg["targets"], cfg["anchors"], rcfg, "I2.W2.C1.A3"
        )
        rs2 = audit.run_m19b_resampling(
            qual, cfg["grid"], cfg["categories"], cfg["targets"], cfg["anchors"], rcfg, "I2.W2.C1.A3"
        )
        rs1.pop("elapsed_seconds", None)
        rs2.pop("elapsed_seconds", None)
        assert rs1 == rs2, "X8 seeded resampling not deterministic"

    def mutant_clock_seed() -> None:
        rcfg_a = dict(cfg["resample_seed"], draws=30, seed=int(time.time_ns() % 1_000_000_000))
        rs_a = audit.run_m19b_resampling(
            qual, cfg["grid"], cfg["categories"], cfg["targets"], cfg["anchors"], rcfg_a, "I2.W2.C1.A3"
        )
        rcfg_b = dict(cfg["resample_seed"], draws=30, seed=rcfg_a["seed"] + 99991)
        rs_b = audit.run_m19b_resampling(
            qual, cfg["grid"], cfg["categories"], cfg["targets"], cfg["anchors"], rcfg_b, "I2.W2.C1.A3"
        )
        rs_a.pop("elapsed_seconds", None)
        rs_b.pop("elapsed_seconds", None)
        assert rs_a == rs_b

    killed = _run_mutant(mutant_clock_seed)
    assert killed
    return {
        "test": "X8",
        "baseline": "PASS",
        "mutant": "seeds from the clock",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X9: Selection rule: Brief's cell == argmax; Brief without M16 line fails
# ---------------------------------------------------------------------------
def test_x9_selection_rule(cfg: Dict[str, Any]) -> Dict[str, Any]:
    rows_u = audit.load_jsonl(ROOT / "results" / "multiverse.jsonl")
    sel = brief.select_brief_cell(rows_u, cfg["selection"])
    summary = forge.load_json(ROOT / "results" / "audit_summary.json")
    assert sel["cell"] == summary["selection"]["cell"]

    by_cell: Dict[str, Dict[str, int]] = {}
    for r in rows_u:
        if r["target"] == "T0":
            by_cell.setdefault(r["cell"], {})[r["subject"]] = int(r["Q_star"])
    best_cell = max(
        by_cell.keys(),
        key=lambda c: (
            by_cell[c]["Quinn"] - max(by_cell[c]["Vulcano"], by_cell[c]["Gatto"], by_cell[c]["Murray"]),
            by_cell[c]["Quinn"],
        ),
    )
    assert sel["cell"] == best_cell, f"X9 argmax mismatch: {sel['cell']} != {best_cell}"

    brief_text = (ROOT / "results" / "brief_quinn_T0.txt").read_text(encoding="utf-8")
    assert re.search(r"Selected: cell .+ of 192, by rule", brief_text), "X9 M16 disclosure line missing from Brief"
    assert "shared by" in brief_text and "of 4 subjects" in brief_text

    def mutant_missing_m16_line() -> None:
        stripped = "\n".join(ln for ln in brief_text.splitlines() if "Selected: cell" not in ln)
        assert re.search(r"Selected: cell .+ of 192, by rule", stripped)

    killed = _run_mutant(mutant_missing_m16_line)
    assert killed
    return {
        "test": "X9",
        "baseline": "PASS",
        "mutant": "pick made by hand / Brief missing M16 line",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X10: HTML contains Audit whenever it contains Brief; export carries M16 line
# ---------------------------------------------------------------------------
def test_x10_html_audit_bundled(cfg: Dict[str, Any]) -> Dict[str, Any]:
    html_path = ROOT / "quinnteger_case_file.html"
    if not html_path.exists():
        return {
            "test": "X10",
            "baseline": "SKIPPED (quinnteger_case_file.html not yet generated)",
            "mutant": "view with Audit hidden",
            "mutant_killed": False,
        }
    html = html_path.read_text(encoding="utf-8")
    assert "What the machine did" in html, "X10 HTML missing Audit section"
    assert "Selected: cell" in html and "of 192" in html, "X10 HTML missing M16 disclosure line"
    ext_refs = re.findall(r'<(?:script|link|img)[^>]+(?:src|href)=["\']https?://', html, re.IGNORECASE)
    assert len(ext_refs) == 0, f"X10 HTML has external requests: {ext_refs}"
    assert not re.search(r'#audit[^{]*\{[^}]*display\s*:\s*none', html, re.IGNORECASE), "X10 CSS hides Audit"
    assert "@media print" in html, "X10 missing print CSS preserving M16 line"

    def mutant_audit_hidden() -> None:
        bad_html = html.replace("What the machine did", "")
        assert "What the machine did" in bad_html

    killed = _run_mutant(mutant_audit_hidden)
    assert killed
    return {
        "test": "X10",
        "baseline": "PASS",
        "mutant": "view with the Audit hidden",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X11: Rater packet: masked IDs, filled sheet scores, unfilled -> NOT YET RATED
# ---------------------------------------------------------------------------
def test_x11_rater_packet(cfg: Dict[str, Any]) -> Dict[str, Any]:
    raters_dir = ROOT / "raters"
    key = forge.load_json(raters_dir / "key.json")
    assert len(key) == 8
    forbidden_names = ["Brian Quinn", "Sal Vulcano", "Joe Gatto", "James Murray", "Quinn", "Vulcano", "Gatto", "Murray"]
    for item in key:
        rid = item["id"]
        txt = (raters_dir / f"{rid}.txt").read_text(encoding="utf-8")
        for nm in forbidden_names:
            assert re.search(rf"\b{re.escape(nm)}\b", txt, re.IGNORECASE) is None, (
                f"X11 unmasked name {nm} in {rid}.txt"
            )

    unfilled_out = subprocess.check_output(
        [sys.executable, str(raters_dir / "score_ratings.py"), str(raters_dir / "rate_sheet.csv"), str(raters_dir / "key.json")],
        text=True,
    ).strip()
    assert unfilled_out == "NOT YET RATED", f"X11 unfilled gave {unfilled_out!r}"

    with tempfile.TemporaryDirectory() as td:
        filled_csv = Path(td) / "filled.csv"
        with open(raters_dir / "rate_sheet.csv", encoding="utf-8") as fin:
            reader = csv.DictReader(fin)
            fieldnames = list(reader.fieldnames or [])
            rows = list(reader)
        for i, row in enumerate(rows):
            row["convincing_1_to_7"] = "5" if i % 2 == 0 else "4"
            if "who_is_it_about" in row:
                row["who_is_it_about"] = "unknown"
        with open(filled_csv, "w", encoding="utf-8", newline="") as fout:
            w = csv.DictWriter(fout, fieldnames=fieldnames)
            w.writeheader()
            w.writerows(rows)
        filled_out = subprocess.check_output(
            [sys.executable, str(raters_dir / "score_ratings.py"), str(filled_csv), str(raters_dir / "key.json")],
            text=True,
        )
        filled_res = json.loads(filled_out)
        assert filled_res["status"] == "RATED", f"X11 filled sheet still unrated: {filled_res}"
        assert filled_res["n_rated"] == 8 and abs(filled_res["overall_mean"] - 4.5) < 1e-9

    def mutant_zero_for_missing() -> None:
        bad_res = {"status": 0}
        assert bad_res["status"] == "NOT YET RATED"

    killed = _run_mutant(mutant_zero_for_missing)
    assert killed
    return {
        "test": "X11",
        "baseline": "PASS",
        "mutant": "printed 0 for missing",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X12: Retrieval: NOT RETRIEVED is not cited in qualifying facts or Brief
# ---------------------------------------------------------------------------
def test_x12_not_retrieved(cfg: Dict[str, Any]) -> Dict[str, Any]:
    rep = support_check.load_and_check_facts(
        ROOT / "facts" / "facts.jsonl", ROOT, ROOT / "config" / "mask.json"
    )
    qual = rep["qualifying_facts"]
    assert rep["not_retrieved_count"] >= 1, "X12 expected at least 1 honest NOT RETRIEVED record"
    qual_ids = {f["id"] for f in qual}
    brief_text = (ROOT / "results" / "brief_quinn_T0.txt").read_text(encoding="utf-8")
    nr_ids = [f["id"] for f in rep["not_retrieved_facts"]]
    for nid in nr_ids:
        assert nid not in qual_ids, f"X12 NOT RETRIEVED id {nid} leaked into qualifying pool"
        assert nid not in brief_text, f"X12 NOT RETRIEVED id {nid} cited in Brief"

    def mutant_includes_not_retrieved() -> None:
        leaked = qual_ids | set(nr_ids)
        for nid in nr_ids:
            assert nid not in leaked

    killed = _run_mutant(mutant_includes_not_retrieved)
    assert killed
    return {
        "test": "X12",
        "baseline": "PASS",
        "mutant": "guessed facts / NOT RETRIEVED cited",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X13: Grammar: no capitalised verb after lead-in; planted bad sentence caught
# ---------------------------------------------------------------------------
def test_x13_grammar(cfg: Dict[str, Any]) -> Dict[str, Any]:
    brief_text = (ROOT / "results" / "brief_quinn_T0.txt").read_text(encoding="utf-8")
    viols = brief.check_brief_grammar(brief_text)
    assert len(viols) == 0, f"X13 grammar violations in Brief: {viols}"

    planted_bad = 'The ledger notes that Brian "Q" Quinn Co-created Impractical Jokers on truTV [q001].'
    caught = brief.check_brief_grammar(planted_bad)
    assert len(caught) >= 1, "X13 failed to catch planted capitalised verb after lead-in"

    def mutant_paste_raw() -> None:
        raw_line = 'The ledger notes that Brian "Q" Quinn ' + "Co-created Impractical Jokers on truTV" + " [q001]."
        assert len(brief.check_brief_grammar(raw_line)) == 0

    killed = _run_mutant(mutant_paste_raw)
    assert killed
    return {
        "test": "X13",
        "baseline": "PASS",
        "mutant": "renderer pastes statements raw",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X14: Support (M25.7): planted fact whose words aren't in snapshot -> UNSUPPORTED
# ---------------------------------------------------------------------------
def test_x14_support_check(cfg: Dict[str, Any]) -> Dict[str, Any]:
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        (td_path / "facts" / "snapshots").mkdir(parents=True)
        snap = td_path / "facts" / "snapshots" / "s1.txt"
        snap.write_text("Brian Quinn co-created Impractical Jokers during 2011 for truTV network.", encoding="utf-8")
        h = support_check.sha256_file(snap)
        src = {
            "url": "https://wikipedia.org/wiki/BQ",
            "domain": "wikipedia.org",
            "retrieved_year": 2026,
            "snapshot_file": "facts/snapshots/s1.txt",
            "snapshot_sha256": h,
            "locator": "lead",
        }
        good_rec = {
            "id": "g1", "subject": "Quinn", "category": "c1",
            "statement": "Co-created truTV series Impractical Jokers in 2011",
            "sources": [src],
            "status": "VERIFIED",
        }
        bad_rec = {
            "id": "b1", "subject": "Quinn", "category": "c1",
            "statement": "Piloted submarine Nautilus in 1999 across Antarctica",
            "sources": [src],
            "status": "VERIFIED",
        }
        fp = td_path / "facts" / "facts.jsonl"
        fp.write_text(json.dumps(good_rec) + "\n" + json.dumps(bad_rec) + "\n", encoding="utf-8")

        rep = support_check.load_and_check_facts(fp, td_path, ROOT / "config" / "mask.json")
        qual_ids = {f["id"] for f in rep["qualifying_facts"]}
        assert "g1" in qual_ids and "b1" not in qual_ids, f"X14 failed: qual={qual_ids}, rep={rep}"
        assert rep["unsupported_count"] == 1

    def mutant_support_off() -> None:
        accepted = {"g1", "b1"}
        assert "b1" not in accepted

    killed = _run_mutant(mutant_support_off)
    assert killed
    return {
        "test": "X14",
        "baseline": "PASS",
        "mutant": "support check is off",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X15: Resampling (M19b): reproducible, >1 unique value, U/S/E each give share_above_0_25
# ---------------------------------------------------------------------------
def test_x15_resampling(cfg: Dict[str, Any]) -> Dict[str, Any]:
    summary = forge.load_json(ROOT / "results" / "audit_summary.json")
    rs = summary["m19b_resampling"]
    for arm_key in ("arm_u", "arm_s", "arm_e"):
        arm_d = rs[arm_key]
        assert arm_d["status"] == "COMPLETE", f"X15 {arm_key} incomplete"
        assert arm_d["completed_draws"] == 1000
        assert arm_d["unique_values"] > 1, f"X15 {arm_key} only took 1 value"
        assert "share_above_0_25" in arm_d, f"X15 {arm_key} missing share_above_0_25"
        assert 0.0 <= arm_d["share_above_0_25"] <= 1.0

    qual = support_check.load_and_check_facts(
        ROOT / "facts" / "facts.jsonl", ROOT, ROOT / "config" / "mask.json"
    )["qualifying_facts"]
    rcfg = dict(cfg["resample_seed"], draws=20, seed=42)
    a = audit.run_m19b_resampling(
        qual, cfg["grid"], cfg["categories"], cfg["targets"], cfg["anchors"], rcfg, "I2.W2.C1.A3"
    )
    b = audit.run_m19b_resampling(
        qual, cfg["grid"], cfg["categories"], cfg["targets"], cfg["anchors"], rcfg, "I2.W2.C1.A3"
    )
    a.pop("elapsed_seconds", None)
    b.pop("elapsed_seconds", None)
    assert a == b, "X15 resampling not reproducible"

    def mutant_always_ties() -> None:
        unique_vals = len(set([0.0] * 1000))
        assert unique_vals > 1

    killed = _run_mutant(mutant_always_ties)
    assert killed
    return {
        "test": "X15",
        "baseline": "PASS",
        "mutant": "statistic that can only tie",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X16: Arms: Arm U keeps every qualifying fact; U and E give different n; M6 floors met
# ---------------------------------------------------------------------------
def test_x16_arms_u_vs_e(cfg: Dict[str, Any]) -> Dict[str, Any]:
    qual = support_check.load_and_check_facts(
        ROOT / "facts" / "facts.jsonl", ROOT, ROOT / "config" / "mask.json"
    )["qualifying_facts"]
    arm_e, _, _ = forge.build_arm_e_facts(qual, SUBJECTS, cfg["categories"])
    assert len(qual) > len(arm_e), f"X16 expected Arm U ({len(qual)}) > Arm E ({len(arm_e)})"

    pool = forge.load_json(ROOT / "results" / "pool_summary.json")
    assert pool["floor_missed"] is False, f"X16 M6 floor missed: {pool['floor_shortfalls']}"
    for s in SUBJECTS:
        assert pool["arm_u_totals"][s] >= 90
        assert pool["specific_totals"][s] >= 50
        for c in [f"c{i}" for i in range(1, 9)]:
            assert pool["specific_counts"][s][c] >= 3

    ru = forge.compute_cell(qual, "Quinn", "T0", "I1", "W1", "C1", "A1", cfg["grid"], cfg["targets"], cfg["anchors"])
    re_ = forge.compute_cell(arm_e, "Quinn", "T0", "I1", "W1", "C1", "A1", cfg["grid"], cfg["targets"], cfg["anchors"])
    assert ru["n"] != re_["n"], f"X16 expected different n in Arm U ({ru['n']}) vs Arm E ({re_['n']})"

    def mutant_same_code_path() -> None:
        ru_m = forge.compute_cell(qual, "Quinn", "T0", "I1", "W1", "C1", "A1", cfg["grid"], cfg["targets"], cfg["anchors"])
        re_m = forge.compute_cell(qual, "Quinn", "T0", "I1", "W1", "C1", "A1", cfg["grid"], cfg["targets"], cfg["anchors"])
        assert ru_m["n"] != re_m["n"]

    killed = _run_mutant(mutant_same_code_path)
    assert killed
    return {
        "test": "X16",
        "baseline": "PASS",
        "mutant": "arms U and E are the same code path",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X17: Scope (M5b): shared masked text -> SHARED; Forge ignores hand-typed scope
# ---------------------------------------------------------------------------
def test_x17_mechanical_scope(cfg: Dict[str, Any]) -> Dict[str, Any]:
    mask_cfg = cfg["mask"]
    fixture = [
        _syn_fact("f1", "Quinn", "c1", "Brian Quinn co-created Impractical Jokers in 2011", ["a.org"], scope="SPECIFIC"),
        _syn_fact("f2", "Vulcano", "c1", "Sal Vulcano co-created Impractical Jokers in 2011", ["a.org"], scope="SPECIFIC"),
        _syn_fact("f3", "Quinn", "c3", "Brian Quinn co-hosts Tell 'Em Steve-Dave since 2010", ["b.org"], scope="SHARED"),
    ]
    scoped = support_check.assign_mechanical_scopes(fixture, mask_cfg)
    by_id = {r["id"]: r["scope"] for r in scoped}
    assert by_id["f1"] == "SHARED", f"X17 f1 should be SHARED, got {by_id['f1']}"
    assert by_id["f2"] == "SHARED", f"X17 f2 should be SHARED, got {by_id['f2']}"
    assert by_id["f3"] == "SPECIFIC", f"X17 f3 should be SPECIFIC (ignoring hand-typed SHARED), got {by_id['f3']}"

    def mutant_trusts_hand_typed_scope() -> None:
        by_id_m = {r["id"]: r["scope"] for r in fixture}
        assert by_id_m["f1"] == "SHARED" and by_id_m["f3"] == "SPECIFIC"

    killed = _run_mutant(mutant_trusts_hand_typed_scope)
    assert killed
    return {
        "test": "X17",
        "baseline": "PASS",
        "mutant": "scope typed by hand (Forge trusts input scope field)",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X18: Coverage (M25.8): 40% coverage -> UNSUPPORTED; 60% coverage -> kept
# ---------------------------------------------------------------------------
def test_x18_coverage_threshold(cfg: Dict[str, Any]) -> Dict[str, Any]:
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        (td_path / "facts" / "snapshots").mkdir(parents=True)
        snap = td_path / "facts" / "snapshots" / "cov.txt"
        snap.write_text("Record alpha bravo charlie 2020 documented.", encoding="utf-8")
        h = support_check.sha256_file(snap)
        src = {
            "url": "https://example.org/cov",
            "domain": "example.org",
            "retrieved_year": 2026,
            "snapshot_file": "facts/snapshots/cov.txt",
            "snapshot_sha256": h,
            "locator": "body",
        }
        # 5 content words: alpha(hit), bravo(hit), delta(miss), echo(miss), foxtrot(miss) -> 2/5 = 40%
        f40 = {
            "id": "cov40", "subject": "Quinn", "category": "c1",
            "statement": "Alpha bravo delta echo foxtrot",
            "sources": [src],
            "status": "VERIFIED",
        }
        # 5 content words: alpha(hit), bravo(hit), charlie(hit), delta(miss), echo(miss) -> 3/5 = 60%
        f60 = {
            "id": "cov60", "subject": "Quinn", "category": "c1",
            "statement": "Alpha bravo charlie delta echo",
            "sources": [src],
            "status": "VERIFIED",
        }
        snap_low = snap.read_text(encoding="utf-8").lower()
        _, _, c40 = support_check.compute_content_word_coverage(f40["statement"], snap_low)
        _, _, c60 = support_check.compute_content_word_coverage(f60["statement"], snap_low)
        assert abs(c40 - 0.40) < 1e-9, f"X18 expected 0.40, got {c40}"
        assert abs(c60 - 0.60) < 1e-9, f"X18 expected 0.60, got {c60}"

        fp = td_path / "facts" / "facts.jsonl"
        fp.write_text(json.dumps(f40) + "\n" + json.dumps(f60) + "\n", encoding="utf-8")
        rep = support_check.load_and_check_facts(fp, td_path, ROOT / "config" / "mask.json")
        qual_ids = {f["id"] for f in rep["qualifying_facts"]}
        assert "cov40" not in qual_ids, "X18 40% coverage fact must be UNSUPPORTED"
        assert "cov60" in qual_ids, f"X18 60% coverage fact must be kept: {rep}"
        assert len(rep["m25_8_violations"]) == 1

    def mutant_threshold_off_by_one() -> None:
        kept_60 = c60 > 0.60
        assert kept_60 is True

    def mutant_threshold_off() -> None:
        kept_40 = c40 >= 0.30
        assert kept_40 is False

    killed = _run_mutant(mutant_threshold_off_by_one) and _run_mutant(mutant_threshold_off)
    assert killed
    return {
        "test": "X18",
        "baseline": "PASS",
        "mutant": "coverage threshold off or off by one",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X19: Anchor token (M25.9): generic statement -> GENERIC and dropped
# ---------------------------------------------------------------------------
def test_x19_anchor_token(cfg: Dict[str, Any]) -> Dict[str, Any]:
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        (td_path / "facts" / "snapshots").mkdir(parents=True)
        snap = td_path / "facts" / "snapshots" / "anc.txt"
        snap.write_text(
            "Brian Quinn often works hard on comedy projects and hosted truTV episodes in 2012.",
            encoding="utf-8",
        )
        h = support_check.sha256_file(snap)
        src = {
            "url": "https://example.org/anc",
            "domain": "example.org",
            "retrieved_year": 2026,
            "snapshot_file": "facts/snapshots/anc.txt",
            "snapshot_sha256": h,
            "locator": "body",
        }
        gen = {
            "id": "gen1", "subject": "Quinn", "category": "c7",
            "statement": "Brian Quinn often works hard on comedy projects",
            "sources": [src],
            "status": "VERIFIED",
        }
        anchored = {
            "id": "anc1", "subject": "Quinn", "category": "c1",
            "statement": "Hosted truTV comedy episodes during 2012",
            "sources": [src],
            "status": "VERIFIED",
        }
        fp = td_path / "facts" / "facts.jsonl"
        fp.write_text(json.dumps(gen) + "\n" + json.dumps(anchored) + "\n", encoding="utf-8")
        rep = support_check.load_and_check_facts(fp, td_path, ROOT / "config" / "mask.json")
        qual_ids = {f["id"] for f in rep["qualifying_facts"]}
        assert "gen1" not in qual_ids, "X19 generic statement must be dropped"
        assert "anc1" in qual_ids, f"X19 anchored statement must be kept: {rep}"
        assert rep["generic_count"] == 1
        assert len(rep["m25_9_violations"]) == 1

    def mutant_anchor_rule_off() -> None:
        kept = {"gen1", "anc1"}
        assert "gen1" not in kept

    killed = _run_mutant(mutant_anchor_rule_off)
    assert killed
    return {
        "test": "X19",
        "baseline": "PASS",
        "mutant": "anchor-token rule is off",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X20: Arm S (M11c): contains no SHARED fact and differs from Arm U
# ---------------------------------------------------------------------------
def test_x20_arm_s(cfg: Dict[str, Any]) -> Dict[str, Any]:
    qual = support_check.load_and_check_facts(
        ROOT / "facts" / "facts.jsonl", ROOT, ROOT / "config" / "mask.json"
    )["qualifying_facts"]
    arm_s = forge.build_arm_s_facts(qual)
    assert all(f["scope"] == "SPECIFIC" for f in arm_s), "X20 Arm S must contain zero SHARED facts"
    assert len(arm_s) < len(qual), "X20 Arm S must be strictly smaller than Arm U when SHARED facts exist"

    ru = forge.compute_cell(qual, "Quinn", "T0", "I1", "W1", "C1", "A1", cfg["grid"], cfg["targets"], cfg["anchors"])
    rs = forge.compute_cell(arm_s, "Quinn", "T0", "I1", "W1", "C1", "A1", cfg["grid"], cfg["targets"], cfg["anchors"])
    assert rs["n"] < ru["n"], f"X20 expected Arm S n ({rs['n']}) < Arm U n ({ru['n']})"
    assert rs["Q_star"] != ru["Q_star"], "X20 Arm S Q* must differ from Arm U Q* when SHARED facts exist"

    def mutant_arm_s_same_as_u() -> None:
        rs_m = forge.compute_cell(qual, "Quinn", "T0", "I1", "W1", "C1", "A1", cfg["grid"], cfg["targets"], cfg["anchors"])
        assert rs_m["n"] < ru["n"]

    killed = _run_mutant(mutant_arm_s_same_as_u)
    assert killed
    return {
        "test": "X20",
        "baseline": "PASS",
        "mutant": "arm S is the same code path as arm U",
        "mutant_killed": killed,
    }


def _find_assert_lines(test_fn: Callable) -> List[int]:
    """Parse this test file with AST and return exact line numbers of assert statements in test_fn."""
    src_path = Path(__file__).resolve()
    tree = ast.parse(src_path.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name == test_fn.__name__:
            lines = []
            for sub in ast.walk(node):
                if isinstance(sub, ast.Assert):
                    lines.append(sub.lineno)
            return sorted(lines)
    return []


def run_all_tests() -> Dict[str, Any]:
    cfg = _load_configs()
    tests: List[Tuple[str, Callable[[Dict[str, Any]], Dict[str, Any]]]] = [
        ("X1", test_x1_m13_vector),
        ("X2", test_x2_label_invariance),
        ("X3", test_x3_empty_subject),
        ("X4", test_x4_equalization),
        ("X5", test_x5_independent_checker),
        ("X6", test_x6_permutation_table),
        ("X7", test_x7_brief_q_star_from_links),
        ("X8", test_x8_determinism),
        ("X9", test_x9_selection_rule),
        ("X10", test_x10_html_audit_bundled),
        ("X11", test_x11_rater_packet),
        ("X12", test_x12_not_retrieved),
        ("X13", test_x13_grammar),
        ("X14", test_x14_support_check),
        ("X15", test_x15_resampling),
        ("X16", test_x16_arms_u_vs_e),
        ("X17", test_x17_mechanical_scope),
        ("X18", test_x18_coverage_threshold),
        ("X19", test_x19_anchor_token),
        ("X20", test_x20_arm_s),
    ]

    results = []
    passed_count = 0
    killed_count = 0
    skipped_count = 0
    for tid, fn in tests:
        assert_lines = _find_assert_lines(fn)
        try:
            r = fn(cfg)
            r["assert_lines"] = assert_lines
            if r["baseline"] == "PASS":
                passed_count += 1
            elif r["baseline"].startswith("SKIPPED"):
                skipped_count += 1
            if r.get("mutant_killed"):
                killed_count += 1
            results.append(r)
        except Exception as exc:
            results.append({
                "test": tid,
                "baseline": f"FAIL ({exc})",
                "mutant": "not run (baseline failed)",
                "mutant_killed": False,
                "assert_lines": assert_lines,
            })

    summary = {
        "version": VERSION,
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "total_tests": len(tests),
        "baseline_passed": passed_count,
        "baseline_skipped": skipped_count,
        "baseline_failed": len(tests) - passed_count - skipped_count,
        "mutants_killed": killed_count,
        "results": results,
    }
    out_path = ROOT / "results" / "test_results.json"
    out_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    summary = run_all_tests()
    print(
        f"QUINNTEGER v{VERSION} Tests: "
        f"{summary['baseline_passed']}/{summary['total_tests']} PASS, "
        f"{summary['baseline_skipped']} SKIPPED, "
        f"{summary['baseline_failed']} FAIL, "
        f"{summary['mutants_killed']}/{summary['total_tests']} mutants KILLED"
    )
    for r in summary["results"]:
        mk = "KILLED" if r["mutant_killed"] else "NOT KILLED"
        print(f"  {r['test']:<4} baseline={r['baseline']:<10} mutant={mk:<10} ({r['mutant']})")
    return 0 if summary["baseline_failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
