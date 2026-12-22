state: done
started: 2026-12-22 18:04 UTC
heartbeat: 2026-12-22 18:08 UTC
by: zQEVikzZ
outputs: claude/work-ledger 9b917b2f4 (findings); reviewed claude/window-follows-cwnd ef631c40a, PR 651

## Plan

Decides: whether PR 651 (`claude/window-follows-cwnd`, tip `ef631c40a`) is ready to merge or needs fix rows. Blind (§Reviews):
(1) the page `8e63ccd9e` pushed before the first counted rows (`e415cae94`) and the amendment before the rows it governs;
(2) the rows are what the page says (forms, arms, rounds, interleaving, misses); (3) recompute every quoted median and the
verdict from `lab/transport-waste/rows/window-*.jsonl` with a script of my own, not `window_summary.py`; (4) the claims stay
inside the fixtures (synthetic series, relay, container); (5) is either arm below its best (W's lever unbounded, D's build);
(6) nothing outside the brief changed (no `server/` change; design.md one line); the comment budget and links pass.
Ends "ready to merge: branch, commit" or appends fix rows with their review.

## Resume

2026-12-22 18:07 UTC: 2026-12-22 18:25 UTC: page before rows (8e63ccd9e 16:34, first row 16:41; amendment 17:08 before 5M-loss 17:12); every median, range and percent recomputed independently from rows/window-*.jsonl and matches; links/comment budget same as release-v0; no CI run on ef631c40a. Next: rig code read (session.js fill asks, run.mjs), smoke rerun of fast form if build fits, then verdict.
2026-12-22 18:04 UTC: claimed. Next: the brief.

## Result

No blocker. ready to merge: `claude/window-follows-cwnd`, `ef631c40a` (PR 651, draft, into `claude/release-v0`; not merged, §Merges).
Blind review of `docs/transport/evidence/send-window-held.md`: page `8e63ccd9e` pushed 16:34, first counted row 16:41; Amendment 1 (17:08) before the first 5M-loss row (17:12), visit limit only.
Rows: 24 visits a form, arms alternated by round, no miss. Every median, range and percentage recomputed by this review's own script from `lab/transport-waste/rows/window-*.jsonl` and matches; the three failing cells (20M exact far ask, 5M-loss view fill, 100M-deep view memory) fail §1's rule as stated, so "not adopted" holds.
The lever's re-check matches the code (`link.rs`: cwnd + two largest frames, set once a frame, no ceiling). No file under `server/` or `client/` changed.
Minor, in `docs/queue/WINDOW-FOLLOWS-CWND-FIX-REVIEW/findings.md`: m1 memory is KiB÷1000 written MB (same for both arms); m2 one 100M-deep round at 77.8 Mbit/s under §2's 80 (medians 84–91); m3 the owner's paragraph gives the whole RSS rise to the window. None moves a cell or the verdict, so no fix row.
Gate: comment budget ok, links the same 3 unresolved as the base, no personal path; full gate not run here (no `wasm-pack`); no CI run on `ef631c40a` (not a `claude/release-*` branch). No visit rerun. Fixtures: the page's (synthetic series, Python relay, 4-core container, headless Chromium); no phone time.
For the owner: the measurement was set up honestly and its numbers check out; the server keeps its current memory setting, and nothing waits on you from this review.
