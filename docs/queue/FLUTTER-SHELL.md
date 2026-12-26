state: done
started: 2026-12-26 17:22 UTC
heartbeat: 2026-12-26 18:43 UTC
by: 96CwDRXj
outputs: claude/flutter-shell 79443a90c, PR 1009

## Resume

2026-12-26 18:32 UTC: counted run 51987919460 on 20b879156: android visits done, ios visits running; next: rows into lab/shells/flutter/rows/run-51987919460/, results in shell-flutter.md, line doc, done
2026-12-26 18:12 UTC: setup run 51983453281 passed both arms both systems, mutants failed as named; rows + doors fix 20b879156; counted run on 20b879156 in flight; next: rows into lab/shells/flutter/rows/run-<id>/, results + verdict + plain words in shell-flutter.md, line doc, ledger done
2026-12-26 17:42 UTC: theory 413af3ba5; app+workflow cf1146c5e [setup] run 51983453281 in flight; draft PR 1009 into claude/app-docs-gather; gate in container stops at prerequisites (wasm-pack absent), its repo steps run by hand pass for this branch; next: read the setup run, fix, counted run, rows, results
2026-12-26 17:35 UTC: theory 413af3ba5; app and workflow cf1146c5e pushed [setup]; next: read the setup run of shell-flutter.yml, fix, then the counted run (no [setup]), rows into lab/shells/flutter/rows/, results in shell-flutter.md
2026-12-26 17:29 UTC: theory pushed 413af3ba5 on claude/flutter-shell (docs/app/evidence/shell-flutter.md); next: lab/shells/flutter (Dart view, Kotlin/Swift factories reusing the plain shells at page-whole-iphone 956fa267d), .github/workflows/shell-flutter.yml, a [setup] run
2026-12-26 17:22 UTC: claimed. Next: the brief.

## Result

Done 12-26: our page whole and our relay inside a Flutter app, beside the plain Kotlin and Swift shells: `docs/app/evidence/shell-flutter.md` (theory pushed at `413af3ba5` before the build) and `lab/shells/flutter` on `claude/flutter-shell` `79443a90c`, draft PR 1009 into `claude/app-docs-gather`; workflow `shell-flutter`.
Theory (sources quoted): `webview_flutter_wkwebview` 3.27.2 offers no scheme handler and a WKWebView's configuration is fixed at creation, so iOS's app-scheme link cannot be set through it; `webview_flutter_android` 4.14.1 has no request interception but can carry the loopback page. Built instead: a platform view of our own (Kotlin and Swift factories making the plain shells' web view), the relay started from the native side (no Dart crossing; the relay's Android entries are JNI only). Flutter's Dart is one widget.
Measured, counted run 51987919460 at `20b879156` (setup run 51983453281 not counted; its one driver fix pre-registered): API 36 emulator and iOS 26.2 simulator, two rounds interleaved with the plain arm, debug builds: every fill 56 / 56 exact with cine, every on-demand 3 / 3, readbacks the same SHA-256 in both arms (worst |Δ| 1 on the emulator's SwiftShader in both arms, as in the plain shell's own runs; 0 on iOS), the QUIC socket in the app's own process on both systems, every door 403, the ask after 60 s away painted, on Android the asks across a Wi-Fi loss painted. Both mutants failed as named.
Verdict: Flutter is viable for route A on both systems as a frame around the plain shell's web view; choosing it rests on its own screens, not the page. Behaviour only; times not claimed (the Flutter arm's asks across the network change were slower in both rounds on the emulator, debug, n = 2: a sign for a phone, not a cost).
Not run: touches through the platform view (the steps are the page's own events); a release build; a phone. Gate: `scripts/gate.sh --quick --no-browser` stops at its prerequisites in the container (wasm-pack absent, the WASM client unbuilt); its comment budget, line-doc size, links and personal-path steps pass for this branch by hand; CI's gate did not run on the PR.
Nothing appended: no defect found that a reader pays for; the slower asks are an emulator debug build's, not quotable.
