state: done
started: 2026-12-25 08:49 UTC
heartbeat: 2026-12-25 08:54 UTC
by: umZaL3jV
outputs: review of claude/ask-depth-below-four 72c082e7f (PR 874, closed); findings docs/queue/ASK-DEPTH-BELOW-FOUR-FIX-REVIEW/findings.md

## Plan

Decided: review only, blind; the rule is the one pre-registered at `f29899896`. Checks, in order:
(1) pre-registration's push time against the first new row's stamp (GitHub activity log, row timestamps);
(2) the pooled 12-round interval recomputed by this session's own script (not the rig's `interval.py`), and also by `interval.py`;
(3) the m1 test's mutants redone at `65d60f13e` (`ASK_FLOOR` 1 and 4 fail, 2 passes); the closing commit's product diff against
`claude/ask-depth-by-link` empty but docs; (4) the verdict the rule's; corrections in place; nothing outside the brief.
Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-25 08:50 UTC: 08:50 UTC: page before first row held (08:04:25Z push, row 08:05:09Z); pooled interval recomputed, matches (0.742-0.936, 1.075-1.102). Next: mutants at 65d60f13e, closing diff 72c082e7f vs claude/ask-depth-by-link
2026-12-25 08:49 UTC: claimed. Next: the brief.

## Result

No blocker: ready to merge: claude/ask-depth-below-four, 72c082e7f (docs only, into claude/ask-depth-by-link). Findings: `docs/queue/ASK-DEPTH-BELOW-FOUR-FIX-REVIEW/findings.md`.
Pre-registration held (measured, activity log): page `f29899896` pushed 08:04:25Z, rig `interval.py` 08:04:10Z, first new row 08:05:09Z; rig unchanged after but for rows.
Interval recomputed from the 48 pooled r150 rows by this session's own script (none failed or VOID): SCROLL-JUMP F2/F4 0.861 (0.742–0.936, bar 0.90), SCROLL 1.079 (1.075–1.102, bound 1.10), equal under seeds 1–3 and to `interval.py`; not settled, so the floor stays 4, as the rule says. PR 874 read closed, not merged.
Mutants redone at `65d60f13e`: floor 1 and floor 4 each fail the m1 test, floor 2 passes; at `72c082e7f` no `ASK_FLOOR`, `downloader.test.mjs` green; no product change against the base.
m1: the link check reports 7 unresolved against the base's 5 (two backticked paths on other branches, from `1883b4de6`); m2: the page's result reaches the base only if the coordinator merges this docs-only branch (PR 874 closed).
Fixtures: 16×16 stand-in frames at 2.08–2.20 MB, r150 at 20 Mbit/s, 170-packet queue, no loss, relay overrunning on r150, headless Chromium, two 4-core containers; times between arms only. Gate stops at its prerequisites here (no WASM build); CI did not run.
For the owner: the earlier test said asking for two large images at a time instead of four might make a jump faster on a slow link. The rerun's numbers check out: the gain swings from a third to nothing between runs, while scrolling the whole series is steadily about 8 % slower. By the rule written down before the rerun, that is not good enough, so the product keeps four, and nothing in the product changes. What is left is to file the write-up of this negative result onto its parent branch.
