state: done
started: 2026-12-16T03:01Z
heartbeat: 2026-12-16T03:11Z
by: uxStBPYf
outputs: claude/line-docs-release e1d7cfb16 (from claude/release-v0 71550b59b), draft PR 539 into claude/release-v0 (not
  merged); the map, docs/queue/LINE-DOCS-RELEASE/map.md on this branch
## Resume
Done. Nothing left for this row; LINE-DOCS-RELEASE-REVIEW reads PR 539 and the map.
## Result
* Four line docs in N4's order (Plan, Goal, One view, In flight, PRs, Owed runs, Waits, Pointers), finished entries left
  to git, no archive. *Measured*, wc -c, 71550b59b -> e1d7cfb16: release.md 65 265 -> 11 600; plan.md 29 225 -> 3 376;
  transport.md 28 296 -> 9 409; codecs.md 23 922 -> 12 180 (all under 12 288).
* The map: one line per removed entry, "done at <commit or PR>" or "moved to <place>". Transport's T1-T11 table moved
  verbatim to docs/transport/design.md §The questions by number; release's owner decisions of 10-03 to 11-11 kept in §Goal.
* Checked: 201 PR numbers read by gh api, the 38 open each in a new file or client.md; branches called done are ancestors
  of 71550b59b; review rows called done are done here; check_links 0 unresolved. Corrected while moving: T5 raced
  12-06; PR 494 closed, its branch in the release; ranked streams merged (6bb646a06); PRs 411, 412, 424, 351, 355, 363,
  500 still open though their branches are in the release.
* Limits (the fixtures): one commit; PR states as of about 03:10-03:45 UTC; open items read by name and keyword, not every
  clause; transport rows after 12-09 not added; plan.md's O-questions but O6, O7, O12, O14 read as superseded, not checked
  one by one; §V0's refresh left to the release's pending item 9; gate.sh --quick --no-browser stops at its
  prerequisites here (WASM client unbuilt); docs only, nothing timed.
* For the owner, in plain words: four of the line files every agent reads before it starts had grown to 147 KB, mostly
  diaries of work long merged. They now hold 37 KB: what is still open, the pull requests waiting for your word, the
  runs still owed and your pending decisions. Nothing was deleted from the record: the old text is in git at 71550b59b,
  and the map says for each removed entry which commit finished it or where its open part now sits. Seven pull
  requests whose work is already in the release are still open on GitHub; they are now listed so you can close them.
* Owner decisions: none new. Merging PR 539 is the owner's, after its review.
