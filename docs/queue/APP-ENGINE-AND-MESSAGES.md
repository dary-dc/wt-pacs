state: done
started: 2026-12-23 15:23 UTC
heartbeat: 2026-12-23 15:32 UTC
by: J9ZPhuxy
outputs: claude/app-options 815164026, PR 707

## Resume

2026-12-23 15:31 UTC: Pushed 815164026 to claude/app-options (§8, 5.3 iOS, 5.14, 5.15); next: gate quick + line-doc size check in a scratch merge onto claude/app-frameworks, PR 707 body, then done
2026-12-23 15:27 UTC: Sources read (WebKit c6cb3010c, Chromium js_sandbox, Android/Apple docs); next: write §5.14 bare engine and §5.3 iOS buffers correction in docs/app/evidence/ways-into-an-app.md on claude/app-options
2026-12-23 15:24 UTC: Reading sources (WebKit c6cb3010c buffers read: Latin-1 external string, one copy on add, Window only); next JSC wasm/JIT, androidx.javascriptengine, Cronet/HttpEngine; then write §5.14-5.15 in docs/app/evidence/ways-into-an-app.md on claude/app-options
2026-12-23 15:23 UTC: claimed. Next: the brief.

## Result

Done, read and not run: `docs/app/evidence/ways-into-an-app.md` §8, 5.3's iOS column, new 5.14 and 5.15, on `claude/app-options` `815164026`, PR 707 updated (draft, into `claude/app-frameworks`); front page and `docs/lines/app.md` in step.
(1) iOS messages: no binary either way to iOS 26 (message bodies and `callAsyncJavaScript` arguments take the same six types, O21, O89; WebKit's result types hold no bytes, O88). From iOS 27.0 (Apple's page, not beta, O84), `addBuffer` gives app-to-page bytes only. Read in WebKit `c6cb3010c` (*derived*): one copy into shared memory unless the bytes are read-only; the Latin-1 string is made over that memory with no copy, one byte per character, so the bytes come through unchanged; the page copies them into bytes itself, a loop on the main thread (`Exposed=Window`: no worker); names cannot be listed; a buffer added after load is seen at the next read; removing one frees its memory only once the page's strings are collected. If the floor is the two latest major versions, iOS 26 still needs the scheme. Every iOS "no binary type" now states that limit.
(2) A new way, 4.2 f: our planner on the platform's engine with no web view. iOS: JavaScriptCore in the app's process; calls are synchronous, Rust can use it through the C API, and the API passes bytes without a copy; machine code needs entitlements an ordinary app lacks (theory), so the planner is interpreted. Android: JavaScriptEngine in an isolated process (API 26+, if the WebView supports it); strings, one-time named bytes and message ports only, so every call is an asynchronous message across a process. Neither has timers, `performance`, `fetch`, workers or a canvas, so we write those.
(3) Against React Native: drops the framework and its binding layer; adds per-platform bridges and native screens. Against a Rust planner: one language and no engine, but a second planner to keep in step with the browser's. Not ranked.
(4) 5.15 lists, for each way, the calls only Java/Kotlin or Swift/Objective-C can make and how each reaches Rust. `NetworkCallback` is Java only (the NDK binds sockets but has no callback); the `nw_` functions are C. Android QUIC: quinn has raw QUIC and moves when told to rebind. `HttpEngine` (API 34+) and Cronet offer only requests and bidirectional streams over HTTP/2 or QUIC, with no WebTransport or datagrams, and they move connections themselves.
No defect or waste in the product found, so no fix row. Gate not run (docs only); link check on the merge onto `claude/app-frameworks`: the base's same 3 unresolved; line docs within size.
For the owner: from iOS 27 an iPhone app can pass raw bytes to its page, but one way only, and the page must convert them on its main thread; iOS 26 cannot, so the app answering the page's requests stays the iPhone's way. Our planning code can also run in a native app with no web view, on the engine each phone already has (in the app on iPhone; in a separate process on Android). We would write the timers React Native gave us and every screen per platform. The cheapest next step is a behaviour-only trial of the planner on each engine. No decision is asked of you yet.
