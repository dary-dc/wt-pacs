state: done
started: 2026-12-25 19:56 UTC
heartbeat: 2026-12-25 20:02 UTC
by: dBGd7JGo
outputs: docs/queue/UNDER-PAGE-WHOLE-REVIEW/findings.md at 2facebf6d; reviewed claude/under-page-whole e26cc3de0, PR 906, not merged

## Plan
Decided: a blind review of claude/under-page-whole (PR 906, e26cc3de0) against its brief and docs/native/evidence/under-page-whole.md; not merged.
1. Protocol: the page's first commit (6a2a73422) precedes the counted run CI 51821556002 at de4753718; the protocol unchanged after it.
2. Rows: the committed rows/verdicts are what the page says; recompute each quoted count (messages, bytes, frames decoded, 23 of 24, 30.0 s) from them.
3. Every control of the release's viewer (claude/release-v0 851d5130c, client/) listed and checked against the page's table.
4. Code: whole.rs, view.js, wasm-glue.js, the carriers; mutants as the page states; rerun what this container can (page-check.mjs, cargo test of lab/app-painter); CI's run read via gh api.
5. Nothing outside the brief changed; the simpler form looked for; claims inside fixtures (emulator/simulator, behaviour only).
Ends: findings (B blockers append a fix row + review), else "done, not merged" with branch and commit.

## Resume

2026-12-25 20:00 UTC: 2026-12-25 20:25 UTC: read the page, rows (recomputed: table, totals, 30 s gap, iOS fail), CI 51821556002 jobs, whole.rs, view.js, drive.js, release viewer controls at 851d5130c; page-check.mjs reran green here; cargo of lab/app-painter cannot build here (needs ingest libdecode.so). Next: mutant redo (drop/opaque in verdict from rows), findings file docs/queue/UNDER-PAGE-WHOLE-REVIEW/findings.md, done.
2026-12-25 19:56 UTC: claimed. Next: the brief.

## Result

Done, no blocker; not merged (the brief). Reviewed claude/under-page-whole e26cc3de0 (draft PR 906), blind.
Protocol pushed before the counted run (6a2a73422, b5dbbfdf3 before CI 51821556002 at de4753718); §Protocol unchanged after it.
Rows recomputed: the gesture table, on demand, iOS cine, the iOS scroll failure, loads and refusals, the change's 30.0 s gap and redial all as the page says. verdict.py over the committed rows reproduces all 27 states; its two kill checks mutated, each mutant then survives on all three runtimes. page-check.mjs rerun green here; lab/app-painter's cargo build cannot run here (needs ingest's libdecode.so), CI read instead.
Every control of the release's viewer listed: five absent from the page's table (a tap on the picture brings the bar, the credit link, ?delivery=, a dialling link's fields, ?preset= as a row): m3; the full-screen row unlabelled theory, likely not carried (m4).
M1: an ask in flight at a session's end (lossless, on demand) is not asked again until another ask, and one ask on a dead session ends the app's view: carried into UNDER-PAGE-WHOLE-FIX's brief and its review's (2facebf6d).
m1 "23 of 24 trial visits" is 11 of 12 (23 of 24 marks); m2 the visit's totals mix two marks; m5 the cine check looser than the protocol, unused.
Line doc docs/lines/native.md not touched: it is on the reviewed branch, not this row's; its "Owed: its blind review" is for the coordinator.
Findings: docs/queue/UNDER-PAGE-WHOLE-REVIEW/findings.md.
For the owner: the work holds. The app ran the release's viewer with every button working and no picture crossing to the page, and the numbers in the write-up match the raw records. One weakness found in the app's code: if a connection dies while the lossless picture is on its way, the app never asks again; the running fix row now has to cover it.
