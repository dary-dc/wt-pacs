state: started
started: 2026-12-08 18:08 UTC
heartbeat: 2026-12-08 18:11 UTC
by: rjZckRyA
outputs: claude/v0-test-gaps-client-2 (from claude/release-v0 4c45b8e42): d39150329 J2, J3; then J4, J5
## Resume
J2 (fullscreen.test.mjs) and J3 (stale-port.mjs) done and pushed at d39150329, each killing its mutant (run.py from
docs/queue/V0-TEST-MUTATION-CLIENT/). Next: J5 (view.test.mjs, VW3), J4 (controller.test.mjs, C8), J1 (av1.test.mjs, AV5).
Commands: git checkout claude/v0-test-gaps-client-2; NODE_PATH=$(npm root -g) python3 run.py SPEC.json OUT.jsonl from the repo root.
Found on the way: a dialling link that fails its connect (served port, nothing listening) leaves its downloader worker
running (stale-port.mjs's second case, measured: 1 left after 1 s); not fixed (tests only), for the review.
