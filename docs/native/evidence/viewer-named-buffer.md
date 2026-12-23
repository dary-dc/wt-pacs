# Does an iOS 27 app need a scheme handler to hand the viewer its frames, or does a named buffer do it?

**Not run (2026-12-23): GitHub's standard macOS runners give no iOS 27 simulator and no Xcode 27.** The question stays
open; until it is run, iOS keeps the scheme ([`viewer-without-socket.md`](viewer-without-socket.md)).

## The decision

* **Yes, the buffer carries the viewer exactly, away and back included, and memory settles after 2 fills**: on iOS 27
  the app hands frames to the page with no scheme handler and no request a frame; the scheme stays for iOS 26.
* **No** (a frame lost or changed, the app's return breaks it, or memory grows with each fill): the scheme stays on every
  iOS version.

Behaviour only: no time from a simulator is a phone's (the copy loop's time a frame is owed on an iPhone,
[`ways-into-an-app.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-options/docs/app/evidence/ways-into-an-app.md) §5.3, on `claude/app-options`).

## What would run (*derived*, not built)

The page's `app` client already takes a `port:` link (`client/transport/ts/app-session.ts`, `portLink`): text and
`ArrayBuffer` messages on a `MessagePort` the app gave the page, as Android's shell does. On iOS a document-start script
in the page's world would hold the other end of that port on the page's main thread:

* page to app: a dial and each ask on a `WKScriptMessageHandler`, the page naming the session itself;
* app to page: each relay message added with `addBuffer:name:contentWorld:` to `.page` (the `NSData` form, one copy in the
  app's process), named to the page by `callAsyncJavaScript`, read as `window.webkit.buffers[name].asLatin1String()`
  into a `Uint8Array` one character a byte, posted to the port with the buffer transferred, and removed with
  `removeBufferWithName:contentWorld:` once the call returns.

The product's code would not change; `lab/viewer-shell/ios/Shell.swift` would gain the handler and the script, guarded by
`#available(iOS 27, *)`. Sources (WebKit at `c6cb3010c`): `WKUserContentController.h` 145–158, the API available
`ios(27.0)`; `WebKitBufferNamespace.idl`, `getter WebKitBuffer ([AtomString] DOMString name)`; `WebKitBuffer.idl`,
`DOMString asUTF16String(); DOMString asLatin1String();`.

## The runners (*measured*, 2026-12-23)

Run 51389423051 at `f4fe444cc` (`.github/workflows/app-trial-named-buffer.yml`), raw rows in
[`viewer-named-buffer/runners-51389423051-f4fe444cc/`](viewer-named-buffer/runners-51389423051-f4fe444cc/). Quoted from
the logs:

| runner | macOS | newest Xcode | `xcrun simctl list runtimes`, iOS |
| --- | --- | --- | --- |
| `macos-26` | `ProductVersion: 26.7.3` | `/Applications/Xcode_26.6.app`, default `Xcode 26.6`, SDK `26.5` | `iOS 26.2 (26.2 - 23C54)`, `iOS 26.4 (26.4.1 - 23E254a)`, `iOS 26.5 (26.5 - 23F77)` |
| `macos-latest` | `ProductVersion: 26.7.3` | as `macos-26` | as `macos-26` |
| `macos-15` | `ProductVersion: 15.8.3` | `/Applications/Xcode_26.3.app`, default `Xcode 16.4` | `iOS 18.5`, `iOS 18.6`, `iOS 26.0 (26.0.1 - 23A8464)`, `iOS 26.1`, `iOS 26.2` |

No Xcode carries the iOS 27 SDK, so neither the API (`ios(27.0)`) nor an iOS 27 runtime is there; a runtime cannot be
downloaded by an Xcode that predates it. Scope: GitHub's standard runners on 2026-12-23; larger runners and a Mac of our
own were not tried (the queue allows only the standard ones).

**What unblocks it:** an Xcode 27 image on GitHub's `macos-26` runners; the probe above, rerun, says when.

## For the owner

We wanted to know whether, from iOS 27, the app could pass the viewer its images through Apple's new "named buffer"
instead of the web address it answers itself today. We could not try it: the Mac machines GitHub lends us stop at iOS
26.5 and have no tools for iOS 27 yet. Nothing changes until they do; iOS keeps today's way, which works. The way to
try it is written down above, and needs no change to the viewer itself.
