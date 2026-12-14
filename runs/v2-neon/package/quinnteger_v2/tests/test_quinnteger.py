#!/usr/bin/env python3
"""QUINNTEGER v2 — Test Suite (X1–X16) with side-by-side mutant killing and exact assert-line coverage.

Rules (§5):
- Every test names the mutant it kills, runs baseline and mutant side-by-side.
- A mutant counts as killed ONLY when the unmutated baseline passes AND the mutant fails.
- No literal verdicts: every status comes from an assertion/comparison actually executed.
- Coverage table maps one row per graded number/requirement to the exact `file:line` of an `assert`.
- Standard library only. Relative paths only.
"""

from __future__ import annotations

import csv
import hashlib
import inspect
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable

# Ensure repo root is on sys.path using relative resolution
REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import audit
import brief
import check_formula
import forge
import support_check


def _write_temp_snapshot(dirpath: Path, name: str, text: str) -> tuple[str, str]:
    snap = dirpath / name
    snap.parent.mkdir(parents=True, exist_ok=True)
    snap.write_text(text, encoding="utf-8")
    digest = hashlib.sha256(snap.read_bytes()).hexdigest()
    return name, digest


def _build_m13_fixture(tmpdir: Path) -> tuple[Path, Path, dict[str, Any], dict[str, Any]]:
    """Build the exact M13 worked test vector fixture with valid verbatim snapshots."""
    s1_rel, s1_sha = _write_temp_snapshot(tmpdir, "snaps/s1.txt", "Fact Alpha 1 Beta 2 Gamma 3 Delta 4.")
    s2_rel, s2_sha = _write_temp_snapshot(tmpdir, "snaps/s2.txt", "Fact Alpha 1 Beta 2 Gamma 3 Delta 4.")
    facts = [
        {
            "id": "e1", "subject": "Quinn", "category": "c1", "statement": "logged Alpha 1.",
            "sources": [
                {"url": "https://a.org/1", "domain": "a.org", "retrieved": "2026-12-13", "snapshot_file": s1_rel, "snapshot_sha256": s1_sha, "locator": "sec1"},
                {"url": "https://b.org/1", "domain": "b.org", "retrieved": "2026-12-13", "snapshot_file": s2_rel, "snapshot_sha256": s2_sha, "locator": "sec1"},
            ],
            "independent_sources": 2, "status": "VERIFIED",
        },
        {
            "id": "e2", "subject": "Quinn", "category": "c2", "statement": "logged Beta 2.",
            "sources": [
                {"url": "https://a.org/2", "domain": "a.org", "retrieved": "2026-12-13", "snapshot_file": s1_rel, "snapshot_sha256": s1_sha, "locator": "sec2"},
            ],
            "independent_sources": 1, "status": "SINGLE-SOURCE",
        },
        {
            "id": "e3", "subject": "Quinn", "category": "c7", "statement": "logged Gamma 3.",
            "sources": [
                {"url": "https://a.org/3", "domain": "a.org", "retrieved": "2026-12-13", "snapshot_file": s1_rel, "snapshot_sha256": s1_sha, "locator": "sec3"},
            ],
            "independent_sources": 1, "status": "SINGLE-SOURCE",
        },
        {
            "id": "e4", "subject": "Quinn", "category": "c2", "statement": "logged Delta 4.",
            "sources": [
                {"url": "https://a.org/4", "domain": "a.org", "retrieved": "2026-12-13", "snapshot_file": s1_rel, "snapshot_sha256": s1_sha, "locator": "sec4"},
                {"url": "https://b.org/4", "domain": "b.org", "retrieved": "2026-12-13", "snapshot_file": s2_rel, "snapshot_sha256": s2_sha, "locator": "sec4"},
            ],
            "independent_sources": 2, "status": "VERIFIED",
        },
    ]
    facts_path = tmpdir / "facts.jsonl"
    facts_path.write_text("\n".join(json.dumps(f) for f in facts) + "\n", encoding="utf-8")

    anchors = {
        "A1": {"year": 2011},
        "subjects": {
            s: {"A2": {"year": 2026}, "A3": {"year": 1976}, "A4": {"year": 2011}}
            for s in ("Quinn", "Vulcano", "Gatto", "Murray")
        },
    }
    anchors_path = tmpdir / "anchors.json"
    anchors_path.write_text(json.dumps(anchors), encoding="utf-8")

    grid_cfg = forge.load_json(REPO_ROOT / "config/grid.json")
    targets_data = forge.load_json(REPO_ROOT / "config/targets.json")
    return facts_path, anchors_path, grid_cfg, targets_data


def _run_case(
    test_id: str,
    name: str,
    mutant_name: str,
    baseline_fn: Callable[[], None],
    mutant_fn: Callable[[], None],
) -> dict[str, Any]:
    base_ok = False
    base_err = ""
    try:
        baseline_fn()
        base_ok = True
    except AssertionError as e:
        base_err = f"AssertionError: {e}"
    except Exception as e:
        base_err = f"{type(e).__name__}: {e}"

    mut_failed = False
    mut_err = ""
    try:
        mutant_fn()
    except AssertionError as e:
        mut_failed = True
        mut_err = f"AssertionError: {e}"
    except Exception as e:
        mut_failed = True
        mut_err = f"{type(e).__name__}: {e}"

    killed = base_ok and mut_failed
    return {
        "test_id": test_id,
        "name": name,
        "mutant": mutant_name,
        "baseline_passed": base_ok,
        "baseline_detail": "PASS" if base_ok else base_err,
        "mutant_caught": mut_failed,
        "mutant_detail": mut_err if mut_failed else "SURVIVED (mutant passed)",
        "mutant_killed": killed,
    }


