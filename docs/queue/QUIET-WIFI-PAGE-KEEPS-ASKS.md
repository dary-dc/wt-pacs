state: done
started: 2026-12-26 08:03 UTC
heartbeat: 2026-12-26 09:54 UTC
by: mJmBeJp9
outputs: claude/quiet-wifi-page-keeps-asks, c63ecd139, PR 979

## Resume

2026-12-26 09:53 UTC: 7ff974dd8: counted rows committed; fix 0 of 25 failed, release 16 of 26. Next: results section, design.md line, PR body, gate pieces, done.
2026-12-26 09:41 UTC: counted run 51922837107 still running. Next: its artifact, results, PR 979 body.
2026-12-26 09:11 UTC: counted run 51922837107 still running (The tries). Next: its artifact, results, PR 979 body.
2026-12-26 08:56 UTC: line doc updated; counted run 51922837107 still in The tries. Next: its artifact, results.
2026-12-26 08:38 UTC: draft PR 979 into claude/release-v0 opened; counted run 51922837107 running. Next: when it ends, fetch its artifact, commit rows, write results, design.md, line doc, update PR body.
2026-12-26 08:38 UTC: counted run 51922837107 at 9416ca18a (protocol at 85aae7fb3; dry 51920366687: fix 0 of 4 failed, release 3 of 4). Native fix row QUIET-WIFI-NATIVE-KEEPS-ASKS appended (98c55d105). Next: wait on the run (gh api repos/dary-dc/wt-pacs/actions/runs/51922837107), fetch the artifact, commit rows under docs/client/evidence/raw/a-frame-lost-in-an-outage/owed-past-redials-51922837107/, write results, design.md line, line doc, draft PR into claude/release-v0.
2026-12-26 08:17 UTC: dry run 51920366687 running (owed-past-redials.yml at 85aae7fb3); ARCHITECTURE updated at HEAD. Next: read the dry run, then mode counted, push, wait with gh api on the run; meanwhile append the native redial.rs fix row.
2026-12-26 08:14 UTC: 85aae7fb3: protocol pre-registered (a-frame-lost-in-an-outage.md §Owed past the re-dials), workflow owed-past-redials.yml in dry mode. Next: read the dry run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/quiet-wifi-page-keeps-asks), then set lab/owed-past-redials/mode.json counted and push.
2026-12-26 08:11 UTC: a03a81a93 on claude/quiet-wifi-page-keeps-asks: downloader keeps owed asks (option 2, no tries bound while owed, redialMs spacing until a frame), tests mutated. Next: docs (ARCHITECTURE §Re-dial and re-issue, evidence page pre-registered), then the page arm silent rerun workflow from lab/reconnect-by-case on this branch.
2026-12-26 08:03 UTC: claimed. Next: the brief.

## Result

Done. `claude/quiet-wifi-page-keeps-asks` at `c63ecd139` has draft PR 979 into `claude/release-v0`. In `downloader.js` `resume`, frames owed are now dialled for until they come and are never failed by the re-dials. Dials start `redialMs` apart until a frame arrives. `tries` now bounds only a first dial and an idle re-dial. The failure path and `redials` are removed (option 2; option 1 had nothing to wake a fill at a silent Wi-Fi).
Tests: dials failing for 15× `redialMs` with an ask and a fill owed, all arrive. It fails with the failure path restored. Two spacing tests each fail on their own mutant.
Rerun (measured): run 51922837107 at `9416ca18a`, protocol pre-registered at `85aae7fb3`, `silent` kind, page arm, release against fix, interleaved, 15 rounds. With the fix 0 of 25 tries failed; with the release 16 of 26 (10 of 13 fills, 6 of 13 reads). 10 of 60 tries void. Fix waits 17.5–23.3 s at a 20 s drop. Section: `docs/client/evidence/a-frame-lost-in-an-outage.md` §Owed past the re-dials.
Fixtures: Android 16 emulator, WebView 162, one GitHub runner, the lab's page, 60 × 607 232 B at 20 Mbit/s. Behaviour only, no phone time; host CPU not read.
By reading, `client/native/src/redial.rs` (`claude/reconnect-move-by-case`) fails its asks the same way (`GaveUp` at `TRIES`). It is not in this base, so QUIET-WIFI-NATIVE-KEEPS-ASKS and its review are appended.
Gate: `scripts/gate.sh` stops at its prerequisites here (no WASM client, no wasm-pack); log in `docs/queue/QUIET-WIFI-PAGE-KEEPS-ASKS/gate.log`. Every client node test, the comment budget and the link check pass (3 links unresolved, all outside this change). CI did not run on the PR.
For the owner, in plain words: at a Wi-Fi that goes quiet while mobile data is up, the page used to give up after six tries and drop the images it was fetching. Now it keeps trying until a network works, and it lost nothing in 25 tries. On a network that never returns, it waits and keeps trying until the reader leaves.
Owner decision (structural, proposed, not built): the viewer's 1 s re-want of a `lost` frame now serves only a command's own failed dial. Making that dial wait in the same way would remove the `lost` flag and the re-want entirely.
