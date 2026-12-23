# APP-OPTIONS-REVIEW: findings

Blind review of APP-OPTIONS: `claude/app-options` at `b819f90fe`, draft PR 707, read against its brief, `CLAUDE.md` and the
queue's standing rules, 2026-12-23. The reviewer and its three advocates (the web view, React Native, full Rust; each a
subagent that wrote none of the work) read the page and fetched its sources. Nothing was built or run. Not merged.

**Verdict: four blockers.** APP-OPTIONS-FIX and APP-OPTIONS-FIX-REVIEW are appended to the queue file.

## What holds (checked)

* All five plan parts are there, in order. The page ends with one plain table and the owner's choices (`docs/app/README.md`).
  The October plan is not edited: `docs/native/README.md` gets one pointer line.
* §3's line counts, recomputed at `b819f90fe` (= `67bb35c3d` for `client/`) with `wc -l`, tests left out:
  * transport 715 TS and 872 Rust; planner 531 + 130; downloader 963 + 267; cache 119;
  * decoders 950 over 12 modules; painter 400; view's worker 474; `client/native` 3 201.
  * The sums are 2 484 ("about 2 500") and 3 368 ("about 3 400").
* Quotes matched against pages fetched 2026-12-23, verbatim and in the sense the page gives them:
  * O1–O9, O11–O18, O20–O22, O24–O26b, O28–O30, O32, O33;
  * O37–O40, O42–O45, O47 (as of its June 2025 date), O48–O50.
* Not verifiable here: O31, O34, O35. The proxy refused GitHub pages with 403.
* Gate steps checked on the branch. It is a fast-forward of its target `claude/app-frameworks`, so this is the merged tree:
  * line docs are all within 12 288 bytes;
  * `check_links.py` shows 3 unresolved, the same 3 as on the target;
  * `comment_budget.sh` ok.
* §2.2's marks are fair except where B2 and B3 say otherwise.

## Blockers

**B1. A stand-in's wait is given as the browser's.**
* Where: §1, row 1, and README §Open 1 ("The browser's own wait on the same phone (1.6–2.7 s on Wi-Fi lost, one phone,
  *measured*)").
* The source is `candidate-discovery.md` §1. It measured a lab page "asks one frame at a time, so nothing is held ahead: the
  worst case for a reader". The shipped viewer was not measured.
* The queue's rule (*The real thing*) says a stand-in's "number is never given as the reader's wait", and owner choice 1
  rests on that number.
* Fix: correct both places, in place. Name the number as the lab page's worst case, a stand-in. State that the shipped
  viewer's wait on a change is not measured.

**B2. The page-kept option with the least new code is missing, and one host is dropped.**
* The missing option: the shipped client unchanged in the web view, over its own WebTransport, re-dialling on a change as it
  does in the browser.
  * The answer rejects it only on "would not move" (line 27). §1 asks only that the viewer goes on.
  * Android: Blink's `web_transport.idl` is `Exposed=(Window,Worker), SecureContext`. It has no runtime flag, and WebView has
    no override (theory from source; untested in WebView).
  * iOS: WebKit's `UnifiedWebPreferences.yaml` has `WebTransportEnabled` default
    `WebKit::defaultWebTransportEnabled()`. `WebPreferencesDefaultValues.cpp` returns `true` under
    `HAVE(WEBTRANSPORT_WITHOUT_SOFT_LINKING)`, and `PlatformHave.h` defines `HAVE_WEBTRANSPORT` for iOS ≥ 26 (trunk).
  * So line 84's "whether it is on in WKWebView: not found" becomes "on by default at WebKit trunk (theory for the shipped
    iOS)".
* The dropped host: `candidate-discovery.md` §2.1 carries the Trusted Web Activity as "survives, **new**" (the page in
  Chrome itself, so isolation and WebTransport are as in the browser). §2.2 neither carries nor retires it.
