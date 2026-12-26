state: done
started: 2026-12-26 21:44 UTC
heartbeat: 2026-12-26 21:56 UTC
by: bmyzdYj3
outputs: findings: docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-REVIEW/findings.md (464847134); fix rows cbd7b131d; PR 1023 not merged

## Plan

Decided: a blind review of PR 1023 (`claude/safari-paint-documented-ways` at 709ab7bff, page `docs/client/evidence/safari-paint-documented-ways.md`); reading only, nothing merged.
1. Own search first, other words than the page's (e.g. "OffscreenCanvas" + "commit"/"blank"/"freeze"/"stall", "transferControlToOffscreen" + iOS, "IPC timeout" + WebGL, "GPUProcess" + "hang"), on bugs.webkit.org REST and WebKit's GitHub commits/PRs; a report or fix the page missed is a blocker.
2. Each "no record" checked against its written searches (`docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS/` rows): words, components, dates as the brief asked.
3. Each quote opened at its source (bugs, WebKit source at the commit named, HTML standard, MDN, Flutter Skwasm source).
4. Our departures from the standard checked at `client/paint/paint-worker.js` on the branch's base.
5. The recommendation follows from what the page found; the line doc and gate's doc steps.
Checked by: findings in `docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-REVIEW/findings.md`; blockers append fix rows (not before 12-27 00:00, §Pace); else "ready to merge: branch, commit".

## Resume

2026-12-26 21:55 UTC: findings.md pushed (464847134): B1 324364@main missed, B2 C's setPlaceholderBuffer flush; next: append SAFARI-PAINT-DOCUMENTED-WAYS-FIX and -FIX-REVIEW to queue-measure-2026-12-22.md, then ledger.py done
2026-12-26 21:51 UTC: Own search pushed (bz-own.py, 24 terms, all components; 581 new topical titles); found 316650, 332916, 330307, 334338, 332832 and commit 985e93c78 unnamed by the page; bug and WebKit source quotes opened (all match); setPlaceholderBuffer's clone flush found (C not as safe as D by the source). Next: HTML/MDN/Flutter quotes, findings.md, result.
2026-12-26 21:45 UTC: Plan pushed; reading PR 1023's page at 709ab7bff; next: own bug/commit search with other words, quotes opened, paint-worker.js checked; findings into docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-REVIEW/findings.md
2026-12-26 21:44 UTC: claimed. Next: the brief.

## Result

done: two blockers, fix rows appended (SAFARI-PAINT-DOCUMENTED-WAYS-FIX and -FIX-REVIEW, not before 12-27 00:00). Not ready to merge: claude/safari-paint-documented-ways 709ab7bff (PR 1023) stays as it is; nothing merged.
B1: WebKit fix missed. 324364@main (3c5ef8070, bug 328269, 2026-10-21): a stream send "can block until the timeout expires ... if the server is asleep" and "eventually kills the GPUProcess via ... didBecomeUnresponsive()". That matches §15's measured hold (GPU process queues idle, worker on a semaphore, FlushContextSync failing at 15 s). Read in the source: absent from Safari 27.2 (d953bbedb) and both safari-7626.1.17 branches read, present on main. Not shown: that our stream meets its 16-byte condition. So "no fix found" and "WebKit has not fixed it" do not hold as written.
B2: the source does not say C (PR 796) is "as safe as D". Every commit to a placeholder clones the frame and flushes it synchronously on the worker (PlaceholderRenderingContext.cpp:63–66, RemoteImageBufferProxy.cpp:495–499), so A, B, C and G all do it and D does not. The measurement that C did not hold on the runners stands.
Minors m1–m7: 332916 (a 15 s block in a macOS 27.2.1 VM's paravirtual driver), 316650, near records, Skwasm runs in a worker only on a cross-origin isolated page, Safari's "Allow WebGL in Web Workers" flag, queue names in docs/, and Layout and Rendering left out of the bug search.
Held: every quote opened (10 bugs, 9 passages of the HTML standard, MDN, release notes, Flutter) matches its source. WebKit's lines were checked at d953bbedb and f86dfb23a, and the 200-commit count was reproduced. Ours has one departure, painting outside an animation frame, and the review found no other.
Own search: 24 terms across all components, 581 new titles read, 25 bugs opened; WebKit main since 2026-07-01 grepped. Rows are in docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-REVIEW/. Limits: the tracker's 1000-row cap hit on "worker" and "hang"; nothing run.
No line doc changed: a reading-only review with no branch of its own (PR 1023's branch is the writer's). No gate run: no file was changed outside the ledger.
Plain words: the search was careful, but it missed a WebKit fix made after the Safari our test machines run. That fix is for a wait that looks exactly like our hold, and it may explain why the newer Technology Preview does not hold. The page also says PR 796's way is as safe as the documented way. By WebKit's code it is not quite: it still makes one waiting call per frame that the documented way does not. The fix row corrects both points. Neither changes the recommendation, MDN's documented way.
Owner: nothing to decide yet. After the fix and its review, choose between the documented way and PR 796, knowing a WebKit fix may already exist upstream.
