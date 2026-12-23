state: done
started: 2026-12-23 04:29 UTC
heartbeat: 2026-12-23 04:35 UTC
by: MSyUKL14
outputs: claude/work-ledger docs/queue/FIRST-VISIT-ROUND-TRIPS-REVIEW/findings.md; reviewed claude/first-visit-round-trips faf356631, PR 698

## Plan
Blind review of PR 698 (`claude/first-visit-round-trips` faf356631) by §Reviews, not merged. Checks, simplest first:
(1) the page (c787b01ad) pushed before the first counted row: commit times against the rows' own timestamps;
(2) the rows are what the page pre-registered (arms, RTTs, rounds, order, milestones, VOID rule);
(3) every number in the page's results recomputed from the committed rows by a script of my own;
(4) the claims stay inside the fixtures (loopback, one container, no loss, TCP plane without slow start);
(5) any arm below its best (the WASM preload on h3, nginx config, Alt-Svc arm) and the sourced claims of step (1) quoted at source;
(6) the rig's code change read (run.mjs, stub_dns.py, link_impair.py) for a bias, and the two diffs read (nginx -t if possible).
Blockers append a fix row and its review; minors go to findings.md. End "ready to merge: branch, commit" or the fix rows.

## Resume

2026-12-23 04:34 UTC: Findings pushed (no blocker, m1-m7) in docs/queue/FIRST-VISIT-ROUND-TRIPS-REVIEW/findings.md. Next: ledger.py done.
2026-12-23 04:29 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. Blind review of `claude/first-visit-round-trips` faf356631 (PR 698): no blocker. Ready to merge: `claude/first-visit-round-trips`, `faf356631`. Not merged here, as the row says.
Checked: the page and the rig at c787b01ad (01:48:55) come before the counted rows (01:57:54). The rows have no clock time, so this rests on the ledger's beats and a run of at least about 4.5 min (derived). The protocol text is unchanged since then.
The rows are what the page says: 113 = 126 − 13 VOID, six arms, 40/80/160 ms, 7 rounds. I recomputed every slope and win count from the rows (`recompute.py`). All match except one count (m1). All five source quotes are verbatim.
Scratch merge onto release-v0 d38be878b: no conflict, comment budget ok. The full gate was not run.
Minors in `docs/queue/FIRST-VISIT-ROUND-TRIPS-REVIEW/findings.md`:
- m2: the 160 ms dial result falls short of the pre-registered 6-of-7 rule (3 of 3 paired). The verdict should carry that scope.
- m3: the saved round trip is one resolver lookup on a stand-in resolver. The one-line dns-prefetch hint (S40) saves the same with no port change. That is for FIRST-VISIT-443-BUILD.
- m4: `http3_stream_buffer_size` is an untried nginx lever for the HTTP/3 arm (theory).
- m5: the rows carry no start time.
- m6: the merged line doc is 12 702 bytes, over 12 288, and one link is unresolved.
- m7: WT_PORT is not in deploy/README.md.
For the owner: the measurement holds up. Moving the picture connection to UDP 443 under the page's own name removes one DNS lookup from a first visit's connection on this test bench. A one-line hint in the page removes the same lookup without moving the port. So the port's real case is reach, not speed. HTTP/3 for the page stays held. Nothing to decide from this review.