* Fix:
  * Add the option as 4.1 f, with its column in §5. Its cost is the shell, plus isolation (O3) on Android. Its bar is §1's
    own, the browser's re-dial.
  * Carry or retire the TWA in §2.2.
  * Add both to trial 1, or say why not.

**B3. Full Rust is misdated, undercounted, and has neither a verdict nor a trial.**
* Misdated (§2.1 line 93, §2.2 line 116, §4.2 e, §5, README's table "Rust toolkits' iOS preview").
  * O47's "tech-preview" is Slint 1.12, June 2025. Slint's current iOS guide
    (https://docs.slint.dev/latest/docs/slint/guide/platforms/mobile/ios.md, fetched 2026-12-23) says "Slint applications
    written in Rust or C++ can be cross-compiled to iOS and run on iPhones, iPads, and their respective simulators", with no
    "preview" or "experimental" on the page.
  * So `docs/native/README.md` §4's Slint row **holds**, and is not re-opened.
* Undercounted.
  * `client/native` already holds in Rust the view, the downloader, the store's credits and budget, `cache.rs`, the paint
    thread, and a winit window measured |Δ| = 0 (`docs/native/README.md`).
  * winit has `android` and `ios` platform modules (docs.rs winit 0.30.12).
  * So full Rust keeps the plan as well, needs no binding and no second language. "the Rust" and "every screen" (§5 rows
    2–3) under-state it.
* No verdict, no trial. §5's "judged for —" and "none queued" do not answer the brief: "judged for which goal", "the one trial
  that tells most". "as trial 2" for Flutter and Compose names no protocol either.
* Fix:
  * Correct the status in place.
  * Count what `client/native` keeps.
  * Give every column of §5 its goal and its one trial, even where none is queued. For full Rust, its window through winit
    on the emulator and the simulator across the emulated change.

**B4. Trial 2 contradicts itself and over-states what runs "as it is".**
* §6 trial 2 has `downloader.js` running "as it is" with "frames never crossing into JavaScript". But `downloader.js` carries
  the bytes:
  * `cache.read(index)` (:329) and `cache.write(index, bytes)` (:389);
  * the decoder workers, `new Worker(... new URL("../decode/decoder.js", import.meta.url))` (:762);
  * `addEventListener("online", …)` (:915).
* §3's "about 2 500 lines … run as they are" needs a qualifier: Hermes's own feature list (facebook/hermes
  `doc/Features.md`) leaves post-ES6 syntax to the build step. Unnamed uses that do not run as they are:
  * dynamic `import()`: downloader.js:834, view-worker.js:55;
  * `import.meta`: downloader.js:762, view.js;
  * `SharedArrayBuffer` and `Atomics.wait`: clock.js;
  * `document`: consumer.js;
  * `localStorage`: presets.js.
* The React Native advocate puts the code that runs untouched nearer 1 600 lines (derived, not recounted by the reviewer).
* Trial 2 fixes what APP-TRIAL-REACT-NATIVE must show, so a self-contradicting spec misleads that row.
* Fix:
  * Say whether the trial runs the plan with the byte path in Rust, or the bytes through JavaScript.
  * Say "after Metro's transpile".
  * Recount per module with the stand-ins named.

## Major

* **M1. Android's scheme body is answered in the repo's own evidence.** §4.1 b and §6 trial 1 say "whether the page then reads
  it piece by piece: **not found**". `docs/native/evidence/local-link-cost.md` §2.1 has it streaming, with a held tail
  (`Read` loops `while (remaining_length > 0)`). Chromium's `android_stream_reader_url_loader.cc` sends the response on the
  first buffer, then reads more per block. The trial should test the held tail, not whether it streams.
* **M2. O4 against O5 is overstated.**
  * `features.cc` sets the default by `IS_ANDROID` alone. WebView is that build.
  * No override of `kMigrateSessionsOnNetworkChangeV2` was found in `android_webview/browser/aw_field_trials.cc`,
    `aw_main_delegate.cc` or `aw_browser_context.cc`.
  * crbug 1430082 is not public.
  * Line 167's "not read" becomes "read, no override in code; server-side variations unreadable". The theory leans toward
    "moves", and the trial is still owed.
* **M3. Copies of a frame are not like for like (§5 row 6).**
  * 4.1 a counts kernel and relay copies; 4.1 b gives only a path; 4.1 c says "one a message at least".
  * `local-link-cost.md` gives 4–5 and 3–4 (scheme, Android and iOS) and 3–4 (messages).
  * 4.2 b–e leave out the Rust session's own copies.
  * Count every column from the network to the GPU, or none.
* **M4. The no-web-view columns' network-change rows cite nothing, though the repo has measured them.**
  * `migrating-client.md` (option C, the Rust core, "quinn untested on iOS"), `native-migration.md`, and
    `migration-arms-emulated.md` (quinn's move and re-dial, measured on the emulator).
  * quinn's `Endpoint::rebind_abstract`: "Allows the endpoint's address to be updated live, affecting all active connections"
    (docs.rs quinn 0.11.12).
  * The Apple cell's "re-dials … or rebinds" has no source.
* **M5. React Native's fetch: the page does not mention Expo's streaming fetch.** §3 transport cites only "its `fetch` does not
  stream (O35)". https://docs.expo.dev/versions/latest/sdk/expo/: "expo/fetch provides a WinterCG-compliant Fetch API that
  works consistently across web and mobile environments", with a `getReader()` example.
* **M6. React Native, missed in its favour.**
  * Worklets' worker runtimes carry WebSocket and AbortSignal, but "Response streaming ❌" (docs.swmansion.com,
    bundleModeFeatures/networking): a ready stand-in for the downloader's worker.
  * JSI's own `ArrayBuffer(IRuntime&, std::shared_ptr<MutableBuffer>)` (hermes `API/jsi/jsi/jsi.h`) gives a zero-copy
    hand-written binding without Nitro or uniffi. §4.2 a and trial 2 should list it.
  * O28 says the generator also targets WASM through wasm-bindgen, which backs §2.2's "bindings generated" for both builds.
* **M7. "Stores, updates" (§5 row 9) says "the same" for the no-web-view columns, where there is no page.** The App Review rules
  that `app-shell-options.md` §6 reads (4.2 "a repackaged website", 2.5.2, 4.7.2) bear on the page-kept columns on iOS and
  are not carried into the frame.

## Minor (one row gathers these; no fix row for them alone)

* m1. Line 75 quotes O10 as "only available from"; the source says "will only be available from WebView version 116".
* m2. `native-parts.md` is cited at lines 104, 110, 111 and 160. It is not on this branch (it is on `claude/native-parts-survey`).
  Give its branch and commit, as `app-frameworks.md` does.
* m3. iOS Multipath TCP handover (O24) for the loopback way's native part is missing from 4.1 a and §5's Apple row
  (`candidate-discovery.md` G).
* m4. The 3 201 count for `client/native` includes `build.rs`, an example, and in-file `mod tests`. The other rows leave tests
  out.
* m5. Makepad names iOS and Android targets (its README). It is absent from 4.2 e.
* m6. O49 rules out eframe on iOS, not egui painted through our own wgpu and winit.
* m7. Nitro's "React Native 0.88" is for Nitro V1, a nightly on npm. The released `react-native-nitro-modules` 0.37.2 takes any
  version. Current React Native is 0.89.1.
* m8. Worklets "0.15" is the docs' version. npm `latest` is 0.14.3.
* m9. react-native-webgpu 0.30.0 needs `react-native >= 0.81` and Worklets: worth a clause.
* m10. "the queue's rules" (§6) and "trials queued" / "none queued" put the work ledger's words into `docs/` (`CLAUDE.md`
  §Names): say "the trials planned" or name the evidence page.
