# The first flight after an idle, inside the path's queue

*Question:* can `bbr-bound`'s first flight after an idle stay inside a 170-packet queue, so that no packet of the frame
the reader waits for is dropped there? *Seen before this* (**measured**, `docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/page.md`
§3 on the ledger, 2026-12-31): FLICK on r40 at 3 % loss up, after the ~4 s idle before the gesture, the server's first
flight filled the relay's 246.8 kB down queue to within 2–23 packets with the list on one stream and overflowed it in 5 of
21 visits (21 of 21 with a stream for each list); a drop in the stop frame's last 300 ms made the stop 80–270 ms late in
15 of 17 visits, none without. Labels: **read** (from code or logs), **theory**, **derived**, **measured**. By the row's
session, 2026-12-31.

## 1 · Rig, fixtures, limits

The rig of `list-a-stream-each.md` §1 unchanged: `lab/want-message/against-today.mjs` on `claude/list-a-stream-each` at
`65bd28db8d`, `--release` server, flags `--congestion bbr-bound --initial-window-bytes 240000 --shallow-send-buffer`, one
relay a visit (`link_impair.py`, loss on the way up alone), `dbts_b1`'s 50 frame sizes padded (2.08–2.20 MB a frame,
`series.mjs`), one 4-core cloud container (server, static host and Chromium headless on cores 0–2, relay on 3). Arms `D`
(the list on one stream, `?list=1`) and `DS` (a stream for each list, `?list=streams`), one visit per invocation.
**Variants:** the *parent*, that tree at `65bd28db8d`; the *fix*, the same tree with this branch's one commit on
`loss_bound.rs` cherry-picked. [`run.sh`](../../../lab/restart-after-idle/run.sh) visits each (link, cell, loss, arm) on
both trees in a round, the tree first alternated by round, arms in the rig's order; the relay's seed is the round's, the
same for both trees. [`read.py`](../../../lab/restart-after-idle/read.py) reads the rows and, from the relay's down-queue
and drop logs, the **restart** (the end of the first silence over 1 s that a flight follows: the idle before the
gesture), the queue's peak and the overflow drops in the 400 ms from it (all down drops are the queue's: loss is up only)
and in the 2 s from it (the stop's frame ends within it). The **stop** is the wait from the flick's last input to frame
24 shown; **late** is over 1590 ms on r40 (both arms' p50 ~1516, one frame 0.84 s).

*Limits:* one relay in a container; r40 (20 Mbit/s each way, 20 ms one way, 170 packets of queue) and c725 (103 Mbit/s,
13 ms one way, 725 ms of queue); `bbr-bound` only; Chromium headless; 12 rounds on r40, 6 on c725.

## 2 · Option 1, read: quinn's BBR has no restart from idle, and its pacer does not pace at BBR's rate

**Read** (quinn-proto 0.11.19 as this tree builds it, `src/congestion/bbr/mod.rs` and `src/connection/pacing.rs`):

* BBR specifies (draft-cardwell-iccrg-bbr-congestion-control-00 §4.3.4.4, *Restarting From Idle*, quoted): "When
  restarting from idle, BBR leaves its cwnd as-is and paces packets at exactly BBR.BtlBw, aiming to return as quickly as
  possible to its target operating point of rate balance and a full pipe." quinn's port has no idle state: no
  line of `bbr/mod.rs` reads an idle or an app-limited restart.
* Its `pacing_rate` is computed and only reported (`metrics()`); the connection's pacer does not read it. The pacer
  refills `window × 1.25 × elapsed / smoothed_rtt` tokens, capped at 2 ms of window (at least 10 packets), whatever
  the controller: after an idle the window is sent at 1.25 windows per smoothed round trip.
* In Startup the window grows by every acknowledged byte: `calculate_cwnd`'s guard `self.cwnd_gain < target_window as
  f32` compares a gain (2.885) with a window in bytes, so it is always true.
* `loss_bound.rs` bypasses nothing: it wraps BBR's `window()` and caps it only after a round losing over 2 %.

So option 1 does not give the behaviour; the restart is built in `loss_bound.rs` (option 2), the only lever the public
`Controller` trait offers being the window.

## 3 · The fix (option 2)

On the first send after an idle longer than a smoothed round trip (nothing in flight at the last acknowledgement),
`bbr-bound` caps the window at the best delivery rate of its last ten rounds × the smoothed round trip / 1.25, and at
least one BDP (best rate × minimum round trip): under quinn's pacer that cap sends the best rate, BBR's restart. The cap
is `inflight_hi`'s, regrown as after a lossy round (1, 2, 4… packets a clean round), and a round begins at the restart,
so the round that spans the idle is not measured as one. Before any round has measured a rate, nothing changes. Three
tests (`a_send_after_an_idle_caps_the_window_at_the_rate`, `a_send_soon_after_emptying_sets_no_cap`,
`an_idle_before_a_rate_sets_no_cap`), each failing on its mutant (the restart not called; any gap a restart; the 1.25
dropped; no round begun; no rate guard).

*Theory:* at 2.5 MB/s and a 100 ms smoothed round trip the cap is 200 kB, of which one 40 ms BDP (100 kB) is on the wire,
so the queue holds about 100 kB of 246.8; RFC 7661's window cap (option 3) would also bound it but restarts below the
rate, and was not built.
