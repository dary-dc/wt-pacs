# The viewer in a Tauri 2 app

The product's viewer page in a Tauri 2 app, on Tauri's own protocol (`scheme`) or served by `tauri-plugin-localhost`
(`localhost`, Android; `localhost-plugin/` is its 2.4.0 with each response written on a thread of its own,
`localhost-serial` the same with the write back in the loop), its frames over `lab/loopback-relay` as `lab/viewer-shell` has them. The protocol, the passes and
the results: [`docs/native/evidence/viewer-in-tauri.md`](../../docs/native/evidence/viewer-in-tauri.md).

```bash
TAURI=tauri lab/viewer-tauri/android/run.sh SERIES.sbnd METADATA.json LABEL scheme localhost   # a booted emulator, NDK_HOME
TAURI=tauri lab/viewer-tauri/ios/run.sh SERIES.sbnd METADATA.json iOS-18-6 iOS-26-2           # macOS with Xcode, xcodegen
python3 lab/viewer-shell/verdict.py OUT/rows.jsonl
```

`src/lib.rs` and `tauri.conf.json` are the app; `android/MainActivity.kt` replaces the generated activity (the allowlist);
`src/drive.rs` is the lab's driver. `.github/workflows/app-shell-tauri-arm.yml` runs both on a push to
`claude/app-shell-tauri-arm`. Behaviour only: no time from a simulator or an emulator is a phone's.
