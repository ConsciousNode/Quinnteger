# QUINNTEGER v2.0.0 — Lifts & Data Provenance

## Code Lifts
**None.** All Python modules (`version.py`, `support_check.py`, `forge.py`, `check_formula.py`, `brief.py`, `audit.py`, `report_gen.py`, `run_all.py`, `raters/score_ratings.py`, and `tests/test_quinnteger.py`) and HTML/CSS templates are 100% original code written from scratch for this build using the Python 3.11 standard library only (MIT Licence).

## Data Source Provenance & Licences
All facts in `facts/facts.jsonl` and anchor years in `facts/anchors.json` are factual metadata (titles, years, episode/season counts, documented roles, and credits) collected on `2026-12-13` from public listings across six distinct registrable domains. Verbatim metadata excerpts are stored in `facts/snapshots/` with SHA-256 hashes recorded in `facts/facts.jsonl`, `facts/anchors.json`, and `MANIFEST.md`:

| Domain | Snapshots | Source Licence / Terms Note |
|---|---|---|
| `wikipedia.org` | `wiki_quinn.txt`, `wiki_vulcano.txt`, `wiki_gatto.txt`, `wiki_murray.txt`, `wiki_ij.txt`, `wiki_tenderloins.txt`, `wiki_misery_index.txt`, `wiki_ij_movie.txt`, `wiki_setun.txt`, `wiki_slide_rule.txt` | CC BY-SA 4.0 (factual metadata & credits only; no prose copied) |
| `fandom.com` | `fandom_quinn.txt`, `fandom_vulcano.txt`, `fandom_gatto.txt`, `fandom_murray.txt`, `fandom_tenderloins.txt` | CC BY-SA 3.0 (factual metadata & credits only; no prose copied) |
| `apple.com` | `apple_tesd.txt`, `apple_tastebuds.txt`, `apple_ij_official.txt`, `apple_meet_cast.txt`, `apple_murray_lunchtable.txt`, `apple_murray_vulpis.txt`, `apple_murray_vine.txt`, `apple_gatto_stories.txt`, `apple_gatto_carolla.txt`, `apple_vulcano_rogan.txt`, `apple_vulcano_glassman.txt` | Public Apple Podcasts episode/show metadata listings |
| `rottentomatoes.com` | `rt_inside_jokes.txt`, `rt_misery_index.txt`, `rt_vulcano.txt`, `rt_gatto.txt` | Public television/film credit metadata listings |
| `jamesmurrayofficial.com` | `official_murray.txt` | Subject's official public bibliography/tour listing |
| `kycolonels.org` | `kycolonels.txt` | Public Famous Colonels roster listing |
