# Does the release's server start BBR's min-RTT clock with the connection?

*2026-12-24, by the session that writes the patch and runs its check. §1–§4 are fixed before any counted row; §5 holds the
results; §7, the same check under the loss bound, is fixed before its counted run, and §8 holds its results. Each claim is labelled source, theory, derived or measured.*

## 1 · The decision

quinn-proto 0.11.19's BBR reads its unset ProbeRtt stamp as expired, so every new connection, and every path a connection
moves to, drops to its smallest window at its first acknowledgements. Two studies found it on the same day and patched it
separately: the browser's (PR 744, `late-quic-start.md` on `claude/wt-start-window-read`) and the native client's (PR 775,
`first-version-trial.md` §6 on `claude/native-new-connection-transfer`). **Does one patch go into the release's server?** The
owner says yes or no; this page gives the case.

| outcome (§4's tests) | leads to |
| --- | --- |
| every test passes in both cells | recommended: the patch merges into `claude/release-v0` after its review; the text for quinn's maintainers ([`../upstream-quinn-bbr-start.md`](../upstream-quinn-bbr-start.md)) is ready, not sent |
| a test fails in a cell | not recommended as is: the failing reading is named, with what would bring the patch back |
| REL is not late in at least 5 of its 10 plain visits in a cell | the gain cannot be read in that cell; the harm tests still read |

## 2 · The patch: one text from two

**Source** (quinn-proto 0.11.19, `src/congestion/bbr/mod.rs`, crates.io):

```rust
fn is_min_rtt_expired(&self, now: Instant, app_limited: bool) -> bool {
    !app_limited
        && self
            .probe_rtt_last_started_at
            .map(|last| now.saturating_duration_since(last) > Duration::from_secs(10))
            .unwrap_or(true)
}
```

`probe_rtt_last_started_at` starts `None` in `Bbr::new`, and `maybe_enter_or_exit_probe_rtt` enters ProbeRtt whenever the
clock reads expired, so the first batch of acknowledgements that is not app-limited does. In `on_ack`, `min_rtt` (starting at
zero) is replaced only `if self.is_min_rtt_expired(now, app_limited) || self.min_rtt > rtt.min()`.

**What the algorithm's own texts do** (source):

* draft-cardwell-iccrg-bbr-congestion-control-00 §4.1.1, `BBRInit()`: "BBR.rtprop = SRTT ? SRTT : Inf" and
  "BBR.rtprop_stamp = Now()".
* Linux `net/ipv4/tcp_bbr.c` (v6.12), `bbr_init`: `bbr->min_rtt_us = tcp_min_rtt(tp);` and `bbr->min_rtt_stamp = tcp_jiffies32;`.
* Chromium's QUIC BBR (`google/quiche`, `quiche/quic/core/congestion_control/bbr_sender.cc` at `27c170c2e`),
  `MaybeUpdateMinRtt`: "// Do not expire min_rtt if none was ever available." then
  `!min_rtt_.IsZero() && (now > (min_rtt_timestamp_ + kMinRttExpiry))`, and the sample is taken
  `if (min_rtt_expired || sample_min_rtt < min_rtt_ || min_rtt_.IsZero())`.

quinn keeps one stamp for both the filter's age and ProbeRtt's timing, and sets it only on entering ProbeRtt, so quiche's
guard alone would not do: once the first sample is in, the unset stamp would read expired at the next batch (*theory*, from
the code above).

**The two patches** (source, their branches):

| | PR 744, `probe-rtt-clock-at-start` | PR 775, `bbr-min-rtt-from-start` |
| --- | --- | --- |
| the clock | `BbrConfig::build` sets `probe_rtt_last_started_at = Some(now)` after `Bbr::new` | `Bbr::new` takes `now` and sets it |
| the first sample | `self.min_rtt.is_zero() \|\| …` first in `on_ack`'s condition | the same clause, the expiry test last |
| in the build | lab feature only | always |
| tests | the window replay (`server/tests/bbr_window.rs`); the mode at 5 ms and at 10 005 ms | the mode after the first ack |
| what it proved (measured) | browser, shaped 1000 and 300 Mbit/s at 40 ms: no late first image in 40 visits against 32 of 40; first image 269–278 ms median against 485–486; no window held small | native client, emulated 20 Mbit/s at 80 ms: no ProbeRtt in 72 of 72 traced connections against 72 of 72; first frame 0.339–0.341 s against 0.382–0.517; a moved path's controller the same |

**The one text** (`patches/quinn-proto-0.11.19-bbr-clock-at-start.patch`, on by default): PR 744's form, which leaves
`Bbr::new`'s public signature alone, with the first-sample clause. The two are the same behaviour: `build` is the only
caller of `Bbr::new` in quinn-proto. Tests, both kept:

* `a_new_bbr_enters_probe_rtt_ten_seconds_after_the_start_not_at_its_first_ack` (`server/src/transport/tuning.rs`):
  Startup at 5 ms, ProbeRtt at 10 005 ms. The unpatched build fails it (`ProbeRtt` at 5 ms, measured).
* `bbr_s_window_after_startup_follows_the_link_when_the_probe_rtt_clock_starts_with_the_connection`
  (`server/tests/bbr_window.rs`): on a replayed 1 Gbit/s, 40 ms link, `min_rtt` 40 ms and the window past 4 MB at 2 s. The
  patch without its first-sample clause fails it (measured); the unpatched build passes it, as it should.

## 3 · What it could harm (theory, from the code)

* **The first min-RTT sample too high or too low.** quinn calls `on_ack` before it updates its `RttEstimator` from the same
  acknowledgement, so the first `rtt.min()` BBR sees is quinn's initial RTT, 333 ms unless set (the release sets none). The
  patch takes it through the zero clause; the unpatched build takes the same value through its expired clock in the same
  call. From the next batch on, both builds take any lower sample and neither takes a higher one until the clock expires at
  10 s. So on a path slower than 333 ms both builds hold BBR's min RTT at 333 ms for 10 s: the patch changes nothing there.
  Not read by §4: the release's controller trace carries BBR's mode and window, not its own `min_rtt`.
* **A link whose queue is already full at the start** (another flow's standing queue, or this client's previous
  connection still draining). The unpatched build's first ProbeRtt drains only its own few packets in flight, then returns to
  Startup about 200 ms and a round trip later; the queue the samples see is the other flow's in both builds. Where the queue
  is this server's own previous connection, the unpatched pause gives it 200 ms to drain before Startup, so its later samples
  may read lower: the patch's Startup then overshoots onto that queue and may lose more at the start. Reading: §4's shallow
  queue cell bounds the overshoot's loss; a cell with a competing flow is not run here (said in §5).
* **A moved path.** quinn builds a new controller for a path to a new address (`PathData::new` in `migrate`), so the patch
  starts that controller's clock at the move: the moved path no longer pauses at its first acknowledgements. A NAT rebinding
  (same address, as `port-only-mapped` compares it) keeps the old controller (`clone_box`) and its clock in both builds. PR
  775 measured the moved path's controller without the pause (above); nothing in the browser's rig moves a path.
* **The first ProbeRtt, 10 s in.** It now runs about 10 s after the connection's start, where today's first is the one at
  the start and today's second runs about 10 s after it: the same schedule after the first. Not read here (visits end
  within 2 s).

