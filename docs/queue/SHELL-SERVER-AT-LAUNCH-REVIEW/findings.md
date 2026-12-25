# SHELL-SERVER-AT-LAUNCH-REVIEW: findings (2026-12-25)

Blind review of `claude/app-shell-phone-cell` `1a046b39a..4eab079c3` (PR 844, draft, into `claude/release-v0`), the
work of SHELL-SERVER-AT-LAUNCH. The reviewer wrote none of it. **No blocker.** Ready to merge: `claude/app-shell-phone-cell`, `4eab079c3`. Not merged (the row's output says not merged).

## What was checked

* **Scope.** 8 files besides the run's rows: the shell (`MainActivity.kt`, `AssetServer.kt`), `run.sh`,
  `udp_dropped.sh`, `serve.sh`, the workflow's kit and A5 steps, `viewer-in-app-shell.md`, `docs/lines/app.md`; the
  plan page's A5 on `claude/work-ledger` at `15f79837a`. Nothing of the product, nothing outside the brief.
* **The claims against the rows (read).** Run 51802860263 at `1e233139e`, conclusion `success`, its step asserting
  `passing 5 dropped 5 silent 5 no-extra 0 wrong-hash 1`; each arm's `udp-dropped.txt` reads as the table (5 of 5 over
  WebTransport with 5 QUIC sessions; rule and silent port 5 of 5 over the WebSocket with 0; no extra 0 of 1,
  "Opening handshake failed."; zeros hash 1 of 1 over the WebSocket); `datagrams.txt` 26 656. The artifact `phone-kit`:
  digest `sha256:484ee99e…6f235a`, expiry 2027-03-25, as the Result says. The kit downloaded here passes its
  `SHA256SUMS`, which is byte-equal to the committed copy. The fallback APK's bundled `wt/dev-transport.json` names
  `192.0.2.1` (read from the APK here), so an exact visit was served by the extra.
* **The mutants.** The row's two checks are the mutants of its claim and are asserted by the step: the extra left out
  turns the arm red; a wrong hash turns WebTransport to the WebSocket; and the passing arm over WebTransport on a
  certificate made at that arm shows the extra's hash, not the APK's, is used. Not redone: no emulator here.
* **The simpler form.** One extra holding the whole file, no parsing beyond the origins the shell read already: the
  simplest the brief offers. m3 below is the one smaller form seen.
* **The merged tree.** `4eab079c3` merged `--no-ff` onto `origin/claude/release-v0` in a scratch tree: no conflict;
  every line doc within 12 288 bytes; `scripts/comment_budget.sh` ok. `scripts/gate.sh --quick --no-browser` stops at
  its prerequisites (no `client/transport/wasm/pkg`: wasm-pack is not in this container): `gate.log`. CI's gate did
  not run (no check run on `4eab079c3`).

## Following the sitting's commands here (no Gradle, no Android SDK; `adb` from platform-tools 37.0.3)

§On a phone's block, then §The fallback form's `DROP=port` command, `SERVER_HOST` a documentation address:

1. `gh run download 51802860263 … -n phone-kit -D kit && sha256sum -c SHA256SUMS`: ran, 14 of 14 OK.
2. `cargo build --release -p series-server && (cd lab && cargo build --release -p loopback-relay)`: ran, 1 min 27 s and
   37 s; both binaries land in the root `target/release`, where `serve.sh` and the check look.
3. `bash client/transport/ts/build.sh --product`: ran; on a fresh tree it runs `npm install` first.
4. `udp_dropped.sh` with no `adb` on PATH: its first line, `udp_dropped.sh needs: adb`, exit 2; with no `APK=` too:
   `needs: adb APK= the kit's, or GRADLE= to build one`. As the brief asks.
5. With `adb`, no device: the silent socket bound, `rule.txt` written, the server and the relay started, the site and
   the transport file made (`wt_url` `https://ADDR:4434/`, `ws_url` `wss://ADDR:4433/`, the hash this certificate's).
   **It stops at `run.sh` line 23, `adb reverse`: "adb: no devices/emulators found", exit 1**, the first command that
   needs the phone. The exit trap stopped the server, the relay and the silent socket; nothing was left running.
6. The launch's quoting, read on a POSIX shell standing for the device's: `--es transport` arrives as one argument, the
   file whole. The emulator's run is the measured check of it.

## Minors (to the gathering row; no fix row: §Rules of this file, *A line doc over its size*)

* **m1.** The sitting needs more than `adb`, unnamed in the block's comment: `gh` signed in (an artifact's download
  needs it, even on a public repository), a Rust toolchain, Node with npm and the registry reachable (step 3). The
  script's check catches missing builds, not these tools; one line in §The fallback form's block says it.
* **m2.** The laptop's inbound side on the Wi-Fi is not named: `DROP=0` and both arms' WebSocket need TCP and UDP 4433
  from the phone admitted to `ADDR` (a host firewall such as a default `firewalld`, or a network that isolates its
  clients, would make `DROP=0` read as dropped or fail). The page names only 4434. One line before the two commands.
* **m3.** `AssetServer`'s `replaced` always holds bytes (the extra, else the APK's own file read once more), so its
  doc's "when given" never fails; passing the extra alone, nullable, is the smaller form. Lab code; no row's result
  changes.

## In plain words, for the owner

The change does what it says. The phone test of a network that blocks UDP no longer needs the test app built on your
laptop: the app from CI is told, each time it starts, which server to use and which certificate to trust, and on the
emulator it then behaved exactly as predicted. I followed the commands on a machine with no Android build tools: the
download, the two server builds and the client build all work, the script says plainly what is missing, and it gets as
far as starting the server and stops exactly where it first needs the phone plugged in. Three small things for the
sitting's notes: the laptop also needs `gh` signed in, Rust and Node; its firewall must let the phone reach port 4433;
and one line of the app's code could be a little simpler. None blocks the test.
