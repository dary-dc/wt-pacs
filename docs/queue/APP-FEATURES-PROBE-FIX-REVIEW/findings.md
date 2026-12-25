# APP-FEATURES-PROBE-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of APP-FEATURES-PROBE-FIX on `claude/app-features-by-route` at
`5e8e1f534` (the fix's commits `b581286e1`, `0849b70b5`; PR 838, draft, not merged), against its brief, its plan step 1,
§Reviews and `APP-FEATURES-PROBE-REVIEW/findings.md`. 2026-12-25 UTC. **No blocker.** Not merged (the row's word).

## B1: closed

* **`wt_server.py`, nothing else changed** (*read*): from `8886a7380` to the tip two commits touch it. `1ac5d469f` (the one
  the fix rests on) changes only the log: `HandshakeCompleted` imported and printed, the `ProtocolNegotiated` line renamed
  "alpn chosen" (the review's `log-patch.diff` form). `40623f45b` (the `--max-sessions` setting, the client's SETTINGS
  logged, `logging`, the `ConnectionTerminated` line) is APP-FEATURES-PROBE-2's, reviewed by its own row. The fix's own
  commits touch no code: `b581286e1` two docs, `0849b70b5` the line doc.
* **Each corrected sentence against the new log lines** (*read*, the committed logs):
  * `51690580765/ios/wt.log`: 18 `handshake done, alpn h3` (the old line) and nothing else: "18 ALPN choices (9 loads × 2
    tries) and no request" holds, and the n12 row's "this run's log shows only the ALPN chosen" holds.
  * `51702958574/wt-aioquic.log` and `51706396155/wt-aioquic.log` (the plain stand-in): each 18 `alpn chosen, h3`, 18
    `handshake completed, the client's Finished verified`, 18 `Stream 0 reset by peer (error code 268, final size 0)`, 18
    `closed, code 0x100`, 0 `request`; per connection in that order (ALPN, Finished, client SETTINGS, reset, close). So
    "TLS completed in 18 of 18, then the request cancelled and the connection closed with 0x100" holds; same Xcode 26.6
    and iOS 26.5 (23F77) as 51690580765, so carrying it to that run's refusal is a fair inference, labelled as the later
    run's.
  * §7's "with the end logged, TLS completed and the client cancelled its request" holds on the same lines.
* **The mutant redone at the tip** (*measured*, `runs/`): desktop Chrome, one round. Right hash: `alpn chosen`, `handshake
  completed`, client settings, the CONNECT request, 32 MiB exact. Wrong hash (32 zero bytes): 2 `alpn chosen`, 0
  `handshake completed`, 2 `closed, code 0x12e, frame 6, reason '199:TLS handshake failure ... 46: certificate unknown
  ... CERTIFICATE_VERIFY_FAILED'`, no request; the page saw "Opening handshake failed" by hashes and by trust. The new
  line parts a refused certificate from a later refusal, as B1 asked.

## m1 to m3: closed as worded

* **m1**: "By hashes" scoped in the n12 note, the Verdict's n12 line and §7 ("the run's CA trusted: whether the hash is
  taken is not answered"); the untrusted-CA arm is queued as WKWEBVIEW-HASHES-UNTRUSTED and its review.
* **m2**: the isolation rows now cite `app-shell-emulator.md` I4 (COOP and COEP without `Document-Isolation-Policy`, not
  isolated on both WebViews, line 29 and 111 there); `viewer-in-app-shell.md` line 30 confirms its isolated rows had DIP.
* **m3**: a dated "Protocol, amended between the Android and the iOS counted runs" section; read against `5b981bd10`: the
  error's `source` and `streamErrorCode` and the milliseconds in `features.js`, `wt.log` kept, `openurl` retried 3 times
  10 s apart in `ios.sh`. Reporting and retries only, as it says.

Old words are kept struck with a dated correction beside them, as `disk-access.md` §2 does.

## Notes (no fix row)

* **n1.** "the client cancelled its request" is exact but terse: the client reset its request stream with no byte sent
  (H3_REQUEST_CANCELLED, final size 0), so no CONNECT left it. A wording minor for the gathering row, if any.
* **n2** (outside this brief). Both runs' `wt-aioquic-sessions.log` hold 2 aioquic tracebacks each
  (`AssertionError: cannot call reset() more than once` in `_handle_stop_sending_frame`) after the sessions' requests; the
  probe page does not mention them. They come after the 9 CONNECTs and their data, so no verdict moves (*read*, not run).
* The gate was not run by this review (no code changed); CI did not run on the fix (its own Result).

Fixtures of this review's runs: this session's Linux container, Chrome for Testing 159.0.8154.112 headless
(`--no-sandbox` by a wrapper), aioquic 1.2.0, loopback, one round, `SETTLE_S=3`, the tree at `5e8e1f534`; `runs/run.sh`
is the earlier review's, unchanged. Behaviour only; nothing about an iPhone.

## For the owner, in plain words

The fix is right. The earlier review said one sentence claimed the iPhone finished the secure handshake on evidence that
could not show it. The later iPhone runs had already logged the handshake's real end, and I counted it in their logs: in
all 18 tries the iPhone accepted the test server's certificate, finished the handshake, then cancelled its request and
hung up. I also repeated the check that proves the new log line means what it says: with a wrong certificate fingerprint,
Chrome leaves no "handshake completed" line and a "certificate unknown" close instead. The corrected sentences keep the
old words struck beside the new, and the three small points are fixed. One question stays open, and it has its own row:
whether an iPhone accepts our server by its fingerprint alone, without trusting the certificate.
