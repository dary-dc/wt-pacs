# Swift screens over our Rust core, against the Compose trial: does the recommendation stand?

*Protocol written 2026-12-25 by the session that builds and runs it, before any counted run, and pushed first (its
commit is cited in §Results). Labels as in `CLAUDE.md`: **source**, **theory**, **derived**, **measured** (behaviour on
a simulator only: no time from here is a phone's), **not found**.*

## The decision

`routes-by-channel.md` §3 item 2 (on `claude/app-docs-gather`) recommends, by reading alone, Swift screens over our
Rust core ahead of Compose Multiplatform for an iPhone with no web page. The Compose trial ran on the simulator
([`compose-app.md`](compose-app.md)); Swift never did. This trial runs the Swift arm the same way.

| outcome | leads to |
| --- | --- |
| Swift passes the same checks with no second binding and no compositor above our layer | the recommendation **stands** |
| Swift needs as many bindings or as many lines as Compose's iOS half | it **falls**: one shared screen code is then the better buy |
| the app cannot be built or booted | nothing learnt here; the recommendation stays *by reading alone* |

## The app, as built (`lab/swift-app/`)

* **The core as it is**: `lab/compose-app/core`, unchanged but for one line (`pub use gpu::attach_layer`, the call
  being in a private module), wrapped by `swift-app/core`'s eight `extern "C"` functions and the hand-written header
  `wtpacs.h`. No generated binding: the plain header carries every call, so none was needed. Calls carry indices and
  JSON text, never a frame, as in the Compose trial.
* **The screen**: SwiftUI, a black `ZStack` and one `UIViewRepresentable` whose `UIView`'s layer is a `CAMetalLayer`,
  960 × 960 device pixels, 300 below the top, zoom 1, no fit: the Compose trial's screen and no more.
* **The visit**: `Visit.kt`'s plain visit ported line for line to Swift (first frame, fill, jump, ten scroll steps), on
  one thread of its own that also takes the core's events; rows in the same shape. The idle and change visits are not
  ported: the Compose trial ran neither on iOS.
* **Build**: `build.sh` links with `swiftc`, no Xcode project, deployment target 15.1, and records the installed SDK
  in the binary (the cause `compose-app.md` §The iOS screen's cause found), signed ad hoc.
* **The runner's side is the Compose trial's**: `compose-app/serve.sh`, `compose-app/ios/run.sh` (now taking `BUNDLE=`
  and `PROCESS=`), `compose-app/verdict.mjs` unchanged.

## The run (`.github/workflows/swift-app.yml`)

On `dbts_a1` (56 HTJ2K frames, `scripts/demo-series.sh`), `series-server --raw-quic` on the runner, `127.0.0.1` from
the simulator, two plain visits per runtime on a new iPhone 16. The server is built at `0e00b66f4`, the commit the
Compose trial's last iOS run served from: this branch's `server/` does not build on macOS (`set_tcp_user_timeout` is
Linux-only and `lab/safari-session/macos_build.py` here does not swap it; *measured*, run 51795683682), a defect
already carried by the work ledger's macOS-build row, so no fix row is appended here.

* **Leg 1**: `macos-15`, Xcode 16.4, the iOS 18.6 runtime: the Compose trial's machine.
* **Leg 2**: `macos-26`, the newest Xcode, the first iOS 26 runtime and the newest iOS runtime installed.

On each leg both apps are built for their size, the Compose app with its pins unchanged: on leg 2 that build is the
toolkit-upgrade probe (a newer Xcode under the same Kotlin and Compose), its outcome recorded, not fatal. The generated
bindings (UniFFI's Swift, the Kotlin framework's header) are counted from the build.

Passes, per visit, as `verdict.mjs` reads them: first, jump and scroll paints equal to `paintReference` to the code
(`worst` 0) with their samples' XXH3 equal to the bundle's digests; fill 56 exact, 0 inexact; the screenshot's view
rectangle equal to the last paint. **The check's own check**: one visit's folder copied, one byte of `first.samples`
and then of `first.rgba` flipped; each copy must fail the verdict.

## Side by side (read from both trees and the runs)

Counted by one rule for both arms: `wc -l` of files written by hand, blank and comment lines included, the workflow
apart; generated files counted apart. For each: lines per phone and shared; bindings; threads a gesture crosses to the
paint; the layers between our picture and the screen; the app's size (bundle and stripped executable, Xcode 16.4);
what a toolkit's upgrade can break. Then the controls of today's viewer that neither trial has, with their lines in
`client/`.

## Predictions (theory, before any run)

| | prediction | refuted by |
| --- | --- | --- |
| P1 | every pass holds on every runtime, as for Compose (same core, same layer, same build fix) | any check not `worst` 0, or a fill short |
| P2 | one binding (the C header); Compose's iOS half needs two (UniFFI's Swift, Kotlin/Native's export) | a second binding needed |
| P3 | the Swift arm's iOS-only hand-written lines are fewer than Compose's iOS half plus its shared Kotlin | the count |
| P4 | the Swift app is smaller by about the Compose and Kotlin runtimes (theory: several MB of the stripped executable) | sizes within 10 % |
| P5 | the mutants each turn the verdict red | a mutant passing |

## Results

*None yet.*
