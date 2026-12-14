# LIFTS.md — External Code & Source Attribution

## Code Lifts
**None.** All Python modules (`version.py`, `forge.py`, `check_formula.py`, `brief.py`, `audit.py`, `render_report.py`, `run_all.py`, `raters/score_ratings.py`, `tests/test_suite.py`) and inline HTML/CSS in `case_file.html` were written from scratch using the Python 3.11 standard library only. No third-party code or templates were copied.

## Specification Reference
- Project specification: `TEMPLATE.md` v2, commit `6c05623`, SHA-256 prefix `adea14ef…09ef` (Ed Interim, DRAFT). Verbatim M1 claim text and worked test vector M13 are taken directly from the specification as required by contract.

## Factual Data Sources (Metadata Only; Zero Quotations)
All facts in `facts/facts.jsonl` and `facts/anchors.json` are short factual metadata paraphrases (<= 25 words, zero quotations) derived from public listings retrieved on `2026-12-13`. Each snapshot file in `facts/snapshots/` is hashed (SHA-256) and referenced in `facts/facts.jsonl` and `MANIFEST.md`:

- **Wikipedia** (`wikipedia.org`, CC BY-SA 4.0): biographical and show metadata pages for Brian Quinn, Sal Vulcano, Joe Gatto, James Murray, The Tenderloins, *Impractical Jokers*, *Impractical Jokers: The Movie*, *The Misery Index*, Setun, and William Oughtred.
- **Impractical Jokers Wiki on Fandom** (`fandom.com`, CC BY-SA 3.0): cast and show listing pages.
- **Official / Publisher & Podcast Listings** (`tellemstevedave.com`, `nopreshnetwork.com`, `joegattoofficial.com`, `jamesmurrayofficial.com`, `podcasts.apple.com`): public show, book, tour, and podcast episode metadata listings.
