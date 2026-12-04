state: started
started: 2026-12-04 12:26 UTC
heartbeat: 2026-12-04 12:29 UTC
by: fGGxwS1c
outputs: claude/open-dial-first (from 1693b4b1d); PR 491
## Resume
Claimed 2026-12-04 12:26 UTC. Next: read the review's B1, M1, M2, N1-N3 and the diff of claude/open-dial-first; tests first (port mutant, checkDial key order), then the fix.
Since (2026-12-04 12:29 UTC): B1 fixed and tested (77d225cab: the link's URL and empty hash checked against the series' transport file, read by head.js beside the metadata; M1's key-order case; N1's default gone; 4 mutants killed); lab/page-open/stale-port.mjs (browser: refused by name here, connect error at 1693b4b1d). Next: evidence §1 (B1, M2 said, N3) and §4 (N2), gate --quick, PR 491's body.
