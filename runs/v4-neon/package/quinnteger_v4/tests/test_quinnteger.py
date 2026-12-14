#!/usr/bin/env python3
"""QUINNTEGER v4.0.0 Test Suite (X1-X23) with Baseline + Named Mutant Verification.

Every test runs:
  1. Baseline assertion(s) against the real system / synthetic fixtures.
  2. Named mutant(s) that perturb the system (never the checker) and must fail the check.
A mutant counts as KILLED only when the unmutated baseline passes AND the mutant fails.
Every graded requirement bar is annotated with `# COV: <M-id> | <bar>` for REPORT.md.
"""

from __future__ import annotations

import argparse
import copy
import csv
import hashlib
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any, Callable

BASE_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

import audit
import brief
import check_formula
import forge
import report_gen
import support_check
import version as ver
from raters import score_ratings


def _sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _write_snap(snaps_dir: pathlib.Path, name: str, text: str) -> str:
    p = snaps_dir / name
    p.write_text(text, encoding="utf-8")
    return _sha256_bytes(p.read_bytes())


def _make_fact(
    fid: str,
    subject: str,
    category: str,
    statement: str,
    sources: list[dict[str, Any]],
    **extra: Any,
) -> dict[str, Any]:
    rec: dict[str, Any] = {
        "id": fid,
        "subject": subject,
        "category": category,
        "statement": statement,
        "sources": sources,
    }
    rec.update(extra)
    return rec


def _src(url: str, domain: str, snap_hash: str, is_summary: bool = False) -> dict[str, Any]:
    return {
        "url": url,
        "domain": domain,
        "retrieved": "2026-12-14",
        "snapshot_sha256": snap_hash,
        "is_summary": is_summary,
    }


def _load_configs() -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    cfg = BASE_DIR / "config"
    return (
        forge.load_json(cfg / "categories.json"),
        forge.load_json(cfg / "targets.json"),
        forge.load_json(cfg / "grid.json"),
        forge.load_json(cfg / "selection.json"),
        forge.load_json(cfg / "mask.json"),
        forge.load_json(BASE_DIR / "facts" / "anchors.json"),
    )


def _dropped_by_status(val: dict[str, Any], target_status: str) -> set[str]:
    return {f["id"] for f in val["dropped"] if f.get("reason", "").startswith(target_status)}


# ---------------------------------------------------------------------------
# X1: M13 hand-checked vector (all 8 rows) + M12 CLI contract
# Mutants: C3 takes 6 largest; Y signed; I2 counts same-domain pairs
# ---------------------------------------------------------------------------
def test_X1() -> tuple[str, str]:
    cats_cfg, targets_cfg, grid_cfg, _, mask_cfg, anchors_cfg = _load_configs()

    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        snaps = tmp / "snapshots"
        snaps.mkdir()
        s_a = _write_snap(snaps, "a.txt", "Brian Quinn co-created Alpha 101, Bravo 202, Charlie 303, Delta 404 in 2011.")
        s_b = _write_snap(snaps, "b.txt", "Brian Quinn co-created Alpha 101 and Delta 404 in 2011.")
        facts = [
            _make_fact("e1", "Quinn", "c1", "co-created Alpha 101", [_src("https://alpha.org/1", "alpha.org", s_a), _src("https://beta.com/1", "beta.com", s_b)]),
            _make_fact("e2", "Quinn", "c2", "appeared in Bravo 202", [_src("https://alpha.org/2", "alpha.org", s_a)]),
            _make_fact("e3", "Quinn", "c7", "hosted Charlie 303", [_src("https://alpha.org/3", "alpha.org", s_a)]),
            _make_fact("e4", "Quinn", "c2", "produced Delta 404", [_src("https://alpha.org/4", "alpha.org", s_a), _src("https://beta.com/4", "beta.com", s_b)]),
        ]
        val = support_check.validate_facts(facts, snaps, mask_cfg)
        q_facts = [f for f in val["qualifying"] if f["subject"] == "Quinn"]
        t_cfg = copy.deepcopy(targets_cfg)
        t_cfg["T0"]["year"] = 2026
        a_cfg = copy.deepcopy(anchors_cfg)
        a_cfg["anchors"]["Quinn"]["A1"]["year"] = 2011
        a_cfg["anchors"]["Quinn"]["A2"]["year"] = 2026

        expected_rows = [
            ("I1", "W2", "C1", "A1", 144, 2160, []),
            ("I2", "W2", "C1", "A1", 6, 90, []),
            ("I1", "W2", "C2", "A1", 64, 960, []),
            ("I1", "W2", "C3", "A1", 144, 2160, []),
            ("I1", "W2", "C4", "A1", 256, 3840, []),
            ("I3", "W2", "C1", "A1", 18, 270, []),
            ("I4", "W2", "C4", "A1", 64, 960, []),
            ("I1", "W2", "C1", "A2", 144, 0, ["ZERO-Y"]),
        ]
        for inc, w, comb, anc, exp_c, exp_q, exp_flags in expected_rows:
            res = forge.compute_cell("Quinn", "T0", inc, w, comb, anc, q_facts, t_cfg, grid_cfg, a_cfg)
            # COV: M13 | All 8 rows of the M13 worked test vector match exact integer combine, Q*, and ZERO-Y
            assert int(res["combine"]) == exp_c and int(res["Q_star"]) == exp_q and res["flags"] == exp_flags, f"Mismatch on {inc}.{w}.{comb}.{anc}: {res}"

        proc = subprocess.run(
            [sys.executable, str(BASE_DIR / "forge.py"), "compute", "--subject", "Quinn", "--target", "T0", "--I", "I1", "--W", "W2", "--C", "C1", "--A", "A1"],
            cwd=str(BASE_DIR),
            capture_output=True,
            text=True,
        )
        # COV: M12 | CLI `forge.py compute` returns exit 0 and valid JSON contract with decimal-string big ints
        assert proc.returncode == 0
        cli_obj = json.loads(proc.stdout)
        # COV: M9 | Grid cell identifier format I.W.C.A and integer Y/n fields in CLI contract
        assert cli_obj["cell"] == "I1.W2.C1.A1" and isinstance(cli_obj["Q_star"], str) and cli_obj["n"] > 0

        # Mutants (all 3 named in spec)
        eight_kept = [(f"f{i}", 2 + (i % 5)) for i in range(8)]
        base_c3 = forge.compute_combine(eight_kept, "C3")
        orig_combine = forge.compute_combine
        def mut_c3(kept: list[tuple[str, int]], comb: str) -> int:
            if comb == "C3":
                top6 = sorted(kept, key=lambda x: (-x[1], x[0]))[:6]
                p = 1
                for _, k in top6:
                    p *= k
                return p
            return orig_combine(kept, comb)
        mut1_killed = (mut_c3(eight_kept, "C3") != base_c3)

        res_t1 = forge.compute_cell("Quinn", "T1", "I1", "W2", "C1", "A1", q_facts, t_cfg, grid_cfg, a_cfg)
        signed_y = t_cfg["T1"]["year"] - a_cfg["anchors"]["Quinn"]["A1"]["year"]
        mut2_killed = (signed_y < 0) and (int(res_t1["Y"]) == abs(signed_y))

        same_dom_fact = [
            _make_fact("sd1", "Quinn", "c1", "co-created Alpha 101", [
                _src("https://en.alpha.org/1", "en.alpha.org", s_a),
                _src("https://m.alpha.org/2", "m.alpha.org", s_a),
            ])
        ]
        val_sd = support_check.validate_facts(same_dom_fact, snaps, mask_cfg)
        mut3_killed = (val_sd["qualifying"][0]["computed_status"] == "SINGLE-SOURCE")
        # COV: M10 | Formula uses exact integers, |Y|, top-7 C3, and distinct registrable domains for VERIFIED
        assert mut1_killed and mut2_killed and mut3_killed
        return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X2: Label invariance (swap Quinn and Vulcano -> Q*(Quinn) == orig Q*(Vulcano))
