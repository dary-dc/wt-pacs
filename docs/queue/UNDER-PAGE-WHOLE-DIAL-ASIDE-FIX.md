state: done
started: 2026-12-26 02:45 UTC
heartbeat: 2026-12-26 03:42 UTC
by: 9R2ZPQjs
outputs: claude/under-page-whole-dial-aside 313cd92b1, draft PR 953, CI 51886361273

## Resume

2026-12-26 03:21 UTC: 04:05 UTC: CI 51886361273 android in The visits; waiting. Then rows, results, line doc, done.
2026-12-26 03:01 UTC: 03:45 UTC: CI 51886361273 android job at boot; waiting. Then rows, results, line doc, done.
2026-12-26 02:51 UTC: 03:30 UTC: draft PR 953 into claude/under-page-whole-fix-2; gate stopped at prerequisites (no WASM client in the container, as FIX-2's), log on the ledger. Waiting on CI 51886361273; then rows into docs/native/evidence/under-page-whole/android-dialaside-run-51886361273-bacb00c37/, results, line doc, done.
2026-12-26 02:50 UTC: 03:20 UTC: protocol 0b1cbc68d, fix+visit+mutant bacb00c37 pushed on claude/under-page-whole-dial-aside. CI 51886361273 (android job) running. Next: wait for it, copy its artifact to docs/native/evidence/under-page-whole/android-dialaside-run-51886361273-bacb00c37/, results+verdict+owner prose in §A dial that cannot end, design Open line, line doc native.md, draft PR into claude/under-page-whole-fix-2, gate, done.
2026-12-26 02:46 UTC: 02:55 UTC: claimed; branch claude/under-page-whole-dial-aside from claude/under-page-whole-fix-2 e94159f0c (not pushed yet). Next: option (1) in lab/app-painter/src/whole.rs serve (dials spawned, back through select!), a 'dial-aside' visit in lab/viewer-shell/android/whole.sh + whole/drive.js + verdict, mutant patch, new workflow, push, CI.
2026-12-26 02:45 UTC: claimed. Next: the brief.

## Result

Done. `claude/under-page-whole-dial-aside` at `313cd92b1`, draft PR 953 into `claude/under-page-whole-fix-2`. The simplest form, option (1): each dial runs as its own task (`dial_aside` in `lab/app-painter/src/whole.rs`), and its session comes back through the loop's `select!`. That removes the wait at the loop's head and adds no timeout and no flag. A network change aborts the dials in flight.
Check (*measured*, behaviour only). CI 51886361273 at `bacb00c37`, Android 36 emulator on a standard runner, loopback servers, 56-frame demo series. The protocol was pushed at `0b1cbc68d`, before the run. In `exact-down`, the exact series' server was stopped before the lossless press. It passed 3 of 3: the 5 steps after the press settled in 1.0–1.2 s, the lossless frame failed once (`handshake: timed out`) and nothing else failed. The mutant `dial-awaited` (the dial awaited in the loop) was killed: one step took 27.07 s.
Other visits: `whole`, `on-demand` and `change` passed 3 of 3, and `opaque` and `drop` were killed. Two visits did not exercise their path, and neither is caused by this change:
- `unwired` survived. Wi-Fi went off 130 ms before its fill ended. That is the visit's timing, not a cost to the reader, so no fix row.
- `ended` failed 3 of 3 and `dead-ask` survived, as at FIX-2: no ask met the ended session. In round 1 of `ended`, and in `dead-ask`, the server's close was never heard and the idle timeout held the fill 33 s. UNDER-PAGE-WHOLE-RESTART-UNHEARD, already queued, covers that.
Gate: `scripts/gate.sh` stopped at its prerequisites: there is no WASM client in this container (as at FIX-2). The log is in docs/queue/UNDER-PAGE-WHOLE-DIAL-ASIDE-FIX/gate.log. CI's gate did not run. Checked by hand instead: `cargo check -p app-painter` on the fix and on the mutant, the comment budget, `bash -n`, `node --check` and a unit check of the verdict.
Not shown: the view's own dial against a view server that does not answer, and iOS.
In plain words: when the lossless copy's server did not answer, the normal picture froze for up to 30 seconds. Now it does not: in the test every step showed in about 1 second, and only the lossless request failed. A copy with the old behaviour put back froze a step for 27 s.
