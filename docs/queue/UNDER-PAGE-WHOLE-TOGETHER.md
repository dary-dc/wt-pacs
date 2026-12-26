state: done
started: 2026-12-26 13:25 UTC
heartbeat: 2026-12-26 14:17 UTC
by: 4iQ4XUMY
outputs: claude/under-page-whole-together ab233ea20, PR 996, CI 51954748487

## Resume

2026-12-26 14:09 UTC: Restart set's rows pushed; visits job of CI 51954748487 still running; next: its artifact, tables, result, PR
2026-12-26 13:49 UTC: Waiting CI 51954748487 (both android jobs in progress); f4636ed62 pushed; next as before
2026-12-26 13:39 UTC: f4636ed62: keep-alive mutant local 3/3 each way pushed; PR 961 join scoped (android.rs, lib.rs, Painter.kt conflicts). Waiting CI 51954748487; then gh api artifacts into docs/native/evidence/under-page-whole/together-run-51954748487-0d756a8e2/{visits,restart}, verdict tables, result, PR
2026-12-26 13:31 UTC: Merged and protocol+minors at 0d756a8e2 (claude/under-page-whole-together); CI 51954748487 running (visits, restart sets). Next: keep-alive mutant locally (client/native cargo test), wait CI, fetch artifacts into docs/native/evidence/under-page-whole/together-*/, result section, PR into claude/under-page-whole-fix-2
2026-12-26 13:27 UTC: Merged 981, 953, 956 on claude/under-page-whole-together bbe93878c; next: prediction page pushed, then the workflow run (3 rounds), then result
2026-12-26 13:25 UTC: claimed. Next: the brief.

## Result

Done. The view's three fixes are joined on `claude/under-page-whole-together` at `ab233ea20`, in draft PR 996 into `claude/under-page-whole-fix-2`. They came in by `--no-ff` merges in this order: 981 at `797112c8f`, 953 at `4c51f7292`, 956 at `23b6ad798`. Each merge message names its conflicts and how they were resolved.
Run (*measured*, behaviour only): CI 51954748487 at `0d756a8e2`, two sets each on its own Android 36 emulator, loopback servers, the 56-frame view, 3 rounds; a runner's times, never a phone's.
- `whole`, `on-demand`, `change` and `exact-down` passed 3 of 3. The mutants `dial-awaited`, `opaque` and `drop` were killed. `unwired` survived, as it can on timing.
- `killed-gap` and `restarted-gap` passed `restart` 6 of 6. `unkeyed-killed` held 30.7–30.8 s, 3 of 3. The keep-alive's mutant failed 3 of 3 on Linux loopback, with the fix passing 3 of 3 between its runs.
- `ended` and `dead-ask` met no ask on the ended session, as before. What the keep-alive moved: there is no idle close after the fill, and no close was lost this time.
The protocol is in `0d756a8e2`. It went out in the same push as the workflow, 4 s before the run started, not in an earlier push.
`killed-gap` round 2 failed `step`. That is the page's known late shown answers (also seen on 956's own runs), a fault of the check, not of the app. Nothing is to be done for it here.
Minors closed: fix-3 review m1 and m2, dial-aside review m1 to m3 (m2 mutated) and the restart review's m1 to m4. M1 (does a background view keep pinging?) goes with the interval decision.
PR 961 is not joined: it conflicts in `android.rs`, `lib.rs` and `Painter.kt`. Joining it would take one painter API for both sides, a rebuild of its kit and the rehearsal again.
Gate: `--quick` stops at its prerequisites (no WASM client here). The comment budget and the line-doc size (12 285 bytes) pass. CI's gate did not run.
For the owner: the three fixes, each tested alone, were tested together and behave exactly as they did alone. The 1 s ping (956) and PR 932's 15 s ping set the same constant, and the release will meet both. Which interval to keep is your decision.
