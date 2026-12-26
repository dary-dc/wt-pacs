state: done
started: 2026-12-26 18:15 UTC
heartbeat: 2026-12-26 19:59 UTC
by: 1iVQoBA8
outputs: claude/safari-hold-whose-fault 4aac14df2, draft PR 1015

## Resume

2026-12-26 19:27 UTC: iOS run 51995717425 in flight (3 jobs, macOS runners queued). One round each on iOS 18.5 and 26.5 simulators: no hold, prompt, GPU process present. §6 draft in session scratch; next: rows run-3, §5.3, §6, §7, done.
2026-12-26 19:16 UTC: iOS rerun fixed (370a8c4c2), its run queued behind 51994213325. Done: §4, §5.1, design.md, line doc. Next: read the iOS run into rows/run-3, §5.3, §6 report draft, §7 for the owner, gate note, done.
2026-12-26 19:04 UTC: §5.1 pushed: STP 27.0 no hold in any arm (control included), intel void, macos-14 not offered. iOS rerun (§5.2) in flight on 6c0c39068. Next: read it into rows/run-3, §5.3, §6 report draft, line doc, done.
2026-12-26 18:39 UTC: §4 pushed (holds without our code, both images). §5 pre-registered 528c05043, run on fab25a689 in flight (STP, macos-15-intel, macos-14, iOS simulators). Next: read it into lab/safari-hold-whose-fault/rows/run-2/, write §5 result, §6 report draft, line doc, done.
2026-12-26 18:35 UTC: Run 51989198761 read: (a) smallest page and (b) three.js r188 example hold on both images, control held 6/6 (§4, efb6e5266). Next: pre-register §5 (every Safari: macos-14, macos-15-intel, Safari Technology Preview, iOS simulators), run it, then §6 report draft, line doc, done.
2026-12-26 18:22 UTC: Protocol pushed 4b00dfce7 (docs/client/evidence/safari-hold-whose-fault.md §1-§3); workflow pushed, run on claude/safari-hold-whose-fault in flight. Next: read the run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/safari-hold-whose-fault), commit rows under lab/safari-hold-whose-fault/rows/, write §4.
2026-12-26 18:15 UTC: claimed. Next: the brief.

## Result

The hold is WebKit's, not ours (measured; virtual machines and their virtual GPU, no real Mac or iPhone). docs/client/evidence/safari-hold-whose-fault.md on claude/safari-hold-whose-fault 4aac14df2, draft PR 1015 into claude/safari-bitmap-handoff; protocol pushed first (4b00dfce7, 528c05043).
§4, run 51989198761: Safari 27.2 on macos-26 and macos-15. The smallest page (a worker clearing a transferred WebGL2 canvas; no line of ours; Python's own server, no headers of ours) held 5 of 5 rounds. three.js r188's own example, unmodified, held 6 of 6. §15's control held 6 of 6. Same call each time (scheduleCommitToPlaceholderCanvas → flushDrawingContext, in 9 of 11 sampled rounds), then the GPU process killed as unresponsive. Chrome: 0 of 12.
(c) No WebKit layout test shows a worker's WebGL on a transferred canvas (325 paths read at WebKit f86dfb23a); not run.
§5.1: Safari Technology Preview 27.0 (WebKit 21627.1) held in no round, our stand-in's included. The pre-registered verdict is void (the control did not hold); read as found, a fix after 27.2 is likely (derived). macos-15-intel void (no WebGL); macos-14 and STP on macos-15 not offered.
§5.3: iOS 18.5 and 18.6 simulators do not hold (3 of 3 each page, the screen read). The iOS 26.2 and 26.5 simulators held in none of the rounds they ran but are unclear (they shut down after 1–2 rounds).
No fix row: nothing of ours starts the hold. The action is §6's report, drafted. The gate stopped at its prerequisites here (the WASM client is not built in this container); CI's gate did not run. The readers' tests pass and every mutant was caught.
Plain words: the smallest page anyone could write, and three.js's own example, freeze Safari 27.2 the way our viewer does. So PR 796 works around WebKit's bug; it does not correct ours. Apple's preview build looks fixed.
Owner: whether to file §6's WebKit report (not filed); whether to merge PR 796 as a workaround until a fixed Safari ships.
