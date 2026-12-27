state: done
started: 2026-12-27 02:11 UTC
heartbeat: 2026-12-27 02:13 UTC
by: rmmgNRVz
outputs: claude/safari-paint-documented-ways, 1c5b98881, PR 1023

## Resume

2026-12-27 02:12 UTC: 02:35 page fixed at 1c5b98881 (B1, m1, m2); next: lines/client.md line, scratch merge onto claude/safari-bitmap-handoff and the gate's line-doc size step, then done
2026-12-27 02:12 UTC: 02:25 cited lines re-opened at d953bbedb (raw.githubusercontent), all as findings B1 says; next: edit §3 A and C cells, §4 C para, §5 C sentence, m1, m2 on claude/safari-paint-documented-ways, push, line doc, scratch-merge size step
2026-12-27 02:11 UTC: claimed. Next: the brief.

## Result

Done: `claude/safari-paint-documented-ways` 1c5b98881 (PR 1023, draft into `claude/safari-bitmap-handoff`), a reading, nothing run on a browser.
B1 closed, corrected in place with dated *Corrected* marks: every cited line re-opened at `d953bbedb` (raw source, the safari-7625.2.8.18 branch) and as the findings say.
§3: C's cell now two copies and a synchronous flush per frame on the worker (`WebGLRenderingContextBase.cpp:868–891`, `ImageBuffer.cpp:245–265, 283–286`, `RemoteImageBufferProxy.cpp:431–438, 495–499`), the page's thread idle; A's cell gains the clone and its flush (B and G "as A"); D's: one copy, a post, a put on the page's thread, no clone, no flush. All *theory*.
§4 and §5 give both sides: C spares the page's thread; it costs a second GPU-side copy and a waiting round trip on the worker per frame that D does not; neither cost in time is measured. Recommendation (D) and "C measured not held" unchanged.
m1: the quote on 332832 alone; 332839 by its own title. m2: the two ledger paths now named by commit on `claude/work-ledger` (`a4ebf83b9`, `464847134`), no row names.
Line-doc size step on a scratch merge onto `claude/safari-bitmap-handoff`: within 12 288 bytes (`docs/lines/client.md` unchanged, its 12-27 line still current).
Not run here: `scripts/gate.sh --quick --no-browser` stops at its prerequisites (the WASM client is not built in this container); CI did not run. The change is one Markdown page.
For the owner: the earlier page said putting the bitmap on the canvas the worker holds (PR 796's way) cost nothing extra. WebKit's code shows it copies each frame a second time and makes the worker wait once per frame for the graphics process; MDN's way instead costs a message to the page and a little work on the page's thread. Which is slower in practice is not measured. The advice, MDN's way, stands.
