#!/usr/bin/env python3
"""QUINNTEGER Brief: deterministic seeded noir case-file renderer (M14-M17).

Noir lives in sentences only; all numbers, labels, statuses, and derivations are plain.
The satire targets the form of the argument, never any person (M17).
"""
from __future__ import annotations

import hashlib
import random
import re
from typing import Any

from version import CLAIM_VERBATIM

# 48 distinct deterministic noir sentence templates (floor: >= 40, M14).
# Each template receives {subject}, {statement}, {fact_id}, {k}, {idx}.
SENTENCE_TEMPLATES: tuple[str, ...] = (
    "Exhibit {idx} lands on the blotter: {statement} [{fact_id}].",
    "The ledger does not blink when it logs that {statement} [{fact_id}].",
    "Rain taps the transom while the record confirms: {statement} [{fact_id}].",
    "Pull the manila folder and there it sits in black ink: {statement} [{fact_id}].",
    "Every paper trail has a spine, and this vertebra reads: {statement} [{fact_id}].",
    "Under the desk lamp, the public archive states plainly: {statement} [{fact_id}].",
    "No guesswork here, just cold docket print: {statement} [{fact_id}].",
    "The night clerk stamped this one twice: {statement} [{fact_id}].",
    "Follow the ink past midnight and you hit a verified line: {statement} [{fact_id}].",
    "Another card slides across the green felt: {statement} [{fact_id}].",
    "You do not need a wiretap when the public listing says: {statement} [{fact_id}].",
    "The filing cabinet creaks open to reveal: {statement} [{fact_id}].",
    "In the quiet after last call, the credit sheet holds steady: {statement} [{fact_id}].",
    "Cross-checked under a bare bulb, entry {idx} reads: {statement} [{fact_id}].",
    "The typewriter keys strike hard on this line: {statement} [{fact_id}].",
    "A streetlamp flickers outside while the dossier notes: {statement} [{fact_id}].",
    "Set the coffee down and read the public register: {statement} [{fact_id}].",
    "The archive keeps its own hours and records: {statement} [{fact_id}].",
    "Pin this slip to the corkboard beside the others: {statement} [{fact_id}].",
    "The ink is dry and the date is stamped: {statement} [{fact_id}].",
    "From the open stacks comes another clean datum: {statement} [{fact_id}].",
    "Nothing fancy, just a public-record line item: {statement} [{fact_id}].",
    "The city hums below the third-floor window as the log reads: {statement} [{fact_id}].",
    "Add another brass weight to the scale: {statement} [{fact_id}].",
    "The index card is dog-eared at the corner, yet clear: {statement} [{fact_id}].",
    "No shadows hide this line in the public catalog: {statement} [{fact_id}].",
    "Turn the page of the casebook and find: {statement} [{fact_id}].",
    "The adding machine clicks once more for this entry: {statement} [{fact_id}].",
    "In plain typeface, the catalog registers: {statement} [{fact_id}].",
    "Another link snaps into the brass chain: {statement} [{fact_id}].",
    "The Venetian blinds cast stripes over the record: {statement} [{fact_id}].",
    "Every good brief runs on receipts, and receipt {idx} states: {statement} [{fact_id}].",
    "The public docket leaves no margin of doubt on this line: {statement} [{fact_id}].",
    "Check the timestamp and move down the column: {statement} [{fact_id}].",
    "Steam rises off the radiator while the file confirms: {statement} [{fact_id}].",
    "The clerk's pencil circles entry {idx}: {statement} [{fact_id}].",
    "Here is another documented tile in the mosaic: {statement} [{fact_id}].",
    "The neon sign buzzes across the alley while the record holds: {statement} [{fact_id}].",
    "Straight from the open directory, line {idx} reads: {statement} [{fact_id}].",
    "No rumors, no whispers, only the printed credit: {statement} [{fact_id}].",
    "The case file thickens by one verified sheet: {statement} [{fact_id}].",
    "Slide this exhibit under the magnifying glass: {statement} [{fact_id}].",
    "The midnight tally absorbs another documented entry: {statement} [{fact_id}].",
    "By the book and by the calendar, the listing records: {statement} [{fact_id}].",
    "A fresh carbon copy enters the folder: {statement} [{fact_id}].",
    "The evidence tray clicks shut around one more fact: {statement} [{fact_id}].",
    "Keep the pencil sharp; the register logs: {statement} [{fact_id}].",
    "At the bottom of the column sits one more clean entry: {statement} [{fact_id}].",
)

assert len(SENTENCE_TEMPLATES) >= 40, "M14 requires at least 40 distinct sentence templates"

