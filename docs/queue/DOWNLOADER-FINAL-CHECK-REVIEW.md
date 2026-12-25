state: done
started: 2026-12-25 04:59 UTC
heartbeat: 2026-12-25 05:11 UTC
by: 3KS4Y3yg
outputs: claude/work-ledger 2cdb577b0 (findings, DOWNLOADER-REMNANTS-FIX + review appended); reviewed claude/one-downloader 0b60460c0, PR 861, not merged

## Plan

Decides: whether claude/one-downloader (PR 861, 0b60460c02) is ready to merge or needs fix rows. Blind: written by 3KS4Y3yg, the work by h7xBEcXJ.
(1) What is left of the old way: grep the branch's product code (client/, server/) for the second downloader, its worker and
session, the pause, the exact transport fetch, lab keys; read the diff against 2b7610d05; recount lines added and removed.
(2) The numbers of (4): protocol commit 299731914 before the first counted visit (commit time against the rows' first ts);
rows what the page says (counts, rounds, arms, seeded order); rule.py rerun from the committed rows and every quoted figure
recomputed; the claim inside the fixtures; any arm below its best.
(3) The code: the new tests rerun and mutated again (aLostExactAskIsAskedAgain, the cache test, PR 852's server test);
nothing outside the brief changed; the simpler form looked for. Gate where this container can run it, CI read.
Checked by: each finding with its file:line or row count. Ends "ready to merge: claude/one-downloader, commit" or fix rows.

## Resume

2026-12-25 05:02 UTC: 2026-12-25 05:20 UTC: Read: protocol 299731914 pushed 03:14:53, first visit 03:25:57; rule.py and bytes.py rerun from rows reproduce every quoted figure; voids 25 balanced; client mutants (lost exact ask, cache kept/read) redone, killed. Old-way remnants found: controller.exactClient shim, client/README.md §Optimal quality stale, dev-server --exact-transport/demo-pair exact-transport.json unread by the pair. Next: server tests in /home/user/rv (cargo test -p series-server exact), mutants, findings.
2026-12-25 04:59 UTC: claimed. Next: the brief.

## Result

Done 12-25, blind. Not ready to merge yet: claude/one-downloader 0b60460c0 (PR 861) waits on DOWNLOADER-STEP-TIE, as the work itself said; no blocker in its numbers or code. Not merged (the row says not merged).
Findings: docs/queue/DOWNLOADER-FINAL-CHECK-REVIEW/findings.md.
Numbers (derived from the committed rows): the protocol 299731914 was pushed 03:14:53 UTC, the first counted visit is stamped 03:25:57, and rule.py and run.mjs have not changed since. 96 visits, 25 void, the voids balanced by arm. rule.py and bytes.py reproduce the rule and bytes files line for line, and the page's table matches. REL ran as the release's own pair (two servers). The verdict stands: the step is not shown a tie.
Old way left behind (no reason given for keeping any of it): M1, the controller still has a second client's seam (controller.exactClient, a shim in view-worker.js); M2, dev-server.py still needs --exact-transport and demo-pair.sh still writes an exact transport file that the pair no longer reads; m1, client/README.md §Optimal quality's first lines are stale. Minors m2 to m4: an ask's write error is dropped when an exact file is present; PR 861's footer and line count; the LOSS bytes interval wording.
Appended DOWNLOADER-REMNANTS-FIX (needs DOWNLOADER-STEP-TIE done, same branch) and its review. The merge needs both reviews.
Rerun here: the client tests and the server tests (191 pass). Mutants redone and killed: 2 on the client, 2 on the server. The comment budget and the line-doc sizes are ok. Not run: the whole gate, because this container has no WASM client build (wasm-pack and wasm32 are missing and were not installed). CI did not run.
Fixtures: one 4-vCPU container, headless Chromium, software decode, the link relay, dbts_b1 at nearby. Times are compared only between interleaved arms, never quoted as a reader's wait.
For the owner: the final check was honest. It was registered before it ran, and its numbers come out the same from its own rows. One downloader is as fast or faster everywhere except the next-slice step, which is still undecided and is being measured on its own. The code still holds a few leftovers from the two-downloader design: a stand-in for the second client, a demo file nobody reads, and a stale README paragraph. A small cleanup row is queued after the step measurement, and the merge waits on both.