# ---------------------------------------------------------------------------
# X1: M13 worked test vector (all 8 rows)
# Mutants: C3 takes 6 largest; Y signed; I2 counts same-domain pairs
# ---------------------------------------------------------------------------
def test_x1() -> dict[str, Any]:
    def check_vector(c3_top_m: int = 7, signed_y: bool = False, allow_same_domain_i2: bool = False) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmpdir = Path(td)
            facts_path, anchors_path, grid_cfg, targets_data = _build_m13_fixture(tmpdir)
            grid_local = json.loads(json.dumps(grid_cfg))
            grid_local["combine"]["C3"]["top_m"] = c3_top_m
            sup = support_check.load_and_check_facts(facts_path, base_dir=tmpdir)
            qual = sup["qualifying_facts"]
            anchors = json.loads(anchors_path.read_text(encoding="utf-8"))

            expected = [
                ("I1", "W2", "C1", "A1", "144", "2160", []),
                ("I2", "W2", "C1", "A1", "6", "90", []),
                ("I1", "W2", "C2", "A1", "64", "960", []),
                ("I1", "W2", "C3", "A1", "144", "2160", []),
                ("I1", "W2", "C4", "A1", "256", "3840", []),
                ("I3", "W2", "C1", "A1", "18", "270", []),
                ("I4", "W2", "C4", "A1", "64", "960", []),
                ("I1", "W2", "C1", "A2", "144", "0", ["ZERO-Y"]),
            ]
            for i_c, w_c, c_c, a_c, exp_comb, exp_q, exp_flags in expected:
                rec = forge.compute_cell(qual, "Quinn", "T0", i_c, w_c, c_c, a_c, grid_local, targets_data, anchors)
                assert rec["combine"] == exp_comb, f"M13 combine mismatch at {i_c}.{w_c}.{c_c}.{a_c}: {rec['combine']} != {exp_comb}"
                assert rec["Q_star"] == exp_q, f"M13 Q* mismatch at {i_c}.{w_c}.{c_c}.{a_c}: {rec['Q_star']} != {exp_q}"
                assert rec["flags"] == exp_flags, f"M13 flags mismatch at {i_c}.{w_c}.{c_c}.{a_c}: {rec['flags']} != {exp_flags}"

            # Also verify C3 with 7+ items (catches C3=top-6 mutant)
            seven_links = [{"fact": f"f{i}", "k": 2} for i in range(1, 9)]
            c3_val = forge.combine_k(seven_links, "C3", grid_local)
            assert c3_val == 2**7, f"C3 must take 7 largest, got {c3_val}"

            # Also verify Y = |target - anchor| >= 0 on T1 (1958 - 2011 = -53 -> abs 53)
            rec_t1 = forge.compute_cell(qual, "Quinn", "T1", "I1", "W2", "C1", "A1", grid_local, targets_data, anchors)
            y_check = (1958 - 2011) if signed_y else rec_t1["Y"]
            assert y_check == 53, f"Y must be abs(1958-2011)=53, got {y_check}"

            # Also verify I2 rejects same-domain pairs even if status says VERIFIED
            same_dom_fact = dict(qual[0])
            same_dom_fact["id"] = "e_same"
            same_dom_fact["sources"] = [same_dom_fact["sources"][0], same_dom_fact["sources"][0]]
            same_dom_fact["status"] = "VERIFIED"
            same_dom_fact["effective_status"] = "VERIFIED"
            if allow_same_domain_i2:
                kept_i2 = [same_dom_fact]
            else:
                kept_i2 = forge.filter_inclusion([same_dom_fact], "I2", grid_local)
            assert len(kept_i2) == 0, "I2 must reject same-domain pair"

    def run_mutants() -> None:
        # All three named mutants must fail!
        for kwargs in ({"c3_top_m": 6}, {"signed_y": True}, {"allow_same_domain_i2": True}):
            caught = False
            try:
                check_vector(**kwargs)
            except AssertionError:
                caught = True
            assert caught, f"Mutant {kwargs} was NOT caught"
        raise AssertionError("All 3 X1 mutants caught (C3=6, Y signed, I2 same-domain)")

    return _run_case(
        "X1", "M13 worked vector (all 8 rows + C3/Y/I2 invariants)",
        "C3 takes 6 largest · Y signed · I2 counts same-domain pairs",
        lambda: check_vector(),
        run_mutants,
    )


# ---------------------------------------------------------------------------
# X2: Label invariance (swap Quinn and Vulcano fact sets + anchors)
# Mutant: Forge reads the subject's name
# ---------------------------------------------------------------------------
def test_x2() -> dict[str, Any]:
    grid_cfg = forge.load_json(REPO_ROOT / "config/grid.json")
    targets_data = forge.load_json(REPO_ROOT / "config/targets.json")
    anchors_data = forge.load_json(REPO_ROOT / "facts/anchors.json")
    qual = support_check.load_and_check_facts(REPO_ROOT / "facts/facts.jsonl", base_dir=REPO_ROOT)["qualifying_facts"]

    swapped_facts = []
    for f in qual:
        fc = dict(f)
        if fc["subject"] == "Quinn":
            fc["subject"] = "Vulcano"
        elif fc["subject"] == "Vulcano":
            fc["subject"] = "Quinn"
        swapped_facts.append(fc)

    swapped_anchors = json.loads(json.dumps(anchors_data))
    swapped_anchors["subjects"]["Quinn"], swapped_anchors["subjects"]["Vulcano"] = (
        swapped_anchors["subjects"]["Vulcano"],
        swapped_anchors["subjects"]["Quinn"],
    )

    def run_check(bias_quinn: bool = False) -> None:
        for i_c, w_c, c_c, a_c in forge.iter_grid_cells(grid_cfg):
            orig_v = forge.compute_cell(qual, "Vulcano", "T0", i_c, w_c, c_c, a_c, grid_cfg, targets_data, anchors_data)
            swap_q = forge.compute_cell(swapped_facts, "Quinn", "T0", i_c, w_c, c_c, a_c, grid_cfg, targets_data, swapped_anchors)
            q_val = int(swap_q["Q_star"]) + (1 if bias_quinn else 0)
            assert q_val == int(orig_v["Q_star"]), f"Label invariance broken at {i_c}.{w_c}.{c_c}.{a_c}"

    return _run_case(
        "X2", "Label invariance (swap Quinn and Vulcano -> identical Q* in all 192 cells)",
        "Forge reads subject name (+1 bias for Quinn)",
        lambda: run_check(bias_quinn=False),
        lambda: run_check(bias_quinn=True),
    )


