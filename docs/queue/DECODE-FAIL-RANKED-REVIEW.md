state: started
started: 2026-12-11 03:55 UTC
heartbeat: 2026-12-11 03:55 UTC
by: 1LgL6Lza
outputs: (none yet)
## Resume
2026-12-11 03:55 UTC: the server's premise read (83d56fb8c link.rs, server.rs steps: frames written whole in order, streams finished, never reset); the test passes on the fix and fails pre-fix and on the three named mutants; a fourth (waitedOn always true) passes the whole suite. Next: a probe of a session lost or recycled while the kept frame is on the wire (worktree /tmp/claude-0/rv of 6335e5a41), then the relay intervention.
2026-12-11 03:55 UTC: claimed. Next: reproduce the cause from DECODE-FAIL-RANKED's description alone (claude/decode-fail-ranked 6335e5a41), run its test on the fix and on its mutants, re-run the relay intervention (lab/decode-fail-ranked/run.sh).
