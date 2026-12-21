state: done
started: 2026-12-21 16:38 UTC
heartbeat: 2026-12-21 16:41 UTC
by: xtihVuWP
outputs: claude/work-ledger: docs/queue/APP-SHELL-PROBE-THEORY-FIX-2-REVIEW.md; PR 581 reviewed at fc261c2eb

## Plan

Decided by the brief: blind review of PR 581's second fix (`fc261c2eb` on `claude/app-shell-probe-theory`) against `docs/queue/APP-SHELL-PROBE-THEORY-FIX-REVIEW.md` §Findings (B2, n1, n2); this session (xtihVuWP) wrote none of §9 (HWdysZPS), its reviews (hkyxuNJF, b7UCZCPv) or fixes (8LgypzmW, kQmDxCRM). Documents only, nothing merged.
1. Diff `612754b11..fc261c2eb`; map each hunk to B2, n1, n2; anything outside §9, its Sources and the line doc is a finding.
2. Re-read every new or changed source line at its tag (WebKit `WebKit-7625.2.8.18.3`, emscripten `3.1.74`, Chromium `153.0.8010.0` if touched) from raw source.
3. Check i1, i1b, i1c against §9.1-9.3: each E follows from the theory, each R is observable.
4. `scripts/check_links.py`. Findings (B/M/m/n) here; verdict and the owner's plain-prose explanation in the Result.

## Findings

Read 2026-12-21 against PR 581 at `fc261c2eb` (diff from `612754b11`), by a session that wrote none of §9, its reviews or
its fixes. Source re-read as raw files at the tags §9 names: WebKit `WebKit-7625.2.8.18.3` (GitHub raw), emscripten `3.1.74`
(a sparse clone of `src/` at the tag, commit `1092ec3`, 2024-12-12), Chromium `153.0.8010.0` (googlesource); the client at
the branch tip.

