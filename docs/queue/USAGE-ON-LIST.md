state: done
started: 2026-12-18 13:35 UTC
heartbeat: 2026-12-18 13:47 UTC
by: vP3vs6Rh
outputs: claude/usage-on-list, 736ea9977, PR 568

## Resume

2026-12-18 13:46 UTC: 736ea9977 pushed, draft PR 568 into claude/release-v0, line doc updated. Gate stops here at the WASM client prerequisite (not built: would install); reading CI on 736ea9977 next, then ledger.py done.
2026-12-18 13:43 UTC: 04c3453b5 pushed; files fetched equal (74 files, release vs branch, 3 rounds interleaved; raw in scratch). Next: gate --brief (running), raw rows to docs/queue/USAGE-ON-LIST/, line doc release.md, draft PR into claude/release-v0.
2026-12-18 13:43 UTC: 04c3453b5: series-check passes with the setting on the list; three mutants caught (no choosePreset; kept not chosen; a select in the viewer). Next: files-fetched comparison vs release-v0 (scratch script, worktree /tmp/claude-0/rel), line doc, gate --brief, draft PR.
2026-12-18 13:37 UTC: 3ffdf7035: setting moved to list.html/list.js, removed from viewer, unit test mutated. Next: move check.mjs dataUsage into series-check.mjs (list page), README, line doc, files-fetched comparison, gate --brief, draft PR.
2026-12-18 13:35 UTC: claimed. Next: the brief.

## Result

Done. The *Data usage* setting is on the series list beside its other options (option (a): `choosePreset` writes this browser's choice, `presetOf` reads it unchanged) and gone from the viewer (its select, styles, `dataUsageOn`). `?preset=` and its aliases still win; `client/README.md` says a host of one series has no list, so there it is `?preset=` alone; glossary updated.
Checked (*measured*, headless Chromium, local dev host, 5-frame grey HTJ2K series; nothing on a phone or a real link): `series-check.mjs` on a 360×740 phone context shows the four with their lines and nearby chosen; on demand chosen, a series opened from its link runs under it by its saved report; back at the list it is still chosen; `?preset=wider` wins; the viewer has no setting. Three mutants each fail it; `list.test.mjs` mutated too. The old check left `check.mjs --phones`.
Not slower, by files fetched: `/?series=grey-5`, three interleaved rounds, release-v0 `18c8bbb6f` and this branch both fetch 74 files; only `/` (−368 B) and `viewer.js` (−584 B) differ (`docs/queue/USAGE-ON-LIST/fetched.json`).
Gate: not run whole here: the container lacks the WASM client's build and making it would install a target and tools (`gate.log`); unit tests, comment budget and link check pass (link check's 3 unresolved are the base's). No CI runs on this branch (gate.yml runs on pushes to `claude/release-*`), so the review's merge push is the first full gate.
For the owner, plainly: you now pick how much data the viewer uses on the list page before opening a series; the viewer page no longer has the dropdown, and it loads exactly the same files as before.
