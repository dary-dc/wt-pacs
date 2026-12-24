state: done
started: 2026-12-24 22:53 UTC
heartbeat: 2026-12-24 23:02 UTC
by: yrGrUojZ
outputs: claude/ios-page-threads 73dbc3542, PR 841

## Resume

2026-12-24 23:01 UTC: 73dbc3542: the section (why traced: 312800@main; W1-W7; worth) in ios-shell.md, design.md Open 4 line, line doc. Next: append IOS-PAGE-THREADS-RUN + -REVIEW to docs/queue-measure-2026-12-22.md on claude/work-ledger; line-doc size check on a scratch merge; draft PR into claude/release-v0; ledger done
2026-12-24 22:53 UTC: branch claude/ios-page-threads at release-v0 tip, nothing yet; next: trace WebKit-7625.2.8.18.3 source (raw.githubusercontent.com) for why crossOriginIsolated is false on a scheme-handler page; then write the section in docs/native/evidence/ios-shell.md
2026-12-24 22:53 UTC: claimed. Next: the brief.

## Result

Done. `claude/ios-page-threads` 73dbc3542, draft PR 841 into `claude/release-v0`: `docs/native/evidence/ios-shell.md` §Why the app's page shares no memory.
Why (derived from WebKit source at WebKit-7621.2.5.14.9, -7623.1.14.14.11, -7625.2.8.18.3): before commit 312800@main (2026-05-07, bug 313972) `crossOriginIsolated` and posting a shared buffer or WebAssembly.Memory read the web process's launch mode, set only for a network-loaded page; the app's scheme never reaches the network process. This matches the counted i1 rows exactly. After it the page's own COOP+COEP decide: derived, the app's page is isolated and its memory posts (the SharedArrayBuffer global still absent: define it before the glue). Which iOS carries the commit: not found. Official word: WebKit bug 314080 (NEW, radar attached, no engineer answer).
Ways: W1 the app's page on a newer WebKit, W2 a page from an in-app http server on 127.0.0.1 (origin moves, fixed port, close in background), W4 wss://127.0.0.1 from our https page stand; W3 (https page, other carrier: mixed content), W5 (no Document-Isolation-Policy in WebKit), W6 (native decoders, against the direction), W7 (private API, rule 2.5.1) do not.
Worth (measured on desktop Chromium, not a phone): 2 threads take 17–30 % off one frame from 1914×2572 up; a fill ≤ 3 %.
Appended: IOS-PAGE-THREADS-RUN (iOS 26.x and 27 simulators, WebKit build read per runtime) and its review, needs this row's review.
Fixtures: source only; nothing run. Full gate not run (docs only); line-doc size checked on a scratch merge.
In plain words: iPhone apps' own pages could not share memory because older WebKit decided "isolated" per process at start-up; WebKit changed that in May 2026, so a new enough iOS may allow it with no design change. The next run reads which iOS has it; if none does, a small web server inside the app is the fallback. It only speeds single large images, not whole series.
