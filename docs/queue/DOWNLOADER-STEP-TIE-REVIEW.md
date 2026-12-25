state: started
started: 2026-12-25 05:55 UTC
heartbeat: 2026-12-25 05:55 UTC
by: Ex65eukg
outputs: (none yet)

## Plan

Decides: whether DOWNLOADER-STEP-TIE's "fine" holds, so `claude/one-downloader` is ready to merge. Checks, simplest first:
(1) the protocol commit `f70aa6d61` is an ancestor of the rows' commit and its time precedes the first counted visit's
timestamp in `lab/one-downloader-check/rows/step-1225*.jsonl`; (2) the rows are what the protocol says (cell S, 5 steps a
visit, 12 rounds, LTE and LOSS, REL `2b7610d05` against OD, seeded `lab/order.mjs` order, voids counted); (3) `rule.py`
rerun from the rows gives the result's numbers, and an independent recompute of the medians agrees; (4) the claim stays
inside the fixtures (one container, headless Chromium, software decode, two fixture series); (5) the commits after the
protocol change nothing timed, and nothing outside the brief. Any blocker: append the fix row and its review.
Ends "ready to merge: claude/one-downloader, <commit>" or fix rows.

## Resume

2026-12-25 05:55 UTC: claimed. Next: the brief.

## Result
