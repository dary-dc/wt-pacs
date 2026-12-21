state: done
started: 2026-12-21 16:32 UTC
heartbeat: 2026-12-21 16:35 UTC
by: kQmDxCRM
outputs: claude/app-shell-probe-theory, fc261c2eb, PR 581

## Resume

2026-12-21 16:33 UTC: 16:40 UTC: B2 re-read at WebKit-7625.2.8.18.3: holds (SerializedScriptValue.cpp:1327,1413,358-365; WebAssemblyMemoryConstructor.cpp:125-126; worker's agent cluster is WorkerMessagingProxy.cpp:164, not Worker.cpp:164). Next: emscripten glue at the pinned version, then edit §9 and the line doc on claude/app-shell-probe-theory.
2026-12-21 16:32 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: PR 581's §9 corrected for APP-SHELL-PROBE-THEORY-FIX-REVIEW's B2, n1 and n2 (`fc261c2eb` on `claude/app-shell-probe-theory`, PR body updated). Nothing was merged.
Limits: documents and source only, nothing built or run. WebKit was re-read at `WebKit-7625.2.8.18.3` and emscripten at `3.1.74`, the client's pin (`client/decode/wasm/build/README.md:47`). Every result labelled "derived" holds only at those tags.
B2 holds: no other refusal path was found. The review's `Worker.cpp:164` is in fact `WorkerMessagingProxy.cpp:164`, which is where the worker takes the document's agent cluster ID. The flag that gates shared memory turns off when there is no JIT or when the sandbox blocks Mach exception handlers. Whether `Atomics.wait` works in a dedicated worker is theory: that line was not read.
Emscripten 3.1.74 was read, not left as theory. It creates the shared memory without the global, but `pthread_create` returns EAGAIN when `typeof SharedArrayBuffer` is `'undefined'` (`library_atomic.js:152`, `library_pthread.js:690-696`). So a stock `-pthread` build on that page starts no thread (derived). Defining the global from the memory's buffer is a workaround that is theory and has not been tried.
Corrected: §9.1, §9.2, §9.3, i1 (E and R for the memory posted to a worker), a new i1c (a dav1d `simd-mt` build), §9.4's closing paragraph, the owner's paragraph, and the line doc's sentence. n1: the swap needs a pool of more than one web process, and i1b names the default pool. n2: the line is 3569. `scripts/check_links.py` shows the base's 3 unresolved links, none of them here.
In plain words: an iPhone page that the app serves itself can still share memory with its helper threads through WebAssembly. It only lacks the ready-made shared-memory object, so it does not have to choose between reaching the app's QUIC part and having shared memory. One catch: the toolkit our decoders are built with looks for that object by name before it starts threads. A decoder using several threads would therefore need a small workaround there, and that workaround is untried. The iPhone checks now test both.
Owner's decision: none.