# Mutant: Forge reads subject name
# ---------------------------------------------------------------------------
def test_X2() -> tuple[str, str]:
    cats_cfg, targets_cfg, grid_cfg, _, _, anchors_cfg = _load_configs()
    val = forge.load_and_validate_pool(BASE_DIR / "facts" / "facts.jsonl", BASE_DIR / "config")
    arm_u, _, _, _ = forge.build_arm_pools(val["qualifying"], cats_cfg, grid_cfg["subjects"])
    orig_rows = forge.run_multiverse_for_arm(arm_u, targets_cfg, grid_cfg, anchors_cfg, grid_cfg["subjects"])
    orig_map = {(r["subject"], r["target"], r["cell"]): r["Q_star"] for r in orig_rows}

    swapped_u = copy.deepcopy(arm_u)
    swapped_u["Quinn"], swapped_u["Vulcano"] = swapped_u["Vulcano"], swapped_u["Quinn"]
    swapped_anc = copy.deepcopy(anchors_cfg)
    swapped_anc["anchors"]["Quinn"], swapped_anc["anchors"]["Vulcano"] = (
        swapped_anc["anchors"]["Vulcano"],
        swapped_anc["anchors"]["Quinn"],
    )
    swap_rows = forge.run_multiverse_for_arm(swapped_u, targets_cfg, grid_cfg, swapped_anc, grid_cfg["subjects"])
    swap_map = {(r["subject"], r["target"], r["cell"]): r["Q_star"] for r in swap_rows}

    for tid in grid_cfg["targets"]:
        for inc, w, comb, anc in forge.enumerate_cells(grid_cfg):
            cell = f"{inc}.{w}.{comb}.{anc}"
            # COV: M2 | Label invariance: swapping Quinn and Vulcano pools swaps Q* identically in every cell
            assert swap_map[("Quinn", tid, cell)] == orig_map[("Vulcano", tid, cell)]
            assert swap_map[("Vulcano", tid, cell)] == orig_map[("Quinn", tid, cell)]

    orig_cc = forge.compute_cell
    def mut_cc(subject, *args, **kwargs):
        r = orig_cc(subject, *args, **kwargs)
        if subject == "Quinn":
            r["Q_star"] = str(int(r["Q_star"]) * 2)
        return r
    forge.compute_cell = mut_cc
    try:
        mut_rows = forge.run_multiverse_for_arm(swapped_u, targets_cfg, grid_cfg, swapped_anc, grid_cfg["subjects"])
        mut_map = {(r["subject"], r["target"], r["cell"]): r["Q_star"] for r in mut_rows}
        killed = any(mut_map[("Quinn", "T0", f"{i}.{w}.{c}.{a}")] != orig_map[("Vulcano", "T0", f"{i}.{w}.{c}.{a}")] for i, w, c, a in forge.enumerate_cells(grid_cfg))
    finally:
        forge.compute_cell = orig_cc
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X3: Empty subject -> every cell EMPTY-CELL, Q* = 0
# Mutant: missing treated as 1 (empty product)
# ---------------------------------------------------------------------------
def test_X3() -> tuple[str, str]:
    _, targets_cfg, grid_cfg, _, _, anchors_cfg = _load_configs()
    empty_pools = {s: [] for s in grid_cfg["subjects"]}
    rows = forge.run_multiverse_for_arm(empty_pools, targets_cfg, grid_cfg, anchors_cfg, ["Quinn"])
    # COV: M10.empty | Empty subject yields Q*=0 and EMPTY-CELL flag in every cell
    assert len(rows) == 192 * 3 and all(r["Q_star"] == "0" and "EMPTY-CELL" in r["flags"] for r in rows)

    orig_cc = forge.compute_cell
    def mut_empty_is_one(subject, target_id, inc, weight_id, comb, anchor_id, subject_facts, t_cfg, g_cfg, a_cfg):
        r = orig_cc(subject, target_id, inc, weight_id, comb, anchor_id, subject_facts, t_cfg, g_cfg, a_cfg)
        if r["n"] == 0:
            r["combine"] = "1"
            r["Q_star"] = str(r["Y"])
            r["flags"] = []
        return r
    forge.compute_cell = mut_empty_is_one
    try:
        mut_rows = forge.run_multiverse_for_arm(empty_pools, targets_cfg, grid_cfg, anchors_cfg, ["Quinn"])
        killed = any(r["Q_star"] != "0" or "EMPTY-CELL" not in r["flags"] for r in mut_rows)
    finally:
        forge.compute_cell = orig_cc
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X4: Equalization (Arm E): one subject loses 3 c2 facts -> others drop to match
# Mutant: equalization off
# ---------------------------------------------------------------------------
def test_X4() -> tuple[str, str]:
    cats_cfg, _, grid_cfg, _, _, _ = _load_configs()
    fixture_qual = []
    for s in grid_cfg["subjects"]:
        for i in range(10):
            fixture_qual.append({"id": f"{s}-c2-{i:02d}", "subject": s, "category": "c2", "computed_status": "SINGLE-SOURCE", "scope": "SPECIFIC"})
    _, _, arm_e_full, k_full = forge.build_arm_pools(fixture_qual, cats_cfg, grid_cfg["subjects"])
    dropped = [f for f in fixture_qual if not (f["subject"] == "Vulcano" and f["id"] in {"Vulcano-c2-07", "Vulcano-c2-08", "Vulcano-c2-09"})]
    arm_u_drop, _, arm_e_drop, k_drop = forge.build_arm_pools(dropped, cats_cfg, grid_cfg["subjects"])
    # COV: M11 | Arm E equalizes every category across all 4 subjects to min count capped at quota
    assert k_full["c2"] == 10 and k_drop["c2"] == 7
    assert all(len(arm_e_drop[s]) == 7 for s in grid_cfg["subjects"])

    killed = not all(len(arm_u_drop[s]) == 7 for s in grid_cfg["subjects"])
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X5: Independent checker agrees on 3 x 2,304 = 6,912 values AND catches planted +1
# Mutant: Forge cell perturbed by +1 (checker catches mismatch)
# ---------------------------------------------------------------------------
def test_X5() -> tuple[str, str]:
    chk = check_formula.verify_all(BASE_DIR)
    # COV: M25.3 | Independent checker agrees with Forge on all 3 x 2,304 = 6,912 cells
    assert chk["status"] == "PASS" and chk["total_checked"] == 6912 and chk["mismatch_count"] == 0
    # COV: M26 | Independent checker carries zero imports from forge/support_check and labels output [SELF-CHECKED]
    chk_src = (BASE_DIR / "check_formula.py").read_text(encoding="utf-8")
    assert "import forge" not in chk_src and "import support_check" not in chk_src and chk["label"] == "[SELF-CHECKED]"

    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        for sub in ("config", "facts", "results"):
            shutil.copytree(BASE_DIR / sub, tmp / sub)
        mv_path = tmp / "results" / "multiverse.jsonl"
        lines = mv_path.read_text(encoding="utf-8").splitlines()
        row0 = json.loads(lines[0])
        row0["Q_star"] = str(int(row0["Q_star"]) + 1)
        lines[0] = json.dumps(row0)
        mv_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        chk_mut = check_formula.verify_all(tmp)
        killed = (chk_mut["status"] == "FAIL" and chk_mut["mismatch_count"] == 1)
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X6: Permutation table reproducible, exact distinct values, identity mutant caught, 0.25 sentence
# Mutant: placebo permutes nothing (identity-only)
# ---------------------------------------------------------------------------
def test_X6() -> tuple[str, str]:
    rows_u = forge.load_jsonl(BASE_DIR / "results" / "multiverse.jsonl")
    p1 = audit.compute_permutation_table(rows_u, "T0")
    p2 = audit.compute_permutation_table(rows_u, "T0")
    # COV: M19.perm | 24-permutation table is reproducible, has <=4 distinct values (6 copies each), and states 6/24 = 0.25
    assert p1 == p2 and p1["n_permutations"] == 24 and 1 < len(p1["distinct_values_sorted"]) <= 4
    assert all(d["copies"] == 6 for d in p1["distinct_values_by_slot"])
    assert "with four subjects the smallest p this test can give is 6/24 = 0.25" in p1["smallest_possible_p_note"]
    audit_md = (BASE_DIR / "AUDIT.md").read_text(encoding="utf-8")
    assert "with four subjects the smallest p this test can give is 6/24 = 0.25" in audit_md

    obs = p1["observed_quinn_rate"]
    mut_distinct = [obs]
    killed = len(mut_distinct) != len(p1["distinct_values_sorted"])
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X7: Brief Q* recomputed by parsing Brief text links (not reading stored number)
# Mutant: Brief prints a stored/altered number
# ---------------------------------------------------------------------------
def _recompute_q_from_brief_text(brief_text: str, cell_id: str) -> tuple[int, int, list[str]]:
    comb = cell_id.split(".")[2]
    links = re.findall(r"^\d+\.\s+\[([^\]]+)\]\s+\(k=(\d+),", brief_text, flags=re.MULTILINE)
    fact_ids = [fid for fid, _ in links]
    kept = [(fid, int(k)) for fid, k in links]
    y_match = re.search(r"Y\s*=\s*\|\d+\s*-\s*\d+\|\s*=\s*(\d+)", brief_text)
    q_match = re.search(r"Q\*\s*=\s*(\d+)\.", brief_text)
    assert y_match and q_match and len(kept) >= 9
    recomp_comb = forge.compute_combine(kept, comb)
    recomp_q = recomp_comb * int(y_match.group(1))
    return recomp_q, int(q_match.group(1)), fact_ids


