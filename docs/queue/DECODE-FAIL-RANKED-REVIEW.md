state: started
started: 2026-12-11 03:55 UTC
heartbeat: 2026-12-11 04:01 UTC
by: 1LgL6Lza
outputs: (none yet)
## Resume
2026-12-11 04:01 UTC: rig built (meson was missing: pip install meson). Intervention started: ON_TREE=/tmp/claude-0/rdc0 OFF_TREE=/tmp/claude-0/rv AF_BIN=/tmp/claude-0/tgt-a/target/release/series-server DIR=/tmp/claude-0/demo-series RUNS=15 bash /tmp/claude-0/rerun/run.sh (run.sh with OUT to /tmp/claude-0/rerun/rows-{on,off}.jsonl); a resume continues with FIRST= the next round.
2026-12-11 03:56 UTC: B1 found by a probe (below); rows re-counted (5 of 30 on, 0 of 30 off, one-sided Fisher p 0.0261, as stated). Building the rig in the background: `bash /tmp/claude-0/build.sh > /tmp/claude-0/build.log` (worktrees /tmp/claude-0/rv = 6335e5a41, rdc0 = f4590fb47, tgt-a = 83d56fb8c + log.patch; fixtures to /tmp/claude-0/demo-series). A resume reruns it (idempotent), then the intervention with run.sh, ON_TREE=/tmp/claude-0/rdc0 OFF_TREE=/tmp/claude-0/rv AF_BIN=/tmp/claude-0/tgt-a/target/release/series-server DIR=/tmp/claude-0/demo-series, OUT to the review's own files.
2026-12-11 03:55 UTC: the server's premise read (83d56fb8c link.rs, server.rs steps: frames written whole in order, streams finished, never reset); the test passes on the fix and fails pre-fix and on the three named mutants; a fourth (waitedOn always true) passes the whole suite. Next: a probe of a session lost or recycled while the kept frame is on the wire (worktree /tmp/claude-0/rv of 6335e5a41), then the relay intervention.
2026-12-11 03:55 UTC: claimed. Next: reproduce the cause from DECODE-FAIL-RANKED's description alone (claude/decode-fail-ranked 6335e5a41), run its test on the fix and on its mutants, re-run the relay intervention (lab/decode-fail-ranked/run.sh).
