# The first version's trial: does reconnecting stand, does make-before-break earn its place, does the move come back?

*2026-12-23. The protocol is [`first-version.md`](first-version.md) §5 at `377388818` (its review's fixes in; run as
written, not rewritten). This page holds what §5 leaves to the row: the build, the exact moments, the seed and the
reading, **pushed before the first counted run**. Emulation only: behaviour, and differences between arms interleaved
on one runner, never a phone's times.*

## 1. The decision (§5, unchanged)

Whether the first version stands as decided (reconnect, make-before-break where the old path lives, *nearby* ahead),
whether make-before-break earns its place over a plain reconnect, and whether the move's saving on a half-received
frame is what theory says. P1–P5, what refutes each and what each outcome leads to are §5's table and paragraph.

## 2. The build

In `lab/switch-client` (commits `8dc203456`, `53ef2a813`, `3a02f991e`), each piece checked by a test that fails when
the piece is broken on purpose (the mutation named):

| piece | test | mutation that fails it |
| --- | --- | --- |
| make-before-break dials apart from the run's loop; the reader keeps asking on the old connection until the new opens | `the_reader_keeps_asking_on_the_old_connection_while_the_new_one_dials` (a relay drops the new connection's first datagrams for 300 ms) | the handshake awaited in the loop |
| a reader `--ahead k` at `--pace-ms P`, each frame's due time on its schedule (a `due` row), a held loop catching up | that test's due gaps; `reader.rs` tests | the due time taken from the actual ask |
| a jump, `--jump F:J`: once frame F is whole, J asked at once and due at the jump | `a_jump_skips_to_its_frame_due_at_once` | the next ask not moved by the jump |
| a switch at half of a frame, `--switch half:J=CMD`, the bytes read logged | `each_switch_runs_once_at_its_time_or_frame` | the half fired at the whole frame; the half never fired |
| the plain-reconnect arm, `--mode plain-reconnect`: the old dropped at the dial | `a_plain_reconnect_drops_the_old_connection_at_the_dial` | the plain arm keeping the old |
| each frame in flight at a change with its bytes read (an `in_flight` row) | `a_reconnected_fill_resumes_from_its_first_missing_frame` | whole frames left in flight; bytes not counted |
| the reading of the rows | `first_version_rows_test.py` (in the gate) | D_rt from any change; the jump frame read as late; φ not from the ask; a frame never whole not a miss; ΔX in bytes |

**Where §5 says `emulate.sh`.** The namespaces §5 means ("as *AE* ran it", the router between client and server, each
client link shaped by `netem`) are `emulated.py`'s, which *AE* ran on its runners; `emulate.sh` is two namespaces with no
router and no shaping. The trial's driver, [`first_version.py`](../../../lab/switch-client/first_version.py), uses
`emulated.py`'s topology and adds the shaping, the cells' moments and the dead path; `emulate.sh` is unchanged.

## 3. Fixtures and moments

* **Host.** One GitHub `ubuntu-24.04` runner, every cell in one job, `sch_netem` loaded; the runner's CPU busy share
  each second in `cpu.tsv`. Its kernel, cores and CPU in `host.txt`.
* **Links.** Client ↔ router over a Wi-Fi link and a mobile link, each shaped at both ends by `netem delay 40ms rate
  20mbit limit 10000` (`R` = 80 ms, 20 Mbit/s each way, no loss); router ↔ server unshaped.
