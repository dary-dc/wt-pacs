# The viewer in an app shell

The product's viewer page in the smallest iOS app (`ios/Shell.swift`, a `WKWebView` on the scheme `viewer://app/`) and
the smallest Android app (`android/`, a plain `WebView`, the page from a server in the app on `127.0.0.1:47200`), its
frames from `series-server --raw-quic` through `lab/loopback-relay` on the host. The protocol, the passes and the
results: [`docs/native/evidence/viewer-in-app-shell.md`](../../docs/native/evidence/viewer-in-app-shell.md).

```bash
lab/viewer-shell/ios/run.sh SERIES.sbnd METADATA.json iOS-18-6 iOS-26-2   # macOS with Xcode
lab/viewer-shell/android/run.sh SERIES.sbnd METADATA.json LABEL           # a booted emulator; GRADLE= the gradle command
python3 lab/viewer-shell/verdict.py OUT/rows.jsonl
python3 lab/viewer-shell/sessions.py OUT/rows.jsonl OUT/host/relay.log          # each relay session against its visit (iOS rows)
```

Both need `series-server`, `loopback-relay` and `client/transport/ts/dist/ws-session.js` built; `serve.sh` starts the
host's side and writes the tree each app serves; `drive.js` is the return visit's steps. The workflow
`.github/workflows/viewer-in-app-shell.yml` does all of it on a push to `claude/viewer-in-app-shell` (`[ios]` or `[android]` in the commit
message runs one system). Behaviour only:
no time from a simulator or an emulator is a phone's.

**With no socket between page and app** ([`docs/native/evidence/viewer-without-socket.md`](../../docs/native/evidence/viewer-without-socket.md)):
`LINK=scheme` (iOS) or `LINK=messages|shared` (Android) runs the same visits with the page's client `app`
(`client/transport/ts/app-session.ts`, at `63d2333c8`, not in the release), the shell's native side bridging it to the relay (`ios/Shell.swift`'s `Carrier`,
`android/.../Carrier.kt`); Android adds the change visit. `android/h3_switch.sh` runs frames-over-http3's fetch-fill rounds
with the page in this shell's WebView. The workflow `.github/workflows/app-trial-no-socket.yml` runs them all on a push to
`claude/app-trial-no-socket`.

`channels/` is the shells' `channels` visit: a native part's messages to our worker, a port handed on against the main
thread passed through, and on iOS a scheme response our worker keeps open
([`docs/app/evidence/port-to-worker.md`](../../docs/app/evidence/port-to-worker.md)): `channels/android.sh` on a booted
emulator, `channels/ios.sh RUNTIME...`, then `python3 channels/read.py OUT/*.json`. The workflow
`.github/workflows/port-to-worker.yml` runs both on a push to `claude/channels-port-to-worker`.
