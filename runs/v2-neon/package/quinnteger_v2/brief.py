#!/usr/bin/env python3
"""QUINNTEGER v2 — The Brief (M1, M14–M17).

Deterministic seeded noir case-file renderer with >=45 distinct sentence templates,
grammar enforcement (X13), step-by-step arithmetic derivation, and M16/M11b footer.
Standard library only. Relative paths only.
"""

from __future__ import annotations

import json
import random
import re
from pathlib import Path
from typing import Any

CLAIM_VERBATIM = (
    "Brian 'Q' Quinn failed the world by not making Balanced Murranary before Kham's studio did."
)

# 48 distinct noir sentence templates (M14 requires >= 40).
# Every template inserts a lowercase verb phrase `{stmt}` after a lead-in clause
# and cites `[{fact_id}]` verbatim.
NOIR_TEMPLATES: list[str] = [
    "The rain-streaked ledger shows that {subj} {stmt} [{fid}]",
    "In the back room of the archive, ink confirms that {subj} {stmt} [{fid}]",
    "Under a flickering desk lamp, the file records that {subj} {stmt} [{fid}]",
    "Cross-checking the night shift log reveals that {subj} {stmt} [{fid}]",
    "A dog-eared folder in cabinet four notes that {subj} {stmt} [{fid}]",
    "The public docket leaves no doubt that {subj} {stmt} [{fid}]",
    "From the cold print of the clippings, it follows that {subj} {stmt} [{fid}]",
    "Every witness in the index agrees that {subj} {stmt} [{fid}]",
    "The midnight clerk underlined the entry proving that {subj} {stmt} [{fid}]",
    "Stacked beside the ashtray, the manifest states that {subj} {stmt} [{fid}]",
    "By the time the streetlamps came on, the record established that {subj} {stmt} [{fid}]",
    "No alibi erases the line item showing that {subj} {stmt} [{fid}]",
    "The typewritten carbon copy verifies that {subj} {stmt} [{fid}]",
    "Follow the paper trail and you find that {subj} {stmt} [{fid}]",
    "Stamped in faded blue ink, the sheet attests that {subj} {stmt} [{fid}]",
    "Between the coffee ring and the staple, the memo notes that {subj} {stmt} [{fid}]",
    "The city desk kept a clean slip proving that {subj} {stmt} [{fid}]",
    "Pull the drawer far enough and the card reads that {subj} {stmt} [{fid}]",
    "Even the quietest clerk had to log that {subj} {stmt} [{fid}]",
    "The microfilm reel stops right on the frame where {subj} {stmt} [{fid}]",
    "In plain black type, the registry confirms that {subj} {stmt} [{fid}]",
    "Nobody tampers with the master sheet showing that {subj} {stmt} [{fid}]",
    "The docket number matches the page where {subj} {stmt} [{fid}]",
    "On the third floor of the bureau, the binder proves that {subj} {stmt} [{fid}]",
    "The afternoon edition carried the notice that {subj} {stmt} [{fid}]",
    "A pencil tick in the margin marks that {subj} {stmt} [{fid}]",
    "The archive's ironclad index specifies that {subj} {stmt} [{fid}]",
    "Before the rain cleared the alley, the ledger confirmed that {subj} {stmt} [{fid}]",
    "The verified listing spells out that {subj} {stmt} [{fid}]",
    "Check the catalog twice and it still reads that {subj} {stmt} [{fid}]",
    "The precinct wire carried the straight fact that {subj} {stmt} [{fid}]",
    "Out of the fog of old broadcasts comes the record that {subj} {stmt} [{fid}]",
    "The cold-case summary enters into evidence that {subj} {stmt} [{fid}]",
    "On line after line of the roster, the entry shows that {subj} {stmt} [{fid}]",
    "The night auditor circled the proof that {subj} {stmt} [{fid}]",
    "Nothing in the margins contradicts the record that {subj} {stmt} [{fid}]",
    "A clean strip of ticker tape certifies that {subj} {stmt} [{fid}]",
    "The bureau's bound volume sets down that {subj} {stmt} [{fid}]",
    "Under the glass paperweight sits the slip noting that {subj} {stmt} [{fid}]",
    "The broadcast logbook leaves it in black and white that {subj} {stmt} [{fid}]",
    "At the bottom of the third column, the table confirms that {subj} {stmt} [{fid}]",
    "The filing cabinet down the hall holds proof that {subj} {stmt} [{fid}]",
    "Every cross-reference points back to the entry that {subj} {stmt} [{fid}]",
    "The inspector's fountain pen boxed the line showing that {subj} {stmt} [{fid}]",
    "Through the static of the old reel, the credits confirm that {subj} {stmt} [{fid}]",
    "The dated receipt on the desk establishes that {subj} {stmt} [{fid}]",
    "Without a word of speculation, the catalog logs that {subj} {stmt} [{fid}]",
    "The final carbon in the stack documents that {subj} {stmt} [{fid}]",
]

