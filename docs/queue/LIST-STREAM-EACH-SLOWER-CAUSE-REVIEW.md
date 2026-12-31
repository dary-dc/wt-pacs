state: started
started: 2026-12-31 23:23 UTC
heartbeat: 2026-12-31 23:28 UTC
by: k6A75Xa6
outputs: (none yet)

## Plan
Decided: whether the cause page (`docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/page.md`, ledger ead627c991) holds. Blind: this session wrote none of it.
1. Read the page against its row's brief and plan (options 1-3 each answered, labels, fixtures, scope, owner's prose).
2. Recompute §3's table, the 15/17-vs-0/25 claim, round 8's figures and §4's begins from `raw/` with readers of my own (not the page's), then diff against the page's readers.
3. Reproduce on one visit: `claude/list-a-stream-each` at 07213739a6 + `diagnostic.patch`, `--release`, FLICK r40 3 %, one round D then DS, the relay's down-queue log kept; it holds if the visit with a drop in frame 24's last 300 ms is the late one. Ruled out only if the container cannot run the relay or Chromium: then say so and rest on step 2.
4. No fix on the branch, so nothing to time; check RESTART-AFTER-IDLE-FIX's brief follows from §3 and names its parent.
Ends "holds" (with minors) or fix rows appended with their reviews.

## Resume

2026-12-31 23:28 UTC: 23:52 UTC: rig built at /tmp/wt-rig (07213739a6 + diagnostic.patch, --release), fixture made. Running FLICK r40 3 % round 8, D then DS, one invocation each, logs copied to target/review/. Found also: S's first 150 ms after the restart 423-428 pkts vs L 393-418 (full-window visits)
2026-12-31 23:26 UTC: 23:40 UTC: §3's table, 15/17 v 0/25, the restart figures, up counts and §4's begins recomputed from raw/ by readers of my own: all hold; minors so far (idle ~3.1 s not ~4 s; 'when and only when' is only-when, DS 4 had 2 tail drops on time; DS 2 begin 16.9 not 13 ms; list 30's late stops begin the old frame 0.7 ms after the read). Next: the one-visit reproduction, FLICK r40 3 % round 8 D,DS on 07213739a6 + diagnostic.patch
2026-12-31 23:23 UTC: claimed. Next: the brief.

## Result
