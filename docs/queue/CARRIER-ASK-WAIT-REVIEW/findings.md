# CARRIER-ASK-WAIT-REVIEW: findings (blind; 2026-12-26)

Reviewed: `claude/ring-fewer-notices` at `433a54c8c` (PR 940, base `claude/app-docs-gather`), the row's commits `64dfd1e25`..`433a54c8c`.
Fixtures of what was rechecked: the committed rows of runs 51866275263, 51868796163, 51869147039 (one ubuntu-24.04 runner,
android-36 x86_64 emulator, WebView 162, `dbts_a1`); this container's Linux for the Rust and Python tests. No time recomputed here is a phone's.

## Rechecked (*measured* from the committed rows)

* Pre-registration: `64dfd1e25` (page) pushed 23:46:15 with `2670fd05b`, setup run 1 started 23:46:19; the predictions
  (`5f37b515c`) pushed 00:12:09, counted run 51869147039 started 00:12:24 at that commit. Both before their runs.
* The rerun's arms and order are the protocol's: 50 visits, five arms, five rounds, decode off then on, each visit
  >= 1 GiB, 20 of 20 asks, no failure; the visits' start order equals `random.Random(20261225 + round + 10*decode)`'s
  shuffle of `wt ws port shared journal`, as `android.sh` and `ring-fewer-notices.md` §The arms write it.
* `stamps.py` rerun on the extracted `visits.tar.gz`: `stamps.jsonl` and `stamps-verdict.json` byte-identical.
* Stamps against the wait: 600 carrier asks, each of hops 1–6 found exactly once inside its own window (an independent
  count, not `stamps.py`'s); 0 sums off by 0.01 ms; 0→1 from 0.32 to 6.7 ms (no sign of a clock-pairing error).
* The page's table: each visit's median then the median of five recomputed (`ws` off 10.75, bound 11.825 → 11.8;
  `journal` off 24.15, on 32.25; `ws` on 21.5, bound 23.65); asks over 25 ms of 100 as written (wt 5, ws 46, port 52,
  shared 55, journal 44 decode off). The ~30 ms steps hold: off, waits cluster at 0–10, 30–40, 60–70 ms in `ws`, `port`, `journal`.
* Code: `the_client_socket_holds_what_chromium_s_does` passes; the mutant without `set_recv_buffer_size` fails it
  (212 992 against 2 097 152). `the_latest_stamps_come_back_in_order` fails on a reversed `latest()`; `stamps_test.py`
  fails without the window's end bound. native-client 18 passed, carrier 15, stamps_test 3; comment budget ok; line
  docs within size.

## Blockers

None.

## Minors (for the row that gathers them)

* m1 (scope): in `shared` and `journal`, hop 5→6 also holds `ring.take(whole).await` (room in the ring) and the
  partial `ring.tell`s (`carrier/src/lib.rs` `read_envelope`): those hand-overs are not stamped apart, so "each
  hand-over under 1 ms" is measured for `port` only. `port`'s 5→6 is a bare `read_exact` and shows the steps (52 of
  100), so the verdict stands; ASKED-FRAME-STEPS would separate them with one stamp after `take`.
* m2: the hops table defines 6 as "the last notice or record queued"; since setup run 2 it is stamped as the last
  byte lands, before the last tell (§Setup run 2 says so). One wording.
* m3: "Q1 and Q2 are expected refuted ... (*derived*, before the counted run)" was pushed at 00:32 (`de976df7b`), after
  the counted run started (00:12:24), before its results: "before the counted run's results".
* m4: "every sum its wait" is true by construction (`stamps.py` telescopes from the page's post to its receipt); the
  check that carries weight is the one above (each hop once in its window): say that one.
* m5: "the relay ... shows the same steps (46 of 100)" is read from `ws`'s whole wait, the relay not stamped: *derived*.
  `wt` off has three asks of 130–170 ms, unmentioned; one 6→7 of 94 ms (`1-shared-d0` ask 4, 172 ms) is under C2's
  median rule but unnamed.
* m6: the receive-buffer endpoint is in `client/native` (the product) with no measured effect on its fixture (Q1, Q2
  refuted); what it earns now is one endpoint instead of two copies. ASKED-FRAME-STEPS's counts should decide keep or revert.
* m7: "CI's three jobs green on every push": the last two pushes (`9b13953cc`, `433a54c8c`, docs only) ran no workflow;
  CI's gate did not run on PR 940 (its base is not `claude/release-v0`). The full gate stops here at the same
  prerequisite (`client/transport/wasm/pkg/transport_wasm_bg.wasm`, no wasm-pack; not installed): `gate.log`.
  Against `claude/release-v0` the branch conflicts in four client files from its earlier work, not this row's; into its base it merges clean.

ready to merge: claude/ring-fewer-notices, 433a54c8c (not merged, by the brief)