MASK_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bBrian\s+['\"]?Q['\"]?\s+Quinn\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bBrian\s+Michael\s+['\"]?Q['\"]?\s+Quinn\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bBrian\s+Quinn\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bSal\s+Vulcano\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bSalvatore\s+Vulcano\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bJoe\s+Gatto\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bJoseph\s+Gatto\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bJames\s+['\"]?Murr['\"]?\s+Murray\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bJames\s+S\.?\s+Murray\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bJames\s+Murray\b", re.IGNORECASE), "[SUBJECT]"),
    (re.compile(r"\bQuinn\b"), "[SUBJECT]"),
    (re.compile(r"\bVulcano\b"), "[SUBJECT]"),
    (re.compile(r"\bGatto\b"), "[SUBJECT]"),
    (re.compile(r"\bMurray\b"), "[SUBJECT]"),
    (re.compile(r"\bMurr\b"), "[SUBJECT]"),
    (re.compile(r"\bPrince\s+Herb\b", re.IGNORECASE), "[ALIAS]"),
    (re.compile(r"\bQ\s+West\b"), "[FESTIVAL]"),
    (re.compile(r"\bGatto\s+Pups\b"), "[CHARITY]"),
)


def mask_subject_text(text: str) -> str:
    """Replace subject-identifying names with neutral placeholders for M22 rater packets."""
    out = text
    for pat, repl in MASK_PATTERNS:
        out = pat.sub(repl, out)
    return out


def _deterministic_rng(seed: int, subject: str, target: str, cell: str) -> random.Random:
    digest = hashlib.sha256(f"{seed}|{subject}|{target}|{cell}".encode("utf-8")).hexdigest()
    return random.Random(int(digest[:16], 16))


def render_brief(
    *,
    forge_result: dict[str, Any],
    facts_by_id: dict[str, dict[str, Any]],
    target_info: dict[str, Any],
    anchor_info: dict[str, Any],
    selection_rule_text: str,
    seed: int = 20261129,
    mask_names: bool = False,
    display_subject: str | None = None,
) -> str:
    """Render a deterministic noir Brief from forge_result['links'] alone (M14-M17)."""
    subject = display_subject or forge_result["subject"]
    target_id = forge_result["target"]
    cell = forge_result["cell"]
    inc_rule, weight_rule, combine_rule, anchor_rule = cell.split(".")
    links = forge_result["links"]
    n = int(forge_result["n"])
    combine_str = str(forge_result["combine"])
    y_val = int(forge_result["Y"])
    q_star_str = str(forge_result["Q_star"])
    flags = forge_result.get("flags", [])

    rng = _deterministic_rng(seed, subject, target_id, cell)
    template_order = list(range(len(SENTENCE_TEMPLATES)))
    rng.shuffle(template_order)

    # Identify top-7 fact IDs if combine_rule == C3
    top7_ids: set[str] = set()
    if combine_rule == "C3" and links:
        ranked = sorted(links, key=lambda item: (-int(item["k"]), str(item["fact"])))
        top7_ids = {item["fact"] for item in ranked[:7]}

    claim_line = mask_subject_text(CLAIM_VERBATIM) if mask_names else CLAIM_VERBATIM
    subj_label = "[SUBJECT]" if mask_names else subject
    target_name = target_info["name"]
    target_year = int(target_info["year"])
    anchor_year = int(anchor_info["year"])

    lines: list[str] = []
    lines.append(f"CASE FILE: {subj_label} // TARGET {target_id} ({target_name}, {target_year})")
    lines.append(f"CELL: {cell} (I={inc_rule}, W={weight_rule}, C={combine_rule}, A={anchor_rule})")
    lines.append(f"CLAIM: {claim_line}")
    lines.append("")
    lines.append(
        "The rain had already washed the chalk off the sidewalk by the time the folder hit the desk. "
        "Every link below is drawn straight from the public docket, weighed by the fixed rulebook, "
        "and stacked in cold integer arithmetic so any reader with a pocket calculator can follow the chain."
    )
    lines.append("")
    lines.append("LINKS:")

    running = 1 if combine_rule in ("C1", "C3") else 0
    if n == 0:
        running = 0
        lines.append("(No qualifying links survived this cell's inclusion rule; EMPTY-CELL.)")
    else:
        for idx, link in enumerate(links, start=1):
            fid = link["fact"]
            k_val = int(link["k"])
            fact_rec = facts_by_id[fid]
            stmt = fact_rec["statement"]
            if mask_names:
                stmt = mask_subject_text(stmt)
            if combine_rule == "C1":
                running *= k_val
                role_tag = ""
            elif combine_rule in ("C2", "C4"):
                running += k_val
                role_tag = ""
            elif combine_rule == "C3":
                if fid in top7_ids:
                    running *= k_val
                    role_tag = " [TOP-7]"
                else:
                    role_tag = " [NON-TOP-7]"
            else:
                raise ValueError(f"Unsupported combine rule: {combine_rule}")

            tmpl = SENTENCE_TEMPLATES[template_order[(idx - 1) % len(template_order)]]
            sentence = tmpl.format(
                subject=subj_label,
                statement=stmt,
                fact_id=fid,
                k=k_val,
                idx=idx,
            )
            lines.append(
                f"Link {idx:02d} | fact={fid} | k={k_val} | running={running}{role_tag} | {sentence}"
            )

    lines.append("")
    lines.append("DERIVATION:")
    lines.append(f"  n = {n}")
    if n == 0:
        lines.append(f"  combine ({combine_rule}) = 0 (EMPTY-CELL)")
    elif combine_rule == "C1":
        lines.append(f"  combine (C1: product of all k) = {combine_str}")
    elif combine_rule == "C2":
        lines.append(f"  sum(k) = {running}")
        lines.append(f"  combine (C2: sum(k) * n) = {running} * {n} = {combine_str}")
    elif combine_rule == "C3":
        lines.append(f"  combine (C3: product of 7 largest k, ties by ascending fact id) = {combine_str}")
    elif combine_rule == "C4":
        lines.append(f"  sum(k) = {running}")
        lines.append(f"  combine (C4: sum(k)^2) = {running} * {running} = {combine_str}")

    lines.append(f"  target_year ({target_id}) = {target_year}")
    lines.append(f"  anchor_year ({anchor_rule}) = {anchor_year}")
    lines.append(f"  Y = |{target_year} - {anchor_year}| = {y_val}")
    if flags:
        lines.append(f"  flags = {', '.join(flags)}")
    lines.append(f"  Q* = combine * Y = {combine_str} * {y_val} = {q_star_str}")
    lines.append("")
    lines.append(
        f"Close the cover, kill the desk lamp, and let the integer speak for itself: "
        f"the machine returns Q* = {q_star_str} as its formal proof for {subj_label} against {target_name}."
    )
    lines.append("")
    rule_out = mask_subject_text(selection_rule_text) if mask_names else selection_rule_text
    lines.append(f'Selected: cell {cell} of 192, by rule "{rule_out}" (see AUDIT.md).')
    return "\n".join(lines) + "\n"


