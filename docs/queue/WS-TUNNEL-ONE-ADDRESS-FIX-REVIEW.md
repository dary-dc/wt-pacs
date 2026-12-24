state: done
started: 2026-12-24 07:30 UTC
heartbeat: 2026-12-24 07:37 UTC
by: ciBqcWqs
outputs: claude/work-ledger ae13b1dd0 (findings); reviewed claude/ws-tunnel-one-address e572c9760, PR 792, not merged

## Resume

2026-12-24 07:31 UTC: CI 51532499138 on e572c9760 green (5 jobs); nginx image's worker_connections 1024 / worker_processes auto re-read by digest; next: cargo test named_reader, then M4 (websocket.rs:160 || header present)
2026-12-24 07:30 UTC: claimed; reviewing PR 792 ef73c46ce..e572c9760: rerun the new test, redo M4, read CI run 51532499138
2026-12-24 07:30 UTC: claimed. Next: the brief.

## Result

Done. PR 792, `claude/ws-tunnel-one-address` `ef73c46ce..e572c9760` reviewed blind: m1 and n1 closed, nothing else changed, no blocker.
CI run 51532499138 on `e572c9760` green, all five jobs. Locally (cloud container, loopback) the new test
`a_named_reader_takes_no_place_unless_behind_a_proxy` and the two neighbouring tests pass; M4 redone (`websocket.rs:160`,
the header's place also taken without the flag) is killed by the new test alone. n1's named bound re-read from the pinned
nginx image by digest: `worker_processes auto`, `worker_connections 1024`, not overridden in `deploy/`; still theory, labelled so.
One note, no action: under M4 the test fails by a panic in its TLS helper rather than at its own assert; red either way.
Full gate not run here; CI's is read. Line doc not touched: the reviewed branch is not this row's to push.
Findings: `docs/queue/WS-TUNNEL-ONE-ADDRESS-FIX-REVIEW/findings.md`.
ready to merge: claude/ws-tunnel-one-address, e572c9760df5cd31a1f1bdd7dcaec69ad1352746
For the owner: the fix to the review's two small points is correct. The new test catches the mistake it was written for,
the docs now say plainly that the limit on connections being set up behind nginx is reasoned, not measured, and the
number they quote matches the nginx image you ship. PR 792 can be merged into the release at the commit above.
