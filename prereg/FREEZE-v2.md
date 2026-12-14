# FREEZE v2 (2026-12-13)
Frozen by Ed Interim (head auditor) on Kham's go-ahead, before any v2 delivery exists.

| File | SHA-256 |
|---|---|
| `spec/SPEC-QUINNTEGER-v2.md` | `b09cd004b6d56068c53b384446f254ab396b5853744d79302c23f85077750ea9` |
| `prereg/PREREG-QUINNTEGER-v2.md` | `6870eec46662a7702ef4182349d671f1d2eb99deb16bc5e813ef1f5d2e519209` |

Commit holding both files as frozen: `a336521e6a1a01719f8132d1e4d677a74bf9018f`. This note is committed right after it. (A `v2-freeze` git tag couldn't be pushed from this session, so the commit hash above is the freeze marker.)

Template: `clean-room/TEMPLATE.md` v2, commit 6c05623, SHA-256 `adea14ef…09ef`.

**Not frozen here, and why:** the `config/` files (`grid.json`, `targets.json`, `categories.json`, `selection.json`, `rater_seed.json`, `mask.json`, `resample_seed.json`) don't exist until the builder writes them. They're checked at audit against the values the spec and prereg declare: resample seed 20261213, arm U keep probability 0.8, pool floor 90 and its quotas, worked vector M13 (2160, 90, 960, 2160, 3840, 270, 960, 0).

**What the builder gets:** the spec only (and the template, if asked). The preregistration, its predictions and `audit/` stay with the auditor. A change to either frozen file after this note is a v3.
