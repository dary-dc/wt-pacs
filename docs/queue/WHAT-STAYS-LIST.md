state: started
started: 2026-12-25 06:50 UTC
heartbeat: 2026-12-25 06:54 UTC
by: uxhMLzyL
outputs: (none yet)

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
