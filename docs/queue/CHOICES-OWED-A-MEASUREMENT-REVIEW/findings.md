# CHOICES-OWED-A-MEASUREMENT, reviewed blind

*CHOICES-OWED-A-MEASUREMENT-REVIEW, 2026-12-25.* The reviewer wrote none of the work (its `by:` is another session's).
Read: the page (ledger `10df81e5a`), the four rows it appended (`5fbd57fe2`), `claude/release-v0` `9c7399ff8`,
`claude/disk-readers` `461b927e0`, and quinn-proto 0.11.19 as published on crates.io. Nothing was run, timed or built: the
page is a reading, so §Reviews' measurement checks become "is each quoted line there, does each derived number
recompute, does each claim stay inside its source". Labels as the page's: *source*, *derived*, *theory*, *measured*.

## Rechecked and holding

* **Item 8.** Every quoted line is there at `9c7399ff8`: `view-worker.js:11` `PROGRESS_MS = 100`, `:34` the
  `setTimeout(flush, PROGRESS_MS)`, `:95–96` the stale comment and `setTimeout(() => startPainter(gl.canvas))`;
  `htj2k.js:11` `finish`, `:79` `dec.getRange ? dec.getRange() : finish(...)`; `htj2k_decoder.cpp:218`
  `.function("getRange", ...)`; `consumer.js` `join` is `#open(opts, () => {})`; `parity.mjs:9`, `:11`, `:65` use
  `finish`. The three recommendations follow from these lines.
* **Item 9.** `git merge-base --is-ancestor`: PR 803's merge `3165cea92` is in `9c7399ff8` and not in B5's `0e3174c89`;
  PR 861's merge `89c55b8bc` is in `9c7399ff8`. Already acted on: SITTING-C-IMAGE-AFTER-BOUND-FIX is done (B13).
* **Item 10, the initial window.** *Source,* the crate: `congestion/cubic.rs:266` `14720.clamp(2 * BASE_DATAGRAM_SIZE,
  10 * BASE_DATAGRAM_SIZE)`, `congestion.rs:105` `BASE_DATAGRAM_SIZE: u64 = 1200`, `congestion/bbr/mod.rs:534`
  `K_MAX_INITIAL_CONGESTION_WINDOW * BASE_DATAGRAM_SIZE`, `:648` `= 200`; BBR's `cwnd` starts at it (`:95`).
  *Derived:* 12 000 and 240 000 B; 38 400 / 240 000 = 0.16. None of the three repository patches of quinn-proto touches
  a controller or the idle timers. `tuning.rs:30–32` sets both controllers' window. Holds.
* **Item 10, the defaults.** `config/transport.rs:376` `max_idle_timeout: Some(VarInt(30_000))`, `:392`
  `keep_alive_interval: None`; the server starts from `TransportConfig::default()` (`tuning.rs:99`); `deploy/` sets
  neither flag. Holds.
* **Items 12, 13.** Prediction 1 and the hosts' sentence are quoted as written (`asked-frame-readers.md:190`, `:197`),
  and the past-RAM series' "~100 GiB on 16 GiB of RAM" (`:203`). The run row keeps to the forced regime. Holds.
* **Rules.** One run row of the four allowed (DISK-READERS-FORCED-ON-RUNNERS); each appended row has its review; the CI
  row cites §CI machines; the phone cell is a protocol only.

## Blocker

**B1. A read past 30 s does not close a Chromium session.** The page's §10 says "after a read longer than about 30 s,
the next network ask waits a whole dial", and KEEP-ALIVE-IDLE-CELL is briefed on it: an Android Chromium cell whose
off arm is predicted to "wait at least two round trips more". The page's own source says otherwise.
`docs/adr/transport-idle-sessions.md` §What a real Chromium does (*measured*, headless Chromium 141, loopback, an open
bidi control stream, the product's shape): "Over a 45 s hold Chromium sent three 29-byte packets, at 15.0, 30.0 and
45.0 s … a keep-alive ping on Chromium's 15 s timer, and it restarts the idle timer at both ends". With server keep-alive
off it was alive at 28, 33, 45 and 180 s. Those rows ran with a 60 s server idle timeout. *Theory:* a 15 s ping is also
below the deployed 30 s, so the session lives. That is not measured at 30 s. The ADR also warns "Do not lean on the 15 s".
What holds the claim is a client that does not ping. The native client is one: `client/native/src/transport.rs:67`
`quinn::TransportConfig::default()`, no keep-alive (*source*), and its test
`the_windows_downloader_answers_after_an_idle_timeout` (`view.rs:663`) shows it redials. Safari is not measured.
The cell's decision, whether the deploy sets the server's keep-alive, is predicted moot for the arm it measures. For
the native client the lever is the client's own `keep_alive_interval`, and the ADR's premise does not apply there:
"the WebTransport API exposes no keep-alive knob" is about a browser. The same claim carries item 17's line "the one
session is closed anyway" and the owner's paragraph ("finds the connection closed"). Item 17's verdict stands without
it: an `end_stream` would still end the fill the reader waits on. **Fix row:** KEEP-ALIVE-IDLE-CELL-FIX (appended).

## Minor (gathered by the file's closing row; no fix row for them alone)

* **m1. Item 17, why the wake arm fails.** The page says `r3_arm.sh`'s `assert s.count(old) == 1` fails. At
  `9c7399ff8` all three `old` strings occur exactly once (`viewer.js` `losslessEl.onclick = `, `consumer.js`
  `  stats() {`, `downloader.js`'s `check` line), so the arm applies. What it injects, `controller.exactClient?.wake()`,
  names a `controller` that `viewer.js` never declares (it imports `controller.js`'s functions only). At the press that
  throws a ReferenceError, and the wake is never posted. `r3_arm.test.mjs` only matches that string, so it passes. The
  verdict holds and is stronger: the arm builds and is silently dead.
* **m2. Item 17, the removal's scope.** "No `endStream` call in `client/transport/`" is true of the callers, since
  `downloader.js` has none. Both transports still define it: `ts/frame-session.ts:282` (and `ts/dist/session.js:214`),
  `wasm/src/lib.rs:56` and `session.rs:658`. The contract has three clauses that use it, not one: `clauses.ts`
  126–135, 147–158 and 372–377. The list also leaves out the fakes in `downloader.test.mjs`,
  `lab/htj2k-transports/fetch-session.ts:63` and `server/README.md:48`. A removal row would need all of them.
* **m3. The words row misses one line.** `docs/transport/design.md:55` (*Decided*): "Initial window: quinn's default
  (12 000 B)". This is the same Cubic number, and INITIAL-WINDOW-WORDS-UNDER-BBR's brief does not name it.
  (`tuning.rs:163` already states BBR's 240 000.)
* **m4. Item 31, "the narrower grant".** The module grants only io_uring, but `wtpacs_io_uring.te:2` says "It reaches
  every container_t on the host". `label=disable` drops SELinux for one container. The two choices are narrower on
  different axes. The recommendation should name both axes.

## Verdict

Items 8, 9, 12, 13 and 17 stand. Item 17's verdict stands as well; m1 and m2 correct its reasons and scope. Item 10's
initial window stands. Item 10's keep-alive has one blocker, B1, and its fix row is appended to
`docs/queue-measure-2026-12-22.md`. There is no PR and no branch: the work is ledger pages, so there is nothing to merge.

## For the owner, in plain words

The reading is mostly right. Every code line it quotes is there, and the quinn numbers recompute: BBR really starts at
240 000 bytes, so the old 38 400 proposal would slow it. One claim is wrong, the one that says a reader who looks at an
image for more than 30 seconds loses the connection. The project's own earlier measurement shows Chrome pings the
server every 15 seconds by itself, so a Chrome session survives minutes of reading without any server keep-alive. The
claim does hold for our native client, which sends no pings and redials after 30 seconds of quiet. That client can be
given its own keep-alive with no server change. So the planned phone test, written for Chrome, would most likely find
no difference. A fix row now points it at the clients that need it, or retires it. Four small corrections to wording
and scope are noted for the closing row.
