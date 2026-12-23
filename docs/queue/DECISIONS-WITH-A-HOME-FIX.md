state: done
started: 2026-12-23 17:01 UTC
heartbeat: 2026-12-23 17:06 UTC
by: 3uTKs1cn
outputs: claude/decisions-with-a-home df7d1c632, PR 756 (draft, updated); ledger e965d2109

## Resume

2026-12-23 17:06 UTC: ledger e965d2109 (coordination rows 2,4,27; m6); next: scratch merge onto release-v0, doc steps, PR 756 body, result
2026-12-23 17:05 UTC: line docs at df7d1c632 (rows 5,6,24; m5); next: coordination rows 2,4,27 and m6 on the ledger worktree /tmp/wt-ledger, then scratch merge + gate doc steps, PR 756 body
2026-12-23 17:04 UTC: rows 3,4,5(next-round),6,7,8,9,14,17,18,20,22,23 + m1,m2 at e8229e5db; next: line docs (client, transport, release; each at its 12 288-byte limit) for rows 5,6,24,27, then coordination rows 2,4,27 on the ledger
2026-12-23 17:01 UTC: B1, B2 fixed at 8ec8262f2; next: table rows 2-9,14,17,18,20,22-24,27 in order
2026-12-23 17:01 UTC: claimed; next: B1, B2 then the (c) lines on claude/decisions-with-a-home
2026-12-23 17:01 UTC: claimed. Next: the brief.

## Result

Done, documents only. `claude/decisions-with-a-home` `df7d1c632` (from `a1b8c294f`), PR 756 updated, not merged; ledger `e965d2109`.
Review first: B1, the on-demand ADR now names `?preset=on-demand`. B2, `defaults.md`:167 and :212 corrected in place from "aliases" to refused (the owner 12-15, `presets.js` `RETIRED`). m1, m2, m5 and m6 fixed too. m3 and m4 are recorded below and in the PR.
Each (c) line of rows 2–9, 14, 17, 18, 20, 22–24 and 27 was re-read at its line and corrected in place: dated, with the old wording or a marker, and a pointer to its home. Five ADR index statuses now match their ADRs: telemetry, exactness, pcs-transfer, study-index, serving-by-uid. The resolution-fitting and window-depth ADRs are marked too.
Row 24 was checked against the tree first. The product's frame clock (`client/view/clock.js`) is kept. PR 411 removed only the lab arms (`lab/frame-clock/arms.js` is gone), so "removed" in the line docs now says that.
Next round's Cell 3 (page view against the worker) is marked not run, kept as written. Coordination §12-18, §Decisions this week and §11-04 now point to the reversal or correction and the home.
Checked on a scratch merge onto `claude/release-v0` `f893d7743` with no conflict. `check_links.py`: 3 unresolved, all the base's. Comment budget ok. Line docs at most 12 279 bytes (two repeated claims became pointers). Gate not run: docs only, and no CI runs on this branch.
In plain words: pages that said the opposite of a decision you already made now say what you decided, and point at where it is kept. Each change shows the date and what the page used to say, and nothing is deleted.
For the owner, nothing settled in what was read:
(1) next-round.md Cell 2 names the page view and `cubic-restart`: which view and controller to re-register.
(2) PR 740 §1 R13 cites the reversed 12-18 report wording, and its pointer back to `two-programs.md` (m3) is owed. No row owns `claude/deploy-from-zero`.
(3) Whether the 11-11 rule (recover from history, no tag) closes the archive policy in `release.md` §Waits.
(4) Whether the resolution-fitting ADR's outside block still holds.
(5) Closing PRs 411 and 473, whose work is in the release.
