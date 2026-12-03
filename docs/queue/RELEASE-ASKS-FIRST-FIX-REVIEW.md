state: done
started: 2026-12-02 23:07 UTC
heartbeat: 2026-12-03 00:26 UTC
by: F3sQ9rhu (resumed 2026-12-03 00:26 UTC; was SsuvFZtE, stalled: last commit 23:23)
outputs: findings in PR 473's body (banner and §Re-review, PATCHed 2026-12-03 00:26 UTC); docs/queue/RELEASE-ASKS-FIRST-FIX-REVIEW/ (findings.md, gate.txt, pr-body-section.md); claude/release-asks-first 83d56fb8c (lines/release.md). PR 473 not merged.
## Resume
Done. SsuvFZtE checked the pre-registration, the rows, the summaries, B2 and the mutants, ran the full gate (green,
425 s) and drafted the findings, then stalled at the PR body PATCH (refused by its permission check, 23:45). F3sQ9rhu
resumed 00:26: PR 473's head 370d55caa and the tip 8233112a7 unchanged since the gate; banner and §Re-review PATCHed into
the body; lines/release.md updated on claude/release-asks-first (83d56fb8c, docs only). Nothing next.
## Result
* **No blocker in the fix; PR 473 not merged, by the pre-registered rule.** Asks first stays out of the 2026-12-04
  release; PR 473 stays a draft for a later queue. No fix rows appended (nothing to fix).
* Pre-registration (6fb83e837, 20:57:15) before the first deep row (21:02:09) and the A6 rows (21:17:57); no cell
  re-picked; both summaries reproduce byte for byte from the rows (measured, by the fix's run; re-derived here).
* Firm cost: DEEP18 (18 Mbit/s, 800 ms FIFO) fill after a jump worse in both arms, intervals clear of 1 (A x1.071,
  x1.057; A6 x1.120, x1.064; AA within 0.3 % of P). B2 closed (aa3c2d68a). server/ unchanged: first mutants stand.
* Gate full and green on 370d55caa (tip merged in). Minor: m1 body head describes the first timing (banner added);
  m2 DEEP103 J3 kept 15 of 27 visits; m3 the ~8 % extra packets after a jump at 18/800 are untested in cause.
* Fixtures and limits: dbts_b1-q8-g8 (23.2 MB) and dbts_b1 (107.4 MB), one DBT volume, no ultrasound clip; one 4-vCPU
  container, headless Chromium, software decode, the userspace relay's link models assumed; no phone or real link.
* For the owner: the fix wrote down its two deep-queue links and its pass rule before running, and its documents match
  the raw rows exactly. Those rows show the rest of the download after a jump taking 6-12 % longer behind a deep
  router queue, with or without the 6 MiB cap, and any slowdown blocks. So the release ships the one-stream server, and
  this PR waits for later with one question: why about 8 % more packets go out after a jump on that link.
