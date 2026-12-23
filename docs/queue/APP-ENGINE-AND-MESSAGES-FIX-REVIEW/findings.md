# APP-ENGINE-AND-MESSAGES-FIX-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews) of `claude/app-options` at `052802888` (PR 707, draft, into
`claude/app-frameworks`) against `docs/queue/APP-ENGINE-AND-MESSAGES-REVIEW/findings.md` and the fix row's brief. This
session wrote none of the work or the first review. Read, nothing built or run. 2026-12-23.

## What was checked, and how

* **Scope.** `815164026..052802888` is one commit touching `docs/app/evidence/ways-into-an-app.md` (5.3's iOS column,
  5.14's table and closing paragraph, §8, §Sources O85 and O93) and `docs/lines/app.md` (two lines). Nothing else changed.
* **B1, WebKit at `c6cb3010c`** (raw files fetched 2026-12-23), each line the fix cites read at that line:
  `WKUserContentController.mm` 285–288 (`_addDataSpan` calls `_addBuffer:nil dataSpan:`) and 259–261 (read-only region →
  `wrapMapWithZeroedEdges`), then `copyBuffer(SharedBuffer::create(dataSpan))` with no `NSData`;
  `WKUserContentController.swift` 45–55 (Swift's `addBuffer(_: RawSpan, ...)` → `_addDataSpan`); `SharedBuffer.cpp` 480–483
  (`SharedBuffer(std::span)` → `VectorDataSegment::create(data)`); `SharedBuffer.h` 117 (the only `create`, taking
  `Vector<uint8_t>&&`, so the span becomes a temporary `Vector`); `Vector.h` 766 (`Vector(std::span)`, not `explicit`,
  `uninitializedCopy`); `SharedMemory.cpp` 53–65 (`copyBuffer` `memcpySpan`s each segment). Objective-C's form:
  `SharedBufferCocoa.mm` 94–99 → `SharedBuffer(CFDataRef)` (`cf/SharedBufferCF.cpp` 36–37) → `CFDataSegment` holding a
  `RetainPtr<CFDataRef>` (`cocoa/CFDataSegment.h` 35–46): wrapped, so one copy. **Read here, *derived*:** two copies from
  Swift, one from `NSData`, as the cell now says; 3–4 and 2–3 on §5.0's basis follow from the old cell's 2–3 for one copy,
  and 3–4 is 5.2's iOS scheme count (line 356). §The answer and the front page compare no copies; §8 states the correction.
* **M1.** 5.14's closing paragraph now has the four items. O30's "This is an early preview ... Wasm support is not yet
  ready for production use" and O31's Wasm3 found verbatim; O58's `ArrayBuffer(IRuntime& runtime,
  std::shared_ptr<MutableBuffer> buffer)` in `jsi.h` at `main` (line 1556); no JIT and threads labelled *theory* as the
  brief asks.
* **m1 to m4.** `console`: `JSGlobalObject.cpp` 433 (`ConsoleObject::create`), `consoleAPIMessage` and `console_enabled_`
  in `js_sandbox_isolate.cc` at `HEAD`; m3's wording against `JSVirtualMachine.h` ("Thread safety is supported by locking the
  virtual machine, with concurrent JavaScript execution supported by allocating separate instances"); m2 and m4 as worded.
* **Scratch merge onto `claude/app-frameworks`** (`origin` 2026-12-23): clean; every line doc within 12 288 bytes
  (`docs/lines/app.md` 1 908); `check_links.py` the same 3 unresolved links on base and merge, none in `docs/app/`.

## Blockers

None. B1 and M1 are closed; nothing outside the brief changed.

## Minors (for the gathering row; no fix row)

* **m1.** 5.3: "Bytes in a read-only region are mapped, not copied ... none, 1–2" is stronger than the source.
  `wrapMapWithZeroedEdges` (`cocoa/SharedMemoryCocoa.mm` 179–) remaps only the whole interior pages and `memcpySpan`s the
  partial first and last pages, and returns null when the span holds no whole page (189–190), so a buffer under a page
  falls back to `copyBuffer`. Say "mapped but for its partial edge pages; under a page, copied".
* **m2.** `docs/lines/app.md` still says "fixed, its fix review next"; on merge it should say the fix review passed.

## Verdict

Ready to merge: `claude/app-options`, `052802888` (into `claude/app-frameworks`, by the row its queue names; not merged here).

**Fixtures and limits.** WebKit trunk `c6cb3010c`, not what an iPhone ships; Chromium and Hermes at `HEAD`/`main`
2026-12-23; O30 and O31 fetched 2026-12-23. Nothing built, run or timed: every copy count is *derived* from source.

**For the owner, in plain words.** The fix is right. The iPhone's new buffer API, called from Swift, really copies the
bytes twice inside the app, so it costs what the request-answering way already costs; the page now says so per API,
and the shipped-engine question is answered point by point from sources that check out. Two small wording points are
left for the end-of-file tidy-up. Nothing is asked of you.
