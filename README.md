# Quinnteger

A satire and a cautionary tale, built to be measured honestly: a machine that produces a beautiful, coherent argument that Brian "Q" Quinn failed the world by not making Balanced Murranary first, where the whole proof is one number, the **Quinnteger**, and an audit that opens the machine up to see what the number is worth.

It has nothing to do with the maths of [Murranary](https://github.com/ConsciousNode/Murranary) beyond the joke. Specs follow [Clean Room GPT](https://github.com/ConsciousNode/clean-room) (template v2).

## Layout
- `spec/`: the Clean Room specs. `SPEC-QUINNTEGER-v1.md` is what Neon built; `SPEC-QUINNTEGER-v2.md` is the draft fixing what the audit found (not frozen).
- `prereg/`: preregistrations, written and dated before a run. `PREREG-QUINNTEGER-v1.md` is the one run 1 was judged by. A v2 prereg comes before any v2 run.
- `runs/v1-neon/`: Neon's delivery for v1.0.0, untouched: the zip (SHA-256 `fd3f7914dda2611d3eea3089924bb150e8f86fe7461d9f5583c42c5ef09b2de5`), its `Report_1.md`, the case-file HTML, and the zip unpacked under `package/`.
- `runs/v4-neon/`: Neon's delivery for v4.0.0 (zip SHA-256 `ce1d3b5e51bd55ade7b1bd6a5d0c0465d4a70cb5c8a9eed6d12421d46babd0cc`), its `Report_1.md`, the case-file HTML and the unpacked package.
- `runs/v3-neon/`: Neon's delivery for v3.0.0 (zip SHA-256 `a231a87dcee1e281895c7926832b52cec8f37a23dad78879a25decf0bc77f4ac`), its `Report_1.md`, the case-file HTML and the unpacked package.
- `runs/v2-neon/`: Neon's delivery for v2.0.0 (zip SHA-256 `e1b62ce3eed088ba154781d5385466621ff77f21c68bcd2adbd3dce919791b95`), its `Report_1.md`, the case-file HTML and the unpacked package.
- `audit/ed-v1/` to `audit/ed-v4/`: Ed's audits of runs 1 to 4 and the scripts behind them.

## Status
- Run 1 (v1 spec, Neon): **EMPTY**. All four subjects shared the same Q* in the selected cell; Quinn strictly first in none of 192 cells.
- Run 2 (v2 spec, frozen at `a336521`): **EMPTY** by the preregistered table. In arm U (all facts) Quinn is strictly first in 119 of 192 cells, but the lead disappears when fact counts are equalized (0 of 192), and it is fragile under resampling. Quinn simply has the most subject-specific facts. Two flaws in our own design are recorded in `audit/ed-v2/AUDIT-ED-v2.md` (G1, G2) for a v3.
- Run 3 (v3 spec, frozen): **EMPTY**. The machine's lead went to Murray (strictly first in 147 of 192 cells in arm U); Quinn led 15. Details and six findings in `audit/ed-v3/AUDIT-ED-v3.md`.
- Run 4 (v4 spec, frozen at `540bfb4`): **LEADS ONLY BY DOCUMENTATION**. Q is strictly first in 118 of 192 cells in arm U and the lead holds up under resampling (0.778 of draws against a 0.75 bar), but it disappears when only `VERIFIED` facts count, in arm S (Murray leads) and in the equalized control, which mostly ties. Details and six findings in `audit/ed-v4/AUDIT-ED-v4.md`.

## Notes
- Facts only, no quotations, nothing about family, relationships, health, money, addresses or legal matters, nothing disparaging.
- Kham intends to share the finished repos with the Tenderloins' PR team, and the contents are written with that in mind: facts only, kind, nothing disparaging.

History before this repo lives in [The Office](https://github.com/ConsciousNode/The-Office) under `dev/quinnteger/` and `dev/2026-12-12_ed_q-integer-*` (an earlier, misread study using Murranary maths, kept as a labelled miss).

License: MIT.
