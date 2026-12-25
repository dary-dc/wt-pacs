# CHANNELS-DESKTOP-REVIEW: findings

Blind review, 2026-12-25, of `docs/app/evidence/channels-desktop.md` (`claude/channels-desktop` 627525365, draft PR 875
into `claude/page-native-channels` 230602b40, which it contains: no conflict). The reviewer wrote none of the work.
Read only: every source below fetched again 2026-12-25 UTC at the commit or page the work names. Nothing built or run.

## What holds (source, re-read)

* **CEF, the no-copy cell (D20, `include/cef_v8.h` at cef 0b90c4d83):** "This is a zero-copy operation - the ArrayBuffer
  uses the memory already allocated by the backing store" (l. 603); "the Data() pointer can be safely read/written from
  any thread" (l. 437); "renderer main thread or WebWorker thread" (l. 436); `added=14600` (l. 445, 611);
  `CreateArrayBuffer`: "NOTE: Always returns nullptr when V8 sandbox is enabled." (l. 580). All verbatim. See m1.
* **WebView2, the no-copy cell (D10):** "Share a shared buffer object with script of the main frame in the WebView";
  `getBuffer()` "returns an ArrayBuffer object with the backing content from the shared buffer"; "Each
  PostSharedBufferToScript will create a separate ArrayBuffer object with its own view of the memory and is separately
  released"; first non-prerelease package listed v1.0.1661.34 (after 1466, 1549, 1619 prerelease). Verbatim.
* **Electron's quotes (D6, D7, D9):** "use V8's memory allocator … will allow you to avoid the copy" (`blog/v8-memory-cage.md`
  l. 64); "will crash at runtime in Electron 20+" (l. 41); "disable the sandbox for specific processes" and "Starting
  from Electron 20, the sandbox is enabled" (`docs/tutorial/sandbox.md` at 54b8578b4, l. 15, 76). Verbatim; but see B1.
* **Absences ("not found", "not used"), each re-searched and holding:**
  Electron on phones: D0 README l. 8, "cross-platform desktop applications"; no phone named. WebView2 shared buffer to a
  worker: the `CoreWebView2DedicatedWorker`, `CoreWebView2SharedWorker` and `CoreWebView2ServiceWorker` API pages list
  `PostWebMessageAsJson`/`AsString` (the shared worker none) and no `PostSharedBufferToScript`, first stable 1.0.4022.49.
  WebView2 on phones: none on D13. CEF on phones: D19, "supported on Windows, macOS and Linux platforms" (about building;
  "not found" is the right word). Qt WebEngine on phones: `qtwebengine-platform-notes.html` lists Windows, Linux, macOS
  only. wry `PostSharedBufferToScript`: `grep -rn SharedBuffer src` at wry 135609ef (0.58.2) gives nothing. WKWebView
  shared memory: *RL* §7.2 at 230602b40, l. 249, "none in 230 public headers (O133)".
