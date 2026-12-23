# NATIVE-NEW-CONNECTION-TRANSFER-FIX-REVIEW: findings

Reviewed 2026-12-23, blind (this session wrote none of the work): PR 775, `claude/native-new-connection-transfer` at
`ddf96f1a1` into `claude/native-first-version-trial`, against its brief (as amended by NATIVE-FIRST-VERSION-TRIAL-REVIEW
M1), the fix row's plan, and `docs/queue-measure-2026-12-22.md` §Reviews and §Rules of this file.

**Verdict: no blocker. Ready to merge: `claude/native-new-connection-transfer`, `ddf96f1a1`.** Not merged (the row
says so). Minors m1 to m6 below, none of which changes a number a reader gets; they go to the gathering row of minors
(§Rules of this file, 2026-12-23).

## What was checked, and how

**The cause, by source** (*read*, quinn-proto 0.11.19 from crates.io, sha256 `0e750cca…befbe`, the checksum
`scripts/patch_crate.sh` pins): `bbr/mod.rs` 213–219, `is_min_rtt_expired` reads an unset `probe_rtt_last_started_at`
as expired (`.unwrap_or(true)`), and `maybe_enter_or_exit_probe_rtt` (221–236) enters ProbeRtt on it; line 88 starts it
`None`. 0.11.19 is still crates.io's newest stable quinn-proto (read 2026-12-23), with the same lines: no upgrade fixes
it. The page's quote of draft-cardwell-iccrg-bbr-congestion-control-02 is verbatim (§4.2.1 `BBROnInit()`:
"BBR.min_rtt_stamp = Now()"; "MinRTTFilterLen is 10 secs"). The page's "as Chromium's BBR takes it" holds:
quiche's `bbr_sender.cc` (main, read 2026-12-23) line 546,
"`if (min_rtt_expired || sample_min_rtt < min_rtt_ || min_rtt_.IsZero()) {`", and line 544 makes an unset min RTT
never expired (`!min_rtt_.IsZero() && …`).

**The fix against the design rules.** One patch of three logic lines (the clock started at build, `now` passed in,
the first sample taken as min RTT); no flag, no new setting. It removes the start-up ProbeRtt of every new BBR (a new
connection's and a moved path's) and nothing else: the next ProbeRtt still comes ten seconds on, as before. The simpler
form was looked for: starting the clock alone leaves BBR's min RTT at zero for ten seconds (mutant 2 below), so both
lines are needed; Chromium's form (an unset min RTT never expired) needs the same `is_zero` clause in `on_ack`. No
simpler form found.

**Tests and mutants, redone** in a work tree at `ddf96f1a1`, this container:

| build | `a_new_bbr_starts_in_startup_not_probe_rtt` | `a_batch_writes_the_inner_window_and_mode` |
| --- | --- | --- |
| as pushed | ok | ok |
| mutant 1: `probe_rtt_last_started_at: None` (the fix undone) | **fails** | **fails** |
| mutant 2: the `min_rtt.is_zero()` clause dropped | ok (survives) | ok (survives) |

Mutant 2 is m1. `cargo test -p series-server` (164 passed), `--features telemetry` (170), `-p server-telemetry` (33),
`scripts/patch_crate.sh quinn-proto --check` (the three patches apply), comment budget, personal paths, both
`lab/switch-client/*_rows_test.py`, and `check_links.py` (3 unresolved, the same 3 on the base branch) pass. The whole
gate stops at its prerequisites here (no WASM client build in this container), as the fix row said;
`scripts/gate.sh --quick --no-browser` log: `docs/queue/NATIVE-NEW-CONNECTION-TRANSFER-FIX-REVIEW/gate.log`.
CI runs no gate on this branch (`gate.yml` runs on `claude/release-*`). Line doc on the merged tree (a fast-forward of
the target): `docs/lines/native.md` 11 202 bytes, under 12 288.

**The page before the run.** §6's protocol is in `ad291e2c1` (committed 19:08:49 UTC), an ancestor of run
51415129292's head `129a5468b`; the run was created 19:09:03 UTC, by the push that carried both. Between `ad291e2c1` and
`ddf96f1a1` the page only gains §6.1: the protocol, predictions and refutation rules are unchanged after the run.
The workflow keeps §Rules' CI terms: push to the row's branch only, `contents: read`, no secret, actions pinned by
commit (`checkout` as `gate.yml`; `upload-artifact` as three other workflows here). The driver's change keeps a
one-server run's order: the shuffle of `[(arm, "")…]` draws the same permutation and `φ` as the shuffle of the arms
for seed 20261223 (checked, 12 rounds, both cells).

