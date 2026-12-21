state: done
started: 2026-12-21 16:04 UTC
heartbeat: 2026-12-21 16:09 UTC
by: b7UCZCPv
outputs: claude/work-ledger: docs/queue/APP-SHELL-PROBE-THEORY-FIX-REVIEW.md, FIX-2 rows appended; PR 581 reviewed at 612754b11

## Plan

Decided by the brief: blind re-review of PR 581's fix (`1c8d826e4`, `612754b11`) against `docs/queue/APP-SHELL-PROBE-THEORY-REVIEW.md` §Findings; this session (b7UCZCPv) wrote none of §9 (HWdysZPS), its review (hkyxuNJF) or the fix (8LgypzmW). Documents only, nothing merged.
1. Diff `e511e36e9..612754b11`; map each change to B1, M1, m1-m4, n1-n2; anything outside §9, its Sources and the line doc is a finding.
2. Re-read every new or changed source line at its tag (WebKit `WebKit-7625.2.8.18.3`, Chromium `153.0.8010.0`, androidx) from raw source; quotes verbatim.
3. Check I0-I4, i1, i1b against §9.1-9.3: each expected result follows from the theory, each refuting result is stated.
4. `scripts/check_links.py` on the file. Findings (B/M/m/n) in this status file; verdict and plain-prose explanation in the Result.

## Findings

Read 2026-12-21 against PR 581 at `612754b11` (the fix `1c8d826e4`, diff from `e511e36e9`), by a session that wrote none of §9,
its review or the fix. Source re-read as raw files at the tags §9 names: WebKit `WebKit-7625.2.8.18.3` (GitHub raw, and a
sparse clone of `Source/WebKit` at the tag for a whole-tree grep), Chromium `153.0.8010.0` (googlesource); the client at the
branch tip. The tag's commit is `4d967f4c`, dated 2026-10-19, as §9 says (the first review could not check it).

**Scope of the fix.** Every hunk is in §9 (from line 180) and `docs/lines/native.md`; nothing else changed.
`scripts/check_links.py`: 3 unresolved, none in this file (the same three as the base).

