state: started
started: 2026-12-26 18:18 UTC
heartbeat: 2026-12-26 18:18 UTC
by: Q9A4W4cf
outputs: (none yet)

## Plan

Decides whether Valdi stays beside React Native and Compose for writing the screens once (`routes-wide-search.md` §7 on `claude/valdi-our-view`).
Smallest first, each stage pushed and run in CI before the next:
1. `lab/valdi-app/`: a Valdi 1.0.0 app as `valdi bootstrap -t ui_application --valdiVersion=1.0.0` makes it (generated in CI, not committed) plus our one module: a `<custom-view>` filling the screen
   (iOS: `UIView` whose layer is a `CAMetalLayer`; Android: `SurfaceView` implementing `ValdiTouchTarget`), one slider and one toggle button in TypeScript.
2. Our Rust behind it: `lab/valdi-app/core`, `native-client`'s painter on wgpu, built by Cargo (static lib iOS, cdylib Android) and given to Bazel as a prebuilt `cc_import`; a 16-bit ramp series painted through our shader.
3. A call from TypeScript into Rust by `valdi_rust_module`; one planner module turned CommonJS loaded from TypeScript.
Checks (the Compose trial's): read-back exact against `client/paint/reference.js`; a drag on the slider moves the slice; toggle out and in, rotation; the threads a gesture crosses, from the views' own log rows.
CI: `.github/workflows/valdi-app.yml`, push to `claude/valdi-trial` only, `contents: read`, actions pinned; macos-26 (Xcode 26.5, simulator, gestures by idb) and ubuntu-24.04 (x86_64 emulator, adb input).
Build cost in lines (ours vs generated) and minutes (cold, from the run's step times). Behaviour only, no time quoted as a phone's.
If a stage's build does not stand in CI within the row: the result says what stopped it, and the stages after it are not claimed.

## Resume

2026-12-26 18:18 UTC: claimed. Next: the brief.

## Result
