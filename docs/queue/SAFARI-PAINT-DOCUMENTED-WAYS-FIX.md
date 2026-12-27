state: done
started: 2026-12-27 01:01 UTC
heartbeat: 2026-12-27 01:07 UTC
by: PuYAaaDG
outputs: claude/safari-paint-documented-ways, c1dc5f7c1, PR 1023

## Resume

2026-12-27 01:05 UTC: 01:40 UTC: page corrected in place, b0c91815d pushed (PR 1023). Next: scripts/comment_budget.sh, line-doc size step on a scratch merge onto claude/safari-bitmap-handoff, scripts/gate.sh --quick --no-browser --brief --log, then ledger.py done
2026-12-27 01:03 UTC: 01:25 UTC: every review quote re-opened (WebKit 3c5ef8070, 985e93c78, sources at d953bbedb/2c302603f/617681eab/f86dfb23a; bugs 328269 332916 316650 332832 334338 330307 318845; Flutter df2f99c3 skwasm_loader.js); no 7627 branch published (STP 27.0 not shown). Next: edit docs/client/evidence/safari-paint-documented-ways.md on claude/safari-paint-documented-ways in place
2026-12-27 01:01 UTC: claimed. Next: the brief.

## Result

done: `docs/client/evidence/safari-paint-documented-ways.md` corrected in place on `claude/safari-paint-documented-ways` (b0c91815d to c1dc5f7c1; PR 1023, draft into `claude/safari-bitmap-handoff`, not merged). Reading only, nothing run on a browser.
B1: §1.2 gains 3c5ef8070 (324364@main, bug 328269) quoted from the commit itself. Checked in StreamClientConnection.h: absent at d953bbedb (Safari 27.2), 2c302603f and 617681eab (safari-7626.1.17 branches), present at f86dfb23a. Its fit to where-safari-holds-the-asks.md §15 is labelled theory, and "our stream under 16 bytes free" is marked not shown. Whether Technology Preview 27.0 (21627.1.9.19.2) contains it is not shown: no branch of its build is published. The claims "no fix found", "no record names it" and "WebKit has not fixed it" are struck and corrected with a dated line.
B2: §3 row C, §4 and §5 now say C keeps setPlaceholderBuffer's clone and its synchronous FlushContextSync each frame, as A, B and G do. The source lines were re-read at d953bbedb: PlaceholderRenderingContext.cpp:63–66, ImageBuffer.cpp clone→copyImageBuffer, RemoteImageBufferProxy.cpp:431–438 and 495–499. D alone has no such flush. C measured not held stays. D remains the recommendation.
Minors: m1 and m3 (332916, 332832/332839, 334338, 330307, 985e93c78) are in §1.1 and §1.2. m2 (316650) and m4 (Skwasm only when cross-origin isolated; #187660 under D's cost) are in. m5 is one clause (AllowWebGLInWorkers, bug 318845). m6 replaces row names with `safari-hold-whose-fault.md`. m7 adds the Layout and Rendering limit. Each new quote was re-opened at its source (WebKit git, bugs.webkit.org REST, Flutter df2f99c3).
Checks: comment_budget green. Line-doc size on a scratch merge onto claude/safari-bitmap-handoff: client.md at 12 288, the limit, after a trim. check_links shows no new unresolved path (4, as at 709ab7bff). `scripts/gate.sh --quick --no-browser` stopped at its prerequisites because the container has no WASM client build; nothing more of it ran, and CI was not read. Log: docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-FIX/gate.log.
Plain words: the page now says WebKit fixed, in October, a wait that looks exactly like our freeze. That fix is not in the Safari our test machines run, and we cannot tell whether Apple's preview build has it. The page also no longer calls PR 796's way as safe as the documented one: WebKit still makes one waiting call per frame on it. The documented way makes none.
Owner: nothing new to decide until SAFARI-PAINT-DOCUMENTED-WAYS-FIX-REVIEW; then the choice between the documented way and PR 796, as §5 puts it.
