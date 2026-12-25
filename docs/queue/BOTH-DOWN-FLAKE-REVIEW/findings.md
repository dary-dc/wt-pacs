# BOTH-DOWN-FLAKE-REVIEW: findings (2026-12-25)

Blind (the reviewed row's `by:` is another session). Read: PR 893, `claude/both-down-flake` at `9c1b24b91`, merge base = `claude/release-v0`'s tip `851d5130c` (no merge needed).

Checked:
* Page pushed first: `e03481e15` committed 15:49:51; CI runs 51809837699 (15:50:02, `df5a8fa23`) and 51810093433 (15:52:07, `d2fb27ab1`) created after. *Measured.*
* Rows recomputed from ledger `docs/queue/BOTH-DOWN-FLAKE/`: before 198 green, 2 red (runner 4, runs 3 and 10, 11 816 and 11 815 ms, both CI's exact both-down message); after 200 green; means 11.5 and 11.6 s. Match the page.
* Mutants redone locally (one cloud container, 4 cores, Node 22.24.0; behaviour only): `aCrashIsRecovered`'s two `finish()` removed: red in 30 of 30, by name, twice a run. `startOnNeed`'s `finish()` removed: green in 3 of 3, as the page says (its frames are asked again, not failed: the guard cannot see it).
* Interleaved local loop, seeded order, 30 rounds (`loop.sh`, `local-loop.tsv`): base `851d5130c` 30 green, tip 30 green, mutant 30 red. The base's flake did not show in 30 (CI showed 2 in 200).
* Nothing outside the brief: the test file, its workflow (push to the row's branch only, `contents: read`, actions pinned), the page, one line of `docs/lines/client.md`. Comment budget ok.
* Simpler form: ending the two worlds is the least code; reading only a world's own messages would touch every test. The guard is one line and removes nothing; acceptable.

No blocker. Minors (for the gathering row):
* m1: the guard matches the literal `10000 ms`; if `decodeMs`'s default changes, it goes silently dead. Build the pattern from the default or name it once.
* m2: the guard misses a leak firing after `process.exit`, or inside `aDeliveredFrameIsNotFailed`'s window (`postMessage` routed to its page, lines 699–728). Harmless today; the page could say it.
* m3: in both ended worlds, if the preceding check fails, `finish()` on an empty queue throws a TypeError instead of a `FAIL` line: still red, not by name.
* m4: `docs/lines/client.md` is exactly 12 288 bytes, at the cap: the next line added there fails the gate.

Not run: `scripts/gate.sh` (here: `client/transport/wasm/pkg` missing, nothing installed; `gate.log`); CI's gate has no run on `9c1b24b91`.

ready to merge: claude/both-down-flake, 9c1b24b91
