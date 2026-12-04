state: started
started: 2026-12-04 13:46 UTC
heartbeat: 2026-12-04 13:48 UTC
by: Rv836jXa
outputs: findings here
## Resume
Since (2026-12-04 13:48 UTC): client/viewer node tests 9/9 green; 7 mutants of checkDial all killed; stale-port.mjs ok at fefcdee25, plus a silent port (UDP sink) and a refused one: both refused by name at the fix, both connect errors at 1693b4b1d; a viewer.js mutant (the file not passed) killed by the browser check, which the gate does not run. Running: scripts/gate.sh --quick at fefcdee25. Next: the findings.
Since (2026-12-04 13:48 UTC): diff 1693b4b1d..fefcdee25 read at claude/open-dial-first fefcdee25. The check runs before any connect error can surface (View.dial never rejects on a connect; view.connect comes after delivered()). Found: checkDial compares wt_url as a string, the list parses it (trustedPort): a WT_URL without :443, or with a capital in its host, gets a dialling link the check then refuses every time (node, scratch port443.mjs). Next: node tests, mutants, stale-port.mjs at both commits plus a silent port, the gate.
Claimed 2026-12-04 13:46 UTC: first due row (OPEN-DIAL-FIRST-FIX done 12:49, inputs still 57 min). Next: read the brief, OPEN-DIAL-FIRST-REVIEW's findings, claude/open-dial-first at fefcdee25 and PR 491.