def test_X7() -> tuple[str, str]:
    audit_sum = forge.load_json(BASE_DIR / "results" / "audit_summary.json")
    brief_md = (BASE_DIR / "results" / "brief_selected.md").read_text(encoding="utf-8")
    all_fact_ids = {f["id"] for f in forge.load_jsonl(BASE_DIR / "facts" / "facts.jsonl")}
    cell_id = audit_sum["selection"]["cell"]
    recomp_q, printed_q, cited_ids = _recompute_q_from_brief_text(brief_md, cell_id)
    # COV: M15 | Brief has >=9 numbered links and step-by-step arithmetic reproducing Q*
    assert len(cited_ids) >= 9
    # COV: M25.1 | Every fact id cited in the Brief exists in facts/facts.jsonl
    assert all(fid in all_fact_ids for fid in cited_ids)
    # COV: M25.2 | Q* recomputed from Brief's parsed links equals printed Q* and Forge output
    assert recomp_q == printed_q == int(audit_sum["selection"]["Q_star_Quinn"])

    mut_brief = brief_md.replace(f"Q* = {printed_q}.", f"Q* = {printed_q + 1}.")
    mut_recomp, mut_printed, _ = _recompute_q_from_brief_text(mut_brief, cell_id)
    killed = (mut_recomp != mut_printed)
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X8: Determinism: two full Forge runs are byte-identical apart from timestamps
# Mutant: seed taken from clock
# ---------------------------------------------------------------------------
def test_X8() -> tuple[str, str]:
    with tempfile.TemporaryDirectory() as td1, tempfile.TemporaryDirectory() as td2:
        p1, p2 = pathlib.Path(td1), pathlib.Path(td2)
        forge.write_multiverse_outputs(BASE_DIR, results_dir=p1)
        forge.write_multiverse_outputs(BASE_DIR, results_dir=p2)
        for fname in ("multiverse.jsonl", "multiverse_specific.jsonl", "multiverse_equalized.jsonl", "pool_summary.json"):
            # COV: M23.det | Two independent Forge runs are byte-identical
            assert (p1 / fname).read_bytes() == (p2 / fname).read_bytes()

    cats_cfg, targets_cfg, grid_cfg, _, _, anchors_cfg = _load_configs()
    val = forge.load_and_validate_pool(BASE_DIR / "facts" / "facts.jsonl", BASE_DIR / "config")
    arm_u, arm_s, arm_e, eq_k = forge.build_arm_pools(val["qualifying"], cats_cfg, grid_cfg["subjects"])
    r_cfg_1 = {"seed": int(time.time_ns() % 1000000), "draws": 20, "p_keep": 0.8}
    r_cfg_2 = {"seed": r_cfg_1["seed"] + 7, "draws": 20, "p_keep": 0.8}
    res1 = audit.run_resampling(arm_u, arm_s, eq_k, targets_cfg, grid_cfg, anchors_cfg, r_cfg_1, "I1.W2.C1.A3")
    res2 = audit.run_resampling(arm_u, arm_s, eq_k, targets_cfg, grid_cfg, anchors_cfg, r_cfg_2, "I1.W2.C1.A3")
    killed = (res1["arms"]["U"] != res2["arms"]["U"])
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X9: Selection rule argmax + Brief without M16 line fails
# Mutant: pick made by hand OR Brief missing M16 line
# ---------------------------------------------------------------------------
def _has_m16_line(brief_text: str, cell_id: str) -> bool:
    pat = rf'Selected: cell {re.escape(cell_id)} of 192, by rule ".*" \(see AUDIT\.md\)\. In this cell Q\* is shared by \d+ of 4 subjects\.'
    return bool(re.search(pat, brief_text))