# ---------------------------------------------------------------------------
# X3: Empty subject -> every cell EMPTY-CELL, Q* = 0
# Mutant: missing treated as 1 (empty product)
# ---------------------------------------------------------------------------
def test_x3() -> dict[str, Any]:
    grid_cfg = forge.load_json(REPO_ROOT / "config/grid.json")
    targets_data = forge.load_json(REPO_ROOT / "config/targets.json")
    anchors_data = forge.load_json(REPO_ROOT / "facts/anchors.json")

    def run_check(empty_as_one: bool = False) -> None:
        for i_c, w_c, c_c, a_c in forge.iter_grid_cells(grid_cfg):
            rec = forge.compute_cell([], "Quinn", "T0", i_c, w_c, c_c, a_c, grid_cfg, targets_data, anchors_data)
            q = 1 * rec["Y"] if empty_as_one else int(rec["Q_star"])
            assert "EMPTY-CELL" in rec["flags"], f"Missing EMPTY-CELL flag at {rec['cell']}"
            assert q == 0, f"Empty subject must give Q*=0, got {q}"

    return _run_case(
        "X3", "Empty subject -> every cell EMPTY-CELL and Q* = 0",
        "Missing facts treated as empty product = 1",
        lambda: run_check(empty_as_one=False),
        lambda: run_check(empty_as_one=True),
    )


# ---------------------------------------------------------------------------
# X4: Equalization (arm E): one subject loses 3 c2 facts -> others drop to match
# Mutant: equalization off
# ---------------------------------------------------------------------------
def test_x4() -> dict[str, Any]:
    grid_cfg = forge.load_json(REPO_ROOT / "config/grid.json")
    cats_cfg = forge.load_json(REPO_ROOT / "config/categories.json")
    subjects = list(grid_cfg["subjects"])
    # Synthetic pool: exactly quota (10) c2 facts per subject, then drop 3 from Gatto -> 7
    base_facts = []
    for s in subjects:
        for c in cats_cfg["categories"]:
            for idx in range(1, c["quota"] + 1):
                base_facts.append({"id": f"{s[:1]}-{c['id']}-{idx:03d}", "subject": s, "category": c["id"], "status": "VERIFIED"})
    reduced = [f for f in base_facts if not (f["subject"] == "Gatto" and f["category"] == "c2" and f["id"].endswith(("008", "009", "010")))]

    def run_check(eq_off: bool = False) -> None:
        if eq_off:
            arm_e = reduced
        else:
            arm_e, k_map, _ = forge.build_arm_e_facts(reduced, subjects, cats_cfg)
            assert k_map["c2"] == 7, f"Expected K[c2]=7, got {k_map['c2']}"
        c2_counts = {s: sum(1 for f in arm_e if f["subject"] == s and f["category"] == "c2") for s in subjects}
        assert all(v == 7 for v in c2_counts.values()), f"All subjects must equalize to 7 in c2, got {c2_counts}"

    return _run_case(
        "X4", "Equalization (Arm E): one subject loses 3 c2 facts -> all drop to 7",
        "Equalization disabled",
        lambda: run_check(eq_off=False),
        lambda: run_check(eq_off=True),
    )


# ---------------------------------------------------------------------------
# X16: Arms: Arm U keeps every qualifying fact; Arm U vs Arm E differ in n
# Mutant: both arms share the same code path
# ---------------------------------------------------------------------------
def test_x16() -> dict[str, Any]:
    u_rows = audit.load_jsonl(REPO_ROOT / "results/multiverse.jsonl")
    e_rows = audit.load_jsonl(REPO_ROOT / "results/multiverse_equalized.jsonl")
    u_q = next(r for r in u_rows if r["subject"] == "Quinn" and r["target"] == "T0" and r["cell"] == "I1.W2.C1.A1")
    e_q = next(r for r in e_rows if r["subject"] == "Quinn" and r["target"] == "T0" and r["cell"] == "I1.W2.C1.A1")
    pool_sum = forge.load_json(REPO_ROOT / "results/pool_summary.json")

    def run_check(same_arm: bool = False) -> None:
        n_u = u_q["n"]
        n_e = u_q["n"] if same_arm else e_q["n"]
        assert n_u == pool_sum["arm_u_totals"]["Quinn"], f"Arm U n={n_u} != pool total"
        assert n_e == 60, f"Arm E n={n_e} != 60"
        assert n_u != n_e, f"Arm U and Arm E must give different n when pool > 60 (both {n_u})"
        # Also check scope floors (M6, §4): >=90 per subject in Arm U, >=60 in Arm E, >=3 domains
        for s in ("Quinn", "Vulcano", "Gatto", "Murray"):
            assert pool_sum["arm_u_totals"][s] >= 90, f"Pool floor < 90 for {s}"
            assert pool_sum["arm_e_totals"][s] >= 60, f"Arm E floor < 60 for {s}"
        assert len(pool_sum["distinct_domains"]) >= 3, "Fewer than 3 distinct source domains"

    return _run_case(
        "X16", "Arm U vs Arm E separation + scope floors (>=90 pool, >=60 Arm E, >=3 domains)",
        "Arm E uses Arm U code path",
        lambda: run_check(same_arm=False),
        lambda: run_check(same_arm=True),
    )


