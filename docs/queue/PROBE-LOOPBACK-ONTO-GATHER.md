state: done
started: 2026-12-23 15:08 UTC
heartbeat: 2026-12-23 16:22 UTC
by: Bqh1rKbC
outputs: claude/release-probe-loopback, e51f8915c, PR 752

## Resume

2026-12-23 16:13 UTC: tip e51f8915c: gate run 51374700578 parts and deploy green, product in progress; next: read it, PR body, done
2026-12-23 15:54 UTC: emulator run 51365349956 green, both mutants caught, rows and dated section pushed, one-run workflow removed; tip e51f8915c; next: CI gate on e51f8915c, then PR body, done
2026-12-23 15:44 UTC: PR 752; emulator run 51365349956 still in its emulator step at 15:44; next unchanged
2026-12-23 15:22 UTC: PR 752 open; waiting on emulator run 51365349956 (both arms in their emulator step); next: read jobs, download artifact rows to docs/native/evidence/app-shell-emulator/2026-12-23-release/, remove the one-run workflow, update PR body, finish
2026-12-23 15:18 UTC: draft PR 752 into claude/release-gather-2; lab gate green (ledger log); emulator run 51365349956 both arms past build, the fixed arm past the ::1 mutant; next: wait on it (gh api repos/dary-dc/wt-pacs/actions/runs/51365349956/jobs), commit rows under docs/native/evidence/app-shell-emulator/, remove the one-run workflow, finish
2026-12-23 15:13 UTC: merge 03bbdaa1e; emulator workflow e1a5651de, run 51365349956 (two arms: fixed full run + ::1 mutant, title-bar mutant) and gate 51365349989 in progress; smoke green locally. Next: local gate --quick to the ledger log, read the runs, remove the one-run workflow, draft PR into claude/release-gather-2
2026-12-23 15:10 UTC: merge 03bbdaa1e (717's code over the release's, evidence corrected in place) and the two-arm emulator workflow cf6a25ce3 pushed on claude/release-probe-loopback; next: read its run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/release-probe-loopback), gate --quick, smoke, PR
2026-12-23 15:08 UTC: 15:20 UTC: merging claude/probe-loopback-fix into claude/release-probe-loopback (from release-gather-2 9b067f95b), five conflicts; 717's app fix + tap-at-place driver catch both faults, the release's press-by-focus does not: composing 717's code over the release's, keeping the release's evidence. Next: resolve, push, gate, CI workflow run
2026-12-23 15:08 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23: `claude/release-probe-loopback` at `e51f8915c` (from `claude/release-gather-2` `9b067f95b`), draft PR 752 into `claude/release-gather-2`; lab only.
Decided (by reading both, then measured): 717's code over the release's. Both bound `127.0.0.1`, but only 717's hands the page the URL with a unit test that dials it; the release's driver pressed buttons by focus, which hides the title-bar fault, and left the app unfixed; 717's has no action bar and taps each button at its place.
Merge `03bbdaa1e`: `EchoServer.kt`, `emulator_run.py` 717's; `smoke.mjs` 717's echo-less load with the release's `LINKS.pace`; README §Run composed; `docs/lines/native.md` the release's with the probe's entry moved; the evidence page's "not fixed in the app" corrected in place, dated.
Measured, behaviour only (run 51365349956, CI `ubuntu-24.04`, Android 16 x86_64 emulator, its own WebView; predictions pushed first in `e1a5651de`): fixed build 7 of 7 loads wrote a row, timed links in both builds, `::1` mutant fails the listener test; title-bar mutant: first two buttons no tap, third a row. Both as predicted. Rows: `docs/native/evidence/app-shell-emulator/2026-12-23-release/`, dated section in `app-shell-emulator.md`; the one-run workflow removed.
Checked: desktop smoke green; `gate.sh --quick --parts lab` green (log in `docs/queue/PROBE-LOOPBACK-ONTO-GATHER/gate.log`); CI gate product, lab, native green on the merge (run 51365087495), product green on the tip (run 51374700578). Not run: a phone, the full local gate (no WASM build here).
PR 717 is now carried by 752; closing it is the owner's.
In plain words: the test app's two faults had been fixed twice, differently; the branch keeps the fix whose tests catch both faults, and a deliberate break of each was caught on an emulator. Next: its blind review.
