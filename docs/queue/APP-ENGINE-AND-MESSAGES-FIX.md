state: done
started: 2026-12-23 16:12 UTC
heartbeat: 2026-12-23 16:15 UTC
by: AALTmMfo
outputs: claude/app-options 052802888, PR 707 (draft, not merged)

## Resume

2026-12-23 16:14 UTC: B1, M1, m1-m4 pushed at 052802888 on claude/app-options; next: scratch merge onto claude/app-frameworks, line-doc size step and check_links.py, then done
2026-12-23 16:12 UTC: claimed. Next: the brief.

## Result

Done: `claude/app-options` 052802888 (PR 707 updated, draft, not merged), text only, in `docs/app/evidence/ways-into-an-app.md` 5.3, 5.14, §8, §Sources, and `docs/lines/app.md`.
* B1: 5.3's iOS copies cell gives each API, read at WebKit `c6cb3010c` (*derived*, files and lines cited): Swift's `addBuffer(_: RawSpan, ...)` copies twice in the app (`_addDataSpan` → `SharedBuffer::create(span)` builds a `Vector`, `SharedBuffer.h` 117, `Vector.h` 766; then `SharedMemory::copyBuffer`), 3–4 on §5.0's basis, as the scheme handler; Objective-C's `NSData` form copies once (wrapped, `SharedBufferCocoa.mm` 94–99), 2–3; a read-only region none. §The answer and the front page compare no copies, so unchanged. §8 states the correction; O85 lists the files read.
* M1: 5.14's closing paragraph gives Hermes item by item: WebAssembly (O30, O31), no JIT on iOS (O92's rule, *theory*), threads (*theory*), bytes by JSI's `ArrayBuffer` (O58).
* m1–m4: `console` in both engines (`consoleAPIMessage`, `console_enabled_`; `JSGlobalObject.cpp` 433), `requestAnimationFrame` and `MessageChannel` for `clock.js`'s other sources, JavaScriptCore's threads as O90 words it, the buffer added to `.page` (O84's quote).
Checks: scratch merge onto `claude/app-frameworks` clean; every line doc within 12 288 bytes; `check_links.py` the same 3 unresolved on base and merge. Gate not run (text only).
Fixtures and limits: WebKit trunk `c6cb3010c` (not what an iPhone ships), Chromium and V8 at `HEAD` 2026-12-23; nothing built, run or timed, every count *derived*.
For the owner, in plain words: the one wrong number is fixed. Swift's way of giving an iPhone page raw bytes copies them twice in the app, so it costs the same as the request-answering way the iPhone already uses; it is still the only way to push bytes without a request per frame. The shipped-engine question is now answered point by point. Nothing is asked of you.
