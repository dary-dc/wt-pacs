state: done
started: 2026-12-25 14:38 UTC
heartbeat: 2026-12-25 14:40 UTC
by: SiWbKr88
outputs: claude/arm-decode-simd-review, 70ee05b9e, PR 884

## Resume

2026-12-25 14:40 UTC: 70ee05b9e on claude/arm-decode-simd-review: B1, M1, M2, m1-m3 fixed in the page, decode/codecs READMEs, build.sh, line doc. Next: line-doc size check merged onto claude/arm-decode-simd, gate --quick, ledger done.
2026-12-25 14:38 UTC: claimed. Next: the brief.

## Result

Done on `claude/arm-decode-simd-review` at 70ee05b9e (a commit on draft PR 884 into `claude/arm-decode-simd`); documents and one comment, nothing run.
B1: `docs/decode/evidence/arm-native-simd.md`'s Verdict corrected in place: a table of the pre-registered outcome per machine and set over the three runs (recomputed with `summary.py` from each run's committed rows), and the "optional gain" reading labelled a departure, the old wording kept as *Was:*. The plain prose, `docs/decode/README.md`'s P-ARM line and `docs/codecs/README.md`'s row follow it.
Per the table (measured, GitHub's Arm runners, not phones): Neoverse-N2 no port on every set; Apple M1 the port is part of the price on tomosynthesis (3 of 3 runs distinguished) and ultrasound (median over 1.2 in 3 of 3, distinguished in 1: the findings' "two of three" counts run 2 as distinguished, but its range 0.97–1.45 overlaps that run's A/A spread 0.88–1.14), not on MR.
M1: c ÷ a1 on M1 0.91–1.19, not distinguished from level; "about 10 % slower" kept as *Was:*.
M2: N2's verdict scoped to SIMDe's translation, the 64 → 16 `byte_alignment` named as a second difference (theory, source quoted from 0.31.0 `ojph_arch.h` line 343), `build.sh`'s comment corrected.
m1, m2, m3: a clause each beside the text they qualify. Line doc `docs/lines/native.md` updated.
Checked: comment budget ok; `scripts/check_links.py` 3 unresolved, the same 3 as before the change; no queue-row name added to `docs/`; line docs within size merged onto `claude/arm-decode-simd`. `scripts/gate.sh --quick --no-browser` stopped at its prerequisites (the transport WebAssembly is not built in this container); CI did not run.
Owner: on Apple's cores the pre-registered rule makes the Arm fast paths part of the app routes' price; take it as that, or accept the page's departure and carry them as an optional gain?
