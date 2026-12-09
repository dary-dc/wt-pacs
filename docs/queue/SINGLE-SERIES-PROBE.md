state: started
started: 2026-12-09 12:05 UTC
heartbeat: 2026-12-09 12:14 UTC
by: w2CQKqsU
outputs: claude/single-series-probe 34dc4f504 (32acf2d5a the page, 34dc4f504 the hosts), from claude/release-v0 5ae01d87e
## Resume
2026-12-09 12:05 UTC: claimed (docs/queue-client-2026-12-09.md; the files before it have no due row: 11-30 and 12-05 hold only held/local rows, 12-09's HOST-IW-REAL-REVIEW's input settled at 11:57, under 20 minutes). Next: branch `claude/single-series-probe` from `origin/claude/release-v0`; find every user of the one-series path (no `?series=`), delete commit by commit, gate after each.
2026-12-09 12:14 UTC: pushed 32acf2d5a (head.js refuses a page with no ?series=, the list link always shown) and 34dc4f504 (nginx's two root locations gone; server-start.sh writes the one series by its id; dev-server.py serves --metadata/--transport under --series' id; server_start_test.sh and dev-server.test.py follow, each failing on the parent: 10 and 1 failures; deploy/check_equivalence.sh --local equivalent, 19 paths, 27 hidden, nginx installed by apt). The parent's gate --quick running in /home/user/base for the baseline. Next: commit 3, the checks and lab pages that open / with no ?series= (client/viewer/check.mjs, finger-check, level-check, demo-check, crafted; lab pages reading /wt/dev-transport.json); gate after each; then docs; then the result.
