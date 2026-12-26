state: done
started: 2026-12-26 13:47 UTC
heartbeat: 2026-12-26 14:38 UTC
by: Cxb4SkPz
outputs: claude/under-page-whole-accept-close, bc057cb25, PR 995

## Resume

2026-12-26 14:33 UTC: CI 51957149569 visits running at 2fd45af2b (fix-3's took 50 min); next: rows, results
2026-12-26 14:23 UTC: CI 51957149569 visits running at 2fd45af2b; next: rows, results
2026-12-26 14:13 UTC: CI 51957149569 visits running at 2fd45af2b; next: rows, results
2026-12-26 14:03 UTC: CI 51957149569 still running at 2fd45af2b; next: rows, results
2026-12-26 13:53 UTC: gate --quick stops at its prerequisite here (no built WASM client; building it installs binaryen and wasm-bindgen, not done), log pushed; CI 51957149569 running; next: rows, results
2026-12-26 13:53 UTC: draft PR 995 into claude/under-page-whole-fix-3; CI 51957149569 running at 2fd45af2b; gate --quick running; next: rows, results
2026-12-26 13:53 UTC: pushed 0d3521e92 (fix, visit, mutant, protocol) and 2fd45af2b (workflow); next: wait CI run on the branch, commit its rows to docs/native/evidence/under-page-whole/, results, design line, line doc, PR into claude/under-page-whole-fix-3
2026-12-26 13:47 UTC: claimed; branch claude/under-page-whole-accept-close from fix-3 797112c8f; next: whole.rs wait reset on a frame landed, the refused-series visit, workflow
2026-12-26 13:47 UTC: claimed. Next: the brief.

## Result

Done. The fix is on `claude/under-page-whole-accept-close` at `bc057cb25`, in draft PR 995 into `claude/under-page-whole-fix-3`. This is option (1), the simplest form: every dial sets its next dial's wait to 1 s (`REDIAL_WAIT`, used by the view and by the exact series), and a landed frame or a network change sets it back to zero. It removes the `Ok`/`Err` pair of waits. The only new state is `exact_wait`.
Protocol pushed at `0d3521e92`, before CI 51957149569 ran at `2fd45af2b` (*measured*, behaviour only).
Fixtures: one Android 36 emulator on a standard Linux runner, loopback servers, the 56-frame demo series, 3 rounds. The times are a runner's, not a phone's.
New visit `refused` (the view server run as `--root` over an empty folder): it passed 3 of 3, with 10 dials in 10 s about 1.005 s apart. All of them were closes after the first writes, so this fix's path was taken.
The mutant `wait-on-writes` was killed: it made 2 037 dials in 10 s.
The other visits match `1ef30245d`. `change` passed 3 of 3. `ended` failed 3 of 3 and `dead-ask` survived, as in every earlier run. `unwired` survived again (the review's m3: a timing of the `change` visit, not this code). The job ended failed on those, as every run before did.
The exact series' wait is *by reading* only: no visit refuses its series. iOS was not run.
Gate: `scripts/gate.sh --quick` stops at its prerequisite in this container (the WASM client is not built, and building it would install tools). CI's gate did not run, because the PR does not target `claude/release-v0`. The app crate and all three mutants compile (`cargo check`, host target); comment budget ok.
Trial merge onto fix-3: clean; the line doc is 12 222 bytes.
For the owner: when our server cannot find a series, it accepts the connection and hangs up. The app used to call back hundreds of times a second. Now it waits a second unless the last connection delivered something: 10 calls in 10 s, against more than 2 000 for the old behaviour.
