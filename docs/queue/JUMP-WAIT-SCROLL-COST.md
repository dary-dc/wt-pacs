state: done
started: 2026-12-22 17:42 UTC
heartbeat: 2026-12-22 18:07 UTC
by: VHAfBM7y
outputs: claude/jump-wait-scroll-cost b93481620, draft PR 654 into claude/jump-wait

## Resume

2026-12-22 18:06 UTC: c89d5d2f1: §7 results (outcome I, cause traced). Next: §6 'not explained' line, plain words, design T3, line doc, PR 632 owner line, draft PR into claude/jump-wait, done
2026-12-22 18:04 UTC: Run 51127097771 read (artifact 17577666269): cause traced: WT1's stop of frame 0 at the first move lets the server's fill go on to frame 5, the ask for frame 1 waits for send-window room, frame 1 lands from its fill copy and the ask's copy then crosses whole again (WT stops it at its head). Next: commit rows + stream table + script, write §7 results, owner line, PR
2026-12-22 17:46 UTC: Page §7 pushed 296b14d65 before any visit; net-log run 51127097771 (workflow jump-wait-scroll-cost at 603bf1af0, c40 pilot, WT0/WT1/WT, 6 rounds) in progress; next: download its artifact (gh api repos/dary-dc/wt-pacs/actions/runs/51127097771/artifacts), read per-stream bytes and stops from netlogs, write §7 results
2026-12-22 17:44 UTC: Step 1 (rows read): WT1 stops frames 0 and 2 in a c40 scroll (as WT does) yet sends ~300-400 more server->client packets than WT0 and WT; rows cannot say which frame; next: page amended, netlog scroll visits c40 WT0/WT1/WT on claude/jump-wait-scroll-cost
2026-12-22 17:42 UTC: claimed. Next: the brief.

## Result

Outcome I: WT1's 0.28 s on a c40 scroll is a cost of the stop itself, traced; it is not a stop on a frame the scroll wants. Page §7 was pushed at 296b14d65 before the run.
Rows held (measured, §6 rerun, 40 visits an arm): WT1 and WT stop the same frames (0 and 2). WT1's fast visits carry ~320–400 more server→client packets than WT0's or WT's, with no overflow.
Net-log visits (run 51127097771 at 603bf1af0; c40, WT0/WT1/WT, 18 visits; behaviour only): each stopped frame 0 had already arrived whole.
Once its stream ends, the server's fill moves on to a sixth frame (6 read instead of 5), and the ask for frame 1 waits for send-window room.
Frame 1 lands from the fill's copy, and the ask's copy then crosses whole again in 4 of 4 WT1 visits with a stop.
WT stops that copy at its head, though 0.35–1.5 MB still cross. WT0 also sends frame 1 twice, but the copy it pays for is the fill's, which ranks below the asks (theory).
Action: the measured remedy is the existing candidate d6959ad1c (WT, scroll ×1.00), which is the owner's choice, so no fix row. Two narrower client changes are named as untested theory.
Changed: §6's "not explained" corrected in place; the plain words, design T3, the line and PR 632's owner line now state the 0.28 s. netlog_streams.py, its table, rows and server logs added.
Fixtures and limits: dbts_b1 frames 0–15; one ubuntu-24.04 runner; Chrome 158; c40 only; relay model, no loss. The visits were slowed by the net log (11 of 18 overflowed). Each stream's frame is read from its size. Gate: --quick stops at prerequisites here (no WASM pkg); comment budget ok; links at the base's 3.
Outputs: claude/jump-wait-scroll-cost b93481620, draft PR 654 into claude/jump-wait.
For the owner: the stop as proposed makes a slow scroll on a short round trip about 0.3 s slower, because one image is downloaded twice. The second commit (d6959ad1c) removes that and also speeds the long jump. Taking it is your decision.