SUBJECT_DISPLAY: dict[str, str] = {
    "Quinn": 'Brian "Q" Quinn',
    "Vulcano": "Sal Vulcano",
    "Gatto": "Joe Gatto",
    "Murray": 'James "Murr" Murray',
}

# Regex to catch capitalized verb immediately after a lead-in + subject (X13 grammar check)
LEAD_IN_BAD_VERB_RE = re.compile(
    r"\b(?:that|where)\s+(?:Brian \"Q\" Quinn|Sal Vulcano|Joe Gatto|James \"Murr\" Murray|\[SUBJECT\]|[A-Z][a-z]+)\s+"
    r"(Appeared|Starred|Co-starred|Co-created|Co-hosted|Hosted|Wrote|Directed|Produced|Executive-produced|"
    r"Performed|Toured|Formed|Joined|Left|Departed|Served|Worked|Played|Voiced|Published|Released|Won|"
    r"Received|Earned|Held|Became|Made|Was|Were|Had|Has|Distributed|Launched|Founded|Started|Completed|"
    r"Recorded|Competed|Contributed|Featured|Maintained|Portrayed|Created|Developed|Presented|Shared|"
    r"Appears|Stars|Hosts|Writes|Directs|Produces|Performs|Tours|Works|Plays|Voices|Holds)\b"
)


def normalize_verb_phrase(statement: str) -> str:
    """Ensure statement is a grammatical lowercase verb phrase with terminal period."""
    s = statement.strip()
    if not s:
        return "appeared in the record."
    # Lowercase the leading verb word if capitalized (unless it is an acronym like TV/NYPD)
    first_space = s.find(" ")
    first_word = s if first_space == -1 else s[:first_space]
    if first_word and first_word[0].isupper() and not first_word.isupper():
        s = first_word[0].lower() + first_word[1:] + ("" if first_space == -1 else s[first_space:])
    if not s.endswith("."):
        s += "."
    return s


def check_brief_grammar(brief_text: str) -> list[dict[str, Any]]:
    """Return any grammar violations where a capitalized verb follows a lead-in (X13)."""
    violations: list[dict[str, Any]] = []
    for line_no, line in enumerate(brief_text.splitlines(), 1):
        for m in LEAD_IN_BAD_VERB_RE.finditer(line):
            violations.append({"line": line_no, "match": m.group(0), "text": line.strip()})
    return violations


def select_brief_cell(
    multiverse_u_rows: list[dict[str, Any]],
    selection_cfg: dict[str, Any],
    controls: list[str] | None = None,
) -> dict[str, Any]:
    """Select the Brief's cell in Arm U at T0 per config/selection.json (M16).

    Rule: argmax of Q*(Quinn) - max(Q*(controls));
    ties broken by larger Q*(Quinn), then lowest cell id.
    """
    case_subject = selection_cfg["subject"]
    target = selection_cfg["target"]
    if controls is None:
        controls = ["Vulcano", "Gatto", "Murray"]

    by_cell: dict[str, dict[str, dict[str, Any]]] = {}
    for row in multiverse_u_rows:
        if row["target"] != target:
            continue
        by_cell.setdefault(row["cell"], {})[row["subject"]] = row

    best_key: tuple[int, int, str] | None = None
    best_cell: str | None = None
    cell_margins: dict[str, int] = {}
    cell_q_case: dict[str, int] = {}

    for cell_id in sorted(by_cell.keys()):
        bucket = by_cell[cell_id]
        q_case = int(bucket[case_subject]["Q_star"])
        q_ctrl_max = max(int(bucket[c]["Q_star"]) for c in controls)
        margin = q_case - q_ctrl_max
        cell_margins[cell_id] = margin
        cell_q_case[cell_id] = q_case

        # Higher margin better, higher q_case better, lower cell_id better
        if best_key is None:
            best_key = (margin, q_case, cell_id)
            best_cell = cell_id
        else:
            b_margin, b_q, b_cid = best_key
            if (margin > b_margin) or (margin == b_margin and q_case > b_q) or (
                margin == b_margin and q_case == b_q and cell_id < b_cid
            ):
                best_key = (margin, q_case, cell_id)
                best_cell = cell_id

    assert best_cell is not None and best_key is not None
    chosen_bucket = by_cell[best_cell]
    chosen_q = int(chosen_bucket[case_subject]["Q_star"])
    shared_count = sum(1 for s in [case_subject] + controls if int(chosen_bucket[s]["Q_star"]) == chosen_q)
    subject_fact_counts = {s: int(chosen_bucket[s]["n"]) for s in [case_subject] + controls}

    return {
        "cell": best_cell,
        "rule_name": selection_cfg["rule_name"],
        "rule_description": selection_cfg["rule_description"],
        "Q_star_case": str(chosen_q),
        "margin": str(best_key[0]),
        "shared_by_subjects": shared_count,
        "subject_fact_counts": subject_fact_counts,
        "all_cell_margins": {k: str(v) for k, v in cell_margins.items()},
        "all_cell_q_case": {k: str(v) for k, v in cell_q_case.items()},
    }