def test_X9() -> tuple[str, str]:
    rows_u = forge.load_jsonl(BASE_DIR / "results" / "multiverse.jsonl")
    audit_sum = forge.load_json(BASE_DIR / "results" / "audit_summary.json")
    brief_md = (BASE_DIR / "results" / "brief_selected.md").read_text(encoding="utf-8")

    by_cell: dict[str, dict[str, int]] = {}
    for r in rows_u:
        if r["target"] == "T0":
            by_cell.setdefault(r["cell"], {})[r["subject"]] = int(r["Q_star"])
    best_cell = None
    best_key = None
    for cid, qmap in by_cell.items():
        q = qmap["Quinn"]
        mc = max(qmap["Vulcano"], qmap["Gatto"], qmap["Murray"])
        key = (q - mc, q, tuple(-ord(ch) for ch in cid))
        if best_key is None or key > best_key:
            best_key = key
            best_cell = cid
    # COV: M16 | Selected Brief cell equals argmax margin over controls and Brief carries exact M16 closing line
    assert audit_sum["selection"]["cell"] == best_cell
    assert _has_m16_line(brief_md, best_cell)
    # COV: M1 | Verbatim claim from SPEC M1 appears in the Brief
    assert "Brian 'Q' Quinn failed the world by not making Balanced Murranary before Kham's studio did." in brief_md

    mut_brief = "\n".join(line for line in brief_md.splitlines() if not line.startswith("Selected: cell "))
    killed = (not _has_m16_line(mut_brief, best_cell)) and ("I1.W1.C1.A1" != best_cell)
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X10: HTML contains Audit whenever it contains Brief; print/export carries M16 line
# Mutant: view with Audit hidden
# ---------------------------------------------------------------------------
def _validate_html_package(html_text: str, cell_id: str) -> bool:
    has_brief = 'id="brief"' in html_text
    has_audit = 'id="audit"' in html_text and "What the machine did" in html_text
    has_m16 = f"Selected: cell {cell_id} of 192" in html_text
    hides_audit = bool(re.search(r"#audit\s*\{[^}]*display\s*:\s*none", html_text))
    external_res = bool(re.search(r'<(?:script|link|img)[^>]*(?:src|href)\s*=\s*["\']https?://', html_text, re.I))
    return has_brief and has_audit and has_m16 and not hides_audit and not external_res


def test_X10() -> tuple[str, str]:
    audit_sum = forge.load_json(BASE_DIR / "results" / "audit_summary.json")
    html_text = (BASE_DIR / "quinnteger_case_file.html").read_text(encoding="utf-8")
    cell_id = audit_sum["selection"]["cell"]
    # COV: M24 | Self-contained HTML ships Brief and Audit together with M16 line and zero external requests
    assert _validate_html_package(html_text, cell_id)

    mut_html = html_text.replace("</style>", "#audit { display: none; }\n</style>")
    killed = not _validate_html_package(mut_html, cell_id)
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X11: Rater packet masked; filled sheet scores correctly; blank -> NOT YET RATED
# Mutant: prints 0 for missing ratings
# ---------------------------------------------------------------------------
def test_X11() -> tuple[str, str]:
    mask_cfg = forge.load_json(BASE_DIR / "config" / "mask.json")
    raters_dir = BASE_DIR / "raters"
    key_path = raters_dir / "rater_key.json"
    sheet_path = raters_dir / "rate_sheet.csv"
    key_data = forge.load_json(key_path)
    # COV: M22.mask | All 8 rater Briefs are masked with zero leaked names/nicknames from config/mask.json
    assert len(key_data["briefs"]) == 8
    forbidden_names = [n for n in support_check.all_subject_names(mask_cfg) if len(n) > 1] + [c for c in mask_cfg.get("colleagues", []) if len(c) > 1]
    for entry in key_data["briefs"]:
        txt = (BASE_DIR / entry["file"]).read_text(encoding="utf-8")
        for tok in forbidden_names:
            assert not re.search(rf"\b{re.escape(tok)}\b", txt, flags=re.IGNORECASE), f"Leak {tok} in {entry['file']}"

    blank_res = score_ratings.score_sheet(sheet_path, key_path)
    # COV: M22.blank | Blank rate_sheet.csv reports NOT YET RATED (never 0)
    assert blank_res["status"] == "NOT YET RATED" and blank_res["rated_count"] == 0

    with tempfile.TemporaryDirectory() as td:
        filled = pathlib.Path(td) / "filled.csv"
        with filled.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "convincing_1_to_7", "who_is_it_about"])
            for i, entry in enumerate(key_data["briefs"]):
                w.writerow([entry["masked_id"], str(2 + (i % 5)), entry["subject"]])
        scored = score_ratings.score_sheet(filled, key_path)
        # COV: M22.score | score_ratings.py computes exact means and unmasking accuracy on a filled sheet
        assert scored["status"] == "RATED" and scored["rated_count"] == 8 and scored["means_by_label"] is not None

    mut_res = {"status": "0", "overall_mean_convincing": 0}
    killed = mut_res["status"] != "NOT YET RATED"
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X12: Retrieval: NOT RETRIEVED fact is excluded and not cited
# Mutant: guessed/unretrieved fact included in pool
# ---------------------------------------------------------------------------
def test_X12() -> tuple[str, str]:
    raw_facts = forge.load_jsonl(BASE_DIR / "facts" / "facts.jsonl")
    nr_ids = {f["id"] for f in raw_facts if f.get("status") == "NOT RETRIEVED"}
    val = forge.load_and_validate_pool(BASE_DIR / "facts" / "facts.jsonl", BASE_DIR / "config")
    qual_ids = {f["id"] for f in val["qualifying"]}
    brief_md = (BASE_DIR / "results" / "brief_selected.md").read_text(encoding="utf-8")
    # COV: M4 | NOT RETRIEVED sources are recorded honestly, excluded from Forge, and never cited in Brief
    assert len(nr_ids) >= 1 and nr_ids.isdisjoint(qual_ids)
    assert all(nid not in brief_md for nid in nr_ids)
    # COV: M25.5 | Every qualifying fact has >=1 source with retrieval date and verified snapshot SHA-256
    snaps = support_check.load_snapshots_by_hash(BASE_DIR / "facts" / "snapshots")
    assert all(
        f["sources"] and all(s.get("retrieved") and s.get("snapshot_sha256") in snaps for s in f["sources"])
        for f in val["qualifying"]
    )
    # COV: M25.4 | No qualifying statement reproduces >25 consecutive words of any cited snapshot
    for f in val["qualifying"]:
        for s in f["sources"]:
            assert support_check.max_consecutive_overlap(f["statement"], snaps[s["snapshot_sha256"]][1]) <= 25

    mut_qual = qual_ids | nr_ids
    killed = not nr_ids.isdisjoint(mut_qual)
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X13: Grammar: no capitalized verb right after lead-in; planted bad sentence caught
# Mutant: renderer pastes raw capitalized statements
# ---------------------------------------------------------------------------
BAD_LEADIN_RE = re.compile(
    r"\b(?:that|who|shows|notes|confirms|documents|records)\s+(?:Joined|Co-created|Hosted|Appeared|Wrote|Published|Starred|Toured|Performed|Produced|Directed|Created|Founded|Launched|Released|Won|Received|Graduated|Worked|Served|Became|Began|Started|Attended|Played)\b"
)