* **Series.** 48 frames of 607 232 bytes (593 KiB, `dbts_a1`'s per-frame size), random bytes; the product's
  `series-server --raw-quic` with its defaults, restarted for every run.
* **Arms**, all `--trigger os` (rtnetlink): **reconnect** `--mode plain-reconnect`; **make-before-break** `--mode
  reconnect`; **move** `--mode migrate`.
* **Switches.** *W* (Wi-Fi lost): Wi-Fi's address and routes removed, then 0.2 s later (`S`) the default route via mobile.
  *B* (Wi-Fi back): Wi-Fi's address and default route added while mobile's address stays; 2 s later mobile's routing
  table is flushed (the old path ends). The switch's time is Wi-Fi lost (*W*) or Wi-Fi added (*B*).
* **Cells**, 12 rounds each, the reader at `P` = 937 ms:

| cell | reader | the switch falls |
| --- | --- | --- |
| W-read, B-read | frames 0–11, `k` = 1 | `φ` after frame 4's ask, `φ` uniform over 0 to `P` |
| B-dead | as B-read | `φ` uniform over 0 to 0.30 s; the router drops all forwarding on the Wi-Fi link from just before Wi-Fi is added to 0.5 s after |
| W-jump, B-jump | frames 0–3 at pace; once frame 3 is whole, a jump to frame 32, then 33–35 at pace | when half of frame 32 has arrived (the client's `half` row signals the driver) |
| W-early | frames 0–9, `k` = 4 (four asked at once) | 0.5 s after frame 0 is whole |

* **Seed and order.** Seed **20261223**. Each cell has its own generator, seeded `20261223 × 100 + i` with `i` the cell's
  place in W-read, W-jump, B-read, B-jump, B-dead, W-early (0–5); per round it shuffles the three arms, then draws `φ`,
  the same `φ` for the round's three arms. Cells run in that order. `order.tsv` logs each run's round, arm, `φ` and exit.

## 4. The reading

[`first_version_rows.py`](../../../lab/switch-client/first_version_rows.py) writes one line a run (`runs.tsv`) and each
prediction's count, as §5 words it:

* `D_rt`: from the new path's step to the first `change` row naming a source. Ready: the new connection's handshake
  (reconnect arms) or the `move` row, from the switch.
* A frame is late by its last byte less its `due` row; the jumped-to frame is read as the jump's wait instead.
* `f/F` at the switch: the `half` row's bytes over the frame's. P5's allowance, 100 ms + `ΔX`, takes `ΔX` as the bytes
  in flight at that reconnect arm's change (its `in_flight` row) over 20 Mbit/s.
* The server's loss declaration: its first `packets lost` line after the switch, mapped through the switch log's clocks.
* P3 on B-read compares the late sums; on B-jump the waits. P4's B-dead difference is the late sums; rounds whose `D_rt`
  is 0.5 s or more are reported apart.
* A miss is a run with no switch, no `done` end, a frame due and never whole, or a non-zero exit; counted, not dropped,
  and its round left out of the paired counts.

A dry run in a container without `sch_netem`, one round a cell, unshaped, ran every cell to its end with no miss
(behaviour only; no time from it is read).

## 5. Results (measured, 2026-12-23)

Run 51394052771 at `a748d1a71` (this page pushed before it at `26e830e4a`), every cell's 12 rounds on one
`ubuntu-24.04` runner (4 cores, AMD EPYC 9V74, kernel 7.0.0-1020-azure); no core above 25 % busy in any second, so the
host did not saturate. Rows: [`runner/`](../../../lab/switch-client/rows/2026-12-23-first-version/runner/) (`runs.tsv`
one line a run, `summary.txt` the counts below). **Misses: 0 of 216 runs.** `D_rt` was 1–2 ms in every run (the
emulation's rtnetlink; a phone's `D_os` is not this). Times are differences between arms on this runner, not a phone's.

| | result (range over 12 rounds unless named) | verdict by §5's rule |
| --- | --- | --- |
| P1 | W-read: make-before-break late in **2 of 12** rounds (`φ` 0.269 s by 0.280 s; `φ` 0.003 s by 0.010 s), plain reconnect in 1 (`φ` 0.269 s, by 0.279 s), the move in 0. B-read: plain reconnect late in 1 (`φ` 0.315 s, by 0.123 s), the others in 0 | **refuted** in W-read (more than 1 of 12, and a late frame at `φ` under 0.30 s − `D_rt`) |
| P2 | W-jump, the move's wait less make-before-break's: −0.095 to −0.370 s, 7 rounds at −0.33 to −0.37 s; `f/F` at the switch 0.50–0.52 | **§4's formula refuted** (outside −0.16 to −0.04 s in 9 of 12); below −0.10 s in **11 of 12**: the owner's choice of §4 |
| P3 | B-jump: make-before-break faster than the move by 0.083–0.091 s in 12 of 12 (waits 0.337 s against 0.420–0.428 s); B-read: no late frame in either | holds (the move faster by > 100 ms in 0 of 12) |
| P4 | B-jump: plain reconnect slower than make-before-break by 0.438–0.621 s, over 100 ms in 12 of 12 (predicted 0.28 s + `D_rt`). B-dead: make-before-break's new connection ready at 1.083–1.084 s (derived 1.08 s + `D_rt`), no late frame in 12 of 12; plain reconnect's late sum 0.555–1.424 s (predicted 0.48–0.77 s) | holds: make-before-break stays |
| P5 | W-early: no late frame in any arm in 12 of 12 (allowance 100 ms + `ΔX`, `ΔX` 0.23 s) | holds |

**Where the reconnect arms lose (measured, from the rows).** In W-jump both reconnect arms are ready 0.285 s after Wi-Fi
is lost (`S` + `D_rt` + one `R`), the first byte of the frame asked again comes 0.090 s after its ask, and its last byte
0.40–0.49 s (10 runs of 24) or 0.61–0.66 s (the other 14; *corrected 2026-12-23*, was 9 and 15) after the ask, where the link's rate gives `R + X(F)` = 0.32 s. The
move's last byte comes 0.58–0.61 s after the switch, the server declaring the old path's packets lost 0.325 s after it.
So the gap is not `ΔX` alone: the whole frame on a new connection takes 0.08–0.34 s longer than the link's rate gives,
and the move keeps half of it. *Corrected 2026-12-23* (the review's M1; this
sentence said a new connection's congestion window starts small and grows per round trip): by source the server starts
every new connection, as it starts a moved path (*AE* I2), at BBR's 240 000 bytes, above this link's 200 000-byte
bandwidth-delay product, so the window's start does not explain it; §6 reads the cause. The same slower transfer is why P1 fails in W-read (a
frame owed at the switch, due `P − φ`, waits 0.29 s for the new connection and 0.40–0.66 s more for the frame) and why P4's differences exceed their
predictions.

**The loser checked once.** No verdict here goes against the move (P3 and P5 hold; nothing drops it), so §5's re-run of
the move at its best is not owed. The loser of W-jump is the reconnect; at its best it would send its ask in 0-RTT, but
the product's server issues no ticket that allows early data (*AE* I3, `0rtt_unavailable`, seen again in this row's dry
run), so it ran at the best the product allows.

**Verdict (scope: this emulation, one runner, `R` 80 ms, 20 Mbit/s, no loss, 607 kB frames, `D_rt` 1–2 ms).**
Make-before-break earns its place over a plain reconnect (P4: 0.44–0.62 s on a jump with Wi-Fi back, and no late frame
where plain reconnect shows 0.56–1.42 s with the new path dead for 0.5 s). Make-before-break is no slower than the move
where the old path lives (P3). Where Wi-Fi is lost abruptly the move is ahead on a jump by more than the 100 ms line in
11 of 12 rounds, about three times §4's `ΔX`, and with one frame held ahead a frame owed at the switch was late in 2 of
12 rounds for make-before-break: by §5, *nearby*'s depth is the next question (P1), and the choice of §4, the move or an
ask by offset, goes to the owner (P2).

**For the owner, in plain words.** We ran the three ways of surviving a network change against each other on a test
machine that pretends to be a phone losing or regaining Wi-Fi, 12 times each. Keeping the old connection while the new
one opens is clearly worth it when Wi-Fi comes back: it saves about half a second on a jump and avoids a late image
when the new network is slow to start. When Wi-Fi is lost suddenly, moving the connection instead of reconnecting
saved about a third of a second on a jump, three times what we predicted, because a fresh connection starts slowly; and
with only one image held ahead, a reader sometimes saw one image late (2 rounds of 12). So two choices come back to
you: whether to build the move (or resume a half-received image by offset, which saves the same), and how many images
the reader should hold ahead. These are emulated times, not a phone's.

## 6. Why a new connection's first frame is slow (pushed before its run)

*2026-12-23, the row that reads §5's slow transfer. Same emulation and fixtures as §3; behaviour, and differences
between builds interleaved on one runner, never a phone's times.*

**Decision.** Whether the 0.08–0.34 s a new connection's whole frame takes beyond `R + X(F)` is a waste the server
removes. Outcomes: the cause is one fault with a small fix (the fix lands, and §5's W-jump and W-read differences are
re-read without it); or no single cause (nothing to do: the move or *nearby*'s depth covers it, said with the
measured ramp).

**What the rows already show (measured, §5's rows).** The first frame on the very first connection is slow too:
frame 0, ask to last byte, 0.38–0.48 s in W-jump's 36 runs, where a warm frame takes 0.336 s in every run. In the slow
mode a frame asked again on the new connection reaches its half at 0.53 s and its end 0.13 s later, at the link's rate:
the transfer stalls early, then runs at full rate. No `packets lost` line follows the new connection in any of the 24
runs. The old connection is migrated by the server in all 24 ("migration initiated" from the mobile address).

**The candidates, by source** (quinn-proto 0.11.19 as patched, *theory*):

* **Start-up pacing.** quinn's pacer refills at `1.25 × window / smoothed RTT` (`connection/pacing.rs`); the smoothed RTT
  is the handshake's first sample, not the 333 ms initial value, and 1.25 × 240 000 bytes per 80 ms is 30 Mbit/s, above
  the link. Predicts no stall. Ruled out unless the trace shows a smoothed RTT above 120 ms.
* **Receive windows.** The client keeps quinn's defaults: 1 250 000 bytes a stream, the connection unlimited; a frame is
  607 240. Predicts no stall. Ruled out.
* **Ack rate.** The client acks every second packet with a 25 ms maximum delay, the same on the warm connection, which
  runs at the link's rate. Predicts no difference between a new and a warm connection. Ruled out.
* **BBR's first ProbeRtt.** `bbr/mod.rs`: `probe_rtt_last_started_at` starts `None`, and `is_min_rtt_expired` reads
  `None` as expired:

  ```
  fn is_min_rtt_expired(&self, now: Instant, app_limited: bool) -> bool {
      !app_limited
          && self
              .probe_rtt_last_started_at
              .map(|last| now.saturating_duration_since(last) > Duration::from_secs(10))
              .unwrap_or(true)
  }
  ```

  So the first batch of acknowledgements that is not app-limited puts every new BBR, a new connection's or a moved
  path's, into ProbeRtt: its window becomes `0.75 ×` the bandwidth estimate `×` min RTT (4 × MTU at the least), held until
  bytes in flight fall under it and then 200 ms and a round trip. The server's telemetry test already records it ("quinn's
  BBR enters ProbeRtt at its first batch"). BBR's draft starts the clock at the connection instead,
  draft-cardwell-iccrg-bbr-congestion-control-02 §4.2.1, `BBROnInit()`: "BBR.min_rtt_stamp = Now()", with
  "MinRTTFilterLen is 10 secs". Predicts the stall, and its size by when in the transfer the first such batch lands:
  the bimodal split.

**The fix (built).** [`patches/quinn-proto-0.11.19-bbr-min-rtt-from-start.patch`](../../../patches/quinn-proto-0.11.19-bbr-min-rtt-from-start.patch):
a new BBR's ten-second clock starts when it is built (`Some(now)`), and its min RTT is taken from the first sample
(`min_rtt.is_zero()`, as Chromium's BBR takes it; without it the clock now not expired would leave min RTT at zero).
It removes the ProbeRtt episode at every connection's and every moved path's start; nothing else in BBR changes. Test:
`a_new_bbr_starts_in_startup_not_probe_rtt` (`server/src/transport/tuning.rs`), failed by the unpatched build (mode
`ProbeRtt`); the telemetry test's expected mode moves to `Startup`. The min-RTT clause has no unit test (quinn's
`RttEstimator` cannot be built outside quinn); the trace shows it (below).

**Protocol.** One `ubuntu-24.04` runner, §3's links, series and seed **20261223**; workflow
`native-new-connection-transfer.yml`. Two builds of `series-server`: *default* at `dc65f17f8` (§5's), *fixed* at this
branch's tip. `first_version.py --servers default=…,fixed=…`: per round the generator shuffles the six (arm, build)
runs, then draws `φ`, the same for the round's six.

1. **Counted.** W-jump and W-read, 12 rounds, plain release builds. Read by `first_version_rows.py` per build and
   [`transfer_rows.py`](../../../lab/switch-client/transfer_rows.py): the first frame (frame 0, ask to last byte), the frame
   asked again on the new connection (W-jump's reconnect arms), the jump's wait, the late frames.
2. **Trace.** W-jump, 12 rounds, the two builds with `--features telemetry`, `--trace`: the server's controller each
   ack batch (window, bytes in flight, smoothed and min RTT, BBR's mode) and the client's mobile link captured, which
   also says whether the migrated old connection keeps sending there.

**Predictions** (*derived*), each refuted as worded:

| | prediction | refuted if |
| --- | --- | --- |
| T1 | default: the controller is in ProbeRtt within its first 2 s on every connection; fixed: on none | a default connection without it, or a fixed one with it |
| T2 | fixed: the frame asked again takes 0.32–0.37 s, ask to last byte, in 24 of 24 reconnect-arm runs | over 0.37 s in more than 2 |
| T3 | fixed: the first frame takes 0.32–0.37 s in W-jump and W-read | over 0.37 s in more than 4 of 72 |
| T4 | the reconnect arms' jump wait falls by 0.08–0.34 s from default to fixed, round by round | a median fall under 0.08 s |
| T5 | W-read: the fixed build late in no more rounds than the default, per arm | more |
| T6 | the trace shows no smoothed RTT above 120 ms before the frame and no loss on the new connection; the old connection sends under 50 kB on the mobile link after Wi-Fi is lost | either seen: another cause shares the stall |

The move's wait is read, not predicted: a moved path builds a new BBR too, so it should fall as well, and P2's gap
(§5) is re-read from these runs.

**What each leads to.** T1–T4 hold: the patch stays in the server, §5's "where the reconnect arms lose" and the design's
line on what the move adds are re-read without the stall. T2 or T3 refuted with T1 holding: ProbeRtt is part of the
cost; the remainder is read from the trace before anything else is built. T1 refuted: the patch is withdrawn and
option (a) is written with the measured ramp.

### 6.1 Results (measured, 2026-12-23)

Run 51415129292 at `129a5468b` (this section's protocol pushed before it at `ad291e2c1`), both steps on one
`ubuntu-24.04` runner (4 cores, AMD EPYC 7763, kernel 7.0.0-1020-azure); no core above 31 % busy in any second, so the
host did not saturate. **Misses: 0 of 216 runs** (144 counted, 72 traced). Rows:
[`rows/2026-12-23-new-connection-transfer/`](../../../lab/switch-client/rows/2026-12-23-new-connection-transfer/)
(`counted/` and `trace/`, each with `transfer.tsv`, `transfer.txt` and a `summary.txt` per build). Times are
differences between builds on this runner, not a phone's.

| | default (counted; traced) | fixed (counted; traced) | verdict |
| --- | --- | --- | --- |
| T1 | ProbeRtt within its first 2 s on 72 of 72 traced connections (both of each reconnect run's, the move's two controllers) | on 0 of 72 | holds |
| T2 | frame asked again: 0.388–0.660 s; 0.384–0.665 s | 0.340–0.341 s in 24 of 24; 24 of 24 | holds |
| T3 | first frame: 0.382–0.517 s | 0.339–0.341 s in 72 of 72 counted, 36 of 36 traced | holds |
| T4 | jump wait, reconnect: 0.885–1.160 s | 0.837–0.847 s; fall by round 0.041–0.320 s, median 0.108 | holds for reconnect |
| | jump wait, make-before-break: 0.885–1.163 s | 0.838–0.847 s; fall 0.042–0.319 s, median **0.072** | **refuted as worded** (below) |
| T5 | W-read late: reconnect 4 of 12, make-before-break 4 of 12 (`φ` 0.269–0.305 s), move 0 | 0 of 12 in every arm | holds |
| T6 | smoothed RTT at the first data batch 81.3–81.6 ms; no loss row; the old connection's bytes on the mobile link 0 kB in every traced run | 81.2–81.8 ms; no loss row; 0 kB | holds |

**The mechanism, from the trace** (default, W-jump round 1, reconnect, the new connection): at its first batch of
acknowledgements after the ask, 163 ms in, BBR enters ProbeRtt with 236 589 bytes in flight and its window cut to
5 304 bytes; nothing more is sent until bytes in flight fall to 13 389 (256 ms), then its window is 142 000–147 000 bytes
(0.75 × its estimated bandwidth-delay product) for 200 ms and a round trip, below the link's 200 000. When that first
batch lands decides the cost, hence the two modes. The fixed build stays in Startup and its smoothed RTT rises to 217 ms
mid-transfer (the default's to 197 ms): Startup fills the netem queue, as it does on a warm connection; it sends at the
link's rate throughout.

**T4 for make-before-break.** The band was set from §5's excess over `R + X(F)` = 0.32 s, but the fixed frame takes
0.340 s, the warm frame's 0.336 s plus the first frame's 4 ms; this run's default sampled the fast mode more often for
make-before-break (median frame asked again 0.422 s against reconnect's 0.479 s). The fix removes the whole excess in
every run (T2); the fall is smaller than predicted because there was less to remove, not because some is left.

**Bytes as sent for each byte needed** (*measured*, the server's controllers' acknowledged plus lost bytes over the eight
frames read, 4 857 920 bytes): reconnect arms 1.075× in both builds, the move 1.009× in both; the half frame asked again
is the reconnect arms' excess. The fix sends no more bytes.

**§5 re-read with the fix** (same runner, the rounds above, not §5's protocol rerun): P2, the move less
make-before-break on W-jump, **−0.132 to −0.142 s, inside §4's −0.16 to −0.04 s in 12 of 12**, below −0.10 s in 12 of
12: the move's saving is §4's `ΔX`, as predicted, and no longer three times it. P1 in W-read: no late frame in any arm
in 12 of 12 (default 4 of 12 for both reconnect arms, at the same `φ`). The move's own wait falls by 0.086–0.122 s
(0.706–0.707 s against 0.792–0.830 s): a moved path's new controller had the same ProbeRtt.

**Verdict, scoped to this emulation** (one runner, `R` 80 ms, 20 Mbit/s, no loss, 593 KiB frames): the slow first
frame of every new connection was quinn's BBR entering ProbeRtt at its start; the patch removes it, and the new
connection then delivers a frame in the warm connection's time. B-cells and W-early were not rerun with the fix.

**For the owner, in plain words.** The server's congestion control, the part that decides how fast to send, had a
start-up fault in the library we use: on every new connection it paused to re-measure the network's delay almost
at once, before it had measured anything, and for about a quarter of a second sent at a fraction of the link's speed.
That is why the first image on any new connection, and the image asked again after a network change, came 0.04–0.33 s
late. A change of three lines to that library, the way the algorithm's own description starts its clock, removes it: in the
test the first image now takes the same 0.34 s as every other, the reconnect after losing Wi-Fi no longer left an image
late, and moving the connection instead of reconnecting saves 0.13 s on a jump, as predicted, not 0.3. It also speeds
the browser's first image, since every connection uses the same server. Emulated times, not a phone's.