**The rows against the page**, recomputed from `rows/2026-12-23-new-connection-transfer/` with scripts of this review
(`runs.tsv` and `cc.jsonl` read directly, not through `transfer_rows.py`):

* 216 runs, every one `done` (144 counted, 72 traced). Holds.
* T1: default, 72 of 72 traced controllers in ProbeRtt within 2 s of their first row (first at 162–171 ms); fixed, 0 of
  72, and none at any time. Holds.
* T2, T3: fixed frame asked again 0.340–0.341 s (24 of 24 counted), first frame 0.339–0.341 s. Hold. The default's
  counted range is 0.388–**0.663** s, not 0.660 (m2).
* T4: per-round falls, reconnect 0.041–0.320 s, median 0.108; make-before-break 0.042–0.319 s, median 0.072, refuted as
  the page says. In the traced step the reconnect fall's median is 0.068 s (m4).
* T5: default late in 4 of 12 in both reconnect arms (rounds 2, 6, 8, 9; `φ` 0.2695–0.3049 s), move 0; fixed 0 of 12 in
  every arm. Holds.
* T6: smoothed RTT at each controller's first batch with over 100 000 bytes in flight 81.3–81.8 ms in both builds; no
  `lost` and no loss row; on the mobile link after Wi-Fi lost, one client port only in every traced run (read from
  `cell.pcap` with a parser of this review for one run, `transfer.tsv`'s 0.0 kB for all 72). Holds.
* P2 re-read: fixed move less make-before-break −0.142 to −0.132 s, in §4's band 12 of 12, below −0.10 s 12 of 12; the
  move's wait falls 0.086–0.122 s. Hold.
* Bytes as sent for each byte needed, recomputed from the controllers' delivered plus lost over 4 857 920 bytes:
  reconnect arms 1.073–1.079×, the move 1.007–1.011×, both builds. The page's 1.075× and 1.009× hold.
* The mechanism paragraph: the fixed build's first data batch paces at 23 532 144 bit/s, `8 × 240 000 B / 81.59 ms`,
  quinn's start-up pacing from BBR's own min RTT: the trace shows the `is_zero` clause working, as the page says.

**Inside the fixtures?** One `ubuntu-24.04` runner, emulated `R` 80 ms, 20 Mbit/s, no loss, 593 KiB frames, both
builds interleaved: the page and `design.md` say so and quote no phone's time. B-cells and W-early not rerun, said.
Neither arm is below its best: both builds ran the same driver, series and seed.

## Minors (none blocks)

* **m1.** No test fails if the patch's `min_rtt.is_zero()` clause is dropped (mutant 2). Without it BBR's min RTT
  stays zero for ten seconds, so its target window is the 240 000-byte initial window whatever the link (*derived*, by
  source: `get_target_cwnd` returns `init_cwnd` when the estimate is zero), a cap on any path whose bandwidth-delay
  product is above it. The page says it has no unit test because `RttEstimator::new` is `pub(crate)` (true); a test
  through a loopback quinn connection reading the controller's state (quinn-proto's `Connection::congestion_state`, whose `Debug` shows
  `min_rtt`) would guard it.
* **m2.** §6.1 T2's default counted range is 0.388–0.663 s (make-before-break's 0.663), written 0.388–0.660.
* **m3.** `design.md` §Open 2 gives "0.10–0.37 s without it, §6"; §6's default rounds give 0.06–0.37 s (the same file's
  §First version line says 0.06–0.37); 0.10–0.37 is §5's. Cite §5 or write 0.06.
* **m4.** T4 is read from the counted step only, as the protocol puts the jump wait there; the traced step's reconnect
  fall has median 0.068 s (default traced frames mostly in the fast mode), which would refute T4 as worded there too.
  The page should say so beside T4's make-before-break note, for the same reason.
* **m5.** The owner's paragraph says the fix "also speeds the browser's first image": by source the browser's
  connections take the same controller factory (`transport/tuning.rs`), but it is not measured here; label it theory.
* **m6.** §6.1 says the fixed build's smoothed RTT "rises to 217 ms"; the traced rows' largest is 227.6 ms (the
  default's 196.9 ms, as written).

## For the owner, in plain words

The fix is right and small. The library our server uses for congestion control paused to re-measure the network at
the very start of every connection, before it had measured anything, and sent slowly for about a quarter of a second;
the patch starts that clock when the connection starts, as the algorithm's published description and Google's own
implementation do. I rebuilt it, undid the fix and saw its test fail, and recomputed every number on the page from the
raw rows: they hold, within an emulated link on one CI machine, not a phone. One line of the patch has no test of its
own (the measured trace shows it working), and a few figures on the page want a small correction; none of that
changes what a reader gets. It is ready to merge.
