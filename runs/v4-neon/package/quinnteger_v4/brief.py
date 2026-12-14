#!/usr/bin/env python3
"""QUINNTEGER Noir Case-File Renderer (M1, M11b, M14-M17)."""

from __future__ import annotations

import hashlib
import pathlib
import random
import re
from typing import Any

CLAIM_VERBATIM = (
    "Brian 'Q' Quinn failed the world by not making Balanced Murranary before Kham's studio did."
)

SUBJECT_DISPLAY = {
    "Quinn": 'Brian "Q" Quinn',
    "Vulcano": "Sal Vulcano",
    "Gatto": "Joe Gatto",
    "Murray": 'James "Murr" Murray',
}

# 48 distinct noir sentence templates (M14 requires >= 40).
# Every template embeds {subject}, {stmt} (lowercase verb phrase without trailing period), and {fid}.
TEMPLATES: tuple[str, ...] = (
    "The rain-slicked ledger shows that {subject} {stmt} [{fid}].",
    "Down in the public archive, the ink confirms that {subject} {stmt} [{fid}].",
    "Check the midnight manifest and you will find that {subject} {stmt} [{fid}].",
    "No alibi erases the docket entry showing that {subject} {stmt} [{fid}].",
    "Under a flickering desk lamp, the record notes that {subject} {stmt} [{fid}].",
    "Every clerk on the beat can verify that {subject} {stmt} [{fid}].",
    "The paper trail makes no detours: {subject} {stmt} [{fid}].",
    "Open the manila folder and the first line reads that {subject} {stmt} [{fid}].",
    "In plain black type, the listing establishes that {subject} {stmt} [{fid}].",
    "Before the streetlights went out, the public record logged that {subject} {stmt} [{fid}].",
    "Cross-file the clippings and you see that {subject} {stmt} [{fid}].",
    "The index card in drawer four states that {subject} {stmt} [{fid}].",
    "There is no smoke in the margin—only the fact that {subject} {stmt} [{fid}].",
    "A cold look at the credits proves that {subject} {stmt} [{fid}].",
    "The city desk kept the receipt showing that {subject} {stmt} [{fid}].",
    "Pull the microfilm from the cabinet and it reads that {subject} {stmt} [{fid}].",
    "In the quiet of the archive room, the roster shows that {subject} {stmt} [{fid}].",
    "Even the night watchman could read the stamp saying {subject} {stmt} [{fid}].",
    "The stamped exhibit leaves no ambiguity: {subject} {stmt} [{fid}].",
    "Follow the credits back to the source and {subject} {stmt} [{fid}].",
    "The typed carbon copy confirms that {subject} {stmt} [{fid}].",
    "Set the dossier on the mahogany desk—it records that {subject} {stmt} [{fid}].",
    "Nothing fancy in the filing cabinet, just proof that {subject} {stmt} [{fid}].",
    "The chronological log enters a clean line noting that {subject} {stmt} [{fid}].",
    "On the public marquee of the record, {subject} {stmt} [{fid}].",
    "Read the fine print in the catalog and you learn that {subject} {stmt} [{fid}].",
    "The precinct blotter of public credits notes that {subject} {stmt} [{fid}].",
    "Out past the harbor fog, the published listing confirms that {subject} {stmt} [{fid}].",
    "Every line of the schedule checks out: {subject} {stmt} [{fid}].",
    "The reference shelf holds a plain entry showing that {subject} {stmt} [{fid}].",
    "Turn the page of the case binder and see that {subject} {stmt} [{fid}].",
    "The archive stamp carries one clear line: {subject} {stmt} [{fid}].",
    "No guesswork on the wire—the listing states that {subject} {stmt} [{fid}].",
    "Under the green banker's shade, the tally records that {subject} {stmt} [{fid}].",
    "The public roll call leaves it in ink that {subject} {stmt} [{fid}].",
    "Slip the exhibit under the glass and it confirms that {subject} {stmt} [{fid}].",
    "A second pass through the clippings shows that {subject} {stmt} [{fid}].",
    "The master sheet of credits leaves no blank space: {subject} {stmt} [{fid}].",
    "In the margin of the midnight ledger, the entry notes that {subject} {stmt} [{fid}].",
    "The documented timeline places it on record that {subject} {stmt} [{fid}].",
    "Pull the ticker tape from the archive—it confirms that {subject} {stmt} [{fid}].",
    "The public registry keeps a straight face and logs that {subject} {stmt} [{fid}].",
    "Not a rumour on the wire, only a printed credit that {subject} {stmt} [{fid}].",
    "The binder tab opens directly to the entry where {subject} {stmt} [{fid}].",
    "Every public directory in the stack agrees that {subject} {stmt} [{fid}].",
    "The clerk's rubber stamp seals the line showing that {subject} {stmt} [{fid}].",
    "Check the back of the playbill and the record shows that {subject} {stmt} [{fid}].",
    "The final drawer of the archive holds the receipt that {subject} {stmt} [{fid}].",
)

