# PAGE-WHOLE-PHONE-KIT-REVIEW: findings

Reviewed PR 1000, `claude/page-whole-phone-kit` `35379e6c1` against `claude/page-whole-android` `40e64284f` (its base), blind:
this session wrote none of the kit. By the brief and §Reviews.

## Checked and standing

* **Pre-registered.** The protocol `5179eac59` at 15:01:40 UTC; the first run 51965837113 at 15:08:18 at `f3e68e94a`. The one
  later edit of the protocol's body before results (arm (b)'s "no WebSocket to fall to") is in `f3e68e94a` (15:08:14),
  labelled *added before the dry run*.
* **Rows recomputed.** `visits.py` rerun here on the committed files of run 51972366658 (`server-sessions.txt` as
  `server.log`, `relay-sessions.txt` as `relay.log`) gives the same `rows.jsonl` and `verdict.json`, line for line, for the
  dry run and both mutants: 8 of 8 counted, "stands"; relay-on-host void by lines 2, 3, 4; other-network void by line 2.
* **The source quoted.** Chromium `android_webview/docs/architecture.md` at HEAD, read 2026-12-26: "WebView runs other services
  (ex. GPU service, Network Service) in-process on all OS versions." (verbatim). So the brief's socket test is rightly corrected.
* **Where the QUIC client runs, in the kit's code.** `Relay.kt` loads `libloopback_relay.so` by `System.loadLibrary` in the
  activity's process; `app/build.gradle.kts` takes `jniLibs/` where `libs.sh` copies both ABIs; no `android:process`
  in the manifest; arm (b) never calls `Relay.start` (`MainActivity.kt`, `Lab.ownTransport`). In the rows: (a)'s main
  process holds one unconnected UDP socket and the relay's listener; (b)'s one UDP socket connected to `10.0.2.2:4433`.
* **The same network for all arms.** One `series-server` on one port and one certificate; (a) and (b) through the APK's
  transport file, (c) through `page_host.py`'s, (d) through its visit file, all at `ADDR`; the relay dials on
  `activeNetwork`. No `adb reverse` outside the relay-on-host mutant (line 3 of every counted visit).
* **Tests.** `visits_test.py` 10 pass. The server's `an_opened_session_is_logged_with_its_peer_and_alpn` passes and fails
  with the log line removed.
* **Nothing outside the brief.** Server: two `info!` lines and one test; the shell: `transport=page` and the relay's start
  and stop guarded by it.

## Blocker

**B1. Five lines of the proof are not held by any test** (`visits.py` mutated here, 17 mutants, 12 killed). Survivors:
(i) line 1's "no wanted session at the server" (`if WANTS[arm] not in kinds` made `False`); (ii) line 4's "the app's
relay carried as many as the server's `wt-pacs/1`" (`carried != native` dropped); (iii) line 4's "a relay listener in
(a)" (`not relay_port` dropped); (iv) "not exact" voids (dropped); (v) "a killed visit is never void" (`void = proof(...)`
for a killed visit). (ii) and (iii) are the brief's "where the QUIC client runs", the line that tells route A from a
relay elsewhere; the dry run exercised only `carried < 1`. The kit's result says "10 tests, each mutated": the lines
above are new code no test fails under. On the phone run, a regression in any of them counts a visit that is not its arm,
or voids a kill. Fix: tests only, one per survivor, each failing under its mutant; no code change.

## Minors (none blocks)

* m1. The protocol names `lab/page-whole/cost/proof.py`; the file is `visits.py`.
* m2. `series-server`'s "session opened" is logged after the client's hello, before the handshake ends and before the
  origin check: a refused or failed connection is logged as a session. Harmless to the proof (an extra session voids,
  never counts); the name says more than the line knows.
* m3. The WebSocket upgrade's `WebSocket session opened` line has no test (the kit says so: "a test of the raw session's line").
* m4. The kit's workflow runs the mutants but does not assert they void: a mutant that counted would leave the job green.
* m5. The other-network mutant ran on (c) only; the arm the decision rests on is (a). Redone on (a) here (below).
* Pre-existing, not this PR: `scripts/comment_budget.sh` flags `lab/viewer-shell/serve.sh` (0.26) on the base too.
