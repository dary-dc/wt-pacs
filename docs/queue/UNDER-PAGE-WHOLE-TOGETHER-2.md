state: done
started: 2026-12-26 15:50 UTC
heartbeat: 2026-12-26 16:47 UTC
by: 1pNRhM71
outputs: claude/under-page-whole-together d42b8d2a0, PR 996, CI 51971254189

## Resume

2026-12-26 16:35 UTC: Still waiting the visits job of CI 51971254189 (restart rows pushed); next as before
2026-12-26 16:25 UTC: Restart rows pushed (6 of 6 by restart, unkeyed held 3/3, before.step late answers 4/6); waiting visits job of CI 51971254189; next its artifact, tables, result, PR 996 body, line doc trim
2026-12-26 16:05 UTC: Waiting CI 51971254189 at ed1efb5d0 (android sets running); next as before; line doc over 12 288 on merge onto fix-2 by 138 B: trim Last verified
2026-12-26 15:54 UTC: 45df1fb50 protocol pushed; ed1efb5d0 starts CI 51971254189 (counted; 51971089180 at the merge cancelled, unread). Next: HOST-less wait on CI via gh api, then artifacts into docs/native/evidence/under-page-whole/together-2-run-51971254189-ed1efb5d0/{visits,restart}, results, PR 996 body
2026-12-26 15:52 UTC: 582fcd6ed: 995 merged into claude/under-page-whole-together, conflicts resolved; next: protocol section pushed, then workflow copy under-page-whole-together-2.yml, run, rows, result
2026-12-26 15:50 UTC: claimed. Next: the brief.

## Result

Done. PR 995 (`bc057cb25`) is joined into `claude/under-page-whole-together` by a `--no-ff` merge at `582fcd6ed`; the tip is `d42b8d2a0`, in draft PR 996 (into `claude/under-page-whole-fix-2`), now titled "four fixes". The merge message names each conflict (`whole.rs`, `whole.sh`, `verdict.py`, three docs) and how it was resolved.
The protocol was pushed at `45df1fb50`, before CI 51971254189 ran at `ed1efb5d0`. CI 51971089180 had started on the merge's own push; it was cancelled unread and is not counted.
Run (*measured*, behaviour only): one Android 36 emulator per set on a standard Linux runner, loopback servers, the 56-frame view, 3 rounds. The times are a runner's, not a phone's.
- `refused` passed 3 of 3, with 10 dials in 10 s about 1.005 s apart. Its mutant `wait-on-writes` was killed (1 410 dials). `dial-awaited` was killed 3 of 3 (30.0 s).
- Every other visit came out as in PR 996's run: four visits passed 3 of 3, three mutants were killed, and `ended`/`dead-ask` and `unwired` behaved as before. `restart` passed 6 of 6, and `unkeyed-killed` held 3 of 3.
- Restart arms, by reading the code: they are not 1 s longer, because a landed frame sets the wait back to zero. Measured: the largest difference is 0.45 s.
- `ended`'s fill finished up to 1.7 s later. That is a lost close plus slower fills after the same 1.0 s redial, which the wait does not reach.
- `before.step` late answers: 4 of 6 gap rounds. This is the page's known check fault (as in PR 956's runs), not the app's.
Minors closed on the evidence: 995 m1 and m2, 996 m1. Answered: 995 m3 (CI builds the crate), 995 m4 (resolved by this merge), 996 m2 (a commit message; history is not rewritten, so it is named here).
Gate: `--quick` stops at its prerequisites (no WASM client). The budget passes, and the line doc is 12 282 B on the merge onto fix-2. CI's gate did not run.
For the owner: all four fixes to the app's view now sit on one branch and were tested together. Each behaves as it did alone. Your only open decision is still the 1 s or 15 s ping.
