# How is a reader on a computer served, with no product for a browser alone?

*Written 2026-12-24 at the owner's word. **Theory only: nothing built or run for this page.** Labels: **source** (quoted
verbatim from the official page named in §Sources, fetched 2026-12-24 UTC), **measured** (a run in this repository,
named with its fixture), **derived** (arithmetic or reading of those), **theory** (reasoned, not checked), **not found**
(looked for on the platform's own pages and not found). Base: `claude/release-v0` `c5089e005` with `claude/app-options`
`3c34c7426`. Phones stay first: this page shapes nothing in the phone's design and says only what carries over.*

**Decides:** how computers are served, and by when that must be decided. The direction it is read under
([`../decision.md`](https://github.com/dary-dc/wt-pacs/blob/claude/native-transport-decision/docs/app/decision.md), open):
on a phone a native part holds the connection, our page keeps the asking, the decoders and the paint; no product for a
reader who has only a browser.

## For the owner, in plain words

A computer is not a phone for the one thing the native part is for. A workstation on a cable does not change network,
and a laptop does so a few times a day, at a sleep or a move between rooms, where today's page re-dials (*theory*: no
count of a reader's changes exists). So on a computer the app's reason is not the network; it is that we decided not to
ship a product for a browser alone.

Of the ways that put our page in an app, two carry it unchanged on every system: **Electron**, which ships its own
Chromium, the engine our page is measured in, and whose page already dials WebTransport and the WebSocket by itself, so
it needs no native part at all; and **Tauri 2**, whose page runs in the system's web view and whose own code is Rust,
the language of the native client we already have. Tauri is small, but on a Mac its web view is Safari's engine, whose
paint stalled 13 to 17 seconds on test Macs (*measured* on test machines, not readers') until PR 796's hand-off, which
never stalled there (*measured*; *added 2026-12-26*, [`page-paint-on-iphone.md`](page-paint-on-iphone.md) §2), and on Linux its web view has
no WebTransport, so our page would take its WebSocket there (*theory*; *corrected 2026-12-25, [`computer-native-reasons.md`](computer-native-reasons.md) §6*: it read that the page does not run
on Linux as shipped, but the page has not needed shared memory since `ad333f40f`). Electron is large and we ship its Chromium's
security updates ourselves.

The phone's app on a Mac (an iPad app on Apple silicon) is free if the iPhone app exists, but brings Safari's engine;
Android apps on Windows ended in March 2025. A browser with a small local program is the hardest to install and asks a
permission prompt in Chrome. Keeping the browser for computers costs no new code: the page and its WebSocket are kept
anyway, as the way back and for networks that block UDP; its cost is that the browser stays a product we support.

**My recommendation, provisional:** computers can wait for the phones. Nothing the phone's design does closes a door
here, as long as the page stays a page. When computers are decided, Electron on Windows (Windows leads on computers,
and two reading-workstation sheets ask for Windows 11) is the way that keeps today's measured engine; Tauri is the way if
the phone's network part is written in Rust and size or the shipped Chromium matters more than Safari's paint on a Mac.

## 1. What a computer asks of an app

* **The page's needs** are those of the browser's viewer ([`../../decode/engines.md`](../../decode/engines.md) rows 1–12):
  WebAssembly with SIMD, a cross-origin isolated page for `SharedArrayBuffer`, WebGL2 on an `OffscreenCanvas`, and
  WebTransport or the WebSocket. Chromium has every row measured (*measured*, engines.md §So); Safari on macOS none,
  and its runs since show the paint hold below; WebKitGTK leaves `SharedArrayBuffer` off as shipped (*measured* twice,
  engines.md note 5), which the page no longer needs (`ad333f40f`, 2026-12-22; *corrected 2026-12-25, [`computer-native-reasons.md`](computer-native-reasons.md) §6*).
* **Network change on a computer** (*theory*, no source counts it): a wired workstation does not change network while a
  reader reads; a laptop at sleep and wake, a dock, a move out of one network's reach. Roaming between
  access points of one hospital network keeps the address in the common case (*theory*, no source fetched). The page's
  re-dial covers each; its wait on the phone was 1.6–2.7 s on Wi-Fi lost (*measured*, one phone, a lab page asking one
  frame at a time, a stand-in, [`../README.md`](../README.md) §Open 1). So a computer needs **no native part for the
  network**, and any way below may use the page's own transport (*derived* from the two above).
* **Managed computers.** Microsoft's device manager deploys, among others, "a Windows installation file with the
  extension **.msi**, **.appx**, **.appxbundle**, **.msix**, and **.msixbundle**", a Win32 app as **.intunewin**, and
  macOS **.pkg** and **.dmg** (*source*, S9). For an in-house app, "You must update the app" (S9). A Mac app outside the
  App Store: "Beginning in macOS 10.15, all software built after June 1, 2019, and distributed with Developer ID must be
  notarized" (*source*, S7). Windows: "Both Windows and macOS prevent users from running unsigned applications"
  (*source*, S3). Whether hospitals allow per-user installs: **not found** (no official count).
* **Systems.** Windows is 65–77 % of computers' page views in every region counted, macOS 16.1–26.0 %, Linux 4.85–6.12 %
  (*source*, StatCounter, read 2026-12-24 in
  [`readers-devices.md`](https://github.com/dary-dc/wt-pacs/blob/claude/readers-devices/docs/app/evidence/readers-devices.md)
  §Computers); the two reading-workstation requirement sheets found ask for Windows 11, one admitting macOS 15
  (same page). Two sheets are not a survey.

## 2. Each way

### 2.1 Electron

* **How it works.** "By embedding Chromium and Node.js into its binary", for "Windows, macOS, and Linux" (*source*, S1).
  "Electron inherits its multi-process architecture from Chromium"; "The main process runs in a Node.js environment";
  "Each Electron app spawns a separate renderer process for each open BrowserWindow" (*source*, S2).
* **Engine.** Its own Chromium on every system: the engine where every row our page stands on is measured (*derived*,
  §1). "Electron targets Chromium even-number versions, releasing every 8 weeks"; "The latest three stable major
  versions are supported" (*source*, S4).
* **Network part.** None needed: the page dials WebTransport and its WebSocket as in Chrome
  ([`../../native/evidence/app-shell-options.md`](https://github.com/dary-dc/wt-pacs/blob/claude/app-shell-options/docs/native/evidence/app-shell-options.md)
  §The answer, Electron's row). If one is wanted, the phone's part carries over only if it is Rust (as a native Node
  module, not read) or a separate process; Kotlin or Swift do not run here (*theory*).
* **Memory, size, update.** One more browser on the computer: a main, a GPU and a renderer process at least (*theory*
  from S2); on Android the page in Chrome used 1.01–1.05 × the page in an app's web view (*measured*, **unreviewed**,
  one emulator, `../decision.md` §4), so Electron's renderer is about Chrome's tab (*theory*); its size on disk: **not
  found** on Electron's pages. Updates: "Currently, only macOS and Windows are supported"; on Linux "use the
  distribution's package manager"; "Your application must be signed for automatic updates on macOS" (*source*, S5).
  Each Chromium security fix reaches readers only through our release (*derived* from S4).
* **Signing, managed computers.** Signing on both (S3); an installer of the device manager's kinds (S9) is ours to
  build; Squirrel's per-user install on Windows (S5) against a hospital's policy: **not found**.
* **Pros:** the measured engine everywhere; no native part; one engine on all three systems. **Cons:** the largest
  install; we ship Chromium's fixes; desktop only, so a second shell beside the phone's. **Refuted if** a hospital's
  managed Windows refuses it where it takes a system web view app, or the page in Electron stops where Chrome does not.

### 2.2 Tauri 2

* **How it works.** "a framework for building tiny, fast binaries for all major desktop and mobile platforms"; "a
  minimal Tauri app can be less than 600KB in size"; Rust for the app's own code (*source*, S6).
* **Engine.** "Tauri uses WebView2 which is based on Microsoft Edge and therefore Chromium"; "Tauri uses WebKit on macOS
  (through WKWebView)", "unsupported macOS versions do not receive WebKit updates"; Linux "through `webkit2gtk`",
  versions by distribution (*source*, S8). So Windows is Chromium; a Mac is Safari's engine, where Safari 27.2 on two
  macOS runner images held the view worker about 15 s after a paint and lost the WebGL2 context (*measured*, virtual
  GPUs, [`../../client/design.md`](../../client/design.md) §Open, Safari holds the view worker); Linux's WebKitGTK leaves
  `SharedArrayBuffer` off (*measured*, §1), which the page no longer needs, and compiles no WebTransport, so the page
  would take its WebSocket there (*theory*, not run; *corrected 2026-12-25, [`computer-native-reasons.md`](computer-native-reasons.md) §6*: it read "so the page does not run there as shipped").
* **Network part.** Rust in the app's own process: if the phone's part is Rust (quinn, as `client/native` already
  holds a session), it carries over unchanged; if it is Kotlin or Swift, it does not (*theory*). Not needed for the
  network (§1).
* **Memory, size, update.** The system web view's processes (*theory*); the installer's WebView2 choices add 0 MB
  (download), about 1.8 MB (bootstrapper), about 127 MB (offline) or about 180 MB (a fixed version) (*source*, S10). Its
  updater needs "a signature to verify that the update is from a trusted source. This cannot be disabled" (*source*,
  S11). WebView2 itself "updates automatically", unless "an IT Admin disables updating" (*source*, S12).
* **Signing, managed computers.** MSI by WiX or an NSIS setup, NSIS per-user by default "instead of `C:/Program
  Files`", or per-machine (*source*, S10); MSI is a kind the device manager deploys (S9).
* **Pros:** small; Rust, our language; the same shell names phones and computers (app-shell-options §The answer).
  **Cons:** three engines; Safari's paint hold on a Mac; on Linux the WebSocket only (corrected 2026-12-25: it read "Linux out as shipped"). **Refuted if** the page holds on a real
  Mac's WKWebView as on the runners, with no workaround the page can take.

### 2.3 The system's web view held directly (WebView2, WKWebView)

* **How it works.** A small native window per system holding the system web view: WebView2 on Windows from C++ or .NET,
  WKWebView on macOS from Swift. On Windows: "The Evergreen WebView2 Runtime will be included as part of the Windows 11
  operating system"; Evergreen "updates automatically without requiring any action from you"; the Fixed Version
  "binaries are over 250 MB" (*source*, S12).
* **Engine.** As Tauri's on each system (S8, S12).
* **Network part.** In the host's language: on a Mac the iPhone's Swift part might be shared (*theory*); on Windows,
  C# or C++, a third language, or Rust behind a library (*theory*).
* **Pros:** the smallest dependency set. **Cons:** a project per system in its own language, the work Tauri does for us
  done by hand (app-shell-options §The answer); the same engines as Tauri. **Refuted if** Tauri covers every need: it
  then does the same with one project.

### 2.4 A browser with a small local program

* **How it works.** The reader opens the viewer in a browser; a program installed on the computer holds the native
  connection and serves the page on the loopback, as the Android loopback way does (*WA* §5).
* **Engine.** The reader's browser (Chrome, Edge, Firefox, Safari): our page as today.
* **The catch.** Chrome's Local Network Access "restricts the ability of websites to send requests to servers on a
  user's local network", loopback included, behind a permission prompt from Chrome 142, with an enterprise policy
  planned (*source*, S13). Firefox's and Safari's rules for a public page to the loopback: **not found** here.
* **Pros:** no window of our own. **Cons:** two things to install and keep running; a prompt; the browser's rules
  decide; it is the browser product with an extra program, which the direction declines. **Refuted** already by §1:
  the program would hold a network part a computer does not need.

### 2.5 The phone's app run on the computer

* **A Mac.** "iOS apps on Mac runs your unmodified iPhone and iPad apps on Apple silicon with no porting process"; one
  may "opt out of running your iOS app in macOS" (*source*, S14). Intel Macs only through Mac Catalyst, a build of its
  own (S14). Its web view is WKWebView, Safari's engine (*theory*: the iOS web view), so the iPhone's page limits come
  with it: the page on the app's scheme never cross-origin isolated (*measured*, simulator,
  [`../../native/evidence/ios-shell.md`](../../native/evidence/ios-shell.md)), and the paint hold of 2.2.
* **Windows.** "Starting March 5, 2025, Windows Subsystem for Android™ and the Amazon Appstore are no longer available
  in the Microsoft Store" (*source*, S15). No official way found to run an Android app on Windows today.
* **Pros:** no work on a Mac once the iPhone app exists. **Cons:** Macs only, Apple silicon only, iPhone's limits.
  **Refuted if** the iPhone app is not built first (`../decision.md`: iOS decided after a sitting).

### 2.6 No computers in the first version

* Readers on computers wait for the second version, or use the released web viewer until it is retired (*theory*).
* **Pros:** nothing built; the phones' app ships first, as the rule asks. **Cons:** readers on workstations, which the
  two requirement sheets suggest are the reading room's (§1), are left on the old viewer. **Refuted if** the readers'
  own count shows most reading on computers (the visit reports' command exists and has not been run).

### 2.7 The browser kept for computers only (the option the owner leans against)

* **How it works.** Today's viewer, today's page, in the reader's browser.
* **Its cost, plainly.** No new code: the page, its WebTransport and its WebSocket are kept anyway, as the way back and
  for networks that block UDP (the owner's note, 2026-12-24). What it keeps alive (*derived*): the browser as a supported
  product, tested in each browser it names; the WebTransport pieces the native phones would let go (its session layer,
  the transport file and its certificate hash), unless computers' browsers use the WebSocket only, which the page
  already does on a refusal. The server pays any QUIC 5.4–25.9 × the WebSocket's processor time a MB in its own
  process (*measured*, runners, [`routes-compared.md`](routes-compared.md)), so a computer on the WebSocket costs the
  server less, not more.
* **Pros:** zero install, zero signing, every system with a browser. **Cons:** a second product to support beside the
  app; the browser's re-dial at each change (rare, §1); Safari's paint hold on a Mac as in every Mac way but Electron.
  **Refuted if** the owner's rule stands as written: no product for a browser alone.

## 3. The ways side by side

| way | Windows | macOS | Linux | engine | network part | ours added | installs as |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Electron | yes | yes | yes, no updater | own Chromium (measured engine) | none needed | a shell, its Chromium's updates | installer we build (S3, S5) |
| Tauri 2 | WebView2 (Chromium) | WKWebView (Safari's hold, *measured*) | WebKitGTK, the WebSocket only (*theory*; corrected 2026-12-25: it read "page off") | the system's | Rust: the phone's if Rust | a Rust shell | MSI or NSIS (S10) |
| system web view direct | WebView2 | WKWebView | — | the system's | host's language | a project per system | ours |
| browser + local program | yes | yes | yes | the reader's browser | needed, unneeded (§1) | a program, a prompt (S13) | a program |
| phone's app on the computer | **no** (S15) | Apple silicon (S14) | no | WKWebView | the iPhone's | nothing | Mac App Store |
| none in version 1 | — | — | — | — | — | nothing | — |
| browser kept | yes | yes | yes | the reader's browser | none | nothing | nothing |

## 4. When it must be decided

* **Not before the phone's network part is chosen** (*derived*): only the part's language changes which computer way is
  cheapest (Rust carries to Tauri; Swift to the Mac's iPhone app; Kotlin to none), and §1 says a computer needs no part.
* **Before the released web viewer is retired**, since the browser is computers' only way until then (*derived*).
* **What decides it:** the readers' own count of computers against phones (not yet run on any deployment); and, if
  Tauri or any Mac way leads, the page's paint in a real Mac's WKWebView (*measured* only on runners' virtual GPUs).
* **What it does not touch:** the phone's design. Every way here takes the page as it is; none asks the page to change
  but the Mac's WebKit hold, which the phone's iOS case asks first.

## Fixtures and limits

Nothing run for this page. The measured claims it cites: Chromium's rows on headless cloud hosts and runners; Safari
27.2 on two GitHub macOS images with virtual GPUs; WebKitGTK 2.52.6; one Android 16 emulator, software paint (the
Chrome-to-web-view ratio, **unreviewed**); one phone on one home link (the re-dial wait, a stand-in page). No real Mac,
no Windows machine, no managed hospital computer, no reader's count of devices. Official pages are as fetched on
2026-12-24 and change without notice; a small model extracted the quotations and they should be checked word for word
against the page before they are cited again.

## Sources (fetched 2026-12-24 UTC)

* S1 Electron, introduction: <https://www.electronjs.org/docs/latest/>
* S2 Electron, process model: <https://www.electronjs.org/docs/latest/tutorial/process-model>
* S3 Electron, code signing: <https://www.electronjs.org/docs/latest/tutorial/code-signing>
* S4 Electron, timelines: <https://www.electronjs.org/docs/latest/tutorial/electron-timelines>
* S5 Electron, `autoUpdater`: <https://www.electronjs.org/docs/latest/api/auto-updater>
* S6 Tauri 2, what is Tauri: <https://v2.tauri.app/start/>
* S7 Apple, notarizing macOS software before distribution: <https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution>
* S8 Tauri 2, webview versions: <https://v2.tauri.app/reference/webview-versions/>
* S9 Microsoft Intune, add apps: <https://learn.microsoft.com/en-us/intune/intune-service/apps/apps-add>
* S10 Tauri 2, Windows installer: <https://v2.tauri.app/distribute/windows-installer/>
* S11 Tauri 2, updater plugin: <https://v2.tauri.app/plugin/updater/>
* S12 Microsoft, distribute your app and the WebView2 Runtime (updated 2026-10-02): <https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution>
* S13 Chrome for Developers, Local Network Access (2025-06-09, updated for Chrome 142): <https://developer.chrome.com/blog/local-network-access>
* S14 Apple, running your iOS apps in macOS: <https://developer.apple.com/documentation/apple-silicon/running-your-ios-apps-in-macos>
* S15 Microsoft, Windows Subsystem for Android (updated 2025-07-11): <https://learn.microsoft.com/en-us/windows/android/wsa/>
