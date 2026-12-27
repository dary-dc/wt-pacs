state: done
started: 2026-12-27 18:48 UTC
heartbeat: 2026-12-27 18:52 UTC
by: 7hWrPnz7
outputs: findings on claude/work-ledger 88f8026991; PR 1073 reviewed, not merged

## Plan
Decided by the brief: blind (this session wrote none of PR 1073), five of the 12 rows of `docs/app/README.md`
§Each choice and the runs under it, at `d210fbe6c2`, drawn by `random.Random(20261227).sample(range(1,13),5)`:
rows 2, 6, 10, 11, 12. For each, afresh: grep `docs/`, `docs/queue/`, `docs/phone-rows/` (the PR's tip and
`claude/work-ledger`) for every run of the same arm, newest first; check the figure, run id, date and
phone/emulator/theory cell against the newest source. Also: the corrections quote old words; nothing outside `docs/app`,
`docs/native`, `docs/lines/app.md` changed. Blocker: a row whose figure a newer run overtakes, or a wrong run/date/from.
Minor: wording. Ends "ready to merge: branch, commit" or fix rows. Not merged.

## Resume

2026-12-27 18:50 UTC: row 10 traced: B1 candidate, README says Tauri 'not run'/'read, not built' (lines 154, 376, 410) while its row 10 and viewer-in-tauri.md cite counted runs 51683813039, 51718621527. Next: rows 11, 12, findings.md
2026-12-27 18:50 UTC: rows 2 and 6 traced (2: figures match links-phone verdict.json; 6: §6 holds, its network figure's run unnamed, minor). Next: rows 10, 11, 12, then findings.md and done
2026-12-27 18:48 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/app-figures-superseded` at `d210fbe6c2` (draft PR 1073). Text only, nothing run. Findings: `docs/queue/APP-FIGURES-SUPERSEDED-REVIEW/findings.md`.
Five of the README's 12 choice rows were drawn by seed 20261227 (rows 2, 6, 10, 11, 12) and each traced again to its newest run. Row 2's S23 figures match `links-phone/verdict.json` exactly. Rows 6, 11 and 12 hold: §6 of 12-22 is the newest link-hop run on a phone, C before B rests on theory alone, and no iPhone device has run.
B1 (blocker): `docs/app/README.md` says Tauri was "not run" (line 154), "read and not run" (376) and "read, not built" (410). The PR's own row 10 rests on Tauri's counted runs 51683813039 (iOS, 12-24) and 51718621527 (Android, 12-25), behaviour only.
M1: `decision.md`, `routes-compared.md`, `routes-without-a-link.md` and `resources-by-route.md` still quote the emulator's 1.98 ×. Its 2026-12-25 recomputation gives 1.90 ×, and `decision.md` gives both. No choice moves on it.
m1 to m3: three cell wordings (row 6's runs not named; the scheme's place on Android; "none measured" on row 11).
Not ready to merge. APP-FIGURES-SUPERSEDED-FIX and its review are appended (not before 12-27 19:00). Nothing merged. The line doc is left to the fix row, because the branch is not this row's.
Fixtures: one S23 (Android 16, WebView 159), two rounds in the links sitting; one API 36 emulator; iOS simulators; behaviour only where so marked.
For the owner, in plain words: the corrected pages hold up on the five choices checked. One slip remains: the app page says in three places that the Tauri shell was never tried, while its new table, and an earlier test, show it was tried and behaved like the plain app. One older emulator number is also still quoted where its own later recount is lower. A short text fix is queued. No decision is asked of you.
