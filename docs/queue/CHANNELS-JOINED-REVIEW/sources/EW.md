# EW — docs/app/evidence/engine-without-web-view.md (at eaa5ac374), blind source check, 2026-12-25

Apple pages read through their `tutorials/data/documentation/...json` form. Quotes below are verbatim from the fetched bytes (tags stripped).

## Absence claims

| # | claim (EW:line) | source | verdict | verbatim quote / finding |
| --- | --- | --- | --- | --- |
| A1 | "the only JIT entitlement Apple documents is macOS's (S1)" (27); "No iOS counterpart was found on Apple's pages (**not found**)" (63–64); plain words "documents the permission for Macs alone" (181) | S1 developer.apple.com/.../com.apple.security.cs.allow-jit (JSON) | S1 SAYS what it is quoted for; **the absence is CONTRADICTED by my own search** | S1: abstract "A Boolean value that indicates whether the app may create writable and executable memory using the `MAP_JIT` flag."; platforms `[{'introducedAt': '10.7', 'name': 'macOS'}]`. But Apple's BrowserEngineKit page https://developer.apple.com/documentation/browserenginekit/protecting-code-compiled-just-in-time (BrowserEngineKit: iOS 17.4, iPadOS 18.0) says: "Add JIT entitlements" … "Add the following entitlements to your web content extension's target, setting their values to true:" and names `com.apple.security.cs.allow-jit` and `com.apple.security.cs.jit-write-allowlist`; the entitlement `com.apple.developer.web-browser-engine.webcontent` is iOS 17.4 / iPadOS 17.4: "An entitlement that grants an alternative browser engine's extension the ability to manage web content." So Apple does document a JIT path on iOS, restricted to alternative-browser-engine extensions. The conclusion for an ordinary App Store app likely stands, but "only … macOS's" and "No iOS counterpart … not found" are wrong as worded. |
| A2 | `com.apple.developer.cs.allow-jit` page: HTTP 404 (132) | same JSON path | SAYS | HTTP 404 reproduced |
| A3 | V8 on iOS: no machine code; iOS among platforms that "prohibit write access to executable memory…" (28–29, 46) | S3 https://v8.dev/blog/jitless | SAYS | "Some platforms (e.g. iOS, smart TVs, game consoles) prohibit write access to executable memory for non-privileged applications, and it has thus been impossible to use V8 there so far"; "When V8 is started with the --jitless flag, V8 runs without any runtime allocation of executable memory."; "all JS user code runs through the Ignition interpreter"; dated "13 March 2019" |
| A4 | QuickJS: machine code "none anywhere: a 'Fast interpreter'" (46–47) | S4 https://bellard.org/quickjs/ | SAYS (the quote); "none anywhere" is inference | "Fast interpreter with very low startup time" |
| A5 | QuickJS WebAssembly **not found** (S4, S5) (48) | S4; S5 quickjs.h, quickjs-libc.c at master | SAYS (absence confirmed) | my grep for `wasm`/`WebAssembly`: 0 hits in the page, `quickjs.h`, `quickjs-libc.c` |
| A6 | V8 jitless: "WebAssembly is currently unsupported", as of 2019 (48) | S3 | SAYS | "WebAssembly is currently unsupported, but interpretation is also in the realm of possibility." |
| A7 | Hermes: no JIT on Android (*theory*: none named in S6) (47) | S6 jsi.h at main | SAYS (absence) | 0 hits for `jit` in `jsi.h`; also 0 in Hermes main `CMakeLists.txt` (my search). Labelled theory; fine |
| A8 | Android's JavaScriptEngine "**no**: 'a connection to an isolated process'" (45), native functions "**no**" (50), bytes "**no**" (51) | WA O95 → https://developer.android.com/reference/androidx/javascriptengine/JavaScriptSandbox | SAYS | "JavaScriptSandbox represents a connection to an isolated process. The isolated process is exclusive to the calling app" (in-repo WA:1063 also carries it) |
| A9 | Hermes ECMAScript "after a transpile": classes "Planned", ES modules "In Progress" (52) | S7 hermes main `doc/Features.md` | SAYS | line 32 "### In Progress", 35 "- ES modules (`import` and `export`)"; 40 "### Planned", 42 "- Classes and method definitions" |
| A10 | V8 "no maintained mobile build found"; `react-native-v8` last 2024-08-20 (55–56) | S13 registry.npmjs.org | SAYS the dates | `v8-android-jit-nointl` latest 11.1000.4, 2023-08-20T03:55:44Z, unpackedSize 23561499; `react-native-v8` 2.5.1, 2024-08-20T18:29:21Z |
| A11 | JSC on Android "stale": jsc-android last 250231.0.0 on 2023-02-05 (26, 55) | S12 registry.npmjs.org/jsc-android | SAYS | latest 250231.0.0, time 2023-02-05T14:42:25Z, unpackedSize 32777777 |
| A12 | JSC iOS workers "none" (49) | WA O90 (in repo: WA:1058) | SAYS (in WA) | WA O90: "concurrent JavaScript execution supported by allocating separate instances of JSVirtualMachine" (original Apple/WebKit file not opened by me) |
| A13 | clock.js "holds `performance` and `setTimeout` only" (111) | repo `client/view/clock.js` | SAYS | only hits: line 4 `performance.timeOrigin + performance.now()`, lines 50/52 `setTimeout`; no rAF, MessageChannel, SharedArrayBuffer, Atomics |