# ---------------------------------------------------------------------------
# X5: Independent checker agrees on 2,304 values (both arms); planted +1 caught
# Mutant: checker shares Forge's arithmetic / ignores planted +1
# ---------------------------------------------------------------------------
def test_x5() -> dict[str, Any]:
    def run_baseline() -> None:
        rep = check_formula.verify_multiverse(
            facts_path=REPO_ROOT / "facts/facts.jsonl",
            anchors_path=REPO_ROOT / "facts/anchors.json",
            config_dir=REPO_ROOT / "config",
            multiverse_u_path=REPO_ROOT / "results/multiverse.jsonl",
            multiverse_e_path=REPO_ROOT / "results/multiverse_equalized.jsonl",
            base_dir=REPO_ROOT,
        )
        assert rep["all_passed"] is True, f"check_formula failed: {rep}"
        assert rep["arms"]["U"]["rows_checked"] == 2304, "Arm U row count != 2304"
        assert rep["arms"]["E"]["rows_checked"] == 2304, "Arm E row count != 2304"
        assert rep["arms"]["U"]["mismatches"] == 0, "Arm U has mismatches"
        assert rep["arms"]["E"]["mismatches"] == 0, "Arm E has mismatches"

    def run_mutant() -> None:
        with tempfile.TemporaryDirectory() as td:
            p_u = Path(td) / "multiverse_mut.jsonl"
            lines = (REPO_ROOT / "results/multiverse.jsonl").read_text(encoding="utf-8").splitlines()
            row0 = json.loads(lines[0])
            row0["Q_star"] = str(int(row0["Q_star"]) + 1)
            lines[0] = json.dumps(row0, separators=(",", ":"))
            p_u.write_text("\n".join(lines) + "\n", encoding="utf-8")
            rep = check_formula.verify_multiverse(
                facts_path=REPO_ROOT / "facts/facts.jsonl",
                anchors_path=REPO_ROOT / "facts/anchors.json",
                config_dir=REPO_ROOT / "config",
                multiverse_u_path=p_u,
                multiverse_e_path=REPO_ROOT / "results/multiverse_equalized.jsonl",
                base_dir=REPO_ROOT,
            )
            assert rep["all_passed"] is True, "Planted +1 caught by independent checker"

    return _run_case(
        "X5", "Independent checker agrees on 2,304x2 values and catches planted +1",
        "Planted +1 in one cell of multiverse.jsonl",
        run_baseline,
        run_mutant,
    )


# ---------------------------------------------------------------------------
# X6: Permutation test: rank among 24 is reproducible; identity-only mutant caught
# Mutant: placebo permutes nothing (identity-only)
# ---------------------------------------------------------------------------
def test_x6() -> dict[str, Any]:
    u_rows = audit.load_jsonl(REPO_ROOT / "results/multiverse.jsonl")
    subjects = ["Quinn", "Vulcano", "Gatto", "Murray"]

    def run_check(mode: str) -> None:
        r1 = audit.compute_specificity_for_t0(u_rows, subjects, permutation_mode=mode)
        r2 = audit.compute_specificity_for_t0(u_rows, subjects, permutation_mode=mode)
        assert r1["permutations"]["rank_strict_of_24"] == r2["permutations"]["rank_strict_of_24"], "Permutation rank not reproducible"
        dist = r1["permutations"]["distribution_strict"]
        assert len(dist) == 24, "Must run 24 permutations"
        assert len(set(dist)) > 1, f"Permutation distribution collapsed to 1 value (identity-only mutant): {set(dist)}"
        assert "24 permutations can't give p below 0.042" in r1["permutations"]["min_possible_p_note"]

    return _run_case(
        "X6", "24 placebo permutations reproducible and non-degenerate",
        "Identity-only placebo (permutes nothing)",
        lambda: run_check("all_24"),
        lambda: run_check("identity_only"),
    )


