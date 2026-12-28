state: done
started: 2026-12-28 01:13 UTC
heartbeat: 2026-12-28 02:23 UTC
by: snt5TsBd
outputs: claude/deploy-browsers-again abe18f7f8 (workflow at b2ada4998), no PR; docs/queue/DEPLOY-BROWSERS-AGAIN/page.md

## Resume

2026-12-28 02:22 UTC: 2026-12-28 02:22 UTC: run 52205305056 iOS: every step 4/4 on the candidate, 12 of 12 reports kept; run 1's misses coincide with TCP connections left without a request until the 10 s handshake deadline (simulator frozen, theory), code for reports unchanged since 1a5f52324. Next: run 2's desktop and Android, then Results
2026-12-28 02:12 UTC: 2026-12-28 02:12 UTC: waiting on run 52205305056 (b2ada4998), Apple jobs. Next: its iOS reports (artifact apple-ios, out/candidate/reports), then Results or a fix row
2026-12-28 01:52 UTC: 2026-12-28 01:52 UTC: run 52200881926 all rows on the ledger; one candidate-only miss: iOS 26.5 round 1 kept no report 20 s after a yes (beacons 2), and 4 of 8 beacons kept on iOS where 1a5f52324 kept 8 of 8. Run 52205305056 (b2ada4998, reports uploaded) to read it. Next: its iOS reports' times, then Results or a fix row
2026-12-28 01:47 UTC: 2026-12-28 01:47 UTC: desktop rows on the ledger: as DEPLOY-BROWSERS (Chrome, Firefox every step both; Safari's own check loses WebGL2 both). Next: the iOS job of run 52200881926, then Results
2026-12-28 01:37 UTC: 2026-12-28 01:37 UTC: Android rows on the ledger: the same units fail as DEPLOY-BROWSERS's 52015475687 (after a commit switch, both commits), banners right. Next: the apple jobs of run 52200881926, then Results
2026-12-28 01:26 UTC: 2026-12-28 01:26 UTC: Linux rows of run 52200881926 on the ledger: same on both commits (WebKit: no WebGL2; banners bbr-bound and bbr). Next: apple and android jobs of that run, rows, Results
2026-12-28 01:26 UTC: 2026-12-28 01:26 UTC: run 52200881926 at 1f816cf7d: Linux both arms fail only at the WebKit step (as DEPLOY-BROWSERS: no WebGL2 there); apple and android running. Next: wait (gh api repos/dary-dc/wt-pacs/actions/runs/52200881926/jobs), artifacts into rows/, Results
2026-12-28 01:15 UTC: 2026-12-28 01:35 UTC: page pushed (ledger 4d3e75697); harness at claude/deploy-browsers-again 1f816cf7d pushed. Next: the deploy-browsers run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/deploy-browsers-again), its artifacts into docs/queue/DEPLOY-BROWSERS-AGAIN/rows/, banners, Results
2026-12-28 01:13 UTC: claimed. Next: the brief.

## Result

No new fault: on every engine reached, nothing a reader does fails at `8f4e57e66` (started with `--congestion bbr-bound`) that passes on `f893d7743`; no fix row (`docs/queue/DEPLOY-BROWSERS-AGAIN/page.md`, protocol pushed at `4d3e75697` before the first run).
Counted run 52200881926 (`claude/deploy-browsers-again` `1f816cf7d`, page and server identical to `8f4e57e66`); run 52205305056 (`b2ada4998`, adds the kept reports' upload) to read one miss. Rows in `docs/queue/DEPLOY-BROWSERS-AGAIN/rows/`.
Banners: the candidate `congestion=bbr-bound` in every log (macOS, Linux, Android 4 of 4 candidate units); `f893d7743` `congestion=bbr` as deployed.
Chrome 159 and Firefox 162 on macOS: every step 2/2 each commit, both runs. Safari 27.2: every reader step; its own check loses WebGL2 on both commits. Linux checks: the same on both but `f893d7743`'s client naming.
A page left and come back to (hide, list and back, the hide after a yes) passes on the candidate in Chrome, Firefox, macOS Safari, iOS Safari and Android Chrome (but right after a commit switch).
One candidate-only miss, run 1, iOS 26.5: no report kept 20 s after a yes and a hide. Run 2 kept 12 of 12 reports; run 1's log shows six TCP connections left without a request until the 10 s handshake deadline in those minutes, none in run 2; the report code is unchanged since `1a5f52324`, which kept 8 of 8. Theory: the simulated app switch froze Safari. Not new: no fix row.
Old, met at this update (both commits): visits right after a switch of commit on one Android origin fail, 3 of 4 (run 1), 1 of 4 (run 2): mixed builds from the HTTP cache (stale-client-code.md).
Limits: CI runners, simulators, an emulator; no GPU, no phone, no time read; Safari before 26.4 only as Linux WebKit; the controller not exercised under loss.
Outputs: `lab/deploy-browsers/` (with `compose.flags.yml`) and `deploy-browsers.yml` on `claude/deploy-browsers-again`; no PR (the brief names none); the gate not run here (lab and workflow only; the container lacks wasm-pack).
For the owner, in plain words: the version to deploy, with the new congestion setting, behaves like the deployed one or better in Chrome, Firefox and Safari on a Mac, Safari on simulated iPhones and Chrome on a simulated Android phone; pictures are exact and leaving a page and coming back works. One simulated iPhone run lost a visit report sent just as the app was switched away; a second run lost none, and that code has not changed. The known risk stays: a recent visitor may see a broken page for a while, as their browser keeps old code.
