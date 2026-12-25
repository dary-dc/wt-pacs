# Can memory our Rust fills in the app reach our page's script and WebAssembly on iOS, with no copy or one?

*Written 2026-12-25 by one session. Labels: **source** (an official page or WebKit's source at the tag named, quoted),
**derived** (read in that source, holds at that tag), **theory**, **measured** (the iOS simulators on GitHub's runners:
behaviour, and times only between arms interleaved in one app on one runner, never a phone's). WebKit read at tag
**`WebKit-7626.1.17.10.8`** (`W:path:line`); JavaScriptCore at the same tag (`J:path:line`).* It follows
[`link-share-or-pass.md`](link-share-or-pass.md) (*LSP*, the copies counted from source) and
[`leanest-link-on-the-iphone.md`](leanest-link-on-the-iphone.md) (*LL*, every way to our worker held by the page's main
thread) and does not repeat them.

## The decision

| outcome | leads to |
| --- | --- |
| a public door shares or passes, exact, from a worker, or on the main thread at a price stated | an arm beside the scheme and the local socket; its kit goes to the total-cost trial's form |
| none | the table of doors below, each with the line or the run that closes it, and the leanest that stands |

## Predictions (*theory*, written before the first counted run)

* **P1.** iOS 27's named buffer over a page-aligned read-only mapping is **live**: a write through the app's writable
  mapping of the same file shows in a string read before it and in one read after (`MAP_MEM_VM_SHARE`, *LSP* §2.2).
  Over an unaligned span it is a **snapshot** (`mach_vm_remap` with copy). Refuted by: the aligned one unchanged.
* **P2.** The buffer is not reachable from a worker (`window.webkit`, *LSP*): `typeof self.webkit` is `undefined` there.
* **P3.** Turning the buffer's string into bytes: the plain loop is exact; `TextEncoder.encodeInto` is **not** (UTF-8
  makes units above 0x7F two or three bytes, and lone surrogates U+FFFD); WebAssembly's string builtins, where
  JavaScriptCore offers them, are exact and write into the decoder's own memory, so that pass is the decoder's input
  copy itself. Each costs several times a plain 1 MiB copy (a call or a load a 16-bit unit); refuted by any exact arm
  within 2× of the copy.
* **P4.** A file the app hands to an `<input type=file>` through `runOpenPanelWithParameters` (iOS 18.4) is read exact
  in the page and in our worker; the worker's read waits for the page's main thread, as the scheme's `fetch` does
  (*LL* S2: a worker's loads go through the document's main thread). A rewrite in place is either seen or an error; the
  grown file is an error (a `File` is a snapshot by the File API).
* **P5.** JavaScriptCore in the app's process wraps our memory with no copy, live both ways
  (`JSObjectMakeArrayBufferWithBytesNoCopy`), and offers no `Worker`, `fetch` or `document`: our page cannot run there.

## Protocol

`lab/devices/memory-doors/`: one app (`Doors.swift`) with a `WKWebView` on its own scheme and the page
(`page/doors.js`, `page/doors-worker.js`). It runs once on each of the oldest and newest iOS 26 and iOS 27 simulator
runtimes of two runners (`macos-26`; `xcode-27`, the label GitHub gives macOS 27 with Xcode 27), on an iPhone 17, by
`.github/workflows/iphone-memory-doors.yml`:

1. JavaScriptCore in the app: our 1 MiB as an `ArrayBuffer` without a copy; read, written by the app, written by
   script; what the context offers; the copier module compiled and run there.
2. Named buffers (only where `addBuffer:name:contentWorld:` answers): `live` (a page-aligned read-only mapping of a
   file the app also maps writable), `liveOff` (the same, 16 bytes in), `heap` (ordinary memory). Read, the app writes
   the other pattern through its writable mapping, read the held string and a fresh one.
3. Strings into bytes, 1 MiB each, five rounds in a seeded order after one warm-up of each arm: the plain copy of an
   `ArrayBuffer` (the yardstick), and for each source (a string the page makes, 16-bit and 8-bit; the buffer's
   `asUTF16String` and `asLatin1String` where offered) each converter (`loop16`, `encodeInto`, WebAssembly with the
   string builtins, WebAssembly with `charCodeAt` imported from script; `latin1` for 8-bit). Each row exact or not.
4. Our worker: whether it sees `webkit`; a 1 MiB string posted to it and converted there.
5. The file door: the app clicks the page's file input by `evaluateJavaScript` (which WebKit runs with a user gesture,
   `W:Source/WebKit/UIProcess/API/Cocoa/WKWebView.mm:1281`) and answers the open panel with a 1 MiB file it wrote. Read
   on the main thread and in the worker (`FileReaderSync`, `arrayBuffer`); then, five rounds in a seeded order, the
   page holds its main thread 500 ms while the worker answers a `ping` (control: the worker runs), reads the file, or
   `fetch`es 1 MiB from the app's scheme (control: held, *LL*); then the app rewrites the file in place, and grows it.
6. Mutants on the first runtime, one round each: `native` (the app spoils byte 1000 of every fill) and `page` (the
   page's `loop16` swaps each unit's bytes). Every exact check they touch must fail.

The bytes: byte *i* of pattern A is (31·*i* + 7) mod 256, of B one more. A run is counted when every runtime reaches
`done`; earlier runs are setup runs, listed with their commits.

## Results

*Pending.*

## Doors read in source and in official pages

*Pending.*

## Fixtures and limits

Simulators on GitHub's runners: the simulator runs as a macOS process, so what an iPhone's sandbox and code signing
forbid (JIT in an app's own process, `J:Source/JavaScriptCore/jit/ExecutableAllocator.cpp:136`) may be allowed here;
behaviour that depends on them is labelled. No iPhone, no phone time. One tag of WebKit; what an iOS build ships is
closed.