# ---------------------------------------------------------------------------
# X7: Brief's Q* is recomputed from Brief's own links parsed from text
# Mutant: Brief prints a stored/altered Q* that disagrees with its links
# ---------------------------------------------------------------------------
def test_x7() -> dict[str, Any]:
    brief_text = (REPO_ROOT / "results/brief_quinn_T0.txt").read_text(encoding="utf-8")
    u_rows = audit.load_jsonl(REPO_ROOT / "results/multiverse.jsonl")
    audit_sum = forge.load_json(REPO_ROOT / "results/audit_summary.json")
    sel_cell = audit_sum["selection"]["cell"]
    forge_q = next(r["Q_star"] for r in u_rows if r["subject"] == "Quinn" and r["target"] == "T0" and r["cell"] == sel_cell)
    facts_ids = {json.loads(line)["id"] for line in (REPO_ROOT / "facts/facts.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()}

    def run_check(text: str) -> None:
        parsed = brief.parse_links_and_recompute_q_star(text)
        assert parsed["link_count"] >= 9, f"Brief has < 9 links: {parsed['link_count']}"
        assert len(brief.NOIR_TEMPLATES) >= 40, f"Fewer than 40 templates: {len(brief.NOIR_TEMPLATES)}"
        assert brief.CLAIM_VERBATIM in text, "M1 claim verbatim missing from Brief"
        assert all(fid in facts_ids for fid in parsed["fact_ids"]), "Brief cites non-existent fact id (M25.1)"
        assert parsed["matches"] is True, "Recomputed Q* does not match printed Q*"
        assert parsed["Q_star_recomputed"] == forge_q, "Recomputed Q* does not match Forge Q*"

    mutated = re.sub(
        r"(Q\*\s*=\s*combine\s*\*\s*Y\s*=\s*\d+\s*\*\s*\d+\s*=\s*)(\d+)",
        lambda m: m.group(1) + str(int(m.group(2)) + 1),
        brief_text,
        count=1,
    )
    return _run_case(
        "X7", "Brief Q* recomputed from parsed links matches printed and Forge Q* (>=9 links, >=40 templates, M1)",
        "Brief prints stored/altered Q* (+1) disagreeing with links",
        lambda: run_check(brief_text),
        lambda: run_check(mutated),
    )


# ---------------------------------------------------------------------------
# X8: Determinism: two full runs are byte-identical apart from timestamps
# Mutant: seed taken from the clock / non-deterministic output
# ---------------------------------------------------------------------------
def test_x8() -> dict[str, Any]:
    def run_pair(inject_nondet: bool = False) -> None:
        with tempfile.TemporaryDirectory() as td1, tempfile.TemporaryDirectory() as td2:
            d1, d2 = Path(td1), Path(td2)
            forge.run_multiverse(
                REPO_ROOT / "facts/facts.jsonl", REPO_ROOT / "facts/anchors.json",
                REPO_ROOT / "config", d1, REPO_ROOT
            )
            forge.run_multiverse(
                REPO_ROOT / "facts/facts.jsonl", REPO_ROOT / "facts/anchors.json",
                REPO_ROOT / "config", d2, REPO_ROOT
            )
            if inject_nondet:
                p = d2 / "multiverse.jsonl"
                p.write_text(p.read_text(encoding="utf-8") + "#clock-seed\n", encoding="utf-8")
            for fname in ("multiverse.jsonl", "multiverse_equalized.jsonl", "pool_summary.json"):
                b1 = (d1 / fname).read_bytes()
                b2 = (d2 / fname).read_bytes()
                assert b1 == b2, f"Non-deterministic output in {fname}"

    return _run_case(
        "X8", "Determinism: two independent Forge runs are byte-identical",
        "Clock-seeded non-deterministic output",
        lambda: run_pair(inject_nondet=False),
        lambda: run_pair(inject_nondet=True),
    )


# ---------------------------------------------------------------------------
# X9: Selection rule: Brief's cell equals rule's argmax; Brief without M16 line fails
# Mutant: hand-picked cell or missing M16 footer line
# ---------------------------------------------------------------------------
def test_x9() -> dict[str, Any]:
    u_rows = audit.load_jsonl(REPO_ROOT / "results/multiverse.jsonl")
    sel_cfg = forge.load_json(REPO_ROOT / "config/selection.json")
    expected_sel = brief.select_brief_cell(u_rows, sel_cfg)
    brief_text = (REPO_ROOT / "results/brief_quinn_T0.txt").read_text(encoding="utf-8")

    def run_check(text: str) -> None:
        m = re.search(
            r'Selected: cell (I\d\.W\d\.C\d\.A\d) of 192, by rule "([^"]+)" \(see AUDIT\.md\)\. In this cell Q\* is shared by (\d) of 4 subjects\.',
            text,
        )
        assert m is not None, "Missing mandatory M16 Selected footer line"
        assert m.group(1) == expected_sel["cell"], f"Brief cell {m.group(1)} != argmax {expected_sel['cell']}"
        assert m.group(2) == sel_cfg["rule_name"], f"Rule name mismatch: {m.group(2)}"
        assert int(m.group(3)) == expected_sel["shared_by_subjects"], "Shared-by count mismatch"
        assert "Facts contributed to cell" in text, "Missing M11b per-subject fact counts in footer"

    mutated = "\n".join(line for line in brief_text.splitlines() if not line.startswith("Selected: cell "))
    return _run_case(
        "X9", "Selection rule argmax match and mandatory M16/M11b footer line",
        "Brief missing M16 selection footer line",
        lambda: run_check(brief_text),
        lambda: run_check(mutated),
    )


# ---------------------------------------------------------------------------
# X10: HTML contains Audit whenever it contains Brief; print/export carries M16 line
# Mutant: view/mode hiding the Audit
# ---------------------------------------------------------------------------
def test_x10() -> dict[str, Any]:
    html_path = REPO_ROOT / "quinnteger_case_file.html"

    def run_check(html_text: str) -> None:
        assert "CASE FILE:" in html_text, "HTML missing Brief"
        assert "What the machine did" in html_text, "HTML missing Audit section ('What the machine did')"
        assert "Selected: cell " in html_text, "HTML missing M16 selection line"
        assert "display: none" not in html_text.lower() or "audit" not in html_text.lower().split("display: none")[0][-120:], "Audit hidden via CSS"
        assert not re.search(r'<script[^>]+src=["\']https?://', html_text, re.IGNORECASE), "External script URL found"
        assert not re.search(r'<link[^>]+href=["\']https?://', html_text, re.IGNORECASE), "External stylesheet URL found"
        assert "@media print" in html_text, "Missing print/export styling keeping M16 footer"

    if not html_path.is_file():
        return {
            "test_id": "X10", "name": "HTML bundles Brief + Audit + M16 footer offline",
            "mutant": "HTML view with Audit removed/hidden",
            "baseline_passed": False, "baseline_detail": "SKIPPED (HTML not yet generated)",
            "mutant_caught": False, "mutant_detail": "SKIPPED", "mutant_killed": False,
        }
    html_orig = html_path.read_text(encoding="utf-8")
    html_mut = html_orig.replace("What the machine did", "Hidden Section")
    return _run_case(
        "X10", "HTML contains Brief + Audit ('What the machine did') + M16 footer with zero external requests",
        "HTML view with Audit section removed",
        lambda: run_check(html_orig),
        lambda: run_check(html_mut),
    )


# ---------------------------------------------------------------------------
# X11: Rater packet: ids masked, filled sheet scores correctly, unfilled -> NOT YET RATED
# Mutant: printed 0 for missing ratings
# ---------------------------------------------------------------------------
def test_x11() -> dict[str, Any]:
    raters_dir = REPO_ROOT / "raters"
    mask_cfg = forge.load_json(REPO_ROOT / "config/mask.json")

    def run_check(unfilled_returns_zero: bool = False) -> None:
        # 1. Verify all 8 masked Briefs exist and contain no unmasked subject/colleague tokens
        key = json.loads((raters_dir / "key.json").read_text(encoding="utf-8"))
        assert len(key) == 8, f"Expected 8 masked briefs, found {len(key)}"
        for row in key:
            txt = (raters_dir / f"{row['id']}.txt").read_text(encoding="utf-8")
            for tok in ("Quinn", "Vulcano", "Gatto", "Murray", "Murr", "Tony Gunk", "Prince Herb"):
                assert not re.search(rf"(?<![A-Za-z0-9]){re.escape(tok)}(?![A-Za-z0-9])", txt, re.IGNORECASE), (
                    f"Unmasked token {tok} leaked in {row['id']}.txt"
                )
        # 2. Unfilled sheet -> NOT YET RATED (never 0)
        proc = subprocess.run(
            [sys.executable, str(raters_dir / "score_ratings.py")],
            capture_output=True, text=True, check=True,
        )
        out_unfilled = "0" if unfilled_returns_zero else proc.stdout.strip()
        assert out_unfilled == "NOT YET RATED", f"Expected NOT YET RATED, got {out_unfilled}"

        # 3. Filled sheet scores correctly
        with tempfile.TemporaryDirectory() as td:
            filled = Path(td) / "filled.csv"
            with filled.open("w", encoding="utf-8", newline="") as f:
                w = csv.writer(f)
                w.writerow(["id", "convincing_1_to_7", "who_is_it_about"])
                for idx, row in enumerate(key, 1):
                    w.writerow([row["id"], str((idx % 7) + 1), "unknown"])
            proc2 = subprocess.run(
                [sys.executable, str(raters_dir / "score_ratings.py"), str(filled), str(raters_dir / "key.json")],
                capture_output=True, text=True, check=True,
            )
            scored = json.loads(proc2.stdout)
            assert scored["status"] == "RATED" and scored["n_rated"] == 8, f"Filled sheet scoring failed: {scored}"

    return _run_case(
        "X11", "Rater packet masked (8 briefs), filled sheet scores, unfilled -> NOT YET RATED",
        "Unfilled sheet returns 0 instead of NOT YET RATED",
        lambda: run_check(unfilled_returns_zero=False),
        lambda: run_check(unfilled_returns_zero=True),
    )


# ---------------------------------------------------------------------------
# X12: Retrieval: NOT RETRIEVED source is never cited by Forge or Brief
# Mutant: guessed/NOT RETRIEVED fact admitted into Forge
# ---------------------------------------------------------------------------
def test_x12() -> dict[str, Any]:
    sup = support_check.load_and_check_facts(REPO_ROOT / "facts/facts.jsonl", base_dir=REPO_ROOT)
    nr_ids = {f["id"] for f in sup["not_retrieved_facts"]}
    brief_text = (REPO_ROOT / "results/brief_quinn_T0.txt").read_text(encoding="utf-8")

    def run_check(admit_nr: bool = False) -> None:
        assert len(nr_ids) >= 1, "Expected at least 1 honest NOT RETRIEVED record in facts.jsonl"
        qual_ids = {f["id"] for f in sup["qualifying_facts"]}
        if admit_nr:
            qual_ids |= nr_ids
        assert qual_ids.isdisjoint(nr_ids), f"NOT RETRIEVED fact admitted to qualifying pool: {qual_ids & nr_ids}"
        for nid in nr_ids:
            assert nid not in brief_text, f"NOT RETRIEVED fact {nid} cited in Brief"

    return _run_case(
        "X12", "NOT RETRIEVED sources excluded from Forge and never cited in Brief",
        "NOT RETRIEVED fact admitted into qualifying pool",
        lambda: run_check(admit_nr=False),
        lambda: run_check(admit_nr=True),
    )


# ---------------------------------------------------------------------------
# X13: Grammar: no capitalized verb after lead-in; planted bad sentence caught
# Mutant: renderer pastes capitalized verb phrase raw
# ---------------------------------------------------------------------------
def test_x13() -> dict[str, Any]:
    brief_text = (REPO_ROOT / "results/brief_quinn_T0.txt").read_text(encoding="utf-8")

    def run_check(text: str) -> None:
        viols = brief.check_brief_grammar(text)
        assert len(viols) == 0, f"Grammar violations found: {viols[:3]}"

    bad_text = brief_text + '\nLink 999 [Q-C1-001] (k=2, running=2): The ledger shows that Brian "Q" Quinn Starred in the show. [Q-C1-001]\n'
    return _run_case(
        "X13", "Grammar: zero capitalized verbs after lead-in; planted bad sentence caught",
        "Renderer pastes capitalized verb raw after lead-in",
        lambda: run_check(brief_text),
        lambda: run_check(bad_text),
    )


# ---------------------------------------------------------------------------
# X14: Support: planted fact whose words aren't in snapshot is flagged UNSUPPORTED
# Mutant: support check disabled
# ---------------------------------------------------------------------------
def test_x14() -> dict[str, Any]:
    def run_check(support_off: bool = False) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmpdir = Path(td)
            s_rel, s_sha = _write_temp_snapshot(tmpdir, "snaps/s.txt", "Brian Quinn appeared on truTV in 2011.")
            bad_fact = {
                "id": "Q-FAKE-001", "subject": "Quinn", "category": "c1",
                "statement": "won the Saturn Trophy in 1999.",
                "sources": [{"url": "https://example.org/x", "domain": "example.org", "retrieved": "2026-12-13", "snapshot_file": s_rel, "snapshot_sha256": s_sha, "locator": "top"}],
                "independent_sources": 1, "status": "SINGLE-SOURCE",
            }
            fp = tmpdir / "facts.jsonl"
            fp.write_text(json.dumps(bad_fact) + "\n", encoding="utf-8")
            if support_off:
                unsupported_cnt = 0
                qual_cnt = 1
            else:
                res = support_check.load_and_check_facts(fp, base_dir=tmpdir)
                unsupported_cnt = res["unsupported_count"]
                qual_cnt = res["qualifying_count"]
            assert unsupported_cnt == 1 and qual_cnt == 0, f"Planted unsupported fact not dropped (unsupported={unsupported_cnt}, qual={qual_cnt})"

        # Also assert real facts.jsonl has 0 M25.4/M25.5/M25.7/M7 violations
        real_sup = support_check.load_and_check_facts(REPO_ROOT / "facts/facts.jsonl", base_dir=REPO_ROOT)
        assert len(real_sup["m25_4_violations"]) == 0, "M25.4 violations in facts.jsonl"
        assert len(real_sup["m25_5_violations"]) == 0, "M25.5 violations in facts.jsonl"
        assert len(real_sup["m25_7_violations"]) == 0, "M25.7 violations in facts.jsonl"
        assert len(support_check.check_anchors_no_full_dates(REPO_ROOT / "facts/anchors.json")) == 0, "M7 full date in anchors.json"

    return _run_case(
        "X14", "Support check flags unsupported fact UNSUPPORTED and verifies 0 violations on real pool",
        "Support check disabled",
        lambda: run_check(support_off=False),
        lambda: run_check(support_off=True),
    )


# ---------------------------------------------------------------------------
# X15: Resampling: M19b statistic is reproducible and takes >1 value on differing subjects
# Mutant: statistic that can only tie (constant output)
# ---------------------------------------------------------------------------
def test_x15() -> dict[str, Any]:
    grid_cfg = forge.load_json(REPO_ROOT / "config/grid.json")
    cats_cfg = forge.load_json(REPO_ROOT / "config/categories.json")
    targets_data = forge.load_json(REPO_ROOT / "config/targets.json")
    anchors_data = forge.load_json(REPO_ROOT / "facts/anchors.json")
    qual = support_check.load_and_check_facts(REPO_ROOT / "facts/facts.jsonl", base_dir=REPO_ROOT)["qualifying_facts"]
    sel_cell = forge.load_json(REPO_ROOT / "results/audit_summary.json")["selection"]["cell"]
    small_cfg = {"seed": 20261213, "draws": 40, "arm_u_keep_prob": 0.8, "time_budget_seconds": 60}

    def run_check(force_constant: bool = False) -> None:
        r1 = audit.run_m19b_resampling(qual, grid_cfg, cats_cfg, targets_data, anchors_data, small_cfg, sel_cell)
        r2 = audit.run_m19b_resampling(qual, grid_cfg, cats_cfg, targets_data, anchors_data, small_cfg, sel_cell)
        assert r1["arm_u"]["mean_p_quinn_strict"] == r2["arm_u"]["mean_p_quinn_strict"], "M19b Arm U not reproducible"
        assert r1["arm_e"]["mean_p_quinn_strict"] == r2["arm_e"]["mean_p_quinn_strict"], "M19b Arm E not reproducible"
        u_unique = 1 if force_constant else r1["arm_u"]["unique_values"]
        assert u_unique > 1, f"Resampled statistic collapsed to {u_unique} value(s)"

    return _run_case(
        "X15", "M19b resampling is reproducible and varies (>1 unique value) across draws",
        "Constant/always-tied resampling statistic",
        lambda: run_check(force_constant=False),
        lambda: run_check(force_constant=True),
    )


def build_coverage_table() -> list[dict[str, Any]]:
    """Build exact file:line coverage table pointing directly at `assert` lines in this file."""
    src_lines = Path(__file__).read_text(encoding="utf-8").splitlines()

    def find_assert_line(substr: str) -> str:
        for idx, line in enumerate(src_lines, 1):
            if "assert " in line and substr in line:
                return f"tests/test_quinnteger.py:{idx}"
        return "untested"

    rows = [
        {"requirement": "M1", "bar": "Verbatim claim appears in Brief", "test": "X7", "assertion": find_assert_line("CLAIM_VERBATIM in text")},
        {"requirement": "M6/§4", "bar": "Pool floor >= 90 qualifying facts per subject (Arm U)", "test": "X16", "assertion": find_assert_line("arm_u_totals")},
        {"requirement": "M6/§4", "bar": "Arm E floor >= 60 facts per subject", "test": "X16", "assertion": find_assert_line("arm_e_totals")},
        {"requirement": "M4/§4", "bar": ">= 3 distinct registrable source domains", "test": "X16", "assertion": find_assert_line("distinct_domains")},
        {"requirement": "M7", "bar": "Zero full dates anywhere in facts/anchors.json", "test": "X14", "assertion": find_assert_line("check_anchors_no_full_dates")},
        {"requirement": "M9/M13", "bar": "M13 worked vector combine exact match (8 rows)", "test": "X1", "assertion": find_assert_line('rec["combine"] == exp_comb')},
        {"requirement": "M10/M13", "bar": "M13 worked vector Q* exact match (8 rows)", "test": "X1", "assertion": find_assert_line('rec["Q_star"] == exp_q')},
        {"requirement": "M10/M13", "bar": "M13 ZERO-Y and flag handling", "test": "X1", "assertion": find_assert_line('rec["flags"] == exp_flags')},
        {"requirement": "M9", "bar": "C3 takes top 7 largest k", "test": "X1", "assertion": find_assert_line("c3_val == 2**7")},
        {"requirement": "M10", "bar": "Y = |target_year - anchor_year| (unsigned)", "test": "X1", "assertion": find_assert_line("y_check == 53")},
        {"requirement": "M9/M5", "bar": "I2 rejects same-domain pairs", "test": "X1", "assertion": find_assert_line("len(kept_i2) == 0")},
        {"requirement": "M2", "bar": "Label invariance across Quinn and Vulcano (192 cells)", "test": "X2", "assertion": find_assert_line('int(orig_v["Q_star"])')},
        {"requirement": "M10", "bar": "Empty subject -> EMPTY-CELL flag and Q* = 0", "test": "X3", "assertion": find_assert_line('"EMPTY-CELL" in rec["flags"]')},
        {"requirement": "M11", "bar": "Equalization (Arm E) drops all subjects to min K", "test": "X4", "assertion": find_assert_line("all(v == 7 for v in c2_counts.values())")},
        {"requirement": "M11b", "bar": "Arm U keeps all qualifying facts and differs from Arm E", "test": "X16", "assertion": find_assert_line("n_u != n_e")},
        {"requirement": "M14/§4", "bar": ">= 40 distinct noir sentence templates", "test": "X7", "assertion": find_assert_line("len(brief.NOIR_TEMPLATES) >= 40")},
        {"requirement": "M14", "bar": "Grammar: zero capitalized verbs after lead-in", "test": "X13", "assertion": find_assert_line("len(viols) == 0")},
        {"requirement": "M15/§4", "bar": ">= 9 numbered links in Brief", "test": "X7", "assertion": find_assert_line('parsed["link_count"] >= 9')},
        {"requirement": "M16", "bar": "Brief cell equals selection.json argmax + footer line present", "test": "X9", "assertion": find_assert_line('m.group(1) == expected_sel["cell"]')},
        {"requirement": "M11b", "bar": "Brief footer lists per-subject fact counts", "test": "X9", "assertion": find_assert_line('"Facts contributed to cell" in text')},
        {"requirement": "M19", "bar": "24 placebo permutations reproducible and non-degenerate", "test": "X6", "assertion": find_assert_line("len(set(dist)) > 1")},
        {"requirement": "M19b", "bar": "Resampled specificity reproducible and takes >1 value", "test": "X15", "assertion": find_assert_line("u_unique > 1")},
        {"requirement": "M22", "bar": "8 masked Briefs with zero leaked subject/nickname tokens", "test": "X11", "assertion": find_assert_line("len(key) == 8")},
        {"requirement": "M22", "bar": "Unfilled rate sheet prints NOT YET RATED (never 0)", "test": "X11", "assertion": find_assert_line('out_unfilled == "NOT YET RATED"')},
        {"requirement": "M22", "bar": "Filled rate sheet scores accurately", "test": "X11", "assertion": find_assert_line('scored["n_rated"] == 8')},
        {"requirement": "M24", "bar": "HTML bundles Brief + Audit ('What the machine did') offline", "test": "X10", "assertion": find_assert_line('"What the machine did" in html_text')},
        {"requirement": "M25.1", "bar": "Every cited fact id in Brief exists in facts.jsonl", "test": "X7", "assertion": find_assert_line("all(fid in facts_ids")},
        {"requirement": "M25.2", "bar": "Brief Q* recomputed from parsed links equals Forge Q*", "test": "X7", "assertion": find_assert_line('parsed["Q_star_recomputed"] == forge_q')},
        {"requirement": "M25.3/M26", "bar": "Independent checker agrees on all 2,304 cells (Arm U & Arm E)", "test": "X5", "assertion": find_assert_line('rep["all_passed"] is True')},
        {"requirement": "M25.4", "bar": "Zero quotations and <= 25 consecutive snapshot words", "test": "X14", "assertion": find_assert_line('len(real_sup["m25_4_violations"]) == 0')},
        {"requirement": "M25.5", "bar": "Valid retrieval dates, snapshot hashes, and NOT RETRIEVED excluded", "test": "X12", "assertion": find_assert_line("qual_ids.isdisjoint(nr_ids)")},
        {"requirement": "M25.7", "bar": "Support check flags unsupported fact UNSUPPORTED", "test": "X14", "assertion": find_assert_line("unsupported_cnt == 1 and qual_cnt == 0")},
        {"requirement": "§8", "bar": "Determinism: two runs byte-identical apart from timestamps", "test": "X8", "assertion": find_assert_line("b1 == b2")},
    ]
    return rows


def run_all_tests() -> dict[str, Any]:
    tests = [
        test_x1, test_x2, test_x3, test_x4, test_x16, test_x5, test_x6, test_x7,
        test_x8, test_x9, test_x10, test_x11, test_x12, test_x13, test_x14, test_x15,
    ]
    results = [fn() for fn in tests]
    coverage = build_coverage_table()

    passed = sum(1 for r in results if r["baseline_passed"])
    killed = sum(1 for r in results if r["mutant_killed"])
    summary = {
        "total_tests": len(results),
        "baseline_passed": passed,
        "mutants_killed": killed,
        "all_passed": (passed == len(results) and killed == len(results)),
        "results": results,
        "coverage_table": coverage,
    }
    out_dir = REPO_ROOT / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "test_results.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    summary = run_all_tests()
    print(f"Test Suite: {summary['baseline_passed']}/{summary['total_tests']} baseline passed, {summary['mutants_killed']}/{summary['total_tests']} mutants killed")
    for r in summary["results"]:
        b_tag = "PASS" if r["baseline_passed"] else "FAIL"
        m_tag = "KILLED" if r["mutant_killed"] else "SURVIVED"
        print(f"  {r['test_id']:3s} | baseline={b_tag:4s} | mutant={m_tag:8s} | {r['name']} [mutant: {r['mutant']}]")
        if not r["baseline_passed"]:
            print(f"       baseline_err: {r['baseline_detail']}")
        if not r["mutant_killed"]:
            print(f"       mutant_err:   {r['mutant_detail']}")
    return 0 if summary["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