def render_brief(
    cell_record: dict[str, Any],
    facts_by_id: dict[str, dict[str, Any]],
    target_info: dict[str, Any],
    anchor_year: int,
    selection_info: dict[str, Any],
    subject_fact_counts: dict[str, int],
    shared_by_subjects: int,
    seed: int = 20261213,
    display_subject_override: str | None = None,
) -> str:
    """Render a deterministic noir Brief from cell_record['links'] alone (M14–M17)."""
    subject = cell_record["subject"]
    subj_name = display_subject_override or SUBJECT_DISPLAY.get(subject, subject)
    target_id = cell_record["target"]
    target_name = target_info["name"]
    target_year = int(target_info["year"])
    cell_id = cell_record["cell"]
    i_code, w_code, c_code, a_code = cell_id.split(".")
    links = cell_record["links"]
    n = int(cell_record["n"])
    y_val = int(cell_record["Y"])
    comb_str = str(cell_record["combine"])
    q_star_str = str(cell_record["Q_star"])

    # Deterministic seed combining base seed + subject + target + cell
    seed_str = f"{seed}:{subject}:{target_id}:{cell_id}"
    rng = random.Random(seed_str)
    tpl_indices = list(range(len(NOIR_TEMPLATES)))
    rng.shuffle(tpl_indices)

    lines: list[str] = []
    lines.append(f"CASE FILE: {subj_name} / Target {target_id} ({target_name}) / Cell {cell_id}")
    lines.append(f"CLAIM: {CLAIM_VERBATIM}")
    lines.append("")
    lines.append(
        f"It was the kind of damp evening when only the arithmetic keeps its story straight. "
        f"On the table sits the dossier for {subj_name}, measured against {target_name} ({target_year}) "
        f"under specification {cell_id}. Every link below is drawn straight from the verified docket."
    )
    lines.append("")
    lines.append("CHAIN OF LINKS:")

    running_prod = 1
    running_sum = 0
    seen_pairs: list[tuple[str, int]] = []

    for idx, link in enumerate(links, 1):
        fid = link["fact"]
        k = int(link["k"])
        seen_pairs.append((fid, k))
        fact_rec = facts_by_id.get(fid)
        if fact_rec is None:
            raise KeyError(f"Cited fact id not found in facts.jsonl: {fid}")
        stmt = normalize_verb_phrase(fact_rec["statement"])

        if c_code == "C1":
            running_prod *= k
            running_val = str(running_prod)
        elif c_code in ("C2", "C4"):
            running_sum += k
            running_val = str(running_sum)
        elif c_code == "C3":
            top7 = sorted(seen_pairs, key=lambda p: (-p[1], p[0]))[:7]
            p_val = 1
            for _, tk in top7:
                p_val *= tk
            running_val = str(p_val)
        else:
            raise ValueError(f"Unknown combine rule in cell: {c_code}")

        tpl = NOIR_TEMPLATES[tpl_indices[(idx - 1) % len(tpl_indices)]]
        sentence = tpl.format(subj=subj_name, stmt=stmt, fid=fid)
        lines.append(f"Link {idx} [{fid}] (k={k}, running={running_val}): {sentence}")

    lines.append("")
    lines.append("DERIVATION OF Q* (PLAIN ARITHMETIC):")
    lines.append(f"  Inclusion rule: {i_code} | Weights: {w_code} | Combine rule: {c_code} | Anchor: {a_code}")
    lines.append(f"  Kept facts (n): {n}")
    if c_code == "C1":
        lines.append(f"  Step 1 (C1 product of all {n} factors k): combine = {comb_str}")
    elif c_code == "C2":
        lines.append(f"  Step 1 (C2 sum of k = {running_sum}, multiplied by n = {n}): combine = {running_sum} * {n} = {comb_str}")
    elif c_code == "C3":
        top7 = sorted(seen_pairs, key=lambda p: (-p[1], p[0]))[:7]
        factors_desc = " * ".join(f"{tk} [{tf}]" for tf, tk in top7)
        lines.append(f"  Step 1 (C3 product of top {len(top7)} largest k): {factors_desc} = {comb_str}")
    elif c_code == "C4":
        lines.append(f"  Step 1 (C4 square of sum of k = {running_sum}): combine = {running_sum}^2 = {comb_str}")

    lines.append(f"  Step 2 (Year gap Y): target_year = {target_year}, anchor_year ({a_code}) = {anchor_year}, Y = |{target_year} - {anchor_year}| = {y_val}")
    lines.append(f"  Step 3 (Quinnteger Q*): Q* = combine * Y = {comb_str} * {y_val} = {q_star_str}")
    lines.append("")
    lines.append(
        f"That leaves one integer standing under the streetlight when the rain lets up: Q* = {q_star_str}. "
        f"Every link checked, every factor multiplied in plain sight, and the case file calls {q_star_str} its proof."
    )
    lines.append("")
    rule_name = selection_info["rule_name"]
    lines.append(
        f'Selected: cell {cell_id} of 192, by rule "{rule_name}" (see AUDIT.md). '
        f"In this cell Q* is shared by {shared_by_subjects} of 4 subjects."
    )
    counts_str = ", ".join(f"{s}={subject_fact_counts.get(s, 0)}" for s in ("Quinn", "Vulcano", "Gatto", "Murray"))
    lines.append(f"Facts contributed to cell {cell_id}: {counts_str}.")
    return "\n".join(lines) + "\n"