**Each finding of the first review.**
* *B1, closed as to its trace, every line re-read:* `NetworkResourceLoader.cpp:915-921` (the one `NewIsolatedGroup`),
  `NetworkProcessProxy.cpp:621`, `WebPageProxy.cpp:10399-10401`, `WebLoaderStrategy.cpp:337-342` ("will be handled by a UIProcess
  URL scheme handler"), `DocumentLoader.cpp:922-923` and `2125-2128` (in `maybeLoadEmpty`), `FrameLoader.cpp:5096`,
  `WebPageProxy.cpp:10122-10126` (disowns the opener only), `WebProcessPool.cpp:693` (workers). `WebURLSchemeTask.cpp` and
  `WebURLSchemeHandler.cpp`: no COOP. A grep of `Source/WebKit` for `CrossOriginMode::Isolated` and `NewIsolatedGroup` finds
  only these. i1b's expectation also holds in source: from the initial `about:blank`, a `SameOriginPlusCOEP` response
  needs a group switch (`W:Source/WebCore/loader/CrossOriginOpenerPolicy.cpp:145-148, 130-141`). **But the fix's wording
  goes past the trace; see B2.**
* *M1 closed:* `dav1d/README.md:41-42` quoted right; the shipped `built/dav1d/dav1d.wasm` (623 146 B) is the `simd` build
  from `wasm/build/inside.sh`, which has no `-pthread` (grep). `inside.sh:38` is the OpenJPH line only; the clause covers dav1d.
* *m1 closed:* `SupportLibWebViewChromiumFactory.java:172-177, 777-781` and `aw_features.cc:100` say what §9.1 says at 153.
* *m2 closed:* `render_frame_host_impl.cc:3569-3580` at 153 (the comment opens at 3569; §9 says 3568, n2). I1 and I3 derived.
* *m3 closed:* `navigation_request.cc:12127-12149` returns isolated on `kSameOriginPlusCoep` alone; `render_frame_host_impl.cc:3546`
  reads the process's level; I4 relabelled theory, as asked.
* *m4 closed:* §9.4 records three features. *n1 closed:* §9.2's scheme row. *n2 closed:* §9.2's WKWebView cell.

**B2 (blocker): on the app's scheme, shared memory is reachable without the `SharedArrayBuffer` constructor; §9 now says
the page "does not get the shared memory", and no check can refute that.** At `WebKit-7625.2.8.18.3`:
`W:Source/JavaScriptCore/wasm/js/WebAssemblyMemoryConstructor.cpp:125-126`: "Even though Options::useSharedArrayBuffer() is
false, we can create SharedArrayBuffer through wasm shared memory. But we cannot send SharedArrayBuffer to the other
workers, so it is not effective." The second sentence does not hold on that page: posting a shared buffer or a shared
`WebAssembly.Memory` is allowed when `isCrossOriginIsolatedContext(...) || JSC::Options::useSharedArrayBuffer()`
(`W:Source/WebCore/bindings/js/SerializedScriptValue.cpp:1327`, and `:1413` for the memory), where the first is the
context's `crossOriginIsolated()` (`:358-365`), which for a document is the main document's COOP value alone
(`Document.cpp:8578-8583`, the line B1 itself rests on). A dedicated worker takes the document's agent cluster ID
(`W:Source/WebCore/workers/Worker.cpp:164`), the one check deserialising makes (`SerializedScriptValue.cpp:4082-4089`,
`4169-4176`). `Atomics` is installed unconditionally (`JSGlobalObject.cpp:720`); shared memory needs
`useWasmFaultSignalHandler`, default `true` (`OptionsList.h:646`), off only without WebAssembly or signal handlers
(`Options.cpp:654-657, 710-762`). **Derived, in the files read:** a page on the app's scheme with COOP and COEP has no
`SharedArrayBuffer` global, yet `new WebAssembly.Memory({initial, maximum, shared: true}).buffer` is shared, can be posted
to a dedicated worker, and `Atomics.wait` there works. That is the memory emscripten's `-pthread` builds use; whether their
glue also needs the global by name: **not read** (theory). Moves: §9.1's last bullets, §9.3's settled list ("gives it
`SharedArrayBuffer` only through the network process"), §9.4's closing paragraph ("a page needing `SharedArrayBuffer` must
come over https (i1b)"), the owner's paragraph ("the app-served page can reach the QUIC part but not the shared memory, and
the network page the reverse") and the line doc's "WKWebView gives `SharedArrayBuffer` only to a page loaded through the
network". i1 records `Atomics.wait` in a worker but says neither how the worker gets a shared buffer nor what to expect.
*Fix:* say "no `SharedArrayBuffer` global; shared memory through a shared `WebAssembly.Memory`" with the lines above; i1's E
gains that a shared `WebAssembly.Memory`'s buffer posted to a worker arrives shared and `Atomics.wait` blocks there, R
being a `DataCloneError` or a copy; a new i1c loads a `-pthread` decoder build on the scheme page (E: theory, unread
glue); reword the trade-off in §9.4 and the owner's paragraph; the line doc's sentence.

**n1.** §9.1's iOS conditions leave out that the swap is skipped for a process pool using one web process
(`NetworkResourceLoader.cpp:1126`, `if (!connection->usesSingleWebProcess())`); i1b's setup should name the default pool.
**n2.** `render_frame_host_impl.cc:3568` is a blank line at 153; the comment opens at 3569.
**n3.** The fix's status file has two times per Resume line ("16:02 UTC: 2026-12-21 16:25 UTC") while its commits are at
16:02 and 16:03; ledger hygiene only.

**The checks against the theory.** I0-I4 follow from §9.1 with m1-m3 applied; each R observable. i1b, i2-i5 follow.
i1's E holds for the global and does not cover the memory (B2).

## Resume

2026-12-21 16:06 UTC: 16:20 UTC: fix diff read; B1's WebKit trace re-read at WebKit-7625.2.8.18.3 (sparse clone, tag commit 4d967f4c 2026-10-19 confirmed): holds, grep finds no other Isolated launch. Next: Chromium 153 lines (m1-m3), client lines (M1), checks I0-I4/i1/i1b, check_links.
2026-12-21 16:04 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind re-review of PR 581's fix (`1c8d826e4`, `612754b11`); findings in §Findings; nothing merged or pushed to PR 581.
Limits: documents and engine source only, nothing run. Source re-read at WebKit `WebKit-7625.2.8.18.3` (commit `4d967f4c`, 2026-10-19, now checked) and Chromium `153.0.8010.0`; "derived" holds at those tags only.
Closed: B1's trace (every line re-read; a whole-tree grep finds no other isolated launch), M1, m1-m4, n1-n2. The fix stays inside §9 and the line doc; check_links shows the base's 3 unresolved, none here.
B2 (blocker): the fix says an app-scheme page "does not get the shared memory". It has no `SharedArrayBuffer` global, but a shared `WebAssembly.Memory` can still be posted to a worker, because that post is gated on `crossOriginIsolated`, which reads true there (`SerializedScriptValue.cpp:1327, 1413`; derived). The page-versus-network trade-off told to the owner is unsupported, and i1 cannot refute it.
n1: the swap also needs the default multi-process pool. n2: an off-by-one line number. n3: the fix's Resume times.
Appended APP-SHELL-PROBE-THEORY-FIX-2 and its review (not before 12-21 17:00); MIGRATING-CLIENT-DESIGN now waits on the second fix review.
In plain words: the corrections hold. One went too far. An iPhone page the app serves itself has no ready-made shared-memory object, but it can still share memory with its helper threads through WebAssembly. So it may not have to choose between reaching the app's QUIC part and having shared memory. The iPhone check must test that path too.
Owner's decision: none.