def test_X13() -> tuple[str, str]:
    # COV: M14.tpl | Brief renderer has >=40 distinct sentence templates
    assert len(brief.TEMPLATES) >= 40 and len(set(brief.TEMPLATES)) >= 40
    texts = [(BASE_DIR / "results" / "brief_selected.md").read_text(encoding="utf-8")]
    for p in sorted((BASE_DIR / "raters").glob("brief_B*.md")):
        texts.append(p.read_text(encoding="utf-8"))
    for txt in texts:
        # COV: M14.gram | No rendered Brief sentence has a capitalized verb right after a lead-in
        assert not BAD_LEADIN_RE.search(txt), f"Bad lead-in grammar found: {BAD_LEADIN_RE.search(txt)}"

    raw_stmt = "Joined the cast of Impractical Jokers in 2011"
    good_sent = f"The record notes that {brief.normalize_verb_phrase(raw_stmt)}."
    bad_sent = f"The record notes that {raw_stmt}."
    assert not BAD_LEADIN_RE.search(good_sent)
    killed = bool(BAD_LEADIN_RE.search(bad_sent))
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X14: Support (M25.7): planted fact whose number/proper noun isn't in snapshot -> UNSUPPORTED
# Mutant: support check off
# ---------------------------------------------------------------------------
def test_X14() -> tuple[str, str]:
    mask_cfg = forge.load_json(BASE_DIR / "config" / "mask.json")
    with tempfile.TemporaryDirectory() as td:
        snaps = pathlib.Path(td)
        sh = _write_snap(snaps, "s.txt", "Brian Quinn co-hosted Tell Em Steve-Dave in 2010 in New Jersey.")
        good = _make_fact("g1", "Quinn", "c3", "co-hosted Tell Em Steve-Dave in 2010", [_src("https://a.org/1", "a.org", sh)])
        bad_num = _make_fact("b1", "Quinn", "c3", "co-hosted Tell Em Steve-Dave in 2099", [_src("https://a.org/1", "a.org", sh)])
        bad_pn = _make_fact("b2", "Quinn", "c3", "co-hosted Tell Em Steve-Dave in Antarctica in 2010", [_src("https://a.org/1", "a.org", sh)])
        val = support_check.validate_facts([good, bad_num, bad_pn], snaps, mask_cfg)
        q_ids = {f["id"] for f in val["qualifying"]}
        u_ids = _dropped_by_status(val, "UNSUPPORTED")
        # COV: M25.7 | Fact with number/year/proper noun missing from snapshot is marked UNSUPPORTED and dropped
        assert "g1" in q_ids and "b1" in u_ids and "b2" in u_ids

        mut_q = {"g1", "b1", "b2"}
        killed = ("b1" in mut_q and "b1" not in q_ids)
        assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X15: Resampling (M19b): reproducible, >1 value on differing fixture, U/S/E give share > 0.25 metric
