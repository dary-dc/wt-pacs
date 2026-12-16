state: done
started: 2026-12-16 03:12 UTC
heartbeat: 2026-12-16 03:16 UTC
by: pfoqL3AU
outputs: findings here; blocker fix on claude/line-docs-release-review 5779699b6 (from claude/line-docs-release dbebca1af,
  PR 539; no PR, not merged: two blockers); map.md corrected in place (l.35, l.68)
## Resume
Done. Nothing left. The fix branch waits for a fix review, or for the owner or the coordinator to take it into PR 539.
## Result
* Blind, old 71550b59b (= release-v0's tip, unchanged since) against dbebca1af; three readers (release; transport;
  codecs+plan), each blocker re-checked here by gh api and git merge-base. *Measured:* every old top-level entry kept
  or mapped (but plan.md l.76-79, the S/M/L preamble, not open); every branch and commit called done an ancestor of
  71550b59b but two in codecs (m3); every PR called merged or closed so; 47 review rows called done are done; the
  T1-T11 table verbatim in docs/transport/design.md but three relative links retargeted; check_links 0 unresolved.
* **B1 (blocker):** plan.md old l.121 (U4) names #260-#267; PR 265 (claude/core-exp2, not in the release) is an open
  draft, in no line doc after; the map said "19 still open", it is 20. Fixed: a §PRs row.
* **B2 (blocker):** release.md old l.226-227 lists 404, 405, 406, 408, 409 as skipped; the map named none. 405 and
  408 are in codecs.md; 404 (agents-docs), 406 (delivery), 409 (phone-run), open drafts outside the release, were in
  no line doc. Fixed: a §PRs row. With them, PRs 498, 499, 501 (open, branches in the release) beside #500 (m1).
* Minor, not fixed: m2 release.md Pointers dropped claude/repo-inventory's inventory (survives in plan.md l.54); m3
  codecs map calls htj2k-a1 4189ef47 and reviews-2026-11-28 67e5e5671 done, neither in the release (PRs 408, 405 kept
  open, nothing lost); m4 §One view verbatim but stale (TELEMETRY-ONE-STEP-REBASE done; host-first-run-fix,
  host-t7-publish, host-exact-4434 in the release), left to pending item 9; m5 transport map: net-check's later
  commits are not all ask:, two §Decided lines live only in ARCHITECTURE.md, 491/492/494 closed 12-16 not 12-15, the
  moved T6 row points at a removed §In flight heading; m6 plan.md O8, O9 dropped as superseded, unchecked (said so);
  m7 release.md Open 8's "codecs, metadata, viewer into work state" not mapped, overtaken by these rows. Fixed: codecs
  l.139's phone round pointed at client.md §Owed runs, where it now is.
* Limits (the fixtures): one commit; PR states by gh api 2026-12-16 03:10-03:20 UTC; open items read by PR number,
  name and keyword, not every clause; branches named without a PR not checked; gate.sh --quick --no-browser on the
  trial merge stops at its prerequisites (WASM client unbuilt) and was not needed, nothing merged; docs only.
* For the owner, in plain words: the four shortened line files keep nearly everything still open, but four open draft
  pull requests had dropped out of every file: 265 (an old core experiment) and 404, 406, 409 (agent docs, a delivery
  rig and the phone runner, never merged). They still need your merge-or-close call, so a fix puts them back. Because
  of them PR 539 was not merged; the fix sits on its own branch for a quick re-check. Owner decisions: none new.