* **Other quotes spot-checked, verbatim:** D1 (structured clone, `ipc.md` l. 548–550; "will block the whole renderer",
  `ipc-renderer.md` l. 225), D2 ("possible to send MessagePorts to other frames, or to Web Workers"; `transfer`
  `MessagePortMain[]`), D4 ("register a receiver at renderer process … 1000ms timeout", `docs/api/shared-texture.md`
  l. 47, not the README), D5's six formats, D15–D18 (each `WK_API_AVAILABLE` line and `HAVE_WEBTRANSPORT`'s guard,
  `PlatformHave.h` l. 2071–2074), D25 (l. 1019, 1202–1220, 1260), D26 (`linux-body`, `BUFFER_LEN: usize = 1024`,
  `MemoryInputStream::from_bytes`), D30, D31 ("Since: Qt 6.7"), D33, D34, D35 ("Status Closed / Delivered", "Release
  22"), D36 (`installPixels`; "Pixel with a little endian uint16_t for alpha").
* **Tauri on five systems:** holds at its source, though the page quotes none: tauri `README.md` (branch `dev`), "tao …
  on macOS, Windows, Linux, Android and iOS", and its Platforms table. See B2 for what "alone" claims.
* Nothing outside the brief changed: three files, the evidence page, one sentence of `docs/app/README.md` §5, the line
  doc (7 922 bytes, under 12 288; every line doc within it on the tip).

## Blockers

* **B1. Electron's no-copy cell does not reach the page's script as its sources stand.** D6 gives zero copies into a V8
  buffer *in the world that loaded the addon*; D7 only says the sandbox must be off. With `contextIsolation` on
  (on by default: "Context isolation has been enabled by default since Electron 12", `context-isolation.md` l. 9), the addon loads in the preload's world, and
  `docs/tutorial/context-isolation.md` l. 5: "both your `preload` scripts and Electron's internal logic run in a separate
  context to the website you load"; the page reaches it through `contextBridge`, which the page's own row counts +1
  (D9, *theory*). So the cell's **0** needs context isolation off as well as the sandbox (or `nodeIntegration` in the
  page's world), else it is 1. Wrong where it decides: §The answer 1, §1's addon row, the pros table, the
  `docs/app/README.md` sentence ("Electron unsandboxed"), and the owner's paragraph ("that process's protection switched
  off": two protections). Fix: say both, or count 1 with isolation on; quote `context-isolation.md` l. 5.
* **B2. "Tauri alone keeps the page and the Rust core the same on phones and computers" (`docs/app/README.md` §5;
  the owner's paragraph: "the one tool that also keeps our Rust core the same on all five systems") is not what the page
  shows.** §The answer 5's bullet 1 says any web-view route keeps the page, with "the native part, if any, … Rust
  behind each platform's channel": every web-view route keeps our Rust core too. What only Tauri gives, within the
  shells read, is answer 5's third bullet: page and Rust core **with no second language and one bridge** (Qt WebView,
  for one, keeps the page on the system's web view on phones, D32, and could keep our core behind its C ABI, but adds
  C++ or QML). Fix: carry "with no second language, one bridge" into both sentences, and quote Tauri's five systems
  (README l. 16, §Platforms) on this page rather than through *CP* alone.

## Minors

* **m1.** CEF's **0** holds only if our network or decoder writes into `Data()` itself; the source frames the store as
  where "expensive operations like memcpy" go (l. 437–439), and it "must be created on a thread with a valid V8 isolate"
  (l. 450), a hop to the V8 thread per buffer or a pool. Say "0 if our core writes into the store, else 1", as the
  WebView2 cell already does.
* **m2.** §6's D32 quote, "all web content is displayed using the operating system's web view", is said of iOS only
  ("On iOS, policies dictate that …"); for Android the page says "uses native APIs where appropriate".
* **m3.** WebKitGTK's WebTransport is not merely *not found*: at WebKit d8e21fca1,
  `NetworkProcess/webtransport/NetworkTransportSession.cpp` l. 231–234 returns `nullptr` under `#if !HAVE(WEBTRANSPORT)`,
  and `HAVE_WEBTRANSPORT` is defined only for Apple platforms (`PlatformHave.h` l. 2071–2074). The cell can say so,
  sourced, and §Fixtures can drop it from *Not read*.
* **m4.** The gate's link step: four new unresolved backticked paths on the page's l. 171 (`docs/tutorial/sandbox.md`,
  `docs/api/utility-process.md`, `docs/api/context-bridge.md`, `docs/api/protocol.md`), read as repository paths
  because that source line names no commit; `scripts/check_links.py` gives 7 unresolved against the base's 3. Prefix
  the line with `electron/electron@54b8578b4` as l. 168 does.

## Gate

`scripts/gate.sh --quick --no-browser` stopped at its prerequisites in this container
(`missing client/transport/wasm/pkg/transport_wasm_bg.wasm`), `gate.log` beside this file; the doc steps were run by
hand on the tip: line docs within 12 288 bytes, `check_personal_paths.sh` clean, `check_links.py` as m4. CI's gate did
not run: PR 875 is not into `claude/release-v0`.

## Verdict

Not ready to merge: B1 and B2 (each a sentence or a cell, and its pointer). CHANNELS-DESKTOP-FIX and its review appended.
