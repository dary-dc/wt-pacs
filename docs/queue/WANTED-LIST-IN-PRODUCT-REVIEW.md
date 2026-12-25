state: done
started: 2026-12-25 05:11 UTC
heartbeat: 2026-12-25 05:14 UTC
by: Him33293
outputs: claude/work-ledger 7b2855ac1: findings; ASK-DEPTH-BELOW-FOUR and its review appended; nothing to merge

## Plan

Decided: whether WANTED-LIST-IN-PRODUCT rightly built nothing. It built no branch and no PR, so the review is of its reading:
(1) the trial's reviewed verdict is against the list: LIST-UNHELD-TRIAL's page and rows, its review's and its fix's status files, PR 856, quoted;
(2) each number in its Result recomputed from the trial's raw rows; the scope kept inside the trial's fixtures;
(3) the lost-frame attack applied to the reading: does the trial's verdict rest on, or leave out, a list crossing a frame's end or a reconnect;
(4) the smallest change named (ASK-DEPTH-BY-LINK, PR 839, its FIX-2) exists and is what the trial supports; nothing of the old messages removed anywhere;
(5) LIST-UNHELD-TRIAL-FIX-REVIEW's state now: if it has reversed the verdict, the parent's reading is a blocker.
Ends "nothing to merge" (no branch) or fix rows.

## Resume

2026-12-25 05:11 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25, blind. WANTED-LIST-IN-PRODUCT built nothing (no `claude/wanted-list`, no PR: checked), so its reading was reviewed. Nothing to merge. Findings: `docs/queue/WANTED-LIST-IN-PRODUCT-REVIEW/findings.md`.
Held: "build nothing" was the right call. The trial's reviewed verdict is its pre-registered outcome (3), and the fix a209e6339 keeps it. Every number quoted was recomputed from `unheld.jsonl` by an independent script (measured): r150 JUMP I 3 561.5 against A* 1 878.5 ms; RETURN messages up 27 against 20 on both links; A*'s r40 slowest steps 1 452–1 512 against 852–990 ms.
B1 (blocker on the Result, not the verdict): the change it names as "already ASK-DEPTH-BY-LINK (PR 839)" is not built. The trial's halved jump came at depth 1 to 2 on 2.15 MB frames. PR 839 clamps the depth to [4, 16] ("never below 4", its evidence page) and read 4 on big frames at every reading, so there it behaves as depth 4 (derived from its code and rows). Appended: ASK-DEPTH-BELOW-FOUR (a lower floor, chosen by a pre-registered run, with the Result corrected in place) and its review.
Minor: m1 the trial has no reconnect cell (nothing is built, so no reader pays); m2 RETURN's messages ground is 198 B a visit; m3 I ties today's depth 4 on r150's jump and loses only to the depth by link.
Scope: the trial's own (one 4-core container, headless Chromium, the relay at 20 Mbit/s, r40 and r150, 2.15 MB frames); no time is a phone's. No code, no gate run, CI did not run. No line doc changed: no output branch.
For the owner: the earlier session was right to build nothing. The final check went against your list, and its numbers hold when recomputed. But it said the one improvement the check supports, asking for fewer large images at a time on a slow link, was already being built. It is not: that work never goes below four at a time, and the gain was measured at one or two. A new row now builds and measures that.
