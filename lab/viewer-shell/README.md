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
(`client/transport/ts/app-session.ts`), the shell's native side bridging it to the relay (`ios/Shell.swift`'s `Carrier`,
`android/.../Carrier.kt`); Android adds the change visit. `android/h3_switch.sh` runs frames-over-http3's fetch-fill rounds
with the page in this shell's WebView. The workflow `.github/workflows/app-trial-no-socket.yml` runs them all on a push to
`claude/app-trial-no-socket`.

**The page dialling the server itself** ([`docs/native/evidence/viewer-over-its-own-webtransport.md`](../../docs/native/evidence/viewer-over-its-own-webtransport.md)):
`LINK=own` (both systems, `PRODUCT=` the tree the server and the page come from) adds nothing to the page: no relay, no
port, no carrier. `serve.sh`'s `serve_own` starts `series-server --websocket` with a test root the system trusts, and
`tcp_forward.py` for the fallback arm; each round runs the arms *wt* and *fallback* in a seeded order, and
`carriers.py OUT/rows.jsonl DUMP` reads each visit's carrier from `tcpdump` of the server's ports. The workflow
`.github/workflows/web-view-own-transport.yml` runs it on a push to `claude/web-view-own-transport`.
