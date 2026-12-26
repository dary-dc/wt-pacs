state: done
started: 2026-12-26 11:24 UTC
heartbeat: 2026-12-26 12:13 UTC
by: 8EwCaiVq
outputs: claude/under-page-whole-dial-aside, 4c51f7292, PR 953

## Resume

2026-12-26 12:07 UTC: Protocol 5983378bf, code e250c7723 pushed; CI 51941100638 running (android job); then rows, result, design line, line doc, done.
2026-12-26 11:38 UTC: Protocol 5983378bf, code e250c7723 pushed; CI 51941100638 running; then rows, result, design line, line doc, done.
2026-12-26 11:27 UTC: Protocol 5983378bf, code e250c7723 pushed; waiting on CI under-page-whole-dial-aside for that commit, then rows into docs/native/evidence/under-page-whole/, result, design line, line doc, done.
2026-12-26 11:26 UTC: Plan is the brief's option (1): jump to scroll's last frame before the press (26–36 never landed in any prior visit), verdict counts frames landed between the exact server's end and the dial's failure; mutant interleaved each round. Nothing pushed yet.
2026-12-26 11:24 UTC: claimed. Next: the brief.

## Result

Done. B1 closed on `claude/under-page-whole-dial-aside` at `4c51f7292` (draft PR 953, protocol `5983378bf` before code `e250c7723`); `whole.rs` unchanged.
Simplest form, the brief's option (1): `exact-down` first jumps back to the slice the scroll ended on (slices 26–36 never landed before the press in any earlier visit, measured), so the five steps after the press ask unheld slices. The verdict also needs a view frame landed between the exact server's end and the dial's failure (`landedDuringDial`); the mutant is killed when a step took 5 s or more or none landed. `dial-awaited` now runs every round from its own build, right after `exact-down`. What it removes: the chance pass (steps onto held slices).
Measured, CI 51941100638 at `e250c7723` (Android 36 emulator, loopback servers, 56-frame demo series, behaviour only, a runner's times): `exact-down` passed 3 of 3, frames 26–30 landed during the dial, steps 0.91–1.11 s; `dial-awaited` killed 3 of 3, `after-1` held 30.1 s, none landed. Lossless failed 32.8–32.9 s after the server's end.
The check's mutant (it dropped from `ok`), by reading earlier rows: CI 51886361273's round 1, where nothing landed, then passes. With the check, it fails (`check-mutant.txt`).
m1 and m2 corrected in place in `docs/native/evidence/under-page-whole.md` (prediction refuted in part, failure from the server's end and press). Unchanged and not this row's: `ended` failed 3 of 3, `dead-ask` survived.
Gate: `scripts/gate.sh --quick` stops at prerequisites (no WASM client in this container); CI's gate did not run.
