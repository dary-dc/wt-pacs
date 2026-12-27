state: done
started: 2026-12-27 18:29 UTC
heartbeat: 2026-12-27 20:24 UTC
by: M4BhK4BA
outputs: claude/safari-paint-three-ways, 5d29092fb, PR 1071

## Resume

2026-12-27 20:14 UTC: results, verdict and owner's words at 5d29092fb (§5–§8); next: append the fix row and its review to the queue file, PR body, ledger done
2026-12-27 19:58 UTC: diagnose run 52160238975 queued behind an unplanned full repeat 52158863764 (triggered by the rows push 693eb69f8; reported as a repeat, not counted); local uncommitted: rows' /Users/runner/ -> ~/ (personal-path gate); push it only after the diagnose run starts (a push under lab/safari-draws replaces the pending run)
2026-12-27 19:32 UTC: §5 written from counted run 52155497485 (rows committed); third way's bitmap arrives null in Safari; §6 diagnostic pre-registered and pushed at 04ff4036b2 ([diagnose], macOS only); next: read that run, write §6 result, verdict, design.md line, fix row if the viewer's
2026-12-27 19:20 UTC: iOS controls of run 52155497485 committed (lab/safari-draws/rows/three-ways-52155497485/): 17 of 18 rows, every way 7/7 steps painted, no loss; 27.2's first load stayed on Safari's start page (a miss); next: macOS viewer jobs' artifacts, then §5
2026-12-27 18:53 UTC: draft PR 1071; run 52154057563 failed at the macOS build (setup, not counted: macos_build.py); fixed 638f67e0f, run 52155497485 in progress; gate here stops at its prerequisites (no wasm-pack), CI gate run 52155521111; next: read 52155497485's jobs and artifacts, commit rows to lab/safari-draws/rows/three-ways/
2026-12-27 18:41 UTC: protocol pushed at 78a4a7971 (docs/client/evidence/safari-paint-three-ways.md §3-§4, reading in §2); workflow at 44cab4621, run 52154057563 in progress; next: open the draft PR, run the gate here, read the run's artifacts (gh api runs/52154057563/artifacts), commit rows to lab/safari-draws/rows/three-ways/
2026-12-27 18:36 UTC: third way built (e208489b60): paint-worker.js WAYS + put, view.js, ?paint= lever; paint check + mutants pass in SwiftShader; WebKit reading delegated (scratch reading.md); next: viewer check --paint locally, draws.py three-way mode + workflow, protocol page
2026-12-27 18:30 UTC: merged claude/safari-bitmap-handoff onto release-v0 (a44242dde1); next: read paint-worker.js and the evidence pages, then the reading section
2026-12-27 18:29 UTC: claimed. Next: the brief.

## Result

Done. `docs/client/evidence/safari-paint-three-ways.md` on `claude/safari-paint-three-ways` (5d29092fb), draft PR 1071 into `claude/release-v0`, not for merging. Third way built: `?paint=page-bitmap` (`put` in paint-worker.js, view.js); paint check and mutants pass on all three ways (SwiftShader).
Reading (*theory*, WebKit d953bbedb, §2): no form of 796 reaches the placeholder without a call that waits on the GPU process (one sink, `commitToPlaceholderCanvas`, its clone flushed by FlushContextSync). So (3) is not "796 without the call": its worker also waits twice a frame. Its page's thread waits nowhere in the lines read.
Protocol pre-registered at 78a4a7971; counted run 52155497485 (macos-15/26, Safari 27.2, Chrome 159, 72 rounds an image; misses: macos-26's server admission bound from 19:07). *Measured*: transferred held (24 of 28 steps over 10 s, contexts lost); 796 passes check 4/4 and steps 5/5 (longest 4.06 s); page-bitmap shows nothing in Safari: each posted bitmap arrives `null` (check 0/5, canvas stays 300×150). In Chrome all three are exact; only page-bitmap's paint waits for a held page (5/5); both bitmap ways' cine paint about 11–14 ms over transferred's. Safari's screen is unreadable (screencapture black), so the held-page read is void there. iOS 26.5/27.2 simulators: all three ways 7/7 steps, 17 of 18 rows.
An unplanned repeat (52158863764) reads the same; the diagnosis run (52160238975) decided nothing (Safari's probe stopped silently).
Corrected in place: where-safari-holds-the-asks.md §10, §14 (the stand-in's page never shown to show its bitmap); design.md's line. Appended: SAFARI-PAGE-BITMAP-NULL and its review (already taken by another session).
Limits: virtual GPUs, no real Mac or iPhone; behaviour only; one 16-bit frame ×80 on loopback.
Gate: this container stops at its prerequisites (no wasm-pack); CI gate on 5d29092fb was cancelled by the next row's push on this branch, earlier reds (line-doc size, a link, runner paths in rows) fixed.
Owner: whether PR 796 goes ahead now, as the only way that works in Safari on these runners, or waits for the third way's fault.
