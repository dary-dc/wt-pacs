# PAGE-WHOLE-PHONE-PREBUILT-REVIEW: findings (2026-12-26)

Blind: this session wrote none of the work. I read `claude/page-whole-phone-prebuilt` at `f5e9c9d84` (draft PR 1012 into
`claude/page-whole-phone-kit`, `eebbe38fc`) against its brief and its parent. The only code between the artifact's
`COMMIT` (`0d1ee9877`) and the tip is in `docs/`, so the APKs are the tip's code.

**Verdict: no blocker. Ready to merge: `claude/page-whole-phone-prebuilt`, `f5e9c9d84`** (into `claude/page-whole-phone-kit`; not merged by this row).

## 1. `run.sh` with `PAGE_APK=`, line by line (read)

* Lines 1 to 62: device facts over adb, `openssl`, and `$BIN/series-server`, which is the laptop's own build and needs no
  Android tool. Line 63 calls `build.sh` only when `PAGE_APK` is empty. Lines 64 to 68: `realpath`, a Python zip check
  of the series metadata, a copy of `libs.txt`, and `sha256sum`. Line 61: `cargo build -p loopback-relay`, a host binary,
  under `MUTANT=relay-on-host` only. After that: `adb install`, `page_host.py`, `adb shell`/`run-as`, `sample.py`,
  `node verdict.mjs` and `visits.py`.
* No line calls Gradle, `sdkmanager`, `aapt`, `apksigner`, the NDK or `libs.sh`. `libs.sh` (which uses the NDK's
  `readelf`) now runs only in `build.sh`. **Holds.**
* Metadata check, tried by hand on the artifact's APK: the artifact's own `dbts_a1.metadata.json` exits 0, the same file
  with one byte added exits 1. **Holds.**
* Artifact `page-whole-phone-apks` (id 17928216460) downloaded: `sha256sum -c SHA256SUMS` OK for all 8 files.
  `page-whole.apk` is `5a4e06c8…f6470`, as the page and `dry/device-arms.txt` say. It contains `assets/series/metadata`
  and `libloopback_relay.so` for arm64-v8a and x86_64, and **no `assets/wt/dev-transport.json`**.

## 2. Started with another server's hash: it fails, it does not fall back

* **No file to fall back to.** `MainActivity.kt` reads `Lab.server(intent) ?: assets.open("wt/dev-transport.json")`.
  The prebuilt APK has no such asset, so an app started without `wt_url` throws in `onCreate` instead of dialling a baked
  server. Only an APK from `lab/page-whole/android/run.sh` carries the asset, and `cost/run.sh` always passes the extras.
* **Arm (a), the relay.** `android.rs` passes the hash to `Relay::start` as a pin. `lib.rs` `tls()` hands it to
  wtransport 0.7.2's `build_default_tls_config`, which, given a verifier, calls
  `config.dangerous().set_certificate_verifier(custom_verifier)` (quoted from the patched crate's `src/tls.rs`). The
  web's roots are then not consulted, for QUIC and for the TCP fallback alike. **Measured** on this container with the
  host `loopback-relay` (the same `lib.rs`) against `series-server` at `f5e9c9d84`:
  * With a random hash: "QUIC refused: … invalid peer certificate: UnknownIssuer", then "ended: the server's TLS over
    TCP: invalid peer certificate: UnknownIssuer", and the page's WebSocket closed 1006.
  * Control, the right hash: the session was still open after 8 s.
  * Script and output: `wrong-hash-relay.sh`, `wrong-hash-relay.txt`. *Fixture:* `fixtures/us_cine_smoke`, loopback, no
    Android device.
* **Arm (b), the page's own WebTransport.** A pinned dial that fails is marked `unreached` (`client/transport/ts/session.ts:43`).
  `downloader.js` `dialEither` then tries the WebSocket to the same URL, and for a WebSocket only the browser's trust
  decides. The app has no `onReceivedSslError` override, so a self-signed `wss` is refused. Both fail, and "the first
  error stands". **Measured** in this container's Playwright Chromium (desktop Chromium, *not* Android's WebView 133):
  * Wrong hash: "rejected: Opening handshake failed."
  * Right hash: "ready".
  * `wss://` to the same server: "error".
  * Files: `wrong-hash-page.cjs`, `wrong-hash-page.txt`. That WebView behaves the same way is *theory* (the same network stack).

## 3. The arms and the proof against `eebbe38fc`

* `visits.py`, `lab/app-client-cost/` and `lab/page-whole/android/run.sh` are unchanged, so the proof's lines are
  unchanged.
* In `launch()`, arms (a) and (b) gain only `--es wt_url … --es cert_sha256 …`. This is the same server, port and hash
  the old build baked in through `transport.json`. Chrome and Compose are byte for byte the same.
* The relay-on-host mutant passes `--es ws_url` instead of the old `sed` on `MainActivity.kt`. That sed replaced exactly
  the value `Lab.relayUrl(intent) ?:` now overrides, so the mutant is the same.
* The raw rows say what the page says: `dry/rows.jsonl` 8 of 8 counted, `mutant-relay-on-host` 1 void,
  `mutant-other-network` 1 void, and the hashes in `device-arms.txt` match. Run 51986699115 succeeded at `0d1ee9877`.

## Minors (none blocks; for the gathering row)

* **m1** The CI dry run unsets `GRADLE` and `NDK`, but the SDK stays installed and on `PATH`. "No Android SDK on the
  laptop" is therefore shown by reading (§1), not by that run. The page's wording ("with `GRADLE` and `NDK` unset, so a
  build would have failed") is accurate. A later run could also unset `ANDROID_HOME` and drop the SDK from `PATH` for the
  dry run.
* **m2** *Theory:* `page-whole.apk` is a debug build signed with the CI runner's throwaway key, and Compose's APK is
  signed with the debug key too. On a phone that already holds either package from another key (an earlier kit or a
  laptop build), `adb install -r` fails with `INSTALL_FAILED_UPDATE_INCOMPATIBLE` and `run.sh` stops. The one command
  could say to uninstall both packages first.
* **m3** `run.sh` copies `libs.txt` with `|| true`. A `PAGE_APK` that is not next to its `libs.txt` leaves `OUT/libs.txt`
  missing, with no message.
* **m4** `page-whole-phone-cost.md` §Mutants, in the sentence this branch edited, still reads "(lines 1, 3, 4 fail …)".
  The new section and the verdict say lines 2, 3 and 4. This was already there before the branch; it is a wording fix.

## Not run

* `scripts/gate.sh --quick --no-browser` stops at its prerequisites step ("missing
  client/transport/wasm/pkg/transport_wasm_bg.wasm"). That is the same limit the work row hit, and nothing was installed
  to get past it.
* CI's gate does not run on a PR into the kit's branch.
* `scripts/comment_budget.sh`: one file over budget, `lab/viewer-shell/serve.sh`, the same at `eebbe38fc`. It is not part
  of this change.
* Line docs after the merge (a fast-forward onto `eebbe38fc`): all within 12 288 bytes (`docs/lines/app.md` is 9 951).
