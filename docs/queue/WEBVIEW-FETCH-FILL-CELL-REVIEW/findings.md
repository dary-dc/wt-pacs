# WEBVIEW-FETCH-FILL-CELL-REVIEW: findings (2026-12-25)

Blind review of `claude/webview-fetch-fill-cell` `87936ec45` (draft PR 863 into `claude/fetch-fill-phone-tools`), against its brief
and §Reviews of `docs/queue-measure-2026-12-22.md`. The reviewer wrote none of the work.

## Checked

1. **The cell is §The phone cell with the web view in Chrome's place.** `frames-over-http3.md` §The phone cell in the app's web view
   keeps the arms, Williams square, switches, rounds, voids, wait for cellular, held stop, server, series, minutes and `trial`'s
   reading by reference, unchanged. Changed, each needed by the swap: the page in the probe's `WebView` by a VIEW intent
   (`singleTask`, `about:blank` between tries in place of `Page.close`); `Profile#preferQuicFor` in place of
   `--origin-to-force-quic-on`; the app holding `ACCESS_NETWORK_STATE`; the host's certificate chaining to a public root
   (`fetch_fill_server.sh` with `CERT` writes no hash, so WebTransport then takes the Web PKI path too: consistent). The decision
   table maps `trial`'s verdicts to `routes-without-a-link.md` §6, as the brief asks. The Chrome path of `fetch_fill_phone.sh`,
   `devtools.open_tab` and `handover.one_round` is unchanged in behaviour (code read; the old tests pass).
2. **The QUIC reach, sourced.** Every quote found verbatim (*read* 2026-12-25): Chromium `e6a4439fb6`
   `android_webview/docs/commandline-flags.md` l. 6–11; `services/network/network_context.cc` `NetworkContext::AddQuicHints`
   (empty host, `origin.port()`, `base::Time::Max()`); `aw_features.cc` l. 39 `kWebViewAddQuicHints` enabled by default;
   `http_stream_factory_job_controller.cc` l. 465; `proof_verifier_chromium.cc` l. 428–430; `quic_session_pool.cc` l. 3174–3182;
   `NetworkChangeNotifierAutoDetect.java` l. 51; `net/base/features.cc` l. 492 (migration V2 on by default on Android);
   `aw_browser_context.cc` l. 654 (idle timeout 300 s). `SupportLibWebViewChromiumFactory.java` lists `ADD_QUIC_HINTS_V1` at
   branch head 7499, not at 7444. androidx `Profile.java` quotes found at `androidx-main` (l. 679–710); the 1.19.0-alpha04 tag not
   read here.
3. **Pre-registration.** `2cc08bda6` (03:35 UTC) before dry run 1 (run 51720821265, created 03:58 at `7d9ebaf00`). Later edits
   add the two conditions and the certificate fixture, before any phone run; no counted run exists yet.
4. **The dry run's rows read again.** `handover.py trial` rerun on `2026-12-25-webview-dry-5/` reproduces `trial.txt` byte for byte
   (best `built`, 8 of 8 shorter, median −1 123 ms, se 2 ms, `holds`). The ~1.1 s: in all 24 WebTransport tries the next dial
   comes 1 000–1 002 ms after the first `dial-failed`, cellular seen 77–148 ms after that failure (`events`, recomputed);
   `client/transport/downloader.js` `resume()` l. 671 `await sleep(deadlines.redialMs)` and `resuming ??=` (l. 610) make a
   `networkChanged()` redial during the sleep a no-op: confirmed. Its fix row and review are appended (REDIAL-ON-NETWORK-RETURN).
5. **Tests and mutants.** `lab.phone.devtools_test` and `handover_test` pass. 7 mutants of the new code (ask DevTools' tab with a
   component; no `-n component`; `Page.close` in an app; Chrome's socket in an app; the app not passed to a try; `open_tab`
   without the app; the socket kept open): 7 killed.

## Blockers

None.

## Minors (doc wording or tests, for the row that gathers them)

* m1. §The phone cell in the app's web view, *For the owner*: "On the emulator that works end to end" — the end-to-end run (5)
  used Chrome's two flags as the certificate's stand-in; the hint alone took a request to a QUIC handshake (runs 2–3), never to an
  answered `GET`. Say the hint plus a public certificate is *theory* until the phone's reach check passes.
* m2. `2026-12-25-webview-dry-5/browser.txt` reads "flags: none of Chrome's" while the web view's flags file held both
  (`found.txt`): the line is true of the app, not the run. The script could print the web view flags file there.
* m3. The gate's link step on the merge into `claude/fetch-fill-phone-tools` finds two new unresolved: l. 415 the quoted
  `[WebView DevTools](developer-ui.md)` (a relative link of Chromium's), l. 387 the backticked path on another branch. The
  personal-path step finds `/home/runner` lines in the new `driver.log`/`emulator.log` rows, as the base's rows already have.
* m4. `devtools.webview_socket` has no test (a mutant of its socket name survives); dry run 5 exercised it end to end.

## Gate

`scripts/gate.sh --quick --brief` on the merge (`f8db2311e`, scratch) stops at its first step: the WASM client is not built in
this container (no install made, `gate.log`). Run by hand there: comment budget ok; line docs, only `docs/lines/release.md`
over (12 676, at the base); `docs/lines/transport.md` 12 288, within; links and personal paths as m3. CI's gate did not run.

## Done by this review

§The phone: one sitting gains the cell's line (brief step 5, not written by the row): ready at this commit, after
REDIAL-ON-NETWORK-RETURN-REVIEW.

ready to merge: claude/webview-fetch-fill-cell, 87936ec45 (into claude/fetch-fill-phone-tools; not merged by this row)
