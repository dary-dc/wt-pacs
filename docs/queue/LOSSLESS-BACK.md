state: started
started: 2026-12-04 16:26 UTC
heartbeat: 2026-12-04 16:37 UTC
by: GnV9upHZ
outputs: claude/lossless-back (b367e5619 the fix and its test, be696483b the docs), from claude/release-2026-12-04 c299b0c32; rows and probes in docs/queue/LOSSLESS-BACK/
## Resume
Fix pushed on claude/lossless-back (b367e5619, be696483b): dialMs doubles with each dial it ends, up to 120 s, reset when a session opens; test aDialHeldBackPastItsDeadlineIsWaitedOut fails on the parent, three mutants killed. Running: probe.mjs interleaved parent/fix, 60 s outage, two rounds (scratchpad arms.sh; parent tree a worktree at c299b0c32). Next: those rows into rows.txt, gate --quick, the result, the client line doc.
