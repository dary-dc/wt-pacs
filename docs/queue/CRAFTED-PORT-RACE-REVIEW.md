state: done
started: 2026-12-23 04:16 UTC
heartbeat: 2026-12-23 04:22 UTC
by: y3RGqgcX
outputs: docs/queue/CRAFTED-PORT-RACE-REVIEW/findings.md; reviewed claude/crafted-port-race d278782da, PR 696

## Plan

Decided: whether PR 696 (`claude/crafted-port-race` d278782da) is ready to merge into `claude/release-v0`. Checks, simplest first:
1. Diff against the merge base: only crafted.mjs, one-port.mjs and its test, the gate line, the line doc (nothing else changed).
2. The test fails on the pre-fix shape (UDP first, no retry) and passes on the tip, rerun here.
3. The four mutants redone, each killed; look for a mutant the test misses.
4. crafted.mjs still dials the transport file's one number; the simpler form looked for.
5. CI runs 51221769151 and 51222972477 read; the local gate run with --brief.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-23 04:22 UTC: 2026-12-23 04:40 UTC: findings pushed (no blocker; m1, m2). Next: ledger.py done
2026-12-23 04:16 UTC: claimed. Next: the brief.

## Result

Done, no blocker. ready to merge: `claude/crafted-port-race`, `d278782da` (PR 696, into `claude/release-v0`); not merged here.
* Nothing outside the brief changed: crafted.mjs, one-port.mjs and its test, one gate line, `docs/lines/client.md` (12 288 bytes).
* Measured: the pre-fix shape (UDP first, no retry) fails the test with `EADDRINUSE`; the four named mutants all fail; a fifth (TCP left open on a refused UDP bind) hangs the test (m1).
* Merged onto `claude/release-v0` `d38be878b` in a scratch tree: clean, every line doc within 12 288 bytes (the base's `release.md` red of run 51221769151 is gone at `d38be878b`). CI run 51222972477 (the tip plus a `release.md` trim): GATE OK, `one-port: ok`, crafted step green.
* Fixtures: one x86_64 cloud container (Node 22.24.0), GitHub's Linux runner. Here the local gate stops at the missing WASM build, and `crafted.mjs`'s `?client=ws` case fails identically on base and merge (bundle absent in the container).
* Minors in `docs/queue/CRAFTED-PORT-RACE-REVIEW/findings.md`: m1 (the gate's `run` has no timeout, so that mutant would hang it), m2 (a harmless `off("error")`). No fix row.
For the owner: the fix for the crafted-link check's port clash is right and small: it takes a TCP port first, puts UDP on the same number, and moves to another number when either is taken; a test causes the clash on purpose and the old code fails it. It can be merged into the release as it stands.