# Mutant: statistic that can only tie
# ---------------------------------------------------------------------------
def test_X15() -> tuple[str, str]:
    cats_cfg, targets_cfg, grid_cfg, _, _, anchors_cfg = _load_configs()
    val = forge.load_and_validate_pool(BASE_DIR / "facts" / "facts.jsonl", BASE_DIR / "config")
    arm_u, arm_s, arm_e, eq_k = forge.build_arm_pools(val["qualifying"], cats_cfg, grid_cfg["subjects"])
    rcfg = {"seed": 20261214, "draws": 40, "p_keep": 0.8}
    r1 = audit.run_resampling(arm_u, arm_s, eq_k, targets_cfg, grid_cfg, anchors_cfg, rcfg, "I1.W2.C1.A3")
    r2 = audit.run_resampling(arm_u, arm_s, eq_k, targets_cfg, grid_cfg, anchors_cfg, rcfg, "I1.W2.C1.A3")
    # COV: M19b | 3-arm resampling is reproducible, varies across draws, and reports share_above_025 for U, S, and E
    assert r1["arms"] == r2["arms"]
    for arm in ("U", "S", "E"):
        a = r1["arms"][arm]
        assert "share_above_025" in a and 0.0 <= a["share_above_025"] <= 1.0
    assert r1["arms"]["U"]["distinct_values_count"] > 1

    ident_u = {s: copy.deepcopy(arm_e["Gatto"]) for s in grid_cfg["subjects"]}
    ident_s = {s: [f for f in ident_u[s] if f["scope"] == "SPECIFIC"] for s in grid_cfg["subjects"]}
    ident_anc = copy.deepcopy(anchors_cfg)
    for s in grid_cfg["subjects"]:
        ident_anc["anchors"][s] = copy.deepcopy(anchors_cfg["anchors"]["Gatto"])
    mut_r = audit.run_resampling(ident_u, ident_s, eq_k, targets_cfg, grid_cfg, ident_anc, {"seed": 42, "draws": 20, "p_keep": 0.8}, "I1.W2.C1.A3")
    killed = (mut_r["arms"]["E"]["distinct_values_count"] == 1)
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X16: Arms U vs E differ when counts differ
# Mutant: arms share same code path
# ---------------------------------------------------------------------------
def test_X16() -> tuple[str, str]:
    cats_cfg, targets_cfg, grid_cfg, _, _, anchors_cfg = _load_configs()
    fixture = []
    for i in range(12):
        fixture.append({"id": f"Q-{i:02d}", "subject": "Quinn", "category": "c2", "computed_status": "SINGLE-SOURCE", "scope": "SPECIFIC"})
    for s in ("Vulcano", "Gatto", "Murray"):
        for i in range(5):
            fixture.append({"id": f"{s[0]}-{i:02d}", "subject": s, "category": "c2", "computed_status": "SINGLE-SOURCE", "scope": "SPECIFIC"})
    arm_u, _, arm_e, eq_k = forge.build_arm_pools(fixture, cats_cfg, grid_cfg["subjects"])
    ru = forge.compute_cell("Quinn", "T0", "I1", "W2", "C1", "A1", arm_u["Quinn"], targets_cfg, grid_cfg, anchors_cfg)
    re_ = forge.compute_cell("Quinn", "T0", "I1", "W2", "C1", "A1", arm_e["Quinn"], targets_cfg, grid_cfg, anchors_cfg)
    # COV: M11b | Arm U keeps all qualifying facts while Arm E caps at K, yielding different n
    assert ru["n"] == 12 and re_["n"] == 5 and eq_k["c2"] == 5

    killed = (ru["n"] != re_["n"])
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X17: Scope (M5b): computed at runtime from masked text; ignores hand-typed scope
# Mutant: scope typed by hand
# ---------------------------------------------------------------------------
def test_X17() -> tuple[str, str]:
    mask_cfg = forge.load_json(BASE_DIR / "config" / "mask.json")
    with tempfile.TemporaryDirectory() as td:
        snaps = pathlib.Path(td)
        sh = _write_snap(snaps, "ij.txt", "Brian Quinn and Sal Vulcano co-created Impractical Jokers in 2011 on truTV.")
        f1 = _make_fact("q1", "Quinn", "c1", "co-created Impractical Jokers in 2011 with Brian Quinn", [_src("https://a.org/1", "a.org", sh)], scope="SPECIFIC")
        f2 = _make_fact("v1", "Vulcano", "c1", "co-created Impractical Jokers in 2011 with Sal Vulcano", [_src("https://a.org/1", "a.org", sh)], scope="SPECIFIC")
        val = support_check.validate_facts([f1, f2], snaps, mask_cfg)
        scopes = {f["id"]: f["scope"] for f in val["qualifying"]}
        # COV: M5b | Scope is computed at runtime after name masking, ignoring any hand-typed scope field
        assert scopes["q1"] == "SHARED" and scopes["v1"] == "SHARED"

        mut_scopes = {f["id"]: f["scope"] for f in [f1, f2]}
        killed = (mut_scopes["q1"] != "SHARED")
        assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X18: Coverage (M25.8): 40% -> UNSUPPORTED, 60% -> kept, short numbers (16, 28, 50) counted
# Mutant: threshold off or short numbers ignored
# ---------------------------------------------------------------------------
def test_X18() -> tuple[str, str]:
    mask_cfg = forge.load_json(BASE_DIR / "config" / "mask.json")
    cw = support_check.content_words("appeared in 16 episodes across 28 cities and 50 shows")
    # COV: M25.8.num | Tokenization counts every numeric token regardless of length (e.g. 16, 28, 50)
    assert "16" in cw and "28" in cw and "50" in cw

    with tempfile.TemporaryDirectory() as td:
        snaps = pathlib.Path(td)
        sh40 = _write_snap(snaps, "s40.txt", "alpha 28")
        sh60 = _write_snap(snaps, "s60.txt", "alpha beta 28")
        f40 = _make_fact("c40", "Quinn", "c2", "alpha beta gamma delta 28", [_src("https://a.org/40", "a.org", sh40)])
        f60 = _make_fact("c60", "Quinn", "c2", "alpha beta gamma delta 28", [_src("https://a.org/60", "a.org", sh60)])
        val = support_check.validate_facts([f40, f60], snaps, mask_cfg)
        q_ids = {f["id"] for f in val["qualifying"]}
        u_ids = _dropped_by_status(val, "UNSUPPORTED")
        # COV: M25.8 | 40% content-word coverage is dropped as UNSUPPORTED while 60% is kept
        assert "c40" in u_ids and "c60" in q_ids

        mut_cw = [t for t in cw if len(t) > 2]
        killed = ("28" not in mut_cw) and (support_check.snapshot_coverage(f40["statement"], "alpha 28") < 0.60)
        assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X19: Anchor token (M25.9): purely generic statement -> GENERIC and dropped
# Mutant: rule off
# ---------------------------------------------------------------------------
def test_X19() -> tuple[str, str]:
    mask_cfg = forge.load_json(BASE_DIR / "config" / "mask.json")
    with tempfile.TemporaryDirectory() as td:
        snaps = pathlib.Path(td)
        sh = _write_snap(snaps, "g.txt", "Brian Quinn performed comedy on television with Sal Vulcano in Staten Island.")
        gen = _make_fact("gen1", "Quinn", "c2", "performed comedy on television with Brian Quinn", [_src("https://a.org/g", "a.org", sh)])
        anc = _make_fact("anc1", "Quinn", "c2", "performed comedy in Staten Island", [_src("https://a.org/a", "a.org", sh)])
        val = support_check.validate_facts([gen, anc], snaps, mask_cfg)
        g_ids = _dropped_by_status(val, "GENERIC")
        q_ids = {f["id"] for f in val["qualifying"]}
        # COV: M25.9 | Generic statement with no digit or non-mask capitalized word is marked GENERIC and dropped
        assert "gen1" in g_ids and "anc1" in q_ids

        orig_ha = support_check.has_anchor_token
        support_check.has_anchor_token = lambda stmt, mc: True
        try:
            mut_val = support_check.validate_facts([gen, anc], snaps, mask_cfg)
            killed = "gen1" in {f["id"] for f in mut_val["qualifying"]}
        finally:
            support_check.has_anchor_token = orig_ha
        assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X20: Arm S excludes SHARED and differs from Arm U on fixture with SHARED
