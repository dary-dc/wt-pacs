state: done
started: 2026-12-25 06:50 UTC
heartbeat: 2026-12-25 06:56 UTC
by: uxhMLzyL
outputs: claude/work-ledger, 26e5db37a, docs/queue/what-stays-list.md; no PR (the brief's output is this branch)

## Plan

Decided by the brief: one list, `docs/queue/what-stays-list.md` on `claude/work-ledger`; nothing removed, nothing run.
1. Sources: the census (54 items), `docs/what-the-product-runs.md` (`claude/code-the-product-runs`), `docs/paths-inventory.md`,
   the briefs of SIMPLIFY-NOW, LAB-FLAGS-OWNED, UNCALLED-CODE; the owner's words from the queue files and TO-DECIDE-12-24.
2. Tree: a scratch tree of `claude/release-v0` with PR 854's head merged (no push); each item checked there by `git grep`.
3. Keep the items still present (not removed) that are a second way or have no user; drop removed ones with their commit.
4. Purpose of each from `git log -S`/the document that added it, never from the name.
5. Each line: purpose, asked by/when, user today, loss without it, native, options, recommendation, decided or yours.
6. Order: what a reader could notice first (viewer-visible, then operator, then build/lab).
Checked by: every census row present at HEAD has a line or a reason it has none; every "already decided" quotes the owner.

## Resume

2026-12-25 06:54 UTC: 06:5x-07:25 sources read (census, what-the-product-runs, paths-inventory, decision.md §7, the three held briefs, TO-DECIDE-12-24, coordination); tree: release-v0 + PR 854 head 7a6c9b467 (a fast-forward) in /tmp/wt-rel. Next: write docs/queue/what-stays-list.md on the ledger and push.
2026-12-25 06:50 UTC: claimed. Next: the brief.

## Result

WHAT-STAYS-LIST done 12-25: docs/queue/what-stays-list.md on claude/work-ledger (26e5db37a), 44 lines in six groups, reader-visible first.
Checked against claude/release-v0 with PR 854 in (claude/release-gather-7 7a6c9b467, a fast-forward of the release) by git grep; nothing run, nothing removed.
Every census item still present has a line (the 13 on the owner, the 9 on nobody, the 6 on a run, the 4 refused, the 1 reversed); plus paths-inventory's candidates C16, S9, D10, D11, D13.
32 lines are yours to decide, each with a recommendation; 12 are already decided, with the owner's words and where.
Sources that disagree, and which is right today: --hold-sessions (SIMPLIFY-NOW removes it, decision.md §7 keeps it for native: §7); recycleAtBytes (the owner's 12-09 keep stands, but the Safari stall it answered is now measured by frames, so it is asked again); readMin/startOnNeed (remove 12-06/12-21 against keep 12-25); bbr-bound (remove against the owner's lean to a default: the lean); LAB-FLAGS-OWNED counts 8 default-build flags, the code has 4 (the rest are lab-levers flags).
Found: PR 858's owners file gives UNCALLED-CODE 8 client options and LAB-FLAGS-OWNED 2 settings their briefs do not plan for, so those rows would end with the gate red (item 26); the client telemetry recorder is decided product code but no product page loads it (item 28).
Not verified: the JS range pass and the deferred GPU start of item 8 were not found by a search; the tree's history is joined at a 2026-11-20 merge, so purposes come from the documents, not first commits.
Fixtures: none (a reading); "measured" lines cite docs/what-the-product-runs.md's two visits (synthetic series, one container, headless Chromium, every read a cache hit).
For the owner, plainly: this is one page that lists every place the product still has two ways of doing something, or a piece nothing uses. Each line says what it is for, who uses it, what you would lose, and what I recommend. Answer by number ("3: remove"); a line you answer goes to its fix row and leaves the list. The oldest waiting is the lab crates inside the product's build (44 days). The ones you may want first: the isolation headers (4), the byte-budget recycle (14), the congestion default (9, as D5), and the deploy leftovers (29-35), which nobody ever put to you.
