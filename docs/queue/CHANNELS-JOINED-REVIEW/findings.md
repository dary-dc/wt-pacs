# CHANNELS-JOINED-REVIEW: findings

*Blind review, 2026-12-25 UTC, of PR 868, `claude/channels-joined` at `eaa5ac374`
(`docs/app/evidence/routes-by-channel.md`, *RBC*), against CHANNELS-JOINED's brief and plan. Read and source checks
only, nothing run. Over 100 sources opened over the four pages (NC `channels-native-code.md`, XP
`channels-cross-platform.md`, EW `engine-without-web-view.md`, WS `routes-wide-search.md`), every absence claim
("not found", "none", "no …") first; the per-claim tables, verbatim quotes and URLs are in [`sources/`](sources/).
Those were opened by three checking agents of this session; the findings below that decide something were opened again
by the reviewer, as marked.*

## What holds

* RBC's RL cells and its §3 restatement of `routes-without-a-link.md` §6 and §7.5 match that page.
* §4's re-fetched quotes hold where opened (JSandbox, WKScriptMessage body types, JNA ~10X, UniFFI vectors, CAMetalLayer
  formats, Flutter's 8-bit texture, JSI, Capacitor, Tauri, Unity, Apple's engine terms, Valdi README, Skip size).
* `client/native/src/paint.rs:193` (`R16Uint`) and `window.rs:370` (`Rgba8Unorm`, `Bgra8Unorm`) as quoted (reviewer).
* Brief items: CHANNELS-DESKTOP and CHANNELS-PORT-TO-WORKER named as owed; `decision.md` one pointer; README and line
  doc one line each. Merged onto `claude/page-native-channels` in a scratch tree: no conflict, line docs within
  12 288 bytes (`docs/lines/app.md` 9 048), links 3 unresolved as on base (reviewer).
* EW's cells in RBC (N-js both forms, the planner) hold; Servo #43779 is open, "Implement WebTransport".

## Blockers: cells whose source does not say it

**B1. Valdi's native-view handover is not "not found"** (WS §3, §5 l.242, §6 l.256–257, l.281; RBC row Valdi,
§3 l.114–118 and the owner's third decision). Valdi's own page, linked from the README WS cites, says it
(reviewer, `https://raw.githubusercontent.com/Snapchat/Valdi/main/docs/docs/native-customviews.md` l.5, fetched
2026-12-25): "Valdi supports injecting native views inside of an existing valdi feature through the `<custom-view>`
element in TSX. This works on all four platforms: iOS (`UIView`), Android (`View`), macOS (`NSView`), and web (DOM
elements)." What stays unread is only a GPU surface (`CAMetalLayer`-backed `UIView`, `SurfaceView`) in it. RBC's
"the step before any trial" is half done, and the owner's "whether Valdi is read next" is put on a false premise.

**B2. Skip's way to host our view is documented** (WS l.192, l.242; RBC row Skip "our wgpu view: **not found** how").
skip.dev/docs/modules/skip-ui/: "ComposeView to render the ContentComposer in the SwiftUI view tree" (any Compose
content, our `SurfaceView` holder included, on Android); a wgpu surface in particular is not shown. RBC l.117 also
changes WS l.259's condition ("It matters if iOS is the first platform") to "only if one SwiftUI code for both phones
is wanted".

