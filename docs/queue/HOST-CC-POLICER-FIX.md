state: done
started: 2026-12-09 15:16 UTC
heartbeat: 2026-12-09 15:18 UTC
by: LEhX9ta1
outputs: claude/host-cc-policer a33c1595e (docs/transport/evidence/controller-real-path.md: Protocol's stamp, Never-claims, the path rows' bullet, Verdict, scope, a new §Correction quoting the old text; docs/lines/transport.md T1; docs/transport/design.md's Open line); claude/work-ledger: docs/queue/HOST-CC-POLICER.md's Result and plain words (dated correction lines, the old text kept); this file. Nothing run against the host; no PR (the branch has none; HOST-CC-POLICER opened none).
## Resume
2026-12-09 15:16 UTC: claimed (docs/queue-2026-11-30.md and docs/queue-2026-12-05.md have no due row; the first due row of docs/queue-2026-12-09.md). Next: read docs/queue/HOST-CC-POLICER-REVIEW.md and its raw rows, then correct the explanation on claude/host-cc-policer by B1, m1, m2, n1; nothing run against the host.
2026-12-09 15:18 UTC: done. Next: HOST-CC-POLICER-FIX-REVIEW (a session that wrote none of HOST-CC-POLICER, its review or this fix).

## What changed, against the review

* **B1**: no line now says the fills stayed below the cap. The Verdict says the policer reading is not obtained because the 1 s
  path rows cannot resolve the second in which each fill meets the cap; each fill sends nearly all its 7.52 MB between the
  server's first and second rows at a median 56.0 Mbit/s for A and AA and 49.7 for B (*derived*, a lower bound; numbers from
  `docs/queue/HOST-CC-POLICER-REVIEW/rate-blind.txt`, re-run here with `rate_blind.py` on `HOST-CC-POLICER/p-host`: same output);
  the 15-17 Mbit/s average holds the page, handshake and decode; Cubic above the cap with one lost packet over its fills, a
  buffer or a loose policer, not resolved; the later need is finer path rows or a fill at the cap for seconds. Corrected in the
  evidence (Verdict, scope, Never-claims, path rows), T1, design.md's Open line, HOST-CC-POLICER's Result (bullets 2, 3, 5, 6)
  and plain words. Each carries "corrected 2026-12-09" and the old text, the evidence's in its new §Correction.
* **m1**: RTT ratio given per arm as medians 1.016 A, 1.008 AA, 1.003 B and maxima 1.24 A, 1.11 AA, 1.17 B
  (`paths-blind.txt`), with the one A fill above the policer reading's 20 %. The median range now reads 1.00-1.02 (1.016
  rounds up; the first text's 1.00-1.01 is in §Correction).
* **m2**: "73 sessions over 1 MB: 71 whole fills and two AA sessions cut at their slot's end, 4.01 and 4.29 MB, whose partial
  sends are in the packet count".
* **n1**: the protocol's amendment stamped 11:09 UTC, as the status file has it.
* The verdict, the table and every other number unchanged. `scripts/check_links.py`: 0 unresolved. The gate not run: docs only.

## Result

* HOST-CC-POLICER's explanation corrected by its review's B1, m1, m2 and n1; the verdict (BBR gains -6.9 and -7.5 %) unchanged.
* Fixtures and limits as the row's: the lab host (cap about 53 Mbit/s each way), three GitHub-hosted runners, `dbts_b1-q8-g8`,
  one session, server path rows at 1 s from run P only (3 blocks). Nothing re-run.

**For the owner, in plain words**: the earlier test said BBR loaded the DBT volume about 7 % faster, and that still holds.
What I fixed is the story told about why. The text had said the transfer never came near the link's speed limit; in fact,
once connected, the server sends nearly the whole volume in about one second at roughly that limit, with either method. BBR
simply gets going faster at the very start. What each method does during that one second at the limit is too fast for the
server's once-a-second records, so the question the test was meant to answer (how the link polices traffic) stays open and
needs finer records or a longer transfer. Nothing for you to decide.
