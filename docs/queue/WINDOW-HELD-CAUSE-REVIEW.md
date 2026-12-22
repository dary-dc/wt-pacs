state: done
started: 2026-12-22 18:34 UTC
heartbeat: 2026-12-22 18:39 UTC
by: bAUQCcs2
outputs: claude/work-ledger dafaf35dd: docs/queue/WINDOW-HELD-CAUSE-REVIEW/findings.md; fix rows appended

## Resume

2026-12-22 18:37 UTC: Reviewed PR 655 at 31811238f: summary reproduces; pre-registration pushed 18:11:38 before rows; 20M rule applied right. Found: cause_summary.py matches an ask to its frame's first server row (wrong admit/wire on 100M-deep), 20M admit +390 ms is window time left unattributed, 5M-loss's pre-registered write_us and loss not reported. Next: findings.md and WINDOW-HELD-CAUSE-FIX(+REVIEW) appended, then done.
2026-12-22 18:34 UTC: claimed. Next: the brief.

## Result

Done, not ready to merge: fix rows appended. Reviewed `claude/window-held-cause` at `31811238f` (PR 655) blind; findings in `docs/queue/WINDOW-HELD-CAUSE-REVIEW/findings.md`.
Holds: the cause section was pushed 18:11:38, before the first visit; `cause_summary.py` reproduces `cause-summary.txt`; the rows' later rewrite only appended path bytes; the 20M refutation rule was applied as written (W's queue + admit 1.63–1.90 s inside D's 0.90–2.15 s); the derived byte counts recompute.
B1: `cause_summary.py` matches an ask to its frame's first server row. Where the fill wrote that frame first (100M-deep's far asks, a 5M-loss ask), the ask's admit and wire segments are wrong in `cause-summary.txt`, and §Alignment's −72 ms comes from this mismatch. No number the page quotes changes. A nearest-row matcher is in the findings dir.
B2: on 20M, W's admit (+390 ms, no overlap with D's) is the ask waiting for room in W's window, which is smaller than the frame. The page calls the cause "not the window's" and leaves it out of the verdict and the plain words.
m1–m5: 5M-loss's pre-registered fill write_us (W 23.6–25.1 s against D 13.7–13.8 s) and loss (W 4–51 % against D 1 %) are not reported; "4.4 Mbit/s" is measured as 4.96–4.98; derived numbers are unlabelled; the path-bytes join is not committed; PR 655 stacks on unmerged 651, conflicts in `docs/lines/transport.md`, and no CI gate ran.
The verdict (no rerun of a bounded variant; memory stays at quinn's 10 MB) stands.
Appended: WINDOW-HELD-CAUSE-FIX (no new run) and its review. The line doc is left to the fix row, which owns the branch.
No owner decision is asked.
