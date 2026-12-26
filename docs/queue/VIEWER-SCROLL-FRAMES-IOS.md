state: done
started: 2026-12-26 01:21 UTC
heartbeat: 2026-12-26 03:32 UTC
by: 8cVS6KDb
outputs: claude/viewer-scroll-frames-ios, 1b8a235f6, PR 957

## Resume

2026-12-26 03:21 UTC: counted run 51883261759 at 3535fcdcf in The visits since 02:31 (setup's one round took 40 min; expect ~04:30). Next: its artifact to lab/viewer-shell/runs/51883261759/, Results/Verdict, lines/app.md, draft PR into claude/viewer-scroll-hold-fix
2026-12-26 03:11 UTC: counted run 51883261759 at 3535fcdcf still running at 03:11. Next: its artifact to lab/viewer-shell/runs/51883261759/, Results/Verdict, lines/app.md, draft PR into claude/viewer-scroll-hold-fix
2026-12-26 02:51 UTC: counted run 51883261759 at 3535fcdcf still running (started ~01:58). Next: its artifact to lab/viewer-shell/runs/51883261759/, Results/Verdict, lines/app.md, draft PR into claude/viewer-scroll-hold-fix
2026-12-26 02:31 UTC: counted run 51883261759 at 3535fcdcf still running. Next: its artifact to lab/viewer-shell/runs/51883261759/, Results/Verdict in docs/app/evidence/viewer-scroll-frames.md, lines/app.md, draft PR into claude/viewer-scroll-hold-fix
2026-12-26 02:21 UTC: 3535fcdcf: setup rows committed, paint stamped by its clear (amended before the counted run); counted run 51883261759 at 3535fcdcf running (3 rounds). Next: download its artifact to lab/viewer-shell/runs/51883261759/, write Results/Verdict/owner prose in docs/app/evidence/viewer-scroll-frames.md, lines/app.md, draft PR into claude/viewer-scroll-hold-fix
2026-12-26 01:54 UTC: setup run 51877449786 at 62266fcde in The visits; local gate cannot run here (missing client/transport/wasm/pkg/transport_wasm_bg.wasm, no install allowed). Next: read the setup artifact, commit rows to lab/viewer-shell/runs/setup-51877449786/, push the counted run
2026-12-26 01:27 UTC: 62266fcde: protocol page docs/app/evidence/viewer-scroll-frames.md, paints.js, still arm, job; setup run 51877449786 running. Next: read its artifact (gh api actions/runs/51877449786/artifacts), commit rows under lab/viewer-shell/runs/setup-51877449786/, then push the counted run (no [setup])
2026-12-26 01:23 UTC: branch claude/viewer-scroll-frames-ios at bd8ae0277 (from claude/viewer-scroll-hold-fix); next: WebKit source read (theory), then lab/viewer-shell commits stamp + workflow viewer-scroll-frames-ios.yml
2026-12-26 01:21 UTC: claimed. Next: the brief.

## Result

Done. `docs/app/evidence/viewer-scroll-frames.md` on `claude/viewer-scroll-frames-ios` at `1b8a235f6`, draft PR 957 into `claude/viewer-scroll-hold-fix`.
Theory (WebKit `main` 6cd733493799, iOS 26's build not known to match): a paint's commit goes from the worker to the UI process directly (`AsyncSetLayerContents`), outside the page's rendering update; that update waits on the UI process after each commit.
Measured (run 51883261759 at `3535fcdcf`, protocol pushed at `62266fcde`/`3535fcdcf` before it; iOS 26.2, 26.4, 26.5 simulators, iPhone 16, 3 rounds × 3 arms interleaved and seeded, 27 visits, none missed; `dbts_a1`, on demand, scripted events):
with no paint drawn to the canvas (`still`) the loop slows as much as with them: 88–248 frames a 5 s scroll phase against the viewer's 80–261, the empty page's 160–300; paired viewer−still −95 to +158, empty−still never below 0.
The viewer paints 4–64 times a scroll phase, far below the loop's rate. P2 refuted, P3 failed as worded.
Verdict: the decision's second row, nothing to change in the viewer; the phone row reads the loop's gaps beside the paints. No time here is a phone's.
Gate: `scripts/gate.sh` could not run in this container (prerequisites: the WASM client's build missing; nothing installed); CI did not run. Lab Python tests pass; the new reader's tests mutated. Line doc size checked on the merged tree.
For the owner: our viewer's drawing does not cause the slower refresh rhythm seen while scrolling on the iPhone simulator; switching the drawing off left the slowdown as it was, and by WebKit's code the picture reaches the screen without waiting for that rhythm. Nothing to fix; a real phone has not been measured.
