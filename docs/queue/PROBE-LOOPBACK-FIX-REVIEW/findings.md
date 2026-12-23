# PROBE-LOOPBACK-FIX-REVIEW: findings (2026-12-23, blind)

Reviewed: PR 717 `claude/probe-loopback-fix` `9f616db92` (into `claude/app-shell-probe`), PR 709 `claude/viewer-cells-messages`
`f36508a87` (into `claude/release-v0`), PR 710 `claude/probe-loopback-design` `5d8a2d61b` (into `claude/app-options`), against the
brief of PROBE-LOOPBACK-FIX and §Reviews. Reviewer wrote none of it.

## Verdict

No blocker. **Ready to merge: `claude/probe-loopback-fix` `9f616db92`; `claude/viewer-cells-messages` `f36508a87`;
`claude/probe-loopback-design` `5d8a2d61b`** (not merged: the row's line).

## Checked

* **The loopback claim, from source** (read here 2026-12-23, libcore `main`): `InetAddress.java` line 1166–1168,
  "`// Android-changed: Always returns IPv6 loopback address in Android.`" `return impl.loopbackAddresses()[0];`;
  `Inet6AddressImpl.java` line 331, `loopbackAddresses = new InetAddress[]{Inet6Address.LOOPBACK, Inet4Address.LOOPBACK};`.
  The README quotes it as written. `eeb73a6e3` (the emulator run's fix) is not an ancestor of `claude/app-shell-probe` and is of
  `claude/release-v0`, as the result says; `349dd3fed` is on `claude/app-shell-probe`.
* **The listener test's mutant** (*measured*, CI run 51259735160, artifact `apks/mutant.txt`): bound to `::1`,
  `listensWhereThePageDials` fails with `ConnectException: Connection refused`. On the emulator the fixed echo is in
  `/proc/net/tcp6` as `::ffff:127.0.0.1` (`links-echo-listen.txt`): an IPv4-mapped bind, reached by `ws://127.0.0.1`.
  Scope: the test catches the defect only as that mutant; on the JVM, `getLoopbackAddress()` is `127.0.0.1`, as the README says.
* **The title bar, its mutant redone** (*measured*, behaviour only: CI run 51266193271, branch `claude/probe-loopback-fix-review`
  `92f9832bd`, Android 16 x86_64 emulator `BE2A.250530.026.F3`, the image's WebView; prediction in the commit message before the run):
  the parent's theme and layout put back (`NoActionBar`, `fitsSystemWindows` and the name line removed). Prediction: the first two
  buttons take no tap, the third does. Result: `coop` and `dip` timed out with no row (buttons at `[0,0][1080,126]`,
  `[0,126][1080,252]`, under the status bar and the action bar, `coop-timeout.png`), `dip-empty-allowlist` (`[0,252][1080,378]`) and
  `url` wrote rows. With the fix (run 51259735160) the same buttons sit at `[0,199]…[1080,451]` and all seven loads wrote rows.
  The tap check discriminates. Rows: `run-51266193271/`.
* **The preflight** (desktop Chromium via `smoke.mjs`, stand-ins, no times): green here; three mutants each fail it (exit 1):
  the preflight removed; the warning left hidden; the WebSocket kept in the order after a failed open.
* **PR 709**: 47 tests pass here; four mutants each fail a test (the no-steps check off; the DevTools preflight off; the
  `OSError` catch around an open removed; the no-steps refusal off). "schema 4 carries the reader's steps" matches
  `docs/adr/telemetry-in-production.md`.
* **PR 710**: one rule, in *Rules*, its link resolves on the branch. The iOS probe binds `127.0.0.1` (`Probe.swift` line 93).
* **Run sheet**: steps 6 and 7 name the APKs with the artifact's SHA-256 (`bd0c21ee…`, `8fd93eb6…`), equal to run 51259735160's
  `SHA256SUMS`; "within 20 s" is `common.js`'s `TIMEOUT_MS = 20_000`.
* **Each branch merged in a scratch tree onto its target**: no conflict; `comment_budget.sh` ok; line docs within 12 288 bytes;
  `check_links.py` unresolved 5/3/3, equal to the targets'. Not run: the full gate (no WASM build here) and no gate CI on these heads.
* Nothing outside the brief changed; the workflow is new, `contents: read`, actions pinned. No simpler form found.

## Minors (for the end-of-file gathering row; no fix row)

* **m1** The fix's Result says that on the cleartext-default build "the red line showed" on the emulator. The run records the
  refusal (`webSocketOpened: "closed before open: code 1006"`, the WebSocket left out, 20 of 20 other visits) but captures no
  screen or text of the warning; that it is drawn is shown by the desktop smoke only. Say "recorded", or capture it.
* **n1** (*pre-existing*, not this change): `smoke.mjs` run twice within about a minute fails with `EADDRINUSE` on 8462, since
  `serve.py`'s echo server does not set `allow_reuse_address`.

## In plain words

The fix does what was asked. The app's echo now listens on the same address the page calls. A test fails if the two ever differ.
The start screen's buttons no longer sit under the title bar: putting the old layout back on the emulator made the top two buttons
untouchable again, which shows the check works. The timed page warns at once if the WebSocket cannot open. The new APK checksums
in the run sheet match the build. One wording point: the warning's appearance on the emulator was inferred, not seen.
