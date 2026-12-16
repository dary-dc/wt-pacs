state: done
started: 2026-12-16T02:58Z
heartbeat: 2026-12-16T03:01Z
by: W6rGXyUj
outputs: claude/line-docs-proposals 11956dbc1, draft PR 537 into claude/release-v0 (not merged); the map,
  docs/queue/LINE-DOCS-PROPOSALS/map.md on this branch
## Resume
Done. Nothing left for this row; LINE-DOCS-PROPOSALS-REVIEW reads PR 537 and the map.
## Result
* docs/lines/proposals.md in N4's order (Plan, Goal, One view, In flight, PRs, Owed runs, Waits, Pointers); every
  section left to git at 71550b59b, no archive. 142 397 bytes at 71550b59b -> 4 150 at 11956dbc1 (*measured*, wc -c).
* The map: one line per removed section (32), each "done at <PR or row>" with its evidence file, or "moved to" the
  new file; every open item of §Consolidated and §The next wave named with where it stands.
* Checked: PRs 324, 358, 366, 368, 370, 375-378, 383 by gh api; the next wave's rows and the 11-13 follow-ups by their
  status files and queue lines; heads of the six open PRs not ancestors of release-v0. check_links 0 unresolved.
* Kept: PRs 375-378 (368, 370 are in client.md), P6's rule (3) and BBR's first flight (open in evidence, never
  queued), TILES-STEP (held). docs/lines/README.md's sentence on the file updated.
* Limits (the fixtures): the file at one commit, 71550b59b; open items read by name and keyword, not every clause of
  1 522 lines; whether 375-378's content is in release-v0 by another route not checked (kept open); gate.sh --quick
  --no-browser stops at its prerequisites here (WASM client unbuilt); docs only, nothing timed.
* For the owner, in plain words: proposals.md was the largest file agents are told to read, 142 KB, the full write-up
  of the demo path's proposals from mid-November. All of it had already been copied into the client's evidence pages,
  or decided since. The file is now 4 KB: a table saying where each proposal's result lives, the four draft PRs from
  that time still open (375-378), and two small questions never queued. Nothing is deleted from the record: the old
  text is at 71550b59b, and the lab scripts that cite its sections still resolve there.
* Owner decisions: none new; closing 375-378 after the next phone round, and merging PR 537 after its review, are yours.
