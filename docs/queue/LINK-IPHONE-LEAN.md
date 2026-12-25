state: done
started: 2026-12-25 16:43 UTC
heartbeat: 2026-12-25 21:03 UTC
by: ThrpEpmk
outputs: claude/link-iphone-lean 32e74ddc6, PR 923

## Resume

2026-12-25 21:01 UTC: Results and verdict pushed at 100f05378. Next: the fix row and its review on the queue file, the scratch merge onto claude/app-docs-gather for the line-doc size, the draft PR, ledger done
2026-12-25 21:00 UTC: Counted run 51834414809 read, rows pushed in lab/viewer-shell/channels/runs/51834414809. Next: results and verdict (L2) in the page, the plain-prose part, a fix row for the viewer's main-thread holds while scrolling, PR
2026-12-25 20:58 UTC: Counted run 51834414809 at d16cf92cb running. Then: rows, results, verdict, PR
2026-12-25 20:39 UTC: Counted run 51834414809 at d16cf92cb running. Then: rows, results, verdict, PR
2026-12-25 20:19 UTC: Counted run 51834414809 at d16cf92cb running (its https and load rounds). Then: rows, results, verdict, PR
2026-12-25 20:00 UTC: Counted run 51834414809 at d16cf92cb running (three channels visits). Then: rows, results, verdict, PR
2026-12-25 19:40 UTC: Counted run 51834414809 at d16cf92cb running. Then: rows, results, verdict, PR
2026-12-25 19:21 UTC: Counted run 51834414809 at d16cf92cb running. Then: rows, results, verdict, PR
2026-12-25 19:11 UTC: Counted run 51834414809 at d16cf92cb (protocol at 5e6cabfa5) running, ~70 min. Then: download artifact link-iphone-lean, rows to lab/viewer-shell/channels/runs/51834414809/, read.py + lean_read.py, results and verdict in docs/app/evidence/leanest-link-on-the-iphone.md, line doc docs/lines/app.md, draft PR into claude/app-docs-gather, fix row if a defect
2026-12-25 19:07 UTC: Setup run 3 (51826799976 at 43b065f21) still running. Next: read it; then the counted run
2026-12-25 18:47 UTC: Setup run 3 (51826799976 at 43b065f21) still running (three runtimes). Next: read it; then the counted run
2026-12-25 18:28 UTC: Setup run 3 (51826799976 at 43b065f21) running. Next: read it; then the counted run (a lab/ commit without [setup])
2026-12-25 18:08 UTC: Setup run 3 at 43b065f21 running (no channels visit: wt with --max-sessions, https, load on every iOS 26 runtime); protocol amended at b6ecf9e51. Next: read it; then the counted run (a lab/ commit without [setup]); then results, line doc, PR into claude/app-docs-gather
2026-12-25 17:56 UTC: Setup run 2 (51822977135 at 919d16cbc) in its ios job; protocol amended at a507aea68. Next: read it, then the counted run (a lab/ commit without [setup])
2026-12-25 17:37 UTC: Setup run 1 (51817641620) read: rows in lab/viewer-shell/channels/runs/setup-17f9926fb; all lean arms exact but shared-worker (no answer); no service worker API; https probe refused; WebTransport defined in the worker on iOS 26.5. Setup run 2 (51822977135 at 919d16cbc) adds the wt visit. Next: read it, amend the protocol (dated) for the wt visit, push the counted run without [setup]
2026-12-25 17:26 UTC: Setup run 51817641620 still in its visits (two channels visits of ~10 min each, then https and load). Next: read its artifact, fix, push the counted run
2026-12-25 17:06 UTC: Setup run 51817641620 at 17f9926fb in its visits step (builds passed on macos-26). Protocol at ff71f3559. Gate not runnable here (no wasm-pack); type-check and the lab tests pass. Next: read its artifact, fix, push the counted run
2026-12-25 16:56 UTC: Protocol page pushed at ff71f3559 (docs/app/evidence/leanest-link-on-the-iphone.md). Setup run 51817641620 at 17f9926fb running; run 51817873194 (no [setup], before the page) cancelled. Next: read the setup run's artifact link-iphone-lean, fix, then push the counted run (a lab/ commit without [setup]) and cite its commit
2026-12-25 16:53 UTC: Setup run pushed at 17f9926fb (workflow link-iphone-lean.yml on macos-26: lean channels arms, https visit, load visit). WebKit source read at d8e21fca1 (didReceive hops to the app's main run loop; every worker's load runs on a document's main thread). Next: protocol page docs/app/evidence/leanest-link-on-the-iphone.md pushed before the counted run; read the setup run: gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/link-iphone-lean
2026-12-25 16:44 UTC: Branch claude/link-iphone-lean at 362145138 (app-docs-gather + app-trial-no-socket merged, client conflicts resolved, race left out). Next: contract on the app links, then read port-to-worker.md, ways-into-an-app.md, the iOS shell; write the protocol page docs/app/evidence/link-on-the-iphone.md before any counted run; the CI job .github/workflows/link-iphone-lean.yml
2026-12-25 16:43 UTC: claimed. Next: the brief.

## Result

Done. Branch claude/link-iphone-lean at 32e74ddc6, draft PR 923 into claude/app-docs-gather; page docs/app/evidence/leanest-link-on-the-iphone.md.
Source (WebKit d8e21fca1, theory): didReceive from any thread runs on the app's main run loop; every worker's load (dedicated, nested, shared, service), its WebSocket and its WebTransport reach the worker through the web process's main thread.
Counted run 51834414809 at d16cf92cb (protocol ff71f3559, amended before it), iOS 26.2/26.4/26.5 simulators, behaviour only: six arms exact and in order (4 800 a runtime); every one held by the page's main thread, +18.6 to +40.2 ms p50; shared worker does not start on the app's scheme, no service worker API; an https page (isolated or not) cannot reach the scheme; our worker's own WebTransport held too (+72, +80 ms at the gesture, 26.4/26.5).
Verdict L2: no way skips the page's main thread on iOS; the scheme leads, one didReceive a frame (64 KiB pieces stall on 26.4/26.5), one response a frame quickest at idle.
Our viewer while scrolling held its main thread 0.71-0.99 of the time, up to 476 ms (mean wait 13-39 ms, derived): fix row VIEWER-SCROLL-HOLD-FIX and its review appended.
Not done: iOS 27 (no runtime), the file read (the sharing reading's), WebTransport to an in-app listener. Gate not runnable in the container (no wasm-pack); CI's gate did not run (PR not into the release); type-check, comment budget, lab tests, line-doc size passed.
Owner: none asked by this row.
