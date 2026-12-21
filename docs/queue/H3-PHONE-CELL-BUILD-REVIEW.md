state: done
started: 2026-12-21 16:42 UTC
heartbeat: 2026-12-21 16:55 UTC
by: 2bBBPHST
outputs: docs/queue/H3-PHONE-CELL-BUILD-REVIEW/findings.md (ledger 63ae6a366); claude/h3-phone-cell 71907b7cd line doc; PR 586 not merged

## Resume

2026-12-21 16:53 UTC: dry run redone (same outcomes, 0 migrated lines, 566 refusals); found B1 fill<frameCount loops, B2 rounds absent from the logs read kept; next: findings.md, rows pushed to ledger, done
2026-12-21 16:48 UTC: tests pass; own mutants: 33 run, 7 survive (test gaps, no code bug); dry run being redone with nginx.org 1.29.8 noble deb extracted under the scratchpad; next: compare with the build's rows, write findings.md
2026-12-21 16:44 UTC: code read against the rule (fetch.js, fetch-range.js, h3.py phone, handover.py fetch-summary); nginx and Chromium sources re-read; next: tests, own mutants, then the dry run redone (fetch_dry.sh, needs nginx with http_v3)
2026-12-21 16:42 UTC: claimed. Next: the brief.

## Result

Reviewed `claude/h3-phone-cell` at `0942f626e` (PR 586) blind against the rule; not merged. Findings: `docs/queue/H3-PHONE-CELL-BUILD-REVIEW/findings.md`.
Checked: tests pass; 32 mutants of this review's own, 24 killed, 8 survive (test gaps, m1); the dry run redone with nginx 1.29.8 and Chromium 158 (loopback, measured): the same outcomes as the build's, 0 "migrated" lines, 566 refused paths; rows in `dry-2026-12-21/`. No host-check log exists to read.
B1: in fill mode, a fill shorter than the series (`--fill` defaults to 60, `usb_cine` has 64 frames) never completes. The GET asks `bytes=0-`, the buffer overflows, and the page re-asks every second for 600 s.
B2: a round whose GETs are missing from S's logs reads `kept`, not `void`. Running the README's W S S W blocks into one rows file misreads the other blocks' rounds.
M1, confirmed from source: nginx refuses every new path of a client with no connection ID, and quiche says "in Chromium client, set_client_connection_id is not called". So S cannot read `moved` on the phone.
M2: the host check is owed (HOST-LOCK held by the phone session).
Fix loop appended: H3-PHONE-CELL-BUILD-FIX and its review.
In plain words: the tools do what the rule asks. Two bugs must be fixed before the sitting. The main news is about the rule, not the build: stock nginx will not follow Chrome to a new network, so S will most likely die at every switch.
Owner: run S as written (expect deaths, which still measures recovery), or first decide whether a server that can follow Chrome is needed.
