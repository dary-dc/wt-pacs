state: done
started: 2026-12-24 05:55 UTC
heartbeat: 2026-12-24 06:23 UTC
by: GKbG1N37
outputs: claude/work-ledger 2f5835f49 findings; ready to merge claude/ws-tunnel-one-address ef73c46ce (PR 792)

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

ready to merge: claude/ws-tunnel-one-address, ef73c46cee1cada81635cb33e73fd96b480cf36e (PR 792, draft into claude/release-v0). No blocker.
Rerun: CI gate run 51490333231 on ef73c46ce all green, its deploy step "another reader: opened=1, the first reader's 17th: refused"; before (51486715382, another reader refused) and after (51488821300, admitted) match admission.md §2026-12-24. Locally the two new server tests, the origin test and compose_test.py pass; comment budget ok; the full gate not run here (CI's read).
Mutants redone: 6 of 7 killed (no header read, socket counted behind the proxy, no 400, place dropped at the upgrade, flag off in compose.yml, header instead of socket without the flag). M4, a place taken for X-Real-IP as well as the socket without the flag, survives: m1.
n1: "TLS handshakes in flight bounded by nginx's upstream connections" is theory, unlabelled; no worker_connections is set.
Simpler form: option (2) also needs the server told nginx's address and lets one reader take all 256; a setting is inherent in both, so the flag is accepted against "not with one more flag".
Fixtures and limits: CI runner, Docker compose, one runner address and one container address, nginx 1.x image defaults; behind NAT, CDN or rootless podman's port forward readers may still share one address (not run).
Appended WS-TUNNEL-ONE-ADDRESS-FIX (m1 test, n1 label; same branch, PR 792 updated) and its review; merging ef73c46ce first does not wait on it. Findings: docs/queue/WS-TUNNEL-ONE-ADDRESS-REVIEW/findings.md.
For the owner, in plain words: the fix that lets each WebSocket reader behind the web server get their own 16 sessions works and is checked on CI; it can be merged. One test does not yet catch a mistake that would let a direct caller spend another person's places, and one sentence about a limit is a guess not marked as one; a small follow-up row fixes both.
