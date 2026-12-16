state: done
started: 
heartbeat: 2026-12-16T03:07Z
by: 35BzDMSn
outputs: claude/line-docs-coord 0da4bc3e4, draft PR 538 into claude/work-ledger (not merged); the map,
  docs/queue/LINE-DOCS-COORD/map.md on that branch
## Resume
Done. Nothing left for this row; LINE-DOCS-COORD-REVIEW reads PR 538 and the map.
## Result
* docs/lines/coordination.md in N4's order (Plan, Goal, Queue files, Resume 2026-12-15, PRs, Owed runs, Waits for the
  owner, Decisions this week, How the coordinator works, Decisions (the owner's), Pointers). 87 088 bytes at c342e4188
  -> 24 225 at 0da4bc3e4 (*measured*, wc -c). Map 14 911 bytes.
* Kept whole as the brief says: §Queue files (due.py's parse unchanged, 5 list items both), §How the coordinator works,
  the newest §Resume; the owner's standing §Decisions kept too. Older §Resume sections and the 11-09 sections left, mapped.
* §Decisions this week kept (rows still append to it): five lines whose branch is outside the release kept; the merged
  lines and six "proposed, not merged" lines whose branch is now in claude/release-v0 left, mapped.
* Checked: every PR number in the removed text by gh api; open heads against claude/release-v0 (merge-base
  --is-ancestor); every named row's status file. Open and carried: PRs 255, 303, 378, 399, 404, 502, 506, 508, 522 (outside
  the release), 473, 495-501 (open, carried), 509; API-V0-CANDIDATES and QUEUE-LEAN blocked, FRAME-RING-FIX held; owed:
  VIEWER-FLOW's timed open, PAINT-EDGE-ROW's GPU run, T1/T6/T7/T8/T11's host runs, the 12-09 phone tools' move.
* Limits (the fixtures): one commit, c342e4188; states as of 2026-12-16 about 03:20 UTC; open items read by name and
  keyword, not every clause; the 11-09 to 11-15 owner items (inventory, PR-body lines, archive policy) carried unverified
  beyond their PRs' states; E's pause not checked; gate not run (docs only; check_links shows no new kind of miss).
* For the owner, in plain words: the coordination file every coordinating session reads had grown to 87 KB, mostly old
  "where things stand" notes from 11-30 to 12-14. It is now 24 KB: the queue list the workers read, the newest note
  (12-15), the coordinator's standing rules, and three short lists of what is still open: draft pull requests (with
  whether the release already carries each), runs still owed, and questions waiting for you. Nothing was deleted from the
  record; the old text is in git and the map says, for each removed paragraph, what finished it or where its open part
  went. It is still above the 12 KB target because the queue list, the newest note and the rules (about 13 KB together, *measured*) were kept whole on purpose.
* Owner decisions: none new. The merge is LINE-DOCS-COORD-REVIEW's, with no blocker.
