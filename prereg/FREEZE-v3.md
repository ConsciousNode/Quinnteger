# FREEZE v3 (2026-12-13)
Frozen by Ed Interim (head auditor) on Kham's go-ahead, before any v3 delivery exists.

| File | SHA-256 |
|---|---|
| `spec/SPEC-QUINNTEGER-v3.md` | `a4bc6900becd77f21b178579ab6cd6bec181c703f07a509dbe00f2e741c8f24a` |
| `prereg/PREREG-QUINNTEGER-v3.md` | `bc63cf7a12509fef408bb5d08360efcd0efa6a7a77da19807ad5527fef6ba3f6` |

Commit holding both files as frozen: `414d30d9f33d270797abd364700d84b6c63c0c3e`. This note is committed right after it. (The freeze marker is the commit hash, since tags can't be pushed from this session.)

Template: `clean-room/TEMPLATE.md` v2, commit 6c05623, SHA-256 `adea14ef…09ef`.

**Not frozen here:** the `config/` files, which the builder writes. They are checked at audit against the declared values: resample seed 20261213, keep probability 0.8, pool floor 90 and quotas, specific floor 50 (≥ 3 per category), coverage threshold 0.60 and its stoplist, worked vector M13.

**What the builder gets:** the spec only (and the template). The preregistration, predictions and `audit/` stay with the auditor. A change to either frozen file after this note is a v4.
