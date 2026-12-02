<!-- For PR 473's body: the banner goes at the top, the Re-review section at the end. This session's PATCH of the body was refused by its permission check (2026-12-02 23:45 UTC). -->

Banner:

> **Held out of the 2026-12-04 release** by its pre-registered rule (§Fix, §Re-review below): the deep-queue timing found the fill after a jump slower, with and without a 6 MiB send window. A draft for a later queue; not to merge into this release. The sections down to §Review describe the first timing.

## Re-review (RELEASE-ASKS-FIRST-FIX-REVIEW, 2026-12-02 23:45 UTC): no blocker in the fix; **not merged, by the rule**

By a session that wrote none of this PR, its fix or its reviews. Full findings:
`claude/work-ledger:docs/queue/RELEASE-ASKS-FIRST-FIX-REVIEW/findings.md`.

* **Pre-registration before the rows.** `6fb83e837` (20:57:15 UTC) fixes the forms, arms, cells, predictions and rule;
  the first deep row is stamped 21:02:09, the first A6 row 21:17:57 (after `8a21dc322`, the deep summary that
  triggered A6 by the rule).
* **No cell re-picked.** The rows hold exactly DEEP103/DEEP18 × P, AA, A × J1, J3, F (162 visits) and the five forms ×
  P, AA, A6 × J1, J3, F, X (540), as pre-registered.
* **The summaries reproduce byte for byte** from the rows (`summary.mjs`); every ratio and packet count in the ADR and
  §Fix matches them.
* **The verdict is firm.** Of the ten worse calls, four have intervals that include 1 and one touches it; but DEEP18's
  fill after a jump is worse in both arms with intervals clear of 1 (A ×1.071, ×1.057; A6 ×1.120, ×1.064; AA within
  0.3 % of P). Asks first stays out of this release.
* **B2 closed** (`aa3c2d68a`): the five passages dated in place.
* **Mutants:** `server/` unchanged since `0db4c658f`; the first review's mutants stand (not re-run).
* **Gate: full, green** on a fresh worktree of `370d55caa` (tip `8233112a7` merged in), 425 s; the decoders' base from
  `mirror.gcr.io` at the same digest after Docker Hub's 429 (local, reverted); skips are the gate's own (numpy, DICOM
  ingest, fetched stacks, lavapipe, nginx, Firefox).
* **Minor:** m1 the head of this body describes the first timing as if it would merge (the banner above says
  otherwise); m2 DEEP103 J3 kept 15 of 27 visits (the relay's edge at 103 Mbit/s); m3 the extra packets after a jump
  at 18/800 decide asks first's return; a server-side count of frames sent twice would settle it without a link.
* Fixtures and limits: the rows' (one DBT volume, `dbts_b1-q8-g8` and `dbts_b1`; one 4-vCPU container, headless
  Chromium, software decode; the relay's models assumed; no phone, real link, Firefox or Safari). This review timed
  nothing.

**For the owner.** The fix did what the first review asked, in the right order: it wrote down the two deep-queue links
and its pass rule before running anything, then ran them, and the numbers in the documents are exactly what the raw
rows give. Those rows show a real cost: on a link behind a deep router queue the rest of the download after a jump
took 6–12 % longer, with or without the 6 MiB cap, and the rule says any slowdown blocks. So the release keeps the
one-stream server, and this PR stays open, unmerged, for later, with one question to answer first: why the server sends
about 8 % more packets after a jump on that link.
