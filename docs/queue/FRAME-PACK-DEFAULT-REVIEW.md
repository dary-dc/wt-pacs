state: started
started: 2026-12-05 19:06 UTC
heartbeat: 2026-12-05 19:07 UTC
by: mSKy9fbL
outputs: (pending) findings in this file; not merged
## Resume
Claimed 2026-12-05 19:06 UTC. Next: read FRAME-PACK-DEFAULT's diff on claude/frame-copy (aab3de931, code 15e8b0819 from f4aee33b5), its status file, §3.5 of docs/client/evidence/copying-a-frame-out-of-the-decoder.md; re-run tests, mutants and one cell.
2026-12-05 19:07 UTC: diff read (client/decode av1-frame.js, av1.js, av1.test.mjs, README); unit tests 724 ok; time, dav1d and memory rows re-derived by an independent script, they match §3.5 (worst memory round +44 MiB, §3.5 says +45). Next: own mutants, one cell re-run.