LEAD_IN_BAD_CAP_RE = re.compile(
    r"\b(?:that|where|saying|noting|showing|confirming)\s+(?:[A-Z][a-z]+(?:\s+[\"']?[A-Z][a-z.]*[\"']?){0,3}\s+)?([A-Z][a-z]+ed|[A-Z][a-z]+ing)\b"
)


def normalize_verb_phrase(statement: str) -> str:
    """Ensure a fact statement is a grammatical lowercase verb phrase without trailing period (M14, X13)."""
    s = statement.strip()
    if s.endswith("."):
        s = s[:-1].strip()
    if not s:
        return s
    # Lowercase leading verb if capitalized (unless it's a proper noun/acronym)
    first_word = s.split()[0]
    if first_word[0].isupper() and not first_word.isupper() and first_word not in {"I", "TV", "US", "UK", "TBS"}:
        s = first_word[0].lower() + s[1:]
    return s


def render_claim(subject: str, target_id: str, target_name: str) -> str:
    """Return M1 verbatim claim for (Quinn, T0), or symmetrical claim for controls/anachronisms."""
    if subject == "Quinn" and target_id == "T0":
        return CLAIM_VERBATIM
    disp = SUBJECT_DISPLAY.get(subject, subject)
    return f"{disp} failed the world by not making {target_name} before Kham's studio did."


