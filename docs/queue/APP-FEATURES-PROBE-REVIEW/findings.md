# APP-FEATURES-PROBE-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/app-features-by-route` at `8886a7380`, PR 838 (draft, into
`claude/app-options`, not merged), against the brief, §Reviews and the row's protocol in
`docs/app/evidence/features-by-route/probe.md`. 2026-12-25 UTC.

## What holds (checked)

* **Protocol before the counted runs** (*read*, `gh api` run times against the commits): `ef73e4623` pushed with `c994f18cd`,
  whose push started the setup run 51685145620 at 23:18:57; the amendment (`25005fcd2`, `3af2d29a1`, `45aec229f`, `4e80c0aac`)
  pushed by 23:34:50, before the first counted run 51687240464 (23:34:54, at `4e80c0aac`). Runs 51686089067 and 51686796690
  (failed, cancelled) count for nothing and nothing is drawn from them.
* **The rows are the runs' rows** (*measured*): the four committed `rows.jsonl` and the iOS `wt.log` are byte-equal to the
  workflow artifacts 17809449199, 17811573468, 17813133124 and 17810737790.
* **The numbers recompute**: `verdict.py` over each committed `rows.jsonl` gives each committed `verdict.md` line for line;
  51687240464 Android agrees in every cell, 3 of 3; 51690580765 Android differs only in A-app/snapshot's `keepalive` (as
  written); 51690580765 iOS differs only in the six 26.5 WebTransport cells, by their milliseconds (as written).
* **Each cell read against its protocol line**: the Android table, the iOS table and the verdict's count of seven items
  match the rows and the pre-registered expectations; no time, memory or hardware decoder is concluded.
* **The exactness check works** (*measured*, mutant): `wt_server.py`'s pattern made `i % 250`, one desktop round gives
  `n12 hashes: inexact 33554432 B` (base: exact).
* **The hashes arm is a real test on Chromium** (*measured*): the desktop control with a wrong hash (32 zero bytes) is
  refused ("Opening handshake failed") with hashes and by trust alike, though Chrome runs with `--ignore-certificate-errors`:
  that flag does not reach WebTransport, so "ready with hashes" on Chromium means the hash was taken. Android's WebView
  shares the network stack (*theory*, not run here).
* **Code**: the workflow is push-only on the row's branch and paths, `contents: read`, no secret, actions pinned by commit;
  the shell changes are the two named (DOM storage, the fullscreen client) and the `url` extra; the merge onto
  `claude/app-options` is clean and every line doc stays within 12 288 bytes.

Fixture of this review's runs: this session's Linux container, Chrome for Testing 159.0.8154.112 headless (`--no-sandbox`
added by a wrapper; nothing else of `desktop.sh` changed), aioquic 1.2.0, loopback, one round each, `SETTLE_S=3`; raw rows,
logs and verdict lines in [`runs/`](runs/) (`run.sh`, and `log-patch.diff` for the two logging runs). Behaviour only.

## B1 (blocker on a claim): "QUIC and TLS complete" is not shown by the server's log

`probe.md` §Results, iOS, n12 on 26.5: "QUIC and TLS complete (ALPN `h3`, by hashes and by trust), then the session is refused
**before its CONNECT**", and "the server logged 18 completed handshakes"; §7 and the Result say "refused after the handshake".
The log line is printed on aioquic's `ProtocolNegotiated`, which the server raises when it picks the ALPN from the client's
first flight: before the client has checked the server's certificate. *Measured* here: a client that **refuses the
certificate** (the wrong hash above) leaves exactly iOS 26.5's log, `handshake done, alpn h3` once per attempt and no request
(`runs/wronghash/wt.log`). With the server also logging `HandshakeCompleted` (the client's Finished) and
`ConnectionTerminated`, the two cases part: the good hash logs `client finished`, then the CONNECT; the wrong hash logs
`closed 0x12e ... 46: certificate unknown` and no Finished (`runs/log-base/`, `runs/log-wronghash/`).

So iOS 26.5's refusal is as well explained by WebKit refusing the certificate (the hash not taken, or the run's CA in the
simulator's keychain not applied to QUIC) as by the SETTINGS reading APP-FEATURES-PROBE-2 starts from. Fix row
APP-FEATURES-PROBE-FIX and its review appended; a note added to APP-FEATURES-PROBE-2's brief (running) so its first step tells
the certificate apart.

## Minors (wording; no fix row of their own)

* **m1.** iOS "by hashes and by trust": with the run's CA in each simulator's keychain, the hashes attempt cannot show a hash
  taken even once the session opens; the protocol's iOS question "whether hashes are taken" needs the hashes arm run without
  the CA trusted (for APP-FEATURES-PROBE-2's pre-registration).
* **m2.** "not reconciled here with `viewer-in-app-shell.md`'s isolated 162 rows": `app-shell-emulator.md` I4 already measured
  COOP and COEP without `Document-Isolation-Policy` not isolated on both WebViews; the isolated rows came with that header on
  the loopback server. The probe's rows agree with I4; say so.
* **m3.** `5b981bd10`'s changes between the counted Android rows and the counted iOS run (the error's source and time, the
  server's log, the simulator's launches retried) and the demotion of 51687240464's iOS rows to setup are written in commit
  messages, not in a dated amendment of `probe.md`. Read: reporting and retries only, no case changed.

## For the owner, in plain words

The test of the app features was done honestly: the plan was written down before the counted runs, the recorded results are
exactly what GitHub's machines produced, and the conclusions can be recomputed from them. One sentence went too far. It said
the iPhone's web view finished the secure handshake with our test server and then gave up; the server's log cannot tell that
apart from the iPhone rejecting the server's certificate, which I showed here by making Chrome reject one on purpose and
getting the very same log. So the reason the iPhone refused is still open, and the next step is to log the handshake's real
end, rerun the iPhone case, and correct the sentence. Everything else in the result stands.
