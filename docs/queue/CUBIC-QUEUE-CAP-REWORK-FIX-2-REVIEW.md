state: done
started: 2026-12-27 06:11 UTC
heartbeat: 2026-12-27 06:13 UTC
by: s8g6JAFd
outputs: claude/cubic-queue-cap, 67b37300d, PR 1045

## Resume

2026-12-27 06:13 UTC: numbers recomputed from rows by own script, all match; next: merge onto claude/release-v0 in scratch, comment budget + line-doc size + links, then done
2026-12-27 06:11 UTC: claimed. Next: the brief.

## Result

Done, no blocker. Ready to merge: `claude/cubic-queue-cap`, 67b37300d (PR 1045, draft; not merged).
Read blind (this session wrote none of the page, run or fixes): the diff 77ced7c30..956a2aacc touches only §7 of `docs/transport/cubic-on-a-deep-queue.md` (two sentences and the not-explained list) and the line doc's status line; `design.md` unchanged, and its "partly fit" still holds.
Every number recomputed from `lab/cubic-queue-cap/rows-{viewer,long}-2026-12-27.jsonl` by this session's own script (derived; size = logged rate × least / 1452, miss = read over 1.25 × least): K1 22 of 26 under 10 at 7.0–8.0 ms (0.27–0.30 ×); R1D 26 of 44 under 10 split 6 at 6.8–8.0 (0.25–0.30 ×), 10 at 8.4–15.6 (0.32–0.59 ×), 10 at 19.0–129.7 (0.71–4.85 ×), 14 passes at 8–10; 27 and 13 of 40 hold; R2I 0.56 × and WIFI-HELD 0.51 × ("about half"); R1I 18 of 28 at 10 or more, R2D 2 of 4 at 16–32: all match. FIX-2's correction of its brief (0.59 ×, not 0.71 ×, for the 16) is right.
m1 (wording, no fix row): "each cell's smallest … 0.25–0.27 ×" holds for the cells that sentence names; NB500's (9.7 ×) and STEP-RTT's (1.96 ×) smallest are not near a quarter, as their queues predict; a later gather row may scope it "of the cells above".
Checked: branch already contains `claude/release-v0` 2c2fc1849; comment budget ok; line docs within 12 288 (transport 12 284); links: 3 unresolved, the same 3 on `claude/release-v0`. Rest of the gate not run (doc only); CI not read.
One commit of this review: the line doc's status "§7 reviewed 12-27" (67b37300d).
Fixtures: relay ≤ 30 Mbit/s, one Chromium build, no phone; the account stays theory, not isolated.
For the owner: the page's corrected explanation of the false alarms now says exactly which ones a built-in delay in the phone's network stack covers and which it does not, and every count in it matches the recorded test rows. Nothing about the decision changes: no rework, the question stays closed for you to accept.
