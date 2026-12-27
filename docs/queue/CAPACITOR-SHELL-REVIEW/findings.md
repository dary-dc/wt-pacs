# CAPACITOR-SHELL-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/capacitor-shell` at `4604f057e`, draft PR 1022 into
`claude/app-docs-gather`, by `docs/queue-measure-2026-12-22.md` §Reviews and the row's brief. 2026-12-27.

## What was checked, and how

| check | how | outcome |
| --- | --- | --- |
| theory pushed before the build and every run | `git log`: theory `39270ce81` (18:46 UTC) is an ancestor of the first code commit `11dc2329e` (18:50) and of the counted commit `db7667328`; `gh api .../workflows/shell-capacitor.yml/runs`: the first run is 51992581053 at 18:50:36 | holds |
| the counted run is the one the protocol names | run 52001945640 at `db7667328`, the commit that adds the setup paragraph, message without `[setup]` so `ROUNDS=2`; all three jobs `success` | holds |
| rows are what the run produced | the run's artifacts `shell-capacitor-android` and `shell-capacitor-ios` downloaded; the six committed files under `rows/run-52001945640/` are byte-equal to them | holds |
| the numbers recompute | `summary.py` rerun on the committed rows: output equal to `summary.txt`; by script: every fill 56/56 exact, 0 inexact, 0 unchecked, 0 errors, on-demand 3/3, both rounds, every arm; the readbacks' full SHA-256, size and worst \|Δ\| one set per arm, the two Android Capacitor arms equal, plain different | holds; the page's table matches |
| arms interleaved in the seeded order | `random.Random(20261228 + round)` over the arms and visits recomputed: the row order equals it on both systems (24 Android, 12 iOS rows) | holds |
| the page served by the arm it names | each fill's `loaded` event: `https://localhost/...` (Android capacitor), `http://127.0.0.1:47200/...` (plain, capacitor-loopback), `capacitor://localhost/...` (iOS capacitor), `viewer://app/...` (iOS plain); origin rows agree | holds |
| QUIC client in the app's process | Android: every UDP socket of the app's uid is among the main process's descriptors (one socket per return visit), and the run's full `logcat.txt` (17 MB, 120 relay lines) has no "QUIC refused" and no "goes over TCP" (the relay's fallback notes, `lab/loopback-relay/src/lib.rs` at `956fa267d`); iOS: `lsof` shows the UDP socket held by `App` (Capacitor) or `PageWhole` (plain) and by no process named `*WebKit*`; the return and on-demand visits' relay logs are whole (under 40 lines) and hold no fallback note | holds (scope: m2, m3) |
| mutants | the key left out of `ws_url`: on both systems the Capacitor fill fails with "the downloader failed to start: the WebSocket dial failed (code 1006)"; the workflow checks that the edit applied | holds |
| Capacitor's statements at their source | `npm pack @capacitor/{core,cli,android,ios}@9.2.1`: each tarball's SHA-512 equals the lock file's `integrity`; published 2026-12-22T21:47:33Z (npm); every quoted string found verbatim: `BridgeWebViewClient.java:23`, `declarations.d.ts:568,574,580,586`, `native-bridge.js:816,829`, `MessageHandler.java:55`, `WebViewLocalServer.java:490`, `Router.swift:22`, `WebViewAssetHandler.swift:98`, `Bridge.java:240`, `CAPBridgeViewController.swift:113,126`, `JSTypes.swift:5-14` (no `Data`), `CapacitorView.swift:6` in `ios-spm-template.tar.gz`, `cli/package.json:30` `"node": ">=24.0.0"` | holds (m4) |
| workflow rules | push to `claude/capacitor-shell` only, `permissions: contents: read`, no secret, actions pinned by the same commits as `gate.yml`; no existing workflow changed | holds |
| nothing outside the brief | files changed: the workflow, `lab/shells/capacitor/**`, the evidence page, `docs/lines/app.md`, and the in-place correction of `viewer-in-app-shell.md` setup run 5 (dated, marked, scope stated: the model of `docs/adr/disk-access.md` §2) | holds |
| scratch merge onto `claude/app-docs-gather` (`--no-ff`, no conflict; the base has not moved) | comment budget ok; line docs within 12 288 bytes (`app.md` 12 240); links 4 unresolved on both the base and the merge (none new); unset-settings ok; the gate itself stops at its prerequisites here (no WASM build), CI's gate did not run | as the work row said |
| simpler form | the second Android arm (`capacitor-loopback`) was needed by prediction 2; the shell code is the subclasses and the two answered paths; nothing simpler found | — |

No blocker.

## Minors (docs or method; no fix row, per §Rules of this file)

* **m1. The first run is not named.** The page says "Two setup runs" and "The first stopped at the Capacitor CLI's
  floor"; there were three runs before the counted one: 51992581053 at `11dc2329e` failed at its "Wait for boot" step
  (the `npx cap --version` the Node floor stops), then 51994865487 and 51997402003. The miss should be named by its id.
* **m2. On Android the socket's process alone does not separate our relay from the WebView's own network stack.**
  *Theory, not sourced here:* Android's WebView runs its network service inside the app's process, so a QUIC socket the
  page itself opened would also be in the main process. What separates them in these rows is the page's status
  (`client ws`), its `ws://127.0.0.1` dial and the relay's log of frames from the server with no fallback note. The
  claim holds; the page should say the owner row is read together with the relay log.
* **m3. A fill's relay log is a 40-line tail.** On iOS, where no full log is kept, a fall back to TCP at a fill's start
  would not appear in its row; the return and on-demand visits' whole logs show QUIC. A full relay log per visit would
  close it.
* **m4. The theory's start order is not what the build does on Android.** §3 and §6 say the `BridgeActivity` starts the
  relay "before `super.onCreate` makes the bridge"; `MainActivity.kt` starts it after `super.onCreate` and then loads the
  page as a second load. The trial's §Worked around says this for iOS only; §3/§6 want a corrected-in-place line. Also
  §4's "it reads a file whole and answers it once" holds for a request without `Range`; `WebViewAssetHandler.swift`
  answers a `Range` request with the asked part (206), which the page's files do not ask.
* **m5. The iOS raw rows add eight hits to "no personal path"** (the runner's `/Users/runner/...` simulator paths), a
  step already red on the base (197 lines, the same class from other runs' raw logs). The step wants a rule for raw CI
  rows; not this branch's to fix.
* **m6.** If the relay does not start on iOS, `ShellViewController` never calls `super.viewDidLoad` and shows nothing,
  where the Android shell says why and closes. Lab shell only; no Capacitor app is planned.

ready to merge: claude/capacitor-shell, 4604f057e4295f8bc597df96acbdc4c65b0bc9bd
