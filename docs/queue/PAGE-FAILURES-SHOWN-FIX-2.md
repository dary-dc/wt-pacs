state: done
started: 2026-12-25 20:30 UTC
heartbeat: 2026-12-25 21:12 UTC
by: VnW3s9T4
outputs: claude/page-failures-shown-fix, 24f4441d7, PR 903

## Resume

2026-12-25 21:02 UTC: waiting on CI run 51846252558 (gate, pull_request) at 24f4441d7; then result and ledger.py done
2026-12-25 20:51 UTC: release-v0 f238db911 merged in at 24f4441d7 (client.md conflict; PR 903 was dirty, so no CI ran on earlier pushes); local gate stops at the WASM prerequisite, 41 node tests pass; next: read CI's gate run on 24f4441d7
2026-12-25 20:46 UTC: evidence and line doc pushed 711e10ed7; next: scripts/gate.sh --quick --brief, then read CI's gate on PR 903 at 711e10ed7
2026-12-25 20:37 UTC: (3) pushed 5e30fb29a: level whole-refused controller test, fails with the arm removed; loaded runs in progress (scratchpad runs.sh), then evidence, line doc, gate, CI read
2026-12-25 20:35 UTC: (2) pushed 5ecead08a: answerAll in six worlds (group-crash, group-late-ack, cache lost/lost-group/lost-mid, keep-group-fails), found by holding the process 11 s; next: loaded runs, fix-reverted run, then (3) controller test
2026-12-25 20:31 UTC: (1) done 93d1a4300 (commits beside the two paths); next (2): trace the downloader world that leaves decoder 1 owing a frame under 8 busy loops (node client/transport/downloader.test.mjs)
2026-12-25 20:30 UTC: claimed. Next: the brief.

## Result

Done on `claude/page-failures-shown-fix` 24f4441d7, draft PR 903 into `claude/release-v0`. CI's whole gate is green there (run 51846252558: product, lab, deploy, gate-passed). Not merged.
B1 closed (93d1a4300): the evidence names the commit beside its two paths from other branches (`b32070028`, `d6a5fda56`). Nothing else in the page changed. PR 903 had a conflict with the release's newer tip, so no CI ran on it. Merging `claude/release-v0` f238db911 (24f4441d7) fixed the conflict and trimmed `docs/lines/client.md` to 12 288 bytes.
M1 closed (5ecead08a, measured): six worlds, not one, left decoder 1 holding frames it never answered. They are group-crash, group-late-ack, the cache's lost, lost-group and lost-mid, and keep-group-fails. Their 10 s deadline fired in a later world whenever the run took longer than about 13.5 s. With the test held 11 s by hand before exit, there were 19 leaks before the fix and none after it. Each world now calls `answerAll` on its new decoder before it ends. No clock is longer. That removes the leak itself, not a symptom of it.
Loaded runs (raw rows: `docs/queue/PAGE-FAILURES-SHOWN-FIX-2/`): 20 of 20 pass under 8 busy loops on 4 cores. On this host the code before the fix also passes there (13.4 s against the reviewer's 14–15 s). With the test and the loops on one core, it leaks 5 runs in 5 before the fix and 0 after. Both versions also fail two timing checks of the fakes there. That load is beyond the brief's, and no reader's code path is involved.
m1 closed (5e30fb29a): a controller test, a level series' refused whole ends the fill with `failed: 1`. It fails with `#progress`'s whole-withheld arm removed.
Fixtures: one 4-core container, node 22.24.0. `scripts/gate.sh` stops here at the missing transport WASM (nothing installed). The gate's 41 node tests pass.
For the owner: CI was red because the write-up cited two files from other branches without naming their commits. That is fixed. The test that failed under load was not broken code. Six test set-ups left a fake decoder holding work, and its 10-second alarm went off in a later test whenever the machine was slow. Each set-up now finishes that work before it ends. A new test covers the one case nobody had checked.
