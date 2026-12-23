state: done
started: 2026-12-23 15:58 UTC
heartbeat: 2026-12-23 16:10 UTC
by: MNPXKMhv
outputs: claude/one-connection-trial, d9e6158a4, PR 747; queue rows EXACT-ONE-DOWNLOADER-TRIAL(+REVIEW) at 58a47248f

## Resume

2026-12-23 16:05 UTC: a4fce2288 pushed (section, design.md, transport.md lines); waiting on the two advocates; next: their fixes, §For the owner, trial row + review appended
2026-12-23 16:04 UTC: Section pushed at 4abf1508d on claude/one-connection-trial; advocates (two downloaders, one downloader) reading it; next: their fixes in place, §For the owner, the trial row + review appended to docs/queue-measure-2026-12-22.md, transport.md line, design.md line
2026-12-23 16:03 UTC: Sources read (trial page, pause page, exact-unasked, a-slice-asked-exact, WIRE, frame_store, pair.js, controller); writing §Under the new goal at the end of docs/client/evidence/one-connection-for-both-series.md on claude/one-connection-trial; then advocates, then the trial row + review appended to docs/queue-measure-2026-12-22.md
2026-12-23 15:59 UTC: Claimed; reading sources on claude/one-connection-trial d3d7d3a6d; next: write §Under the new goal in docs/client/evidence/one-connection-for-both-series.md
2026-12-23 15:58 UTC: claimed. Next: the brief.

## Result

Theory only, nothing built or run: `docs/client/evidence/one-connection-for-both-series.md` §Under the new goal on `claude/one-connection-trial` at `d9e6158a4` (PR 747 updated). Read by an advocate for one downloader and one for two before ending; their fixes in place.
* Counted: today, PR, one connection naming both series, one worker with two connections, and E: the exact frames as indexes N..2N−1 of the view's series. E is the one-downloader shape with no new field on any message (one worker, session and admission place, no pause), at a real build: the store over two files, a digest of the pair, the planner's fill cap, a rank band, the downloader's index ranges.
* The exact frame's wait (derived from measured rows, `dbts_b1`, one container): once the fill is out of the way the press is its floor plus 0.1–0.46 s, and the floor is mostly the frame's own bytes over the rate (53–67 % of PR's press). Only asking before the press moves that part, at 2.11 MB a rest without a press.
* The jump's fault: cured by ranking exact asks under the view's asks and over the fill (server only). A stop of the stream needs a new per-ask cancel and throws bytes away.
* One session adds a serial send (an ask waits for a blocked fill frame), named and read in the trial.
* Appended: EXACT-ONE-DOWNLOADER-TRIAL (REL, PR, E; X and XJ; four forms; a 10 % margin; undecided forms named) and its review.
Owner: if E ties PR in the trial, the choice between E's build and PR's pause kept is yours.