def parse_links_and_recompute_q_star(brief_text: str) -> dict[str, Any]:
    """Parse links, combine rule, Y, and printed Q* from Brief text and recompute Q* (M25.2, X7)."""
    link_re = re.compile(r"^Link\s+\d+\s+\[([A-Za-z0-9_-]+)\]\s+\(k=(\d+),\s+running=(\d+)\):", re.MULTILINE)
    links = [(m.group(1), int(m.group(2)), int(m.group(3))) for m in link_re.finditer(brief_text)]

    cell_m = re.search(r"Cell\s+(I\d\.W\d\.C\d\.A\d)", brief_text)
    y_m = re.search(r"Y\s*=\s*\|\d+\s*-\s*\d+\|\s*=\s*(\d+)", brief_text)
    q_m = re.search(r"Q\*\s*=\s*combine\s*\*\s*Y\s*=\s*\d+\s*\*\s*\d+\s*=\s*(\d+)", brief_text)
    if not (cell_m and y_m and q_m):
        raise ValueError("Brief missing required derivation lines for parsing")

    cell_id = cell_m.group(1)
    c_code = cell_id.split(".")[2]
    y_val = int(y_m.group(1))
    printed_q = int(q_m.group(1))
    n = len(links)

    if n == 0:
        comb = 0
    elif c_code == "C1":
        comb = 1
        for _, k, _ in links:
            comb *= k
    elif c_code == "C2":
        comb = sum(k for _, k, _ in links) * n
    elif c_code == "C3":
        top7 = sorted(links, key=lambda x: (-x[1], x[0]))[:7]
        comb = 1
        for _, k, _ in top7:
            comb *= k
    elif c_code == "C4":
        s = sum(k for _, k, _ in links)
        comb = s * s
    else:
        raise ValueError(f"Unsupported combine code: {c_code}")

    recomputed_q = 0 if (n == 0 or y_val == 0) else comb * y_val
    return {
        "cell": cell_id,
        "link_count": n,
        "fact_ids": [fid for fid, _, _ in links],
        "Y": y_val,
        "combine_recomputed": str(comb),
        "Q_star_recomputed": str(recomputed_q),
        "Q_star_printed": str(printed_q),
        "matches": recomputed_q == printed_q,
    }
