state: done
started: 2026-12-23 15:40 UTC
heartbeat: 2026-12-23 15:51 UTC
by: SqW23uhh
outputs: claude/decisions-with-a-home a1b8c294f, PR 756 (draft); docs/queue/DECISIONS-WITH-A-HOME/page.md

## Resume

2026-12-23 15:50 UTC: steps 1-3 pushed: 4 ADRs + release line on claude/decisions-with-a-home; table at docs/queue/DECISIONS-WITH-A-HOME/page.md (2c2be7aab). Next: gate --quick --no-browser, draft PR, append DECISIONS-WITH-A-HOME-FIX + review rows, done.
2026-12-23 15:46 UTC: step 1 pushed (8a2a07e6c). Step 2 in progress: coordination sweep back (21 rows), docs and line-doc sweeps running; next write docs/queue/DECISIONS-WITH-A-HOME/page.md, then <=5 ADR homes, draft PR into claude/release-v0.
2026-12-23 15:41 UTC: step 1 pushed: docs/adr/two-programs.md + README row on claude/decisions-with-a-home 8a2a07e6c. Next: step 2 sweep (docs/, docs/lines/, coordination.md) into docs/queue/DECISIONS-WITH-A-HOME/page.md on the ledger, then step 3 homes (<=5 ADRs), draft PR into claude/release-v0.
2026-12-23 15:40 UTC: claimed. Next: the brief.

## Result

Outputs: `claude/decisions-with-a-home` `a1b8c294f`, draft PR 756 into `claude/release-v0`. The table is `docs/queue/DECISIONS-WITH-A-HOME/page.md` on this branch (`2c2be7aab`). The fix row and its review are appended (`0ab258dbb`).
(1) `docs/adr/two-programs.md` records nginx for the page and `series-server` for the frames, with the owner's three reasons of 12-23. It sets aside A (one binary), A+B (that binary under systemd) and C (one container), each with the goal it was judged for and what brings it back. It cites PR 740 (`aac8a5790`) and repeats none of its figures. PR 740's pointer back is owed on that branch, since the page is not on the base.
(2) Read, not measured. The sweep covered `docs/`, the line docs, the coordination file and the queue files' owner lines. It found 30 settled decisions: 16 with a line contradicting their home (c), 9 asked or studied again after being settled (b), and the rest repeated with no home (a).
(3) Three more ADRs, where (b) or (c) cost a row, a design or a review:
  - visit reports stay on the host (12-19 reversed 12-18; PR 570 and PR 740 §1 R13 still carry the 12-18 wording)
  - on demand waits for a goal (12-18; four rows built PR 702 on 12-22; parked 12-23)
  - an unchecked hardware view is no argument against the decoder (11-23 and 12-06; a verdict to discard was withdrawn)
  Not given a home: the one downloader and native, which rows in flight own, and the decisions that already have a home (their stale lines go to the fix row).
Checks: `check_links.py` shows only the base's 3 unresolved links. The comment budget and line-doc sizes pass. The gate stopped at its prerequisites here (the WASM client is not built), so CI's run is the one to read.
For the owner: four decisions now each have one page, so the next time one comes up there is a single place to look. Most of the other pages that disagree with a decision are just out of date. One fix row corrects them in place without changing any decision.