**B3. RBC §2 gives UniFFI's Android binding the wrong JNA cost.** It quotes interface mapping's "~10X" for "JNA's
per-call cost on Android under UniFFI", citing NC §1; NC l.23–24 says UniFFI switched to direct mapping in 0.30, and
JNA's FAQ (reviewer, `java-native-access/jna` master `www/FrequentlyAskedQuestions.md` l.190, l.194): "JNA direct
mapping can provide performance near that of custom JNI"; "a speedup of about an order of magnitude moving to JNA
direct mapping, and a factor of two or three moving from there to custom JNI". UniFFI's changelog: "Switch to JNA
direct mapping ([#2229]…)" (l.300). The cell should carry direct mapping's words, not interface mapping's.

**B4. XP's "no UI-thread requirement found" on `JavaScriptReplyProxy` is false** (XP l.293, l.308, and "`resolve`
from our thread" l.30, l.307). Its own source P14 (reviewer,
developer.android.com/reference/androidx/webkit/JavaScriptReplyProxy): "@UiThread public abstract class
JavaScriptReplyProxy". Not in RBC's deciding cells (Capacitor stays out of the front for its JSON), but a "not found"
its cited page contradicts.

## Majors (wrong as worded, conclusion stands)

* **M1.** EW l.27, l.63–64, l.181: "no iOS JIT entitlement found". Apple's BrowserEngineKit page "Protecting code
  compiled just in time" (iOS 17.4) lists `com.apple.security.cs.allow-jit` and `…jit-write-allowlist` for a browser's
  web content extension. It holds for an ordinary App Store app, which is the claim to write.
* **M2.** WS l.143, l.236: Skia's 16-bit single channel "alpha only"; rust-skia's `ColorType` has `R16UNorm` and
  `R16Float` ("Single channel data (16 bits half-float) interpreted as red"). RBC row N-ru's "Skia below wgpu" rests
  on it.
* **M3.** WS l.167 "embedding Godot: not found": LibGodot (godotengine.org/releases/4.6) embeds it, but "The initial
  release supports Linux, Windows, and macOS"; on phones it holds. WS §5–§6 and RBC row Qt/Godot state "converts it to
  float on mobile" where the source says "may be unsupported on mobile or web, and will consequently be converted".
* **M4.** NC l.33, l.89: Metal `r16Unorm` "All" from Apple4, not Apple3 (feature-set table). NC pins: C17's
  raw-window-handle quotes are on `master`, not `v0.6.2`; C3's `native_window_jni.h` path at `4f463a6b` does not
  resolve; C15's `a0c9d51` is wgpu 31.0.0, not 31.0.1. NC l.59, l.139 "attach cost not found": no figure, but jni-rs
  says "Attaching a thread is an expensive operation if it was not already attached"; write "no figure found".
* **M5.** RBC row N-co: "Kotlin → Swift → UniFFI: two bindings" follows NC l.122 and l.130, while XP §8 (l.23 of its
  section) says UniFFI's Swift is not callable from Kotlin, so the binding is a C header plus cinterop. The joined page
  carries one side of a disagreement between its own inputs without saying so.

## Minors (wording, labels, pointers; gathered by the file's minors row)

* RBC row K-f2 calls it "the Home Screen web app"; WS l.114's K-f2 is the TWA, and the row merges the two.
* RBC drops labels its pages carry: N-co's second compositor (*theory*, XP §8), Lynx's custom element and Qt's C ABI
  (*theory*, WS); Lynx's copy theory is WS §3 l.195, not §5, and its iOS `NSData` side is dropped.
* RBC's section pointers: the ~10X quote is NC answer 2, not §1; the planner's "not timed" and Rust form are EW's
  answer, not §4.
* XP: l.361's `process-ipc-message-fn.js:19–20` is line 29; l.363's quote stops before "and WebView2"; l.33 labelled
  *read* is a docs quote; Flutter's "root isolate on the main thread" is the default (merged threads) only.
* NC: C1's `FindClass` sentence is a paraphrase in quote marks; C8's format list is a table, not that sentence; C10's
  "`ByteArray` in Kotlin" is not on the UniFFI pages cited. (An agent also marked C13 "not found": wrong, it is FAQ
  l.190, rechecked above.)
* EW: `ledger()` is `controller.js:531`, not 532; l.25 "three ways" against "Four engines" below.
* WS: GeckoView "JSON" omits primitives and that its messaging is "only available to privileged extensions"; WPE's
  "`evaluateJavascript` found" is not in the README cited; the Home Screen app's "none" is theory, unlabelled.
* **Names** (CLAUDE.md §Names): "CHANNELS-JOINED", a queue row, appears in `docs/` (EW l.36, l.189; XP l.14, l.530).

## Verdict

Not ready to merge: B1–B4 append CHANNELS-JOINED-FIX and its review. The order RBC §3 recommends does not move on
any finding: B1–B2 make Valdi and Skip more readable, not ranked; B3 lowers N-pl's Android binding cost, which only
strengthens item 2.
