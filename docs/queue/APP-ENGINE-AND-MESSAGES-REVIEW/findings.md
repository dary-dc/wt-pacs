# APP-ENGINE-AND-MESSAGES-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md` §Reviews) of `claude/app-options` at `815164026` (PR 707, draft, into
`claude/app-frameworks`): `docs/app/evidence/ways-into-an-app.md` §8, the iOS column of 5.3, 4.2 f, 5.14 and 5.15, and the
front page and line doc that follow. This session wrote none of it. Everything was read and nothing was run on a device. 2026-12-23.

## What was checked, and how

* **WebKit at `c6cb3010c`** (raw files fetched 2026-12-23): `WKUserContentController.{h,mm,swift}`, `WebKitBuffer.idl`,
  `WebKitBufferNamespace.cpp`, `WebKitNamespace.idl`, `SharedMemoryJSBuffer.cpp`, `WebUserContentController.cpp`,
  `JavaScriptEvaluationResult.serialization.in`, `JSVirtualMachine.h`, `JSTypedArray.h`, `JSAPIGlobalObject.cpp`,
  `ExecutableAllocator.cpp`, `Options.cpp`. For B1 also `platform/SharedBuffer.{h,cpp}`, `platform/SharedMemory.cpp`,
  `platform/cocoa/SharedBufferCocoa.mm` and `WTF/wtf/Vector.h`. Every quote in O85–O88 and O90–O93 is in the file named.
* **Apple** (documentation JSON): O84 is iOS 27.0 and not beta, and its abstract is as quoted. The declaration Apple
  documents is `func addBuffer(_ buffer: RawSpan, name: String, to contentWorld: WKContentWorld)`. O89's "Supported value types are" was found.
* **Android**: the quotes from O94, O95 (the four on JavaScriptSandbox, JavaScriptIsolate and Message), O96 (1.1.1, September 23,
  2026; 1.2.0-alpha01, November 18, 2026), O98 and O99 (both) are all found verbatim. O97 (`js_sandbox_isolate.cc` at
  `HEAD`) has `Context::New`, the `android` global and its two functions. Hermes's README at `30a3e65a4` has O102's two sentences.
* **This repository**: the planner's four files at `815164026` are 531 + 130 + 85 + 6 = 752 lines. `setTimeout` appears 2 times in
  `controller.js` and 2 times in `clock.js`. `performance` is in `clock.js` and `Promise.withResolvers` in `store.js`.
* **The brief's four parts**: each is answered (5.3, 5.14, 5.14's closing paragraph, 5.15). Nothing outside the three files changed.
* **Scratch merge onto `claude/app-frameworks`** at `origin` 2026-12-23: the merge is clean, every line doc is within 12 288 bytes,
  and `check_links.py` finds the same 3 unresolved links on the base and on the merge.

## Blocker

**B1. The copies the buffer costs in the app's process are undercounted for the API the page cites.** 5.3's iOS
"copies and threads" cell and the Result both say that WebKit makes "one copy into shared memory unless the bytes are read-only",
which gives "Buffer: 2–3 on §5.0's basis" against the scheme's 3–4. O84, the API the page cites, is Swift's
`addBuffer(_: RawSpan, ...)`, and that API reaches `_addDataSpan`, which calls `_addBuffer:nil dataSpan:`
(`WKUserContentController.mm` 285–288). With no `NSData`, `_addBuffer` calls `SharedMemory::copyBuffer(SharedBuffer::create(dataSpan))`.
`SharedBuffer(std::span)` builds a `VectorDataSegment` from a `Vector<uint8_t>` that is constructed from the span
(`SharedBuffer.cpp` 480–483; `Vector(std::span<U>)`, `Vector.h` 766), which copies. `copyBuffer` then `memcpySpan`s the result
into shared memory (`SharedMemory.cpp` 53–65). **Read here, *derived*:** the Swift API makes **two** copies in the app's process
unless the bytes lie in a read-only region. Objective-C's `addBuffer:name:contentWorld:` (`NS_REFINED_FOR_SWIFT`) passes
`NSData`, which `SharedBuffer::create(NSData *)` wraps (`SharedBufferCocoa.mm` 94–99), so that API makes one copy. The
Swift comment the page quotes, "immediately make a copy", is the reason given for the unsafe span. It is not a count of the copies.
On §5.0's basis the count becomes **3–4 from Swift** and 2–3 from Objective-C's `NSData`, so the buffer ties with the scheme
handler instead of beating it. The figure is used to compare ways, so the page has to state it per API.

## Major

**M1. The brief's "engine shipped in the app" has one paragraph where it asks for each item.** The brief says "For each: what is
missing (DOM, `fetch`, workers, canvas), WebAssembly and its speed without a JIT, threads, how bytes cross, what we would
write ourselves". 5.14's closing paragraph names Hermes and its timers (*theory*). It does not cover:
* WebAssembly. The page's own O30 and O31 already say React Native has none in production.
* A JIT on iOS. Any engine shipped in an app runs under the same entitlement rule as O92 (*theory*), and Hermes has none by design.
* Threads.
* How bytes cross. The React Native trial moved them through JSI's `ArrayBuffer`, in the app's process.

These fit in a short table column or four lines, from sources the page already has. This is not a blocker by itself.
It goes in the fix row because B1 opens one.

## Minors

* **m1.** "The context holds ECMAScript and an `android` object ... nothing else" (5.14, Android) and "ECMAScript only" (iOS)
  leave out `console`. V8 and JavaScriptCore both install it, and `js_sandbox_isolate.cc` forwards console messages to the app
  when the app enables them (`consoleAPIMessage`, `console_enabled_`). Say "and `console`".
* **m2.** 5.14's "what we write" lists the timers and `performance`. `clock.js`'s `raf` source also calls `requestAnimationFrame`,
  and its `channel` source needs a message channel. Either name them, or say that only the `timeout` source runs.
* **m3.** "One thread a virtual machine" (5.14, iOS) reads as a rule. O90 says a virtual machine is locked for use
  from any thread, and running at the same time needs separate machines. Word it that way.
* **m4.** O84's "The buffer will only be visible to JavaScript executing in that content world" is quoted in §Sources but not
  carried into 5.3. The client's own script runs in the page's world, so the buffer must be added to `.page`.

## Verdict

One blocker (B1), so the review is not ready to merge. APP-ENGINE-AND-MESSAGES-FIX and its review are appended to
`docs/queue-measure-2026-12-22.md`. No row waits on this review. No defect or waste in the product was found. These are documents only.

**Fixtures and limits.** WebKit was read at trunk `c6cb3010c`, which is not what an iPhone ships. Chromium was read at `HEAD`
on 2026-12-23. Apple's and Android's pages were fetched 2026-12-23. Nothing was built, run or timed, so every copy count is
*derived* from source and none is measured.

**For the owner, in plain words.** The extension answers both of your questions, and its quotes check out. One number
is wrong. Swift's way of handing an iPhone page raw bytes copies them twice inside the app, not once. With that copy,
the iOS 27 buffer is no cheaper than the scheme handler the iPhone already uses. It is still the only way to push bytes into
the page without a request for each frame. A short fix corrects the count and fills in the shipped-engine paragraph. Nothing is asked of you.