**Scope of the fix.** Every hunk is in §9 (its header note, §9.1-9.4, the owner's paragraph) and `docs/lines/native.md`;
nothing else changed. `scripts/check_links.py`: 3 unresolved, none in these files (the base's three).

**Each finding of the previous review.**
* *B2 closed, every line re-read and holding:* `WebAssemblyMemoryConstructor.cpp:125-126` (quoted verbatim) and `:128-129`
  (the `shared` read under `useWasmFaultSignalHandler`); `SerializedScriptValue.cpp:358-365`, `:1327` (shared buffer, after
  the storage refusal at 1323), `:1413` (shared memory), `:4082-4089` and `:4169-4176` (agent cluster only);
  `WorkerMessagingProxy.cpp:164` (`auto agentClusterID = scriptExecutionContext->agentClusterID();`; the fix rightly
  replaced the review's `Worker.cpp:164`, which is `postMessageToWorkerGlobalScope`); `JSWebAssemblyMemory.cpp:77-78`
  (`ArrayBuffer::createShared`); `JSGlobalObject.cpp:720` (`Atomics`, unconditional) against `:1526-1527` (the global only
  under `useSharedArrayBuffer`); `OptionsList.h:646`; `Options.cpp:566-567, 654-657, 710-722, 757-762, 856-857, 885-892`;
  `AtomicsObject.cpp:459`; `Document.cpp:8578-8583`. Emscripten `3.1.74`: `src/runtime_init_memory.js:33-48`,
  `src/library_atomic.js:152` (quoted verbatim), `src/library_pthread.js:690-696`. A grep of `src/` at the tag finds the
  global by name only there, in `library_pipefs.js`/`library_sockfs.js` asserts, `wasm2js.js` and `library_wasm_worker.js`:
  none on a decoder's load path, so i1c's "no thread starts" rather than a load-time `ReferenceError` holds in the JS read
  (the C side, `system/lib`, not read). Client: `client/decode/wasm/build/README.md:47` (3.1.74), dav1d's `simd-mt` exists
  at 3.1.74 (`client/decode/wasm/dav1d/build.sh:16, 90`, `-pthread`, `PTHREAD_POOL_SIZE=4`), `client/view/clock.js:74`,
  `client/decode/frame-buffer.js:6`; both lab options (`consumer.js:39`, `decoder.js:19`), as §9.4 says. §9.1, §9.2, §9.3,
  §9.4's closing paragraph, the owner's paragraph and the line doc now say "no global; shared memory through
  `WebAssembly.Memory`", each label kept.
* *n1 closed:* `NetworkResourceLoader.cpp:1126` is `if (!connection->usesSingleWebProcess()) {`; §9.1 and i1b name the pool.
* *n2 closed:* `render_frame_host_impl.cc:3569` opens the comment at 153; 3568 is blank.
* *n3:* ledger only; the second fix's Resume repeats the pattern ("16:33 UTC: 16:40 UTC"). Not a document finding.

**m1. i1's expected `"ok"` depends on an order the check does not fix.** The page "writes and calls `Atomics.notify`" while
the worker waits; if the write lands before the worker's `Atomics.wait(cell, 0, 0, t)`, that returns `"not-equal"`, and a
notify before the wait leaves `"timed-out"`. Neither is in E or R, so a run can neither confirm nor refute. *Fix:* the
worker posts "ready" before waiting and the page notifies until `Atomics.notify` returns 1; or E accepts `"ok"` or
`"not-equal"` with the shared write seen, R keeping `TypeError`, `DataCloneError` and a copy.
**n1. The worker's `Atomics.wait` can be derived, not left as theory.** `isAtomicsWaitAllowedOnCurrentThread` returns the
controller's flag (`W:Source/WebCore/bindings/js/WebCoreTypedArrayController.cpp:54-57`), set true for a dedicated worker
or a worklet (`W:Source/WebCore/bindings/js/WebCoreJSClientData.cpp:200`, `type == WorkerThreadType::DedicatedWorker ||
type == WorkerThreadType::Worklet`). §9.1's last sentence, §9.3 and i1's label can say derived.
**n2.** i1b's "all three present" was written when i1 recorded three things; i1 now records four (the flag, the global,
the buffer arriving shared, `Atomics.wait`). Say "all four" or name them.

**The checks against the theory.** i1 follows from §9.1 save m1's order; its R are each observable. i1b follows (the
default pool, the network path's process option). i1c follows from emscripten `3.1.74`'s glue as read; its second half is
theory and labelled so; "what dav1d then does" is unread and labelled so. No blocker.

## Resume

2026-12-21 16:40 UTC: every new WebKit/emscripten/Chromium/client line re-read: all hold; Atomics.wait in a dedicated worker now derivable (WebCoreJSClientData.cpp:200). Next: check_links, checks i1/i1b/i1c, write Findings.
2026-12-21 16:38 UTC: plan pushed; fix diff 612754b11..fc261c2eb read (§9 and line doc only). Next: re-read each new WebKit/emscripten/Chromium/client line at its tag.
2026-12-21 16:38 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of PR 581's second fix (`fc261c2eb`, diff from `612754b11`); findings in §Findings; nothing merged or pushed to PR 581.
Limits: documents and source only, nothing run. Re-read at WebKit `WebKit-7625.2.8.18.3`, emscripten `3.1.74` (`src/` only; the C side not read) and Chromium `153.0.8010.0`; "derived" holds at those tags only.
Closed: B2 (every line the fix adds re-read and holding, `WorkerMessagingProxy.cpp:164` the right file), n1 (the pool condition, `NetworkResourceLoader.cpp:1126`), n2 (`:3569`). The fix stays inside §9 and the line doc; check_links shows the base's 3 unresolved, none here.
No blocker. m1: i1 expects `Atomics.wait` to return "ok" but fixes no order between the worker's wait and the page's write, so "not-equal" or "timed-out" would neither confirm nor refute; a "ready" message first, or E widened. n1: the worker's `Atomics.wait` is derivable (`WebCoreJSClientData.cpp:200`, `WebCoreTypedArrayController.cpp:54-57`), not theory. n2: i1b's "all three" now means four.
No fix row appended: none blocks; the line doc's "its review owed" is the branch owner's to update.
In plain words: the second correction is right. An iPhone page the app serves itself can share memory with its helper threads through WebAssembly, and the decoder toolkit we use refuses to start threads there unless the page adds a small workaround, as the document now says. One check needs a clearer order of steps so that any result it gives counts.
Owner's decision: none.
