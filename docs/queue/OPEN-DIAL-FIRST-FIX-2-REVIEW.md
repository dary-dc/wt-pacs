state: started
started: 2026-12-04 15:26 UTC
heartbeat: 2026-12-04 15:31 UTC
by: irWKJ6Fo
outputs: findings here; for the next release, not merged
## Resume
Since (2026-12-04 15:31 UTC): probe keys.mjs pushed (every spelling the writers produce opens; host:443 and a capital file two cache directories). Running: scripts/gate.sh --quick at b48ad085a (WASM client built, vendor fetched here). Next: the result.
Since (2026-12-04 15:27 UTC): diff fefcdee25..b48ad085a read; client/viewer node tests 9/9; 8 mutants of dial-link.js: 6 killed, 2 survive (malformed wt_url passed through: equivalent; a trailing slash stripped: no test pins it); stale-port.mjs ok at b48ad085a, its viewer.js mutant fails it. Found: the ordinary link still keys the cache by the raw wt_url, the dialling one by its href (two directories for host:443 or a capital). Running: scripts/gate.sh --quick at b48ad085a. Next: findings.
Claimed 2026-12-04 15:26 UTC. Reviewing claude/open-dial-first at b48ad085a (FIX-2: 059ce7ee5, cd2c7e378, b48ad085a) against docs/queue/OPEN-DIAL-FIRST-FIX-REVIEW.md B1, M1, N1-N3. Next: read the diff, run the tests and mutate, gate --quick, findings here.
