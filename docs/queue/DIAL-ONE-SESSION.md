state: done
started: 2026-12-26 21:16 UTC
heartbeat: 2026-12-26 21:28 UTC
by: K2GHBkEH
outputs: claude/dial-one-session 48fbc4c1e, PR 1034

## Resume

2026-12-26 21:27 UTC: Docs pushed 48fbc4c1e (ARCHITECTURE §Re-dial rule, line doc 12 286 B, merges clean onto release-gather-13 f85ee6319); :637 probed in scratch (a closed session that fails its asks: no WebSocket move; a silent one: moved, as meant). Next: gate --brief --log /tmp/wt-ledger/docs/queue/DIAL-ONE-SESSION/gate.log, PR, result
2026-12-26 21:25 UTC: Fix (b) pushed d98c9a4cc: T1 restated (no session but the one in use left open), T2 and hanging test un-gated and passing; mutants in scratch (T2 guard, epoch check, waiter join, (a)) each fail a test. Next: answer :637 suspicion, line doc, gate, draft PR into claude/release-gather-13, result
2026-12-26 21:19 UTC: Hanging-dial test pushed (994753a6c); (a) tried: T1, T2 pass, hanging test fails (no dial on the new network while the old hangs) so (a) ruled out by F1; next: (b) in connect/resume, tests un-gated from DEFECTS, mutants, gate, PR into claude/release-gather-13
2026-12-26 21:16 UTC: claimed. Next: the brief.

## Result

Done: `claude/dial-one-session` `48fbc4c1e`, draft PR 1034 into `claude/release-gather-13` (merges clean onto `f85ee6319`; line doc 12 286 B).
T2: `if (session && !session.stats().closed) return;` atop `connect()`, as decided.
T1, form (b) chosen; (a) ruled out by F1, shown not derived: with (a) the new test (the old dial hanging at the change) sees no dial on the new network while the old one hangs (2 dials, ask unserved). (b) uses the existing `epoch` as the dial generation: a dial whose epoch ended closes its session; its waiters, raced against the epoch's end, join the newer dial. No new flag; the restated T1 test checks "no session but the one in use left open".
Checked (behaviour, Node unit suites, stand-in transport; no browser, network, phone or time): T1, T2 and the hanging-dial test run without `DEFECTS` and pass; on the code before the fix all three fail (4 checks). Mutants, each fails a test: the T2 guard dropped; the epoch check before `adopt` dropped; the waiters' join dropped; (a) on top of (b) (a crash: `live()` returns no session). One mutant survived (`dialling` nulled only by its own dial) and was simplified away. Downloader, consumer, cache suites green.
`downloader.js:637` answered, nothing to do: probed in scratch (not committed), a closed session that fails its asks resumes without moving to the WebSocket; only a silent one moves, as meant. The product's session fails everything at close (`session.ts:61-65`). Its "opens T1's race" half is closed by this fix.
`scripts/gate.sh` stopped at prerequisites (no WASM `pkg/` here; not built: the worker installs nothing); log `docs/queue/DIAL-ONE-SESSION/gate.log`. CI did not run (the PR is not into `claude/release-v0`).
For the owner, in plain words: at a network switch the page used to open a second connection and could leave one open, which the server kept for nothing. Now the page connects on the new network at once, and the old, maybe stuck, attempt is shut when it finishes. Nothing is asked of you.
