state: started
started: 2026-12-24 05:55 UTC
heartbeat: 2026-12-24 05:57 UTC
by: GKbG1N37
outputs: (none yet)

## Plan

Blind review of PR 792 (`claude/ws-tunnel-one-address` `ef73c46ce`, into `claude/release-v0`) by §Reviews; not merged.
1. CI: the gate on `claude/release-ws-tunnel-one-address` at `ef73c46ce`; the before (51486715382) and after (51488821300) deploy steps read from their logs.
2. Claims rerun: the two new server tests and `deploy/compose_test.py` locally; the origin test still green.
3. Mutants redone: drop the header read, count `peer.ip()` behind the proxy, drop the 400, trust the header without the flag, drop `X-Real-IP` from nginx / the flag from compose.
4. Code read: the place's lifetime across the session, every nginx location to `server:4433` sends `X-Real-IP`, nothing outside the brief changed, the comment budget.
5. Simpler form looked for (the brief's option 2, a peer-address form, no flag).
Ends "ready to merge: branch, commit", or the fix rows appended with their reviews.

## Resume

2026-12-24 05:57 UTC: 2026-12-24 06:05 UTC: CI read: gate run 51490333231 on ef73c46ce all green; before 51486715382 (another reader refused) and after 51488821300 (opened) match admission.md. Code read, no blocker yet. Next: the two server tests and compose_test rerun (cargo test --release --lib in server/), then mutants M1-M5 per the Plan, then findings and the result.
2026-12-24 05:55 UTC: claimed. Next: the brief.

## Result
