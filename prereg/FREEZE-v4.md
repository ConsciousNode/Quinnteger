# FREEZE v4 (2026-12-14)
Frozen by Ed Interim (head auditor) on Kham's go-ahead, before any v4 delivery exists.

| File | SHA-256 |
|---|---|
| `spec/SPEC-QUINNTEGER-v4.md` | `4e6c5915d3d2cd1a2186dccf77cedcc63a249ef283e39bae69255b4c8ae8ed5a` |
| `prereg/PREREG-QUINNTEGER-v4.md` | `af8df4b8263e35fb55792c703a5100673ab15c895b0517b6e6af0fda4b99d409` |

Commit holding both files as frozen: `540bfb4`. This note is committed right after it. (The freeze marker is the commit hash, since tags can't be pushed from this session.)

Template: `clean-room/TEMPLATE.md` v2, commit 6c05623, SHA-256 `adea14ef…09ef`.

**Not frozen here:** the `config/` files, which the builder writes. They are checked at audit against the declared values: resample seed 20261213, keep probability 0.8, pool floor 90 and quotas (9, 15, 12, 12, 12, 12, 9, 9), specific floor 50 (≥ 3 per category), coverage threshold 0.60 and its stoplist (every number counts), dedupe threshold 0.90, collection caps 25 per category and 150 per subject, worked vector M13 (2160, 90, 960, 2160, 3840, 270, 960, 0).

**What the builder gets:** the spec only (and the template). The preregistration and predictions stay with the auditor. A change to either frozen file after this note is a v5.
