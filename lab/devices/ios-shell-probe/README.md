# iOS shell probe

The smallest WKWebView app that runs the iOS checks of [`docs/native/evidence/ios-shell.md`](../../../docs/native/evidence/ios-shell.md)
on a simulator: the page on the app's own scheme (`probe://app/`, isolated under `/iso/`; the same handler answers `tauri://` and `capacitor://`, and `--fullscreen 1` sets `isElementFullscreenEnabled`) or over https, an in-app
WebSocket echo on `127.0.0.1`, and a scheme response the page must read piece by piece.

```bash
VARIANTS=simd-mt client/decode/wasm/dav1d/build.sh     # Linux: the threaded decoder i1c loads
lab/devices/ios-shell-probe/run.sh lab/.av1-build/out iOS-18-6 iOS-26-2   # macOS with Xcode
```

`run.sh` needs `probe-host.test` in the hosts file at a non-loopback address of the Mac; the workflow
`.github/workflows/ios-shell-probe.yml` (at `8d6648d3d`, not carried into the release) does all of it on a push to `claude/local-link-ios`. Rows land in `out/rows.jsonl`,
`verdict.py` reads them. No signing: simulator only.