## Positive claims, further sources

| # | claim (EW:line) | source | verdict | verbatim quote |
| --- | --- | --- | --- | --- |
| P1 | App Review 2.5.2 quote; "Last Updated October 16, 2026" (59–61) | S2 developer.apple.com/app-store/review/guidelines/ | SAYS | "Apps should be self-contained in their bundles, and may not read or write data outside the designated container area, nor may they download, install, or execute code which introduces or changes features or functionality of the app, including other apps."; "Last Updated: October 16, 2026" |
| P2 | QuickJS ES2025, "few C files…367 KiB", MIT, 2026-06-04 (45, 52, 53, 55, 57) | S4 | SAYS | "It supports the ES2025 specification."; "Small and easily embeddable: just a few C files, no external dependency, 367 KiB of x86 code for a simple hello world program."; "QuickJS is released under the MIT license"; "2026-06-04: New release" |
| P3 | `JS_NewArrayBuffer(ctx, buf, len, free_func, opaque, is_shared)` at quickjs.h 918; Worker 3700, `pthread_create` 3846 (49, 51) | S5 raw quickjs master | SAYS | quickjs.h 917–920 `typedef void JSFreeArrayBufferDataFunc(...)`, `JSValue JS_NewArrayBuffer(JSContext *ctx, uint8_t *buf, size_t len, JSFreeArrayBufferDataFunc *free_func, void *opaque, JS_BOOL is_shared);`; libc 3700 `"Worker",`; 3846 `ret = pthread_create(&tid, &attr, worker_func, args);` |
| P4 | Hermes JSI 167/566/637–643 (51) | S6 jsi.h main | SAYS | 167 `class JSI_EXPORT MutableBuffer {`; 566–567 `virtual ArrayBuffer createArrayBuffer(` / `std::shared_ptr<MutableBuffer> buffer) = 0;`; 639 "MutableBuffer directly points to \p arrayBuffer's data instead of copying the data over" |
| P5 | V8 BackingStore 440–448 (51) | S10 v8 main include/v8-array-buffer.h | SAYS | 440–441 "Returns a new standalone BackingStore that takes over the ownership of the given buffer." |
| P6 | V8 embed: isolates, function templates (49–50) | S9 v8.dev/docs/embed | SAYS (terms present) | "function template" and "isolate" occur |
| P7 | JavaScriptEngine AAR 104 765 bytes (53) | S8 dl.google.com …/javascriptengine-1.1.1.aar | SAYS | `content-length: 104765` |
| P8 | JavaScriptEngine 1.1.1 on 2026-09-23; 1.2.0-alpha01 (55–56) | WA O96 → developer.android.com/jetpack/androidx/releases/javascriptengine | SAYS | dates on page: "September 23, 2026" (1.1.1), "November 18, 2026" (1.2.0-alpha01) |
| P9 | jsc-android built from a GTK WebKit branch (S11) | S11 jsc-android-buildscripts README | SAYS | "it relies on CMake build scripts maintained in a GTK branch of WebKit"; "On load, JSC prints the version out to logcat" |
| P10 | `@react-native-community/javascriptcore` 0.2.0 on 2025-03-24; README quotes (55, S14) | S14 registry | SAYS | 0.2.0, 2025-03-24T09:22:33Z; "JavaScriptCore has been extracted from core react-native"; "This library only supports React Native 0.79 and above with new architect[ure]" (page's quote truncates before "with new architecture") |
| P11 | quickjs-ng "after it went dormant" (55) | S15 quickjs-ng README | SAYS | "This project is a _fork_ of the [original QuickJS project] by Fabrice Bellard and Charlie Gordon, after it went dormant, with the intent of reigniting its development." |
| P12 | scan totals 1 118 / 207 / 831 / 3 866 (19–21) | repo `engine-without-web-view/by-file.md` 59–62 | SAYS | "unchanged: 1118 code lines", "unchanged, over host globals: 207", "an import touches the page: 831", "touches the page: 3866" |
| P13 | `ledger()` at `controller.js:532` (105) | repo client/view/controller.js | SAYS, off by one | `async ledger(` is line 531; line 532 is its `import("../decode/wasm-glue.js")` |

Sources opened for EW: S1, S1's 404 sibling, S2, S3, S4, S5 (2 files), S6, S7, S8, S9, S10, S11, S12, S13 (2), S14, S15, O95, O96, BrowserEngineKit (3 pages), Hermes CMakeLists, repo files.

## Other findings on EW

* Internal inconsistency: answer (25) "One engine on both phones exists three ways: Hermes, QuickJS, V8"; plain words (175) "Four engines run inside the app on both phones: Apple's own JavaScriptCore, Meta's Hermes, Google's V8 and the small QuickJS". JSC is the system's on iOS and bundled on Android, so "four" is defensible but contradicts "three ways".
* "CHANNELS-JOINED" (36, 189) is a queue/work label in `docs/` (CLAUDE.md §Names says such names stay out of `docs/`); the joined page is `routes-by-channel.md`.

## routes-by-channel.md cells citing *EW*

| routes-by-channel line | cell / sentence | cited | verdict |
| --- | --- | --- | --- |
| 44 | N-js in one process: "the engine's C or C++ API, no-copy `ArrayBuffer`s; interpreted on iOS"; frame "**none**; only indexes and gestures enter the engine"; link **no** | *EW* §1–2 | SAYS: EW §2:80 (C API, JSI, V8 C++, QuickJS C), §1:51 (no-copy), §1:46 (interpreted on iOS), §2:78 ("this route passes indexes and gestures only"). |
| 45 | N-js on Android's JavaScriptEngine: "Kotlin ports to a sandbox process, ≥ 2 copies for bytes"; link "**yes**, every call a message" | *EW* §1–2 | SAYS: §1:45, §1:51 ("≥ 2 copies"), §2:80 (Kotlin bridge from the ports), answer:31 ("every call a message"). |
| 107 | JSE out of the front: "a link where in-process engines have none" | *EW* answer | SAYS: EW:31–33. |
| 109–112 | planner kept in JS "(QuickJS or Hermes, interpreted on iOS, its time **not timed**) or written once in Rust (`view.rs`, parity open)"; EW's owed trial "behaviour only" | *EW* §4 | Mostly SAYS, but section: the QuickJS-or-Hermes trial, behaviour only, is §4 (121–123); "interpreted … not timed" is in the answer (29–30), and the Rust alternative with parity open is in the answer (34–36), not §4. Minor section-pointer mismatch. |

No substantive mismatch between routes-by-channel and EW.