## 4 · Protocol (pre-registered)

* **Arms.** **REL**: `series-server` built from `claude/release-v0` at `f893d7743`; **FIX**: built from this branch, which
  is that commit with the patch alone. Both `--release --features telemetry`, traced the same way (a controller row per
  batch of acknowledgements, path samples every 50 ms), so the observer costs are the same in both.
* **Rig** (`lab/fast-link/run.mjs` as the browser study ran it, its cells and arms added on the run branch
  `claude/bbr-start-for-release-run`, workflow `bbr-start-for-release.yml`, readings `claude/bbr-start-for-release-run:lab/bbr-start/read.py`): a veth pair between two network namespaces on a GitHub `ubuntu-24.04` runner, netem
  for half the round trip each way under a tbf at the cell's rate with a tail-drop queue; the release's own client page and
  transport (`client/transport/ts`), Chrome headless as the runner installs it; the series `dbts_b1` frames 0–15 (plain
  fill) and frame 40 (jump); a fresh server and browser a visit; check 1's blasts first (the shaper carries the rate).
* **Cells**, two speeds: **`1000-40-q10`**, 1000 Mbit/s, 40 ms, a **shallow** queue of 10 ms (1.25 MB, a quarter of the
  link's bandwidth × round trip), clean; **`300-40-l1`**, 300 Mbit/s, 40 ms, the rig's 100 ms queue, **1 % random loss**
  each way at netem.
* **Order.** Ten rounds a cell, each arm's plain and jump visits back to back, the arms' order drawn from the seed
  `bbr-start-for-release-2026-12-24` and the kind first flipped every round: 40 visits a cell, 10 a kind and arm. A
  smoke (one round a cell) first, not counted.
* **Readings: first image** F0, ask to frame 0 on a plain visit; **fill**
  F, plain; **jump** J, reported; **bytes as sent for each byte needed**, the server's UDP payload sent
  (`sent_bytes`, retransmissions included, its last path sample) over the envelope bytes the page received; **drops at the
  shaper**, the server-to-client tbf's and netem's packet drops (netem's include the cell's random loss); quinn's lost
  packets; BBR's modes in the visit; **held**, past Startup at the visit's end with its window under 1 MB.
* **Tests, FIX against REL, each cell** (the margins): (1) **first image**: the 95 % bootstrap interval (seeded,
  10 000 resamples) of FIX's median F0 minus REL's lies wholly below 0; (2) **fill**: FIX's median F no more than 10 %
  above REL's; (3) **bytes**: FIX's median bytes-as-sent ratio no more than 0.02 above REL's; (4) **drops**: FIX's median
  shaper drops no more than 25 % above REL's, or 10 packets, whichever is larger; (5) **no FIX visit held**; (6) **no
  ProbeRtt** in any FIX visit's trace (every visit ends before 10 s).
* **Predictions** (derived, from PR 744's runs at 1000-40 and 300-40 with the 100 ms queue, and §3):
  * `1000-40-q10`: REL late (F0 ≥ 350 ms) in 7 or more of 10 plain visits, ProbeRtt before frame 0 in those; FIX late in
    none, F0 median 260–300 ms; plain F within 10 % of each other; the shallow queue drops packets in Startup in both arms
    after frame 0; bytes-as-sent 1.00–1.15× in both.
  * `300-40-l1`: the same split at the start (the random loss does not stop the first ProbeRtt); FIX F0 median 270–320 ms;
    both arms resend what the loss and Startup's overshoot cost, PR 744's clean 300-40 resent ~0.3 of the bytes in every
    arm, so bytes-as-sent 1.2–1.5× in both, within 0.02 of each other.
  * **Refuted by** any test failing, or REL not late in a cell.
* **Not read here:** a competing flow, 10 s in, a phone, another browser, round trips other than 40 ms, a moved path.

## 5 · Results (measured, 2026-12-24)

Counted run 51472440463 at `bda926f58` on `claude/bbr-start-for-release-run`, page `672cece23` (smoke 51470603967, 8 visits,
not counted: every step present, both banners `congestion=bbr`, REL in ProbeRtt in 2 of 2, FIX in 0). GitHub
`ubuntu-24.04`, Chrome 158.0.8127.88 headless; check 1 passed on UDP both ways in both cells; 80 visits, none void, none
timed out, every frame exact; the busiest core at most 0.48 of a core, so the host did not saturate. Rows, traces and the
reading: `claude/bbr-start-for-release-run:lab/bbr-start/rows/` (`read-run-1.md`, by `read.py`).

| cell | arm | late (F0 ≥ 350 ms) | F0 median (range), ms | plain F median (range), ms | J median, ms | sent ÷ needed, median (range) | shaper drops, median | quinn lost packets, median | ProbeRtt | held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1000-40-q10 | REL | 7 of 10 | 468 (191–534) | 816 (520–933) | 111 | 1.275× (1.140–1.567) | 285 | 5 600 | 20 of 20 | 0 |
| 1000-40-q10 | FIX | 1 of 10 | 271 (266–452) | 636 (605–838) | 114 | **1.387×** (1.220–1.734) | 327 | 6 944 | 0 of 20 | 0 |
| 300-40-l1 | REL | 9 of 10 | 517 (321–682) | 1 479 (1 217–1 617) | 362 | 1.369× (1.084–1.742) | 304 | 6 086 | 20 of 20 | 0 |
| 300-40-l1 | FIX | 0 of 10 | 291 (270–320) | 1 184 (1 164–1 210) | 306 | **1.398×** (1.246–1.699) | 346 | 7 012 | 0 of 20 | 0 |

**The six tests (§4), FIX against REL:**

| test | 1000-40-q10 | 300-40-l1 |
| --- | --- | --- |
| (1) F0, interval wholly below 0 | −197 ms (−239 to **+48**): **fails** | −226 ms (−265 to −188): passes |
| (2) fill within +10 % | 636 against 816 ms: passes | 1 184 against 1 479 ms: passes |
| (3) bytes within +0.02× | 1.387× against 1.275×: **fails** | 1.398× against 1.369×: **fails** |
| (4) drops within 25 % or 10 | 327 against 285: passes | 346 against 304: passes |
| (5) none held | 0 of 20: passes | 0 of 20: passes |
| (6) no ProbeRtt | 0 of 20: passes | 0 of 20: passes |

**Reported, not judged** (measured, the same rows):

* **Where the bytes go.** By kind, sent for each byte needed, REL against FIX: `1000-40-q10` plain 1.243× against 1.254×,
  jump 1.564× against 1.652×; `300-40-l1` plain 1.246× against 1.334×, jump 1.516× against 1.470×. Both builds already
  send a quarter to a half more than the reader needs on these cells: quinn's lost packets, 5 600–7 000 a visit, are sent
  again. *Theory:* the patch starts Startup about 200 ms sooner and never pauses it, so its overshoot into the queue
  comes with more in flight; quinn's BBR does not leave Startup on loss.
* **Test (1)'s interval at `1000-40-q10`.** REL's three fast visits (191–224 ms) are faster than every FIX visit
  (266–277 ms but one, 452 ms): with ten visits an arm the bootstrap reaches them. FIX's first image is about 50 ms behind
  today's lucky start and about 200 ms ahead of today's typical one, as the browser study found.
* **Against §4's predictions:** REL late in 7 and 9 of 10 (predicted 7 or more), FIX in 1 and 0 (predicted none: one
  miss), FIX F0 medians 271 and 291 ms (in 260–300 and 270–320); bytes 1.28–1.40×, inside 1.00–1.15× at the shallow queue
  for neither arm (**miss**) and inside 1.2–1.5× with loss, but not within 0.02 of each other (**miss**); the plain fill
  20–22 % faster with FIX, where equal was predicted.

**Verdict, scoped** (§6's fixtures, two cells at 40 ms, the first 2 s of a connection): **not recommended as is**, by §1's
rule: test (3) fails in both cells, test (1) at the shallow queue. The patch gives the reader the first image about
200 ms sooner and the fill 20 % sooner on both cells, and sends 0.03–0.11 more bytes for each byte needed than the release,
which already sends 1.28–1.37. What would bring it back: a Startup that stops overshooting on loss, read with and without
the patch on these two cells, so the bytes test compares two builds whose start differs in the clock alone; or the
owner's word that a fifth of a second on every first image is worth those bytes.

## 6 · Fixtures and limits

GitHub `ubuntu-24.04` runners (4 cores), Chrome headless on the runner, a kernel shaper on a veth pair, not a radio; one
series of one DBT volume (`dbts_b1`, frames 0–15, 34.4 MB, and frame 40); times are compared only between the arms
interleaved on one runner, never quoted as a reader's wait on a real link. The browser study's caveat holds: the tbf's drop
count may read a GSO send as one drop (`late-quic-start.md` §16 on `claude/wt-start-window-read`), so drops are compared
between arms, not read as packets.

## 7 · Under BBRv3's loss bound: protocol (pre-registered, 2026-12-24)

*Fixed before its first counted run by the session that runs it; §8 will hold the results.*

**The decision.** §5's patch costs bytes because its Startup overshoots sooner and quinn's BBR does not leave Startup on
loss. The server already has an option that bounds that overshoot, `--congestion bbr-bound` (`server/src/transport/loss_bound.rs`:
a round losing over 2 % caps the window at 0.85 of the in-flight it reached; opt-in, the release's default is `bbr`). Does
the patch go into the release under that bound, or is the overshoot the controller's question (`design.md` Open, T1) and
the patch waits for it?

| outcome (the tests below) | leads to |
| --- | --- |
| A and B pass in both cells | recommended under the bound: the patch and `bbr-bound` as the release's controller, together, for the owner (the default is the owner's word) |
| A passes and B fails | the bound pays the clock's extra but the pair loses to today's release on the failing reading: named; the patch waits for T1 |
| A fails on bytes or drops | the bound does not remove the clock's extra: the overshoot is T1's, and the patch waits for it |
| test (1) fails in A and B in both cells | the bound takes the first image's gain: the patch waits for T1 |
| REL-B not late in at least 5 of 10 plain visits in a cell | A's gain cannot be read in that cell; its harm tests and B still read |

* **Arms**, four: **REL** and **FIX** as §4 (`f893d7743` and `672cece23`, the same binaries' commits), and **REL-B** and
  **FIX-B**, the same two builds started with `--congestion bbr-bound`. No new server code: the run branch's `run.mjs` passes
  an arm's controller to the server and stops the cell if the server's banner does not read it (`congestion=bbr-bound`
  for the bound's arms, `congestion=bbr` for the others).
* **Rig, cells, readings** as §4: `1000-40-q10` and `300-40-l1`, the same runner image, page, series and check 1.
* **Order.** Ten rounds a cell, each arm's plain and jump visits back to back, the four arms' order drawn from the seed
  `bbr-start-under-bound-2026-12-24` and the kind first flipped every round: 80 visits a cell, 10 a kind and arm. A smoke
  (one round a cell) first, not counted. REL and FIX run again here, so A, B and §5's pair are read from one run.
* **The bound's arms' modes** (derived, from the code): the trace reads BBR's mode by downcasting the controller to quinn's
  `Bbr` (`server/telemetry/src/cc_trace.rs`), which `LossBound` is not, so under the bound every trace row's mode is empty.
  For REL-B and FIX-B, **ProbeRtt** is read as a window of at most 8 packets (9 600 B) anywhere in the visit, and **held** as
  a window under 1 MB at the visit's end; for REL and FIX both are read from the mode as §4. *Measured on §5's rows:* every
  visit with ProbeRtt in its trace had a smallest window of 4 800–5 680 B, every visit without one at least 135 036 B (80 of
  80). *Limit:* the bound's own floor is 4 packets, so a cap that low would read as ProbeRtt; at these cells' bandwidth ×
  round trip (1.5 and 5 MB) a cap is 0.85 × at least 0.7 of it.
* **Amended after the smoke, before the counted run** (run 51491062643 at `4f25ea47b`, 16 visits, not counted: every banner
  read its arm's controller; REL-B's smallest window 5 304 B, FIX-B's at least 231 697 B, as the ProbeRtt reading assumes).
  At `300-40-l1` both bound arms ended under 1 MB (731 880 and 871 878 B): there the window under 1 MB is the bound's cap,
  which **held** cannot tell from a stuck BBR without the mode. So for REL-B and FIX-B test (5) is **reported, not judged**;
  what a held window costs the reader is read by test (2). Nothing else changes.
* **Tests, the six of §4 with their margins**, each cell, twice: **A**, FIX-B against REL-B (the clock alone, under the
  bound); **B**, FIX-B against REL (what the release would ship, against what it ships). Reported, not judged: §5's pair
  again, and REL-B against REL.
* **Predictions** (theory, from `loss_bound.rs` and §5's traces):
  * REL-B late as REL (F0 ≥ 350 ms in 7 or more of 10 plain visits a cell, ProbeRtt in all its visits): the bound passes
    every event to the inner BBR, whose first ProbeRtt comes before any loss. FIX-B none in ProbeRtt; F0 median 260–310 ms
    at `1000-40-q10` and 270–330 ms at `300-40-l1`: frame 0 lands in the first rounds, mostly before the first lossy round.
  * Bytes for each byte needed: REL-B and FIX-B below REL's (1.275× and 1.369× in §5), at 1.05–1.25× at `1000-40-q10`,
    where the shallow queue's overshoot losses cross the 2 % threshold and the cap stops them in two or three rounds, and
    1.10–1.30× at `300-40-l1`, where 1 % random loss alone stays under it and only the overshoot rounds cap; FIX-B within
    0.02 of REL-B. So A passes (1)–(6) and B passes (2)–(6) in both cells; B's (1) passes at `300-40-l1` and may fail at
    `1000-40-q10` as §5's did, by REL's few lucky starts.
  * Plain fill: FIX-B within 10 % of FIX's, at most 10 % above REL-B's and REL's.
  * **Refuted by** any of A's or B's tests failing but B's (1) at `1000-40-q10`, REL-B not late, or a B arm's bytes at or
    above its unbounded twin's.
* **Not read here:** what §4 does not read; `cubic-restart`; the bound on a phone or a real link (T1's).

## 8 · Under the loss bound: results (measured, 2026-12-24)

Counted run 51492946401 at `d6f6c1237` on `claude/bbr-start-for-release-run`, page `4530b8889` (§7 as amended after the
smoke 51491062643). GitHub `ubuntu-24.04`, the runner's Chrome headless; check 1 passed on UDP both ways in both cells;
160 visits, none void, none timed out; every banner read its arm's controller (`congestion=bbr` for REL and FIX,
`congestion=bbr-bound` for REL-B and FIX-B); the busiest core at most 0.60 of a core, so the host did not saturate. Rows,
traces and the reading: `claude/bbr-start-for-release-run:lab/bbr-start/rows/` (`read-run-2.md`, by `read.py`).

| cell | arm | late (F0 ≥ 350 ms) | F0 median (range), ms | plain F median (range), ms | J median, ms | sent ÷ needed, median (range) | shaper drops, median | quinn lost packets, median | ProbeRtt | held |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1000-40-q10 | REL | 8 of 10 | 499 (207–550) | 855 (536–901) | 114 | 1.302× (1.171–1.634) | 278 | 5 586 | 20 of 20 | 0 |
| 1000-40-q10 | FIX | 0 of 10 | 277 (272–295) | 626 (596–697) | 115 | 1.424× (1.201–1.678) | 334 | 7 399 | 0 of 20 | 0 |
| 1000-40-q10 | REL-B | 5 of 10 | 342 (181–685) | 771 (549–1 042) | 112 | 1.139× (1.072–1.425) | 132 | 2 742 | 20 of 20 | 0 |
| 1000-40-q10 | FIX-B | 0 of 10 | 276 (271–287) | 635 (597–715) | 115 | **1.165×** (1.085–1.437) | 142 | 2 775 | 0 of 20 | 0 |
| 300-40-l1 | REL | 8 of 10 | 482 (263–524) | 1 390 (1 180–1 449) | 345 | 1.398× (1.145–1.681) | 274 | 5 731 | 20 of 20 | 0 |
| 300-40-l1 | FIX | 0 of 10 | 276 (269–320) | 1 211 (1 171–1 359) | 340 | 1.424× (1.213–1.784) | 356 | 7 348 | 0 of 20 | 0 |
| 300-40-l1 | REL-B | 7 of 10 | 580 (210–765) | 1 584 (1 133–3 699) | 302 | 1.181× (1.025–1.405) | 90 | 1 450 | 20 of 20 | 11 |
| 300-40-l1 | FIX-B | 3 of 10 | 326 (271–592) | **1 633** (1 180–3 704) | 250 | 1.122× (1.029–1.400) | 51 | 787 | 1 of 20 | 7 |

**The tests (§7):** A, FIX-B against REL-B; B, FIX-B against REL. Test (5) for the bound's arms is reported (§7's amendment).

| test | A, 1000-40-q10 | A, 300-40-l1 | B, 1000-40-q10 | B, 300-40-l1 |
| --- | --- | --- | --- | --- |
| (1) F0, interval wholly below 0 | −66 ms (−256 to **+60**): **fails** | −254 ms (−311 to **+28**): **fails** | −223 ms (−255 to −72): passes | −156 ms (−196 to −26): passes |
| (2) fill within +10 % | 635 against 771 ms: passes | 1 633 against 1 584 ms: passes | 635 against 855 ms: passes | 1 633 against 1 390 ms: **fails** |
| (3) bytes within +0.02× | 1.165× against 1.139×: **fails** | 1.122× against 1.181×: passes | 1.165× against 1.302×: passes | 1.122× against 1.398×: passes |
| (4) drops within 25 % or 10 | 142 against 132: passes | 51 against 90: passes | 142 against 278: passes | 51 against 274: passes |
| (5) none held, reported | 0 of 20 | 7 of 20 | 0 of 20 | 7 of 20 |
| (6) no ProbeRtt | 0 of 20: passes | 1 of 20: **fails** | 0 of 20: passes | 1 of 20: **fails** |

**Reported, not judged** (measured, the same rows):

* **§5's pair again.** FIX against REL: F0 −222 and −206 ms (intervals below 0 in both cells this time), fill 626 against
  855 and 1 211 against 1 390 ms, bytes 1.424× against 1.302× and 1.424× against 1.398× (test (3) fails in both cells
  again), drops 334 against 278 and 356 against 274 (test (4) fails at `300-40-l1`, passed in §5).
* **Bytes by kind**, sent for each byte needed, REL / FIX / REL-B / FIX-B: `1000-40-q10` plain 1.234 / 1.254 / 1.116 /
  1.133×, jump 1.524 / 1.650 / 1.368 / 1.431×; `300-40-l1` plain 1.218 / 1.307 / 1.029 / 1.048×, jump 1.584 / 1.466 /
  1.281 / 1.293×. Each bound arm sends 0.16–0.30 less for each byte needed than its build under `bbr`.
* **The one FIX-B visit read as ProbeRtt** (`300-40-l1`, round 8, jump) is the limit §7 names: its window fell to 4 800 B
  at 82 ms, the bound's cap at its floor of 4 packets. *Derived from its trace*, not ProbeRtt: the patched BBR has none in
  its 40 traced visits without the bound (§5, and FIX here). *Corrected 2026-12-24:* this said "46 packets lost against
  1 301 delivered"; the trace counts bytes (`cc_trace.rs`), and its path sample at 50 ms reads one packet, 46 bytes, lost.
  One 46-byte packet in a 1 301-byte first round is 3.4 %, and the bound judged that round with the in-flight of the ack
  batch before (46 B, against 196 956 B when the round closed), so the cap went to its floor: a defect of
  `loss_bound.rs`, not the overshoot the bound exists to stop. In that visit the bound's arm is below its best. Fixed on
  `claude/bbr-bound-first-round` (`docs/transport/transport-conclusions.md` §1 *Built since*); not rerun here.
* **What the bound costs at `300-40-l1`.** 8 of 20 FIX-B visits had a window under 200 kB after 300 ms, against 1 of 20
  FIX (REL-B's 14 of 20 against REL's 8 cannot be read so: REL's low windows are its ProbeRtt); the plain fill's tail
  reached 3.7 s in both bound arms (1.45 s without). At the shallow queue the bound costs no fill: FIX-B 635 against FIX's
  626 ms. *Corrected 2026-12-24:* this said "1 % random loss does cross the 2 % threshold: in a small early round a few
  losses are over 2 % of it". The cell's losses are not independent packets (*measured*, losses within 2 ms of each
  other grouped as one event, by the review's `bursts.py` on these traces): under the bound a visit has 26–27 loss events
  of median 11 packets, 4–5 % of them one packet; REL and FIX 29–30 events of median 27 and 40. Independent 1 % loss on
  the ~26 000 packets a visit sends would be ~260 one-packet losses. *Theory, not checked:* netem drops a whole GSO
  send, as §6 notes tbf counts one. *Derived:* an 11-packet burst is over 2 % of any round under ~550 packets, so the
  bound caps on every loss event in the first ~0.5 MB of flight. The cost above is the bound's under ~11-packet burst
  loss at 1 % of packets, not under 1 % random loss.
* **Against §7's predictions:** REL-B late in 5 and 7 of 10 (predicted 7 or more: **miss** at `1000-40-q10`), ProbeRtt in
  20 of 20 in both (hit); FIX-B F0 medians 276 and 326 ms (in 260–310 and 270–330), late in 3 of 10 at `300-40-l1`
  (none predicted: **miss**); bytes below REL's in both bound arms and both cells and inside 1.05–1.25× and 1.10–1.30×
  (hit), but FIX-B not within 0.02 of REL-B in either cell (+0.026 and −0.059: **miss**); A failing (1) in both cells and (3)
  at `1000-40-q10` (**miss**); B failing (2) and (6) at `300-40-l1` (**miss**); FIX-B's fill within 10 % of FIX's at
  `1000-40-q10` (hit), 35 % slower at `300-40-l1` (**miss**). *Corrected 2026-12-24:* this said §7's theory that 1 % random
  loss alone stays under the bound's threshold "is refuted by the early rounds"; it is not tested: the rig's loss comes in
  bursts of ~11 packets (above), which the theory did not assume.

**Verdict, scoped** (§6's fixtures, two cells at 40 ms, the first 2 s of a connection): by §7's table, **A fails on bytes**
(+0.026× at `1000-40-q10`, against a margin of 0.02), so **the patch waits for T1**. *Corrected 2026-12-24:* this said "the
bound does not remove the clock's extra bytes, it shrinks them"; the test cannot resolve its margin. A's bytes difference
is +0.026 (95 % interval −0.17 to +0.29) at `1000-40-q10` and −0.059 (−0.18 to +0.14) at `300-40-l1` (*measured*, 20 000
bootstrap resamples, the review's `recompute.py`): under the bound the clock's bytes are undecided by ten visits a kind,
and the rule as written sends the patch to T1. Against today's release (B), the patch under the bound gives the first
image 156–223 ms sooner and sends 0.14–0.28 less for each byte needed, but at `300-40-l1` its fill is 17 % slower
(1 633 against 1 390 ms) and its tail reaches 3.7 s, under ~11-packet burst loss and with one visit capped by the
bound's code (above): what the bound costs there is the bound's, and T1's to weigh with the fixed code (`design.md` Open).
Not recommended as is.
