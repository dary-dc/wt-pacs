# CHANNELS-JOINED-FIX-REVIEW: findings

*Blind review, 2026-12-25 UTC, of PR 868, `claude/channels-joined` at `d7297b7b0` (fix commits `ead3014d0..d7297b7b0`
over the reviewed `eaa5ac374`), against `docs/queue/CHANNELS-JOINED-REVIEW/findings.md` B1–B4, M1–M5. Read and source
checks only; every deciding source fetched again by the reviewer on 2026-12-25, nothing run or measured.*

## Nothing else changed

`git diff eaa5ac374 d7297b7b0`: six files, 89+/53−. Every hunk in the five evidence pages maps to one finding (B1:
RBC Valdi row, §3, limits, plain prose, owner's decision; WS §3, table, §6 item, §7 "to read next". B2: RBC Skip row,
§3, §4 quote; WS §3, table. B3: RBC N-pl cell, §2, §4 rows. B4: XP l.30, l.293, (2). M1: EW l.27, l.63–68, S16, l.190.
M2: WS l.143, table; RBC N-ru. M3: WS l.170, table, §7; RBC Qt/Godot. M4: NC l.33, l.59, l.89, l.138, C3, C15, C17.
M5: XP §8; RBC N-co, plain prose l.169). The sixth file is `docs/lines/app.md`, one entry. No route is reordered, as the
fix says. No queue-row name added to `docs/`.

## Each finding against its source (fetched 2026-12-25)

| | source | its words | closed |
| --- | --- | --- | --- |
| B1 | Snapchat/Valdi `docs/docs/native-customviews.md` (main) l.5 | "This works on all four platforms: iOS (`UIView`), Android (`View`), macOS (`NSView`), and web (DOM elements)." | yes |
| B2 | skip.dev/docs/modules/skip-ui/ | "ComposeView is an Android-only SwiftUI view that you can use to embed Compose directly into your SwiftUI view tree." RBC l.117's condition is WS's again ("if iOS is the first platform") | yes (m1) |
| B3 | jna `www/FrequentlyAskedQuestions.md` (master) l.190, l.194; uniffi-rs `CHANGELOG.md` l.300 under "v0.30.0" (l.279) | "JNA direct mapping can provide performance near that of custom JNI"; "a speedup of about an order of magnitude moving to JNA direct mapping, and a factor of two or three moving from there to custom JNI"; "Switch to JNA direct mapping" | yes |
| B4 | developer.android.com `JavaScriptReplyProxy`; capacitor `MessageHandler.java` (main) l.92–99, `PluginCall.java` l.47–49 | "@UiThread public abstract class JavaScriptReplyProxy"; `resolve` → `sendResponseMessage` → `javaScriptReplyProxy.postMessage(data.toString())` with no post; only the legacy path posts (l.115) | yes |
| M1 | BrowserEngineKit "Protecting code compiled just in time" (JSON data); BrowserEngineKit's platforms "iOS 17.4" | "Add the following entitlements to your web content extension’s target, setting their values to true"; "…add both the com.apple.security.cs.allow-jit and com.apple.security.cs.jit-write-allowlist entitlements, each with the value true" | yes (m4) |
| M2 | rust-skia `ColorType`; google/skia `include/core/SkColorType.h` (main) l.124–127 | `R16UNorm`, `R16Float` "(16 bits half-float) interpreted as red"; "Single channel data (16 bits) interpreted as red. G and B are forced to 0, alpha is forced to opaque." | yes |
| M3 | godotengine.org/releases/4.6/; godot `doc/classes/Image.xml` (master) l.789 | "you can now embed the engine directly into your own applications"; "The initial release supports Linux, Windows, and macOS"; "It may be unsupported on mobile or web, and will consequently be converted to [constant FORMAT_RF]" | yes |
| M4 | Metal-Feature-Set-Tables.pdf, ordinary 16-bit formats; frameworks/native `4f463a6b`; wgpu `a0c9d51` `Cargo.toml` and tags; raw-window-handle `1b859486` and `v0.6.2`; jni-rs `v0.22.5` `crates/jni/src/vm/java_vm.rs` | R16Unorm: Apple2, Apple3 "Filter Write Color MSAA Blend", Apple4 on "All"; `include/android/native_window_jni.h` resolves at the repo root (not under `libs/nativewindow/include/`, which has no such file); `version = "31.0.0"`, v31.0.0 is `a2491cf`, v31.0.1 `c1581b3`; "Android native objects are thread-safe by default" and "can only be safely used from the main thread" in `1b859486`, absent from v0.6.2; l.509 "Attaching a thread is an expensive operation if it was not already attached" | yes (m3) |
| M5 | `lab/compose-app/…/App.kt`, `lab/compose-app/ios/app/App.swift` on the branch | `interface Core {` (l.18); `final class SwiftCore: NSObject, Core {` (l.8) | yes (m2) |

Scratch merge of `d7297b7b0` onto `claude/page-native-channels`: no conflict; line docs within 12 288 bytes
(`docs/lines/app.md` 9 250); `scripts/check_links.py` 3 unresolved, the same 3 as on the base; comment budget green.
The gate's other steps not run here (a docs-only change; `client/transport/wasm/pkg` not built in this container); CI did
not run (the PR is into `claude/page-native-channels`, not `claude/release-v0`).

## Minors (wording, labels, pointers; for the file's minors row; none blocks)

* **m1.** RBC's Skip row and WS's Skip table cell label "our view in a `ComposeView` on Android" *source*; the source
  shows Compose in SwiftUI, and WS §3's own text calls our `SurfaceView` there *theory*. Write *theory* in both cells.
* **m2.** XP §8's pointer `App.kt:17` is the doc comment; `interface Core` is l.18.
* **m3.** NC C3 lists `include/android/native_window_jni.h` after `libs/nativewindow/…` paths: it is the repository
  root's `include/`; say "repo root".
* **m4.** EW's S16 second quote drops its condition, "If you use `pthread_jit_write_with_callback_np()` … instead of
  `be_memory_inline_jit_restrict_rwx_to_rx_with_witness()`"; the plain list is `extended-virtual-addressing` and
  `allow-jit`. The conclusion (no JIT for an ordinary App Store app) is unchanged.

## Verdict

B1–B4 and M1–M5 closed against their sources; nothing else in the five pages changed; no blocker.
ready to merge: claude/channels-joined, d7297b7b0 (into `claude/page-native-channels`; not merged by this row).
