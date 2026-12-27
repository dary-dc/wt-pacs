state: done
started: 2026-12-27 18:58 UTC
heartbeat: 2026-12-27 20:43 UTC
by: 2TWJTkWY
outputs: claude/route-a-process-gone, 4003359539, PR 1077

## Resume

2026-12-27 20:32 UTC: Android rerun 52166268888 running; next: read it, results and verdict in the page
2026-12-27 20:22 UTC: run 52161237666's rows kept at af44e0d40 (iOS counted: every cause back, nothing re-sent, mutant blank); Android rerun 52166268888 ([android]) for the app cause and the shared arm; next: results in the page while it runs
2026-12-27 20:19 UTC: run 52161237666: iOS done (3 rounds, every cause back, nothing re-sent; mutant blank); Android shared arm still running; next: read Android, write results
2026-12-27 20:00 UTC: run 52161237666 at 67305c2da running (iOS causes, Android shared arm); next: read it
2026-12-27 19:40 UTC: first run 52158304644: fill and rest recovered on both, nothing re-sent; its rows at docs/app/evidence/route-a-process-gone/52158304644; fixes at 67305c2da (fill forced at the first picture, carrier .so built, iOS memory warning); run 52161237666 running; next: read it, then results and verdict
2026-12-27 19:26 UTC: run 52158304644 at 87830a3a2: both systems' causes running; next: read its artifacts
2026-12-27 19:16 UTC: run 52157067752 failed at the drivers' start (ROOT unset), cancelled; fixed at 87830a3a2, a new run on that push; next: read it
2026-12-27 19:07 UTC: protocol pushed at 7bab70623 (docs/app/evidence/route-a-process-gone.md §1-6); waiting on run 52157067752; next: its artifacts into docs/app/evidence/route-a-process-gone/, results, verdict
2026-12-27 19:06 UTC: drivers, reader, workflow pushed at 8cbb92543; CI run 52157067752 (route-a-process-gone) running; next: read its artifacts (gh api runs/52157067752), fix and rerun if needed, then docs/app/evidence/route-a-process-gone.md
2026-12-27 19:03 UTC: shells' recovery pushed at 3264ced82 (Android new web view, iOS reload, slice asked back, recover=none mutant); next: android/gone.sh, ios/gone.sh, gone_read.py, workflow route-a-process-gone.yml
2026-12-27 18:59 UTC: claimed; branch claude/route-a-process-gone at 90916d34f (from claude/app-docs-gather); next: read the shells, drive.js, run.sh, write the recovery and a workflow
2026-12-27 18:58 UTC: claimed. Next: the brief.

## Result

Done 12-27: both lab shells recover from the page's process ending; `docs/app/evidence/route-a-process-gone.md` on `claude/route-a-process-gone` `4003359539`, draft PR 1077 into `claude/app-docs-gather`.
Built: Android's `onRenderProcessGone` closes the dead page's app session, destroys the view and opens a new one; iOS reloads in `webViewWebContentProcessDidTerminate`; the shell keeps the last painted slice in a file and asks it back; `recover=none` is the mutant. Drivers `lab/viewer-shell/{android,ios}/gone.sh`, reader `gone_read.py`, workflow `route-a-process-gone`.
Measured (behaviour; iOS 26.2 simulator run 52161237666, its iOS rows replaced by 52175369409 (ROUTE-A-PROCESS-GONE-FIX), API 36 emulator with WebView 133 `ws` and 162 `shared` run 52166268888; 56-frame `dbts_a1`): 27 of 27 forced deaths (crash in the fill, kill at rest, the app killed and reopened) back on the same series and slice [corrected 12-27: 25 on the stored slice; in run 52161237666 no iOS kill was in a fill, and in the rerun two iOS fill crashes before a slice was stored opened as a first visit]; a low-memory signal ended nothing; the relay re-sent none of what the cache had written, and 4 to 26 of 56 frames the dead Android page held unwritten [on iOS every frame the dead page had taken, 31, 33, 18 of 56]; the shared link's Rust session closed and freed at each death, but one 16 MiB ring per page life is never freed. Mutant: Android app ended ("crash wasn't handled by all associated webviews"), iOS view blank.
Fixture limits: every death forced (no jetsam, no low-memory killer); the iOS scheme link not run; the slice kept by the shell, not the page. Run 52158304644 was the tools' check (host `memory_pressure` left the simulator not booted).
Gate: `--quick --no-browser` stops at its prerequisites (WASM client unbuilt); link check, comment budget, line-doc size pass; CI's gate not read (the PR is into `claude/app-docs-gather`).
For the owner: when the phone ends the part of the app that holds our page, both apps now reopen it on the same picture; without this Android closed the app and iOS showed black. Saved pictures are not downloaded again, only the few not yet saved. Owed: how often a real phone does it, and a small fix so Android's shared-memory link frees its memory per lost page.
