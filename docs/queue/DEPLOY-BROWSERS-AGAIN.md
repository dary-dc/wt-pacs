state: started
started: 2026-12-28 01:13 UTC
heartbeat: 2026-12-28 02:22 UTC
by: snt5TsBd
outputs: claude/deploy-browsers-again b2ada4998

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