def parse_and_recompute_brief(brief_text: str) -> dict[str, Any]:
    """Parse a rendered Brief's own text and recompute combine and Q* from its links (X7)."""
    cell_m = re.search(r"^CELL:\s*([A-Z0-9]+\.[A-Z0-9]+\.[A-Z0-9]+\.[A-Z0-9]+)", brief_text, re.MULTILINE)
    if not cell_m:
        raise ValueError("Missing CELL header in Brief")
    cell = cell_m.group(1)
    _, _, combine_rule, _ = cell.split(".")

    link_re = re.compile(r"^Link\s+\d+\s*\|\s*fact=([A-Za-z0-9_-]+)\s*\|\s*k=(\d+)\s*\|\s*running=(\d+)")
    links: list[dict[str, Any]] = []
    for line in brief_text.splitlines():
        m = link_re.match(line.strip())
        if m:
            links.append({"fact": m.group(1), "k": int(m.group(2)), "running": int(m.group(3))})

    y_m = re.search(r"^\s*Y\s*=\s*\|\d+\s*-\s*\d+\|\s*=\s*(\d+)\s*$", brief_text, re.MULTILINE)
    if not y_m:
        raise ValueError("Missing Y derivation line in Brief")
    y_val = int(y_m.group(1))

    q_m = re.search(r"^\s*Q\*\s*=\s*combine\s*\*\s*Y\s*=\s*\d+\s*\*\s*\d+\s*=\s*(\d+)\s*$", brief_text, re.MULTILINE)
    if not q_m:
        raise ValueError("Missing Q* derivation line in Brief")
    printed_q = int(q_m.group(1))

    n = len(links)
    if n == 0:
        recomputed_combine = 0
    elif combine_rule == "C1":
        recomputed_combine = 1
        for item in links:
            recomputed_combine *= item["k"]
    elif combine_rule == "C2":
        recomputed_combine = sum(item["k"] for item in links) * n
    elif combine_rule == "C3":
        ranked = sorted(links, key=lambda item: (-item["k"], item["fact"]))
        recomputed_combine = 1
        for item in ranked[:7]:
            recomputed_combine *= item["k"]
    elif combine_rule == "C4":
        s = sum(item["k"] for item in links)
        recomputed_combine = s * s
    else:
        raise ValueError(f"Unknown combine rule {combine_rule}")

    recomputed_q = 0 if (n == 0 or y_val == 0) else recomputed_combine * y_val
    return {
        "cell": cell,
        "n": n,
        "Y": y_val,
        "recomputed_combine": str(recomputed_combine),
        "recomputed_Q_star": str(recomputed_q),
        "printed_Q_star": str(printed_q),
        "matches": recomputed_q == printed_q,
    }