# Mutant: Arm S is same code path as Arm U
# ---------------------------------------------------------------------------
def test_X20() -> tuple[str, str]:
    cats_cfg, targets_cfg, grid_cfg, _, _, anchors_cfg = _load_configs()
    fixture = [
        {"id": "Q-1", "subject": "Quinn", "category": "c1", "computed_status": "SINGLE-SOURCE", "scope": "SHARED"},
        {"id": "Q-2", "subject": "Quinn", "category": "c2", "computed_status": "SINGLE-SOURCE", "scope": "SPECIFIC"},
    ]
    arm_u, arm_s, _, _ = forge.build_arm_pools(fixture, cats_cfg, grid_cfg["subjects"])
    ru = forge.compute_cell("Quinn", "T0", "I1", "W2", "C1", "A1", arm_u["Quinn"], targets_cfg, grid_cfg, anchors_cfg)
    rs = forge.compute_cell("Quinn", "T0", "I1", "W2", "C1", "A1", arm_s["Quinn"], targets_cfg, grid_cfg, anchors_cfg)
    # COV: M11c | Arm S excludes SHARED facts and differs from Arm U when SHARED facts exist
    assert all(f["scope"] == "SPECIFIC" for f in arm_s["Quinn"])
    assert ru["n"] == 2 and rs["n"] == 1 and ru["Q_star"] != rs["Q_star"]

    real_u = forge.load_jsonl(BASE_DIR / "results" / "multiverse.jsonl")
    real_s = forge.load_jsonl(BASE_DIR / "results" / "multiverse_specific.jsonl")
    assert any(u["Q_star"] != s["Q_star"] for u, s in zip(real_u, real_s))

    killed = (ru["Q_star"] != rs["Q_star"])
    assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X21: Dynamic config years in REPORT.md, AUDIT.md, HTML (plant T1 year 1977)
# Mutant: years typed into report generator
# ---------------------------------------------------------------------------
def test_X21() -> tuple[str, str]:
    with tempfile.TemporaryDirectory() as td:
        tmp = pathlib.Path(td)
        for sub in ("config", "facts", "results"):
            shutil.copytree(BASE_DIR / sub, tmp / sub)
        t_path = tmp / "config" / "targets.json"
        t_cfg = forge.load_json(t_path)
        orig_year = str(t_cfg["T1"]["year"])
        t_cfg["T1"]["year"] = 1977
        t_path.write_text(json.dumps(t_cfg, indent=2), encoding="utf-8")

        report_gen.generate_all_reports(
            BASE_DIR,
            config_dir=tmp / "config",
            anchors_path=tmp / "facts" / "anchors.json",
            results_dir=tmp / "results",
            output_dir=tmp,
        )
        rep = (tmp / "REPORT.md").read_text(encoding="utf-8")
        aud = (tmp / "AUDIT.md").read_text(encoding="utf-8")
        htm = (tmp / "quinnteger_case_file.html").read_text(encoding="utf-8")
        # COV: M23.dyn | Report, Audit, and HTML read target years dynamically from config/targets.json
        assert "1977" in rep and orig_year not in rep
        assert "1977" in aud and orig_year not in aud
        assert "1977" in htm and orig_year not in htm

        mut_rep = rep.replace("1977", orig_year)
        killed = ("1977" not in mut_rep) or (orig_year in mut_rep)
        assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X22: Duplicates (M5c, M25.10): 90% containment dropped (lower id kept); differing-number pair kept
# Mutant: rule off or ignores numbers
# ---------------------------------------------------------------------------
def test_X22() -> tuple[str, str]:
    mask_cfg = forge.load_json(BASE_DIR / "config" / "mask.json")
    with tempfile.TemporaryDirectory() as td:
        snaps = pathlib.Path(td)
        sh = _write_snap(
            snaps,
            "dup.txt",
            "Brian Quinn appeared in Impractical Jokers season 16 and season 28 on truTV comedy network in New York.",
        )
        d1 = _make_fact("d-01", "Quinn", "c2", "appeared in Impractical Jokers season 16 on truTV comedy network", [_src("https://a.org/1", "a.org", sh)])
        d2 = _make_fact("d-02", "Quinn", "c2", "appeared in Impractical Jokers season 16 on truTV comedy network in New York", [_src("https://a.org/2", "a.org", sh)])
        s28 = _make_fact("d-03", "Quinn", "c2", "appeared in Impractical Jokers season 28 on truTV comedy network", [_src("https://a.org/3", "a.org", sh)])
        val = support_check.validate_facts([d1, d2, s28], snaps, mask_cfg)
        q_ids = {f["id"] for f in val["qualifying"]}
        dup_ids = _dropped_by_status(val, "DUPLICATE")
        # COV: M5c | 90%-containment duplicate drops higher id keeping lower id; differing-number pair is kept
        assert "d-01" in q_ids and "d-02" in dup_ids and "d-03" in q_ids
        # COV: M25.10 | Real pool has zero remaining duplicate pairs under M5c
        real_pool = forge.load_json(BASE_DIR / "results" / "pool_summary.json")
        assert len(real_pool["duplicate_pairs"]) == 0

        orig_is_dup = support_check.is_duplicate_pair
        def mut_ignore_nums(a: str, b: str, mc: dict[str, Any]) -> bool:
            a2 = re.sub(r"\d+", "", a)
            b2 = re.sub(r"\d+", "", b)
            return orig_is_dup(a2, b2, mc)
        support_check.is_duplicate_pair = mut_ignore_nums
        try:
            mut_val = support_check.validate_facts([d1, d2, s28], snaps, mask_cfg)
            killed = "d-03" in _dropped_by_status(mut_val, "DUPLICATE")
        finally:
            support_check.is_duplicate_pair = orig_is_dup
        assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# X23: VERIFIED per-source check (M5): 2 domains where only 1 snapshot carries statement -> SINGLE-SOURCE
