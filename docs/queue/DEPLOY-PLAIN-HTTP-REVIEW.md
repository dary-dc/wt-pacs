state: started
started: 2026-12-06 03:26 UTC
heartbeat: 2026-12-06 03:38 UTC
by: Fd3xhZfn
outputs: findings in this file and PR 498's body; not merged
## Resume
Claimed. Next: read claude/deploy-plain-http (982ee4ebc) against its parent claude/release-2026-12-07, blind to the author's reasoning; re-run its checks and a mutant; write findings here.
Done so far: the diff read against claude/release-2026-12-07 972b5fe3b; RFC 6797's five quotes found verbatim (§6.2, §7.2, §8.1.1, §8.3); the nginx layer probed with the pinned nginx:1.29-alpine image (fix with and without a certificate, parent with one: the author's table reproduced); mutants a (HSTS over HTTP) and b (8765 loopback with no certificate) run. Next: gate --quick on 982ee4ebc, then findings.
Findings drafted in DEPLOY-PLAIN-HTTP-REVIEW.body (no blocker, M1-M3). gate --quick at 982ee4ebc: first run stopped at the ingest merge test for want of xxhash (this container, not the change); re-running with the README venv (PYTHON=.venv/bin/python).
