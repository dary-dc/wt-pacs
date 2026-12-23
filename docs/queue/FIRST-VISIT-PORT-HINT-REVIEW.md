state: done
started: 2026-12-23 09:56 UTC
heartbeat: 2026-12-23 09:58 UTC
by: v6vpZciG
outputs: docs/queue/FIRST-VISIT-PORT-HINT-REVIEW/findings.md at d9d32dd4f; ready to merge claude/first-visit-port-hint 21c5b8f20, PR 733

## Plan

Decided: whether PR 733 (`claude/first-visit-port-hint` 21c5b8f20) stands as measured, so FIRST-VISIT-PORT-HINT-BUILD can ship the hint.
Checks, §Reviews for a measurement, cheapest first:
1. The protocol (46da47888) predates the first counted row: commit times against the rows' and logs' first stamps; nothing in the protocol changed after.
2. The rows are what the page says: arms, delays, rounds, Williams order, VOID rule, per-visit resolver log.
3. Recompute every number of §The port's lookup (dial means, deltas, wins, frame-0 slopes) from `lab/page-open/rows/port-hint-2026-12-23.json` with a script of my own.
4. The rig's diff read whole: only the dial varies between arms; the hint arm's page is the viewer's with one line; `reader-wt-443` on the page's name; no arm below its best (e.g. 443 arm with a cold resolver it need not have).
5. The claim stays inside the fixtures (stand-in resolver, TUN relay drops, headless Chromium); the verdict's scope; design.md's line and the line doc.
6. Rerun a short slice of the cell if the container can (not counted) to check the resolver's timing claim.
Ends: ready to merge: branch, commit (no merge: brief says not merged), or fix rows appended before BUILD.

## Resume

2026-12-23 09:56 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Reviewed `claude/first-visit-port-hint` 21c5b8f20 (PR 733), blind; findings `docs/queue/FIRST-VISIT-PORT-HINT-REVIEW/findings.md` (d9d32dd4f).
Protocol pushed 09:40:13 at 46da47888, unchanged after; results 09:51:58. Rows are what the page says: 63 visits, 21 per arm, 7 rounds × 40/80/160 ms in lab/order.mjs's order, no VOID; drops 0/21, 20/21, 21/21 by delay.
Every number recomputed from the rows with this review's own script: slopes, paired medians and wins, and the resolver's `_4433._https` times all hold. The first pre-registered row applies (dial −0.98 against today, +0.03 against 443, 7/7 at every delay).
Rig read: only the dial varies (one line after `<title>`, a second nginx config differing only in its rewrite; 443 bound and pointed to); no arm below its best.
Minors (no fix row, doc wording): m1 frame 0's "1.4 to 1.6" uses the slope of medians, an all-visit fit gives 1.1 to 1.2; m2 the Chromium build is not named in the new section; m3 the line-doc trim dropped "not written" from T10; m4 rows carry no wall-clock stamp.
Not re-run on the TUN plane; no CI check runs on this branch. release.md is over 12 288 bytes on the base already, not here.
Ready to merge: claude/first-visit-port-hint, 21c5b8f20 (not merged).
For the owner: the measurement holds up. The one-line hint in the viewer's page really makes the picture connection ready as early as it would be on the usual web port, every time, at every network delay tried. The only soft spot is how much sooner the first picture shows: between about one and one and a half round trips, depending on how you average. That does not change the decision to add the hint.
