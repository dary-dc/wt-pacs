state: done
started: 2026-12-02 20:55 UTC
heartbeat: 2026-12-02 22:47 UTC
by: TjpmNzZk
outputs: claude/release-asks-first 370d55caa (PR 473, draft, not merged: held out of this release by the rule);
  aa3c2d68a (B2), 6fb83e837 (forms, A6, pre-registration), rows-1202-deep.jsonl, rows-1202-a6.jsonl and their
  summaries, the ADR's results, lines/release; PR 473's body §Fix; gate: docs/queue/RELEASE-ASKS-FIRST-FIX/gate.txt
## Resume
Done. Next: RELEASE-ASKS-FIRST-FIX-REVIEW (not TjpmNzZk, BXx3MiHt or XdygGod7) reads B1's rows against the
pre-registration and B2; by this row's verdict PR 473 is not merged into this release; RELEASE-REVIEW notes in PR 450
that asks first stays out.
## Result
* **B2 closed**: the five passages dated in place (WIRE x3, transport-conclusions, telemetry-server-pipeline).
* **B1**: DEEP103 (103 Mbit/s, 23 ms one way, 360 ms FIFO) and DEEP18 (18 Mbit/s, 800 ms), pre-registered at
  6fb83e837 (20:57) before the first row (21:03); P = release d5def12b7, A = this branch on it, 9 Williams rounds.
* *Measured*, A: fill after a jump worse, DEEP103 J1 x1.062, DEEP18 J1 x1.071, J3 x1.057; jumps tie or better.
* *Measured*, A6 (6 MiB send window) on all five forms: worse in seven cells (fill DEEP18 J1 x1.120, J3 x1.064,
  DEEP103 F x1.100, LTE X x1.080; jump CLEAN J1 x1.097, J3 x1.067, DEEP103 J3 x1.066); LTE/LOSS jumps x0.18-0.58.
* **Rule: both fail; asks first stays out of the 2026-12-04 release**; PR 473 stays a draft for next week.
* At 18/800 A and A6 send ~7.8 % more packets after a jump (~0.87 MB): measured, not explained.
* Gate full on bd0aee356 (tip 8233112a7 merged) green; the decoders' rebuild via mirror.gcr.io after Docker Hub's 429.
* Fixtures/limits: dbts_b1-q8-g8 + dbts_b1 (one DBT volume); F fills the ~7.5 MB window; one 4-vCPU container,
  headless Chromium, software decode; relay voids 38/189 deep visits at 103 Mbit/s (host's edge); no phone/real link.
* Owner: nothing to decide (the rule decided); next week's queue holds the extra-bytes question.

*For the owner:* one stream per frame makes a jump during a download two to five times faster on lossy and mobile
links, but on links whose router keeps a deep queue (common on home Wi-Fi) the rest of the download after a jump came
6-7 % slower, because the server sent about two frames' worth of extra data; capping the server at 6 MiB, as the old
evidence did, did not help and slowed a few other cells. Any slowdown blocks a change, so Friday ships today's
one-stream server and this change waits for next week.
