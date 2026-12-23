state: done
started: 2026-12-23 09:15 UTC
heartbeat: 2026-12-23 09:20 UTC
by: t27X7aSn
outputs: review of claude/half-rtt-flake fd26e28a2 (PR 728): ready to merge; rows docs/queue/HALF-RTT-FLAKE-REVIEW/rerun.rows

## Plan

Blind review (§Reviews, for code) of `claude/half-rtt-flake` fd26e28a2 (PR 728) against HALF-RTT-FLAKE's brief and its README.
1. Read the diff: the CID filter's parsing against RFC 9000 §17.2/§17.3; nothing outside the brief changed.
2. Rerun the claims on the branch's tip: the test itself; forced port reuse with the fix (expect pass) and with the filter removed (expect fail); the split control-stream write (expect fail). Patches from `docs/queue/HALF-RTT-FLAKE/experiments/`.
3. Look for a simpler form (close each dial's session; bind the back socket differently) and say why it is or is not better.
4. Line-doc size step on the branch merged onto `claude/release-v0` in a scratch tree.
Ends "ready to merge: branch, commit" or the fix rows; minors named as minors.

## Resume

2026-12-23 09:19 UTC: Mutants rerun: fix+reuse 8/8 pass, no-filter+reuse 8/8 fail (7-10), split-write 3/3 fail, restored passes. Next: line-doc size on merged tree, simpler-form check, result.
2026-12-23 09:15 UTC: Plan pushed; diff read. Next: build server tests at fd26e28a2 (cd server; cargo test --lib half_rtt), then port-reuse/no-filter/split-write mutants from docs/queue/HALF-RTT-FLAKE/experiments/.
2026-12-23 09:15 UTC: claimed. Next: the brief.

## Result

Done: ready to merge: `claude/half-rtt-flake`, `fd26e28a2` (draft PR 728, into `claude/release-v0`). No blocker, no fix row.
Read: the change is in the test only (`server.rs` `mod tests`) plus two doc lines. Server code is unchanged. The ID parsing matches RFC 9000 §17.2 and §17.3: the long header's lengths are at byte 5, and a short header's Destination ID uses the length the relay already knows. A stray datagram that arrives before the client's first datagram is not counted.
Rerun (measured, rows in `docs/queue/HALF-RTT-FLAKE-REVIEW/rerun.rows`): forced port reuse alternated in a seeded order. With the fix: 8 of 8 pass. With the filter removed: 8 of 8 fail, counts 7 to 10. A split control-stream write fails the fixed test 3 of 3 (most dials at 3); restored, it passes. The whole lib suite passed once (170 tests). `tip.73.log` holds the one failure, as cited.
Merged onto `claude/release-v0` `d38be878b` in a scratch tree: no conflicts, line docs within 12 288 bytes, comment budget ok. Not run here: the full gate (WASM/browser steps). Fixtures: one 4-core container, debug build, loopback, no browser.
Simpler form looked for: keeping each dial's back socket bound until the test ends would stop the port reuse in about 4 lines, without parsing. The ID filter is kept: it says exactly what the test counts, and it also holds if strays arrive any other way.
Minor (wording; for the row that gathers minors): `source_cid` and `addressed_to` were inserted between `carries_one_rtt`'s doc comment and its `fn`. So `source_cid` now carries both doc comments, and `carries_one_rtt` has none.
Not changed: the release line doc on the author's branch (a review pushes no branch of its own).
For the owner: the test fix is right, and it still catches the real defect it guards against. Its only flaw is a misplaced comment. It can be merged.