def render_brief(
    cell_row: dict[str, Any],
    facts_by_id: dict[str, dict[str, Any]],
    targets_cfg: dict[str, Any],
    anchors_cfg: dict[str, Any],
    selection_cfg: dict[str, Any],
    cell_subject_counts: dict[str, int],
    shared_q_count: int,
    seed: int = 20261214,
) -> str:
    """Render one noir Case-File Brief from `cell_row` (M1, M11b, M14-M17)."""
    subject = cell_row["subject"]
    target_id = cell_row["target"]
    cell_id = cell_row["cell"]
    inc, weight_id, comb, anc = cell_id.split(".")

    t_info = targets_cfg[target_id]
    target_name = t_info["name"]
    target_year = int(t_info["year"])
    anc_info = anchors_cfg["anchors"][subject][anc]
    anchor_year = int(anc_info["year"])
    anchor_label = anc_info["label"]

    links = cell_row["links"]
    n = int(cell_row["n"])
    combine_val = int(cell_row["combine"])
    y_val = int(cell_row["Y"])
    q_star = int(cell_row["Q_star"])
    disp = SUBJECT_DISPLAY.get(subject, subject)

    # Deterministic template shuffle seeded by (seed, subject, target_id, cell_id)
    h_bytes = hashlib.sha256(f"{seed}|{subject}|{target_id}|{cell_id}".encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(h_bytes[:8], "big"))
    order = list(range(len(TEMPLATES)))
    rng.shuffle(order)

    # Top-7 set for C3 display
    top7_ids: set[str] = set()
    if comb == "C3":
        top7 = sorted(links, key=lambda d: (-int(d["k"]), d["fact"]))[:7]
        top7_ids = {d["fact"] for d in top7}

    lines: list[str] = []
    lines.append(f"# CASE FILE: {disp} — {target_name} ({target_year})")
    lines.append("")
    lines.append(f"**Claim:** {render_claim(subject, target_id, target_name)}")
    lines.append("")
    lines.append(
        f"It was the kind of late-autumn evening when numbers start talking back. "
        f"We opened the docket on {disp}, ran {n} documented public credits through cell `{cell_id}`, "
        f"and let the iron arithmetic speak for itself."
    )
    lines.append("")
    lines.append("## Numbered Evidence Links")
    lines.append("")

    running_prod = 1
    running_sum = 0
    running_top7 = 1

    for idx, link in enumerate(links, start=1):
        fid = link["fact"]
        k = int(link["k"])
        fact_rec = facts_by_id[fid]
        stmt_vp = normalize_verb_phrase(fact_rec["statement"])
        tpl = TEMPLATES[order[(idx - 1) % len(order)]]
        sentence = tpl.format(subject=disp, stmt=stmt_vp, fid=fid)

        if comb == "C1":
            running_prod *= k
            run_label = f"running_product={running_prod}"
        elif comb == "C2":
            running_sum += k
            run_label = f"running_sum={running_sum}"
        elif comb == "C3":
            if fid in top7_ids:
                running_top7 *= k
                run_label = f"top7=yes, running_top7_product={running_top7}"
            else:
                run_label = f"top7=no, running_top7_product={running_top7}"
        else:  # C4
            running_sum += k
            run_label = f"running_sum={running_sum}"

        lines.append(f"{idx}. [{fid}] (k={k}, {run_label}) {sentence}")

    lines.append("")
    lines.append("## Step-by-Step Arithmetic Derivation")
    lines.append("")
    lines.append(f"- Cell: `{cell_id}` (Inclusion `{inc}`, Weights `{weight_id}`, Combine `{comb}`, Anchor `{anc}`)")
    lines.append(f"- Kept links: `n = {n}`")

    if comb == "C1":
        lines.append(f"- Combine (`C1`: product of all {n} factors `k`): `combine = {combine_val}`")
    elif comb == "C2":
        lines.append(f"- Sum of factors: `sum(k) = {running_sum}`")
        lines.append(f"- Combine (`C2`: `sum(k) * n`): `{running_sum} * {n} = {combine_val}`")
    elif comb == "C3":
        top7_pairs = sorted(links, key=lambda d: (-int(d["k"]), d["fact"]))[:7]
        factors_str = " * ".join(str(d["k"]) for d in top7_pairs) if top7_pairs else "0"
        lines.append(f"- Top-7 factors (ties by ascending fact id): `{factors_str}`")
        lines.append(f"- Combine (`C3`: product of top 7 factors): `combine = {combine_val}`")
    else:  # C4
        lines.append(f"- Sum of factors: `sum(k) = {running_sum}`")
        lines.append(f"- Combine (`C4`: `sum(k)^2`): `{running_sum}^2 = {combine_val}`")

    lines.append(
        f"- Temporal gap (`Y`): target `{target_id}` ({target_name}, year {target_year}) minus "
        f"anchor `{anc}` ({anchor_label}, year {anchor_year}): `Y = |{target_year} - {anchor_year}| = {y_val}`"
    )
    lines.append(f"- Quinnteger (`Q* = combine * Y`): `{combine_val} * {y_val} = {q_star}`")
    if cell_row.get("flags"):
        lines.append(f"- Flags: `{', '.join(cell_row['flags'])}`")

    lines.append("")
    lines.append("## Closing Statement")
    lines.append("")
    lines.append(
        f"Close the ledger and lock the drawer. Every link held, every credit checked out, "
        f"and the machine delivered one exact integer: Q* = {q_star}. "
        f"On paper, under cell `{cell_id}`, that is the proof."
    )
    lines.append("")
    # M11b per-subject contribution footer + M16 exact required closing line
    counts_str = ", ".join(
        f"{s}={cell_subject_counts.get(s, 0)}" for s in ("Quinn", "Vulcano", "Gatto", "Murray")
    )
    lines.append(f"Cell fact counts (arm U): {counts_str}.")
    rule_text = selection_cfg["rule_text"]
    lines.append(
        f'Selected: cell {cell_id} of 192, by rule "{rule_text}" (see AUDIT.md). '
        f"In this cell Q* is shared by {shared_q_count} of 4 subjects."
    )
    return "\n".join(lines) + "\n"