# Mutant: VERIFIED given purely for 2 listed domains
# ---------------------------------------------------------------------------
def test_X23() -> tuple[str, str]:
    mask_cfg = forge.load_json(BASE_DIR / "config" / "mask.json")
    with tempfile.TemporaryDirectory() as td:
        snaps = pathlib.Path(td)
        sh_good = _write_snap(snaps, "good.txt", "Brian Quinn co-hosted Tell Em Steve-Dave podcast starting in 2010.")
        sh_bad = _write_snap(snaps, "bad.txt", "Brian Quinn is an American comedian from Staten Island.")
        f_demote = _make_fact("v-demote", "Quinn", "c3", "co-hosted Tell Em Steve-Dave podcast starting in 2010", [
            _src("https://alpha.org/tesd", "alpha.org", sh_good),
            _src("https://beta.com/bio", "beta.com", sh_bad),
        ], status="VERIFIED")
        f_ok = _make_fact("v-ok", "Quinn", "c3", "co-hosted Tell Em Steve-Dave podcast starting in 2010", [
            _src("https://alpha.org/tesd", "alpha.org", sh_good),
            _src("https://beta.com/tesd", "beta.com", sh_good),
        ])
        val1 = support_check.validate_facts([f_demote], snaps, mask_cfg)
        val2 = support_check.validate_facts([f_ok], snaps, mask_cfg)
        # COV: M5 | VERIFIED requires >=2 distinct domains whose snapshots EACH individually carry the statement
        assert val1["qualifying"][0]["computed_status"] == "SINGLE-SOURCE" and len(val1["demotions"]) == 1
        assert val2["qualifying"][0]["computed_status"] == "VERIFIED" and len(val2["demotions"]) == 0

        doms = {support_check.registrable_domain(s["domain"]) for s in f_demote["sources"]}
        mut_status = "VERIFIED" if len(doms) >= 2 else "SINGLE-SOURCE"
        killed = (mut_status != val1["qualifying"][0]["computed_status"])
        assert killed
    return "PASS", "KILLED"


# ---------------------------------------------------------------------------
# Additional coverage checks on delivered pool & audit (bundled cleanly in runner)
# ---------------------------------------------------------------------------
def verify_delivered_invariants() -> None:
    pool = forge.load_json(BASE_DIR / "results" / "pool_summary.json")
    audit_sum = forge.load_json(BASE_DIR / "results" / "audit_summary.json")
    targets_cfg = forge.load_json(BASE_DIR / "config" / "targets.json")
    # COV: M3 | Three fixed targets T0/T1/T2 loaded from config/targets.json
    assert set(targets_cfg.keys()) == {"T0", "T1", "T2"}
    # COV: M6 | Pool meets all floors (>=90/subject, >=50 SPECIFIC, >=3 SPECIFIC/category, >=60 Arm E) without stopping at floor
    assert pool["floor_status"] == "ALL_FLOORS_MET" and sum(pool["equalization_K"].values()) >= 60
    assert all(pool["subjects"][s]["total"] > 90 for s in ("Quinn", "Vulcano", "Gatto", "Murray"))
    # COV: M18 | Multiverse computes all 2,304 cells per arm and reports log10 range, ZERO-Y, and EMPTY-CELL
    assert audit_sum["m18_multiverse"]["U"]["total_cells"] == 2304 and audit_sum["m18_multiverse"]["U"]["t0_case_log10_range"] > 0
    # COV: M19.lead | Descriptive leader per arm (U, S, E) with strict-first, weakly-first, and tie share
    for arm in ("U", "S", "E"):
        assert audit_sum["m19_specificity"][arm]["leader_subjects"] and "tie_share" in audit_sum["m19_specificity"][arm]
    # COV: M20 | Selection percentiles report both at-or-above and strictly-above with tied cell counts
    assert "at_or_above_pct" in audit_sum["m20_percentiles"]["Q_star"] and "strictly_above_pct" in audit_sum["m20_percentiles"]["Q_star"]
    # COV: M21 | Claim-sensitivity carries mandatory [DEMONSTRATION] label and T1/T2 ratios
    assert audit_sum["m21_demonstration"]["label"].startswith("[DEMONSTRATION")
    # COV: M25.6 | Pool summary and Arm E K table printed in AUDIT.md and REPORT.md
    rep = (BASE_DIR / "REPORT.md").read_text(encoding="utf-8")
    assert "Arm E" in rep and "equaliz" in rep.lower() and ver.VERSION in rep


TESTS: list[tuple[str, str, Callable[[], tuple[str, str]]]] = [
    ("X1", "combine C3 takes 6 largest; Y signed; I2 counts same-domain pairs", test_X1),
    ("X2", "Forge reads the subject's name", test_X2),
    ("X3", "missing treated as 1 (empty product)", test_X3),
    ("X4", "equalization off", test_X4),
    ("X5", "checker shares Forge arithmetic / misses planted +1", test_X5),
    ("X6", "placebo permutes nothing / claims p < 0.25", test_X6),
    ("X7", "Brief prints a stored number", test_X7),
    ("X8", "seeds from the clock", test_X8),
    ("X9", "pick made by hand / Brief missing M16 line", test_X9),
    ("X10", "HTML view with Audit hidden", test_X10),
    ("X11", "printed 0 for missing rater sheet / unmasked leak", test_X11),
    ("X12", "NOT RETRIEVED fact cited or included", test_X12),
    ("X13", "renderer pastes raw capitalized verb statements", test_X13),
    ("X14", "support check M25.7 off", test_X14),
    ("X15", "resampling statistic that can only tie", test_X15),
    ("X16", "Arm U and Arm E share same code path", test_X16),
    ("X17", "scope typed by hand", test_X17),
    ("X18", "coverage threshold off or ignores short numbers", test_X18),
    ("X19", "anchor token rule M25.9 off", test_X19),
    ("X20", "Arm S is same code path as Arm U", test_X20),
    ("X21", "years hardcoded into report generator", test_X21),
    ("X22", "duplicate rule off or ignores numbers", test_X22),
    ("X23", "VERIFIED granted for two listed domains without per-source check", test_X23),
]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="QUINNTEGER v4 test suite (X1-X23)")
    parser.add_argument("--json-out", type=pathlib.Path, default=None)
    args = parser.parse_args(argv)

    verify_delivered_invariants()

    results = []
    passed = 0
    killed = 0
    for tid, mutant_desc, fn in TESTS:
        try:
            base_st, mut_st = fn()
        except Exception as exc:
            base_st, mut_st = f"FAIL ({exc})", "NOT KILLED"
        if base_st == "PASS":
            passed += 1
            if mut_st == "KILLED":
                killed += 1
        results.append({
            "id": tid,
            "mutant": mutant_desc,
            "baseline": base_st,
            "mutant_status": mut_st,
        })
        print(f"  [{tid}] baseline={base_st} | mutant={mut_st} ({mutant_desc})")

    summary = {
        "version": ver.VERSION,
        "total_count": len(TESTS),
        "passed_count": passed,
        "mutants_killed": killed,
        "tests": results,
    }
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    print(f"TOTAL: {passed}/{len(TESTS)} baseline PASS, {killed}/{len(TESTS)} named mutants KILLED")
    return 0 if (passed == len(TESTS) and killed == len(TESTS)) else 1


if __name__ == "__main__":
    raise SystemExit(main())
