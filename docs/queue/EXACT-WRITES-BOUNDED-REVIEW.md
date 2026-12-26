state: done
started: 2026-12-26 19:57 UTC
heartbeat: 2026-12-26 20:18 UTC
by: 93m9Gkto
outputs: docs/queue/EXACT-WRITES-BOUNDED-REVIEW/findings.md, probe.rs; fix rows EXACT-WRITES-BOUNDED-FIX(-REVIEW)

## Resume

2026-12-26 20:07 UTC: both tests rerun, both mutants fail as claimed; finding: a view ask is held behind ASKS_AHEAD exact asks unacknowledged (probe fails at 8 on the branch, passes at 16 on the parent 98d3f47c7); next: full suite, findings file, fix rows
2026-12-26 19:58 UTC: claimed; reviewing claude/exact-writes-bounded bf428ac6f in /tmp/rev; next: build, rerun both tests and their mutants, probe a view ask behind 8+ exact asks
2026-12-26 19:57 UTC: claimed. Next: the brief.

## Result

Done: fix rows. `claude/exact-writes-bounded` `bf428ac6f` (PR #1026) is not ready to merge: B1 in `docs/queue/EXACT-WRITES-BOUNDED-REVIEW/findings.md`.
Rerun (measured; cargo test --release, loopback QUIC through the tests' relay, 4/8-entry fixtures; behaviour only, nothing about a phone): both tests pass; the bound removed fails the first, the `acks.len()` form fails the second; suite 200 passed twice; nothing else in `link.rs` changed.
B1 (measured): the bound is awaited in `Media::send` on the session's loop and counts view asks too, so a view ask made after 8 or more exact asks unacknowledged is not written (probe fails at 8, 9, 16, 64 on the branch; passes in 0.3 s at 9, 16, 64 on the parent `98d3f47c7`). The existing view-ask test makes exactly 8 exact asks and so misses it.
n1: `a_stream_ranked_after_its_header_is_queued_is_sent_at_its_rank` flakes under load on the parent too; not this change.
Appended: EXACT-WRITES-BOUNDED-FIX (on the same branch, from `bf428ac6f`) and its review. Gate not run here (fix rows); no CI run exists on `bf428ac6f`.
For the owner, plainly: the change does stop the server from holding unlimited exact frames in memory, but it does so by making the session stop and wait, and while it waits it cannot hear the reader's next ordinary request either. On a slow link, a reader who has asked for several exact frames would see their normal image held up behind them. The fix row keeps the limit but makes only the exact requests wait.
