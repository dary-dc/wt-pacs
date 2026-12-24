state: done
started: 2026-12-24 11:49 UTC
heartbeat: 2026-12-24 12:22 UTC
by: yonjfFZ3
outputs: review of claude/native-shared-switch-parts 9926a3b53, PR 788; ready to merge; findings on claude/work-ledger

## Plan

Reviewing PR 788 at `9926a3b53` (`claude/native-shared-switch-parts`) against the brief of SWITCH-CLIENT-RECONNECT-SILENCE.
1. Nothing else changed: `git diff b0aea33ac 9926a3b53` is the test's silence (`run.rs`), §7.3's m1, §7.4 and the line doc only.
2. The cause: recompute §7.4's counts and the 301–352 ms from `triple-runs.tsv`; check the rule counted only real gaps
   (a failure without a gap over 300 ms, or a gap over 300 ms after its silence, would point at the client).
3. Rerun interleaved, my own seed (20261224): `before` = `b0aea33ac`, `after` = `9926a3b53`, both patched by the row's
   `gap.py`, three suites of one arm at once, 18 rounds, the row's `runs.py` with the seed changed; rows to
   `docs/queue/SWITCH-CLIENT-RECONNECT-SILENCE-REVIEW/rerun.tsv`. Refuted if after fails or before fails without a gap.
4. Mutants redone on `9926a3b53`: `twice` and `up` by the row's `mut.py`, 3 runs each, the test alone.
5. Simpler form: the test at the product's constant against a lab number or no silence; whether the doc says what it stops checking.
Ends "ready to merge: claude/native-shared-switch-parts, 9926a3b53" or fix rows.

## Resume

2026-12-24 12:20 UTC: rerun.tsv 18 rounds pushed (6bb584056): before 24/54 failed, each RGAP>300 ms; after 0/54, gaps to 571 ms. Next: mutants twice/up on 9926a3b53 (clean worktree, mut.py), 3 runs each; findings.
2026-12-24 12:13 UTC: rerun.tsv rows to date pushed; runs.py running in bg; next: mutants, findings.
2026-12-24 12:13 UTC: rerun.tsv rows to date pushed; runs.py running in bg; next: mutants, findings.
2026-12-24 12:03 UTC: rerun.tsv rounds 1-6 pushed (before failing with RQUIET >300 ms, after 0). runs.py running in bg; if lost: runs.py BIN rerun.tsv <next round> 3 with bins rebuilt per NOTES.md. Next: mutants, findings.
2026-12-24 11:55 UTC: §7.4's counts recomputed from triple-runs.tsv and gaps-runs.tsv: all match. Bins built (before b0aea33ac, after 9926a3b53, row's gap.py). Running runs.py (seed 20261224) BIN rerun.tsv 1 3 -> docs/queue/SWITCH-CLIENT-RECONNECT-SILENCE-REVIEW/rerun.tsv; resume with runs.py BIN OUT <next round> 3. Next: mutants twice/up on 9926a3b53, findings.
2026-12-24 11:49 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/native-shared-switch-parts`, `9926a3b53` (PR 788).
Only the reconnect test's silence, §7.3's m1, §7.4 and the line doc changed; §7.4's counts recompute from the row's rows.
Cause rerun (*measured*, own seed 20261224, three suites of one arm at once, 18 rounds interleaved, one 4-CPU cloud
container, debug, loopback): before `b0aea33ac` 24 of 54 failed, each exactly a run whose longest wait between media rows
after conn=1's handshake passed 300 ms (24 and the same 24), 301–451 ms from the last media row to its silence; after
`9926a3b53` 0 of 54, waits to 571 ms (24 over 300 ms). A real gap under load, not the client miscounting: the fixture.
Mutants redone 3 of 3 each: `twice` fails it; `up` passes it and fails the silence test, as §7.4 says. CI gate run
51574417642 green. Minors: m1 the `twice` mutant fails at the first lookup, not the dial-count assertions; m2 the line doc
is 2 bytes under the gate's 12 288. Rows and findings: `docs/queue/SWITCH-CLIENT-RECONNECT-SILENCE-REVIEW/`.
For the owner: a lab test of the native client sometimes opened one connection too many on a busy computer. I reran it
both ways, mixed in turn: the old test failed 24 times in 54, always when data paused just over the 300 ms the lab
used; with the product's 3 s it never failed, even with pauses up to 0.57 s. The product is unchanged and right to
reconnect after a real pause. No decision asked.
