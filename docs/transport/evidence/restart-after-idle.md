# The first flight after an idle, inside the path's queue

*Question:* can `bbr-bound`'s first flight after an idle stay inside a 170-packet queue, so that no packet of the frame
the reader waits for is dropped there? *Seen before this* (**measured**, `claude/work-ledger:docs/queue/LIST-STREAM-EACH-SLOWER-CAUSE/page.md`
§3, 2026-12-31): FLICK on r40 at 3 % loss up, after the ~4 s idle before the gesture, the server's first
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

## 3 · The fix (option 2), three caps tried

On the first send after an idle longer than a smoothed round trip (nothing in flight at the last acknowledgement),
`bbr-bound` caps the window at the best delivery rate of its last ten rounds × the smoothed round trip / 1.25, and at
least one BDP (best rate × minimum round trip): under quinn's pacer that cap sends the best rate, BBR's restart. The cap
is held as `inflight_hi`, and a round begins at the restart, so the round that spans the idle is not measured as one.
Before any round has measured a rate, nothing changes. How the cap regrows, and its floor, were changed twice on what the
first rounds showed (**measured**, rows in [`rows/v1`](../../../lab/restart-after-idle/rows/v1) and
[`rows/v2`](../../../lab/restart-after-idle/rows/v2), two rounds each, then stopped):

| cap | commit | what two rounds showed |
| --- | --- | --- |
| 1 · the rate's, regrown 1, 2, 4… packets a clean round (as after a lossy round) | `8ff7df0036` | no overflow in the 400 ms, but the doubling refilled the queue: 5 of 8 fix visits on r40 overflowed 431–609 ms after the restart |
| 2 · the rate's, regrown one packet a clean round until a lossy round | `9202459b1e` | D at 0 %: flights of ~15 kB (the queue's peak 17–19 kB), stop 2023 and 2039 ms: the last rounds' rates were app-limited, so the rate's cap was tiny |
| 3 · as 2, and at least BBR's window at the restart | `19306b377d` | the run of §4 |

Tests (`loss_bound.rs`): `a_send_after_an_idle_caps_the_window_at_the_rate`, `a_restart_under_bbrs_window_holds_bbrs_window`,
`after_a_restart_clean_rounds_add_a_packet_each`, `a_send_soon_after_emptying_sets_no_cap`,
`an_idle_before_a_rate_sets_no_cap`; each fails on its mutant (the restart not called; any gap a restart; the 1.25
dropped; no round begun; no rate guard; BBR's window not the floor; growth not linear; a lossy round not bringing back the
doubling).

*Theory:* at 2.5 MB/s and a 100 ms smoothed round trip the rate's cap is 200 kB, of which one 40 ms BDP (100 kB) is on
the wire, so the queue holds about 100 kB of 246.8. RFC 7661's window cap (option 3) was not built.

## 4 · Results: cap 3 against its parent

**Measured**, 2027-01-01 00:47–02:39 UTC, 12 rounds on r40 (FLICK at 3 % and 0 % loss up, D and DS), 6 on c725 (FLICK
and JUMPS at 3 %, D and DS), 144 visits, the trees interleaved (§1). Rows, the relay's logs and the read:
[`rows/v3`](../../../lab/restart-after-idle/rows/v3) (`read.out` is `read.py`'s output).

| r40 FLICK | overflow in the 400 ms after the restart | a drop in the 2 s after it | stop over 1590 ms | stop p50 ms |
| --- | --- | --- | --- | --- |
| D 0 %, parent / fix | 3/12 / **0/12** | 5/12 / 0/12 | 2/12 / 2/12 | 1516 / 1516 |
| DS 0 % | 10/12 / **0/12** | 12/12 / 3/12 | 4/12 / 6/12 | 1518 / 1658 |
| D 3 % | 1/12 / **0/12** | 3/12 / 2/12 | 2/12 / 4/12 | 1518 / 1516 |
| DS 3 % | 7/12 / **0/12** | 12/12 / 2/12 | 6/12 / 3/12 | 1566 / 1519 |
| pooled | 21/48 / **0/48** | 32/48 / 7/48 | **14/48 / 15/48** | |

* **The overflow after the idle is rarer, not gone** (0 of 48 fix visits within 400 ms; the parent 21 of 48), and drops
  in the 2 s fall from 32 to 7 visits. *Corrected 2027-01-01, by the review's rerun* (**measured**, 8 rounds on fresh
  seeds, `claude/work-ledger:docs/queue/RESTART-AFTER-IDLE-FIX-REVIEW/findings.md`): 2 of 32 fix visits overflowed in the
  400 ms (both D 3 %, 284 and 305 packets queued in 100 ms), the parent 15 of 32; pooled, **2 of 80 against 36 of 80**.
* **The stop is not earlier.** Late stops are 15 of 48 on the fix against 14: in **8 fix visits the restart is too
  slow** — 332–377 packets queued in the 400 ms against the parent's 549–857 — and the stop takes 2024–2088 ms, about
  0.5 s late, with no drop at all; the same rounds' parent visits sent 800–850. Three DS 0 % fix visits sent 584–834 and
  still overflowed 413–513 ms after the restart (a large BBR window at the restart is the floor, cap 3). The other late
  fix visits (1589–1668 ms) had no drop in the 2 s or one after 860 ms.
* **c725 unchanged** (**measured**, 6 rounds): stop p50 FLICK D 419 / 422 ms, DS 420 / 420; JUMPS D 417 / 418, DS 416 /
  414 (parent / fix); no down drop on either tree.

## 5 · Verdict and scope

* **Option 1 fails** (**read**, §2): quinn's BBR has no restart from idle and its pacer never reads BBR's pacing rate.
* **Option 2, as built, does not pass the check.** It keeps the first flight after the idle inside r40's queue in all but
  2 of 80 visits (*corrected 2027-01-01*: "in every visit" held for this run's 48, not the review's rerun), but the stop is no earlier (15/48 late against 14/48) because the cap it restarts at is too small in a sixth of
  the visits: neither the rate of the last rounds (app-limited under the shallow send buffer) nor BBR's window at the
  restart (small after an opening loss) estimates the path, and a packet a round cannot recover in a flick's 1.5 s. It
  is **not ready to merge**; the draft PR says so.
* **What would decide it** (**theory**): a restart cap from an estimate that is not app-limited — the largest in-flight a
  clean round reached before the idle, or BBR's own bandwidth filter, which quinn does not expose — or option 3 (RFC 7661).
* *Scope:* §1's limits; the r40 late counts are 12 visits a cell.

## 6 · A restart held one round (2027-01-01)

*Protocol* (the review's fix row, 2027-01-01): simplest first, each replacing the last, (1) the rate's cap of §3 without
BBR's window as its floor, held only for the round the restart begins, then the cap held before it (a loss cap smaller
than the restart's is kept through it); (2) if (1) refills the queue when it lets go, the largest in-flight a round that
was not lossy reached before the idle, held one round; (3) RFC 7661's cap. Checked as §4, with no overflow in the 400 ms
after the restart and no fix visit under 535 packets queued in them (the parent's fewest). A cap that overflows in a
screen of two rounds is stopped there, as §3's were. Rig, fixtures and limits §1; the rounds 40–43 are fresh seeds;
[`run.sh`](../../../lab/restart-after-idle/run.sh) now takes its trees from the environment. Read by `read.py` and by the
review's own reader (`claude/work-ledger:docs/queue/RESTART-AFTER-IDLE-FIX-REVIEW/read.py`), which agree on every count.

**Measured**, r40 FLICK, D and DS at 0 % and 3 %, 2 rounds, 8 visits a tree (parent / fix):

| cap held one round | rows | overflow in 400 ms | a drop in 2 s | stop over 1590 ms | fix packets in 400 ms | first overflow drop |
| --- | --- | --- | --- | --- | --- | --- |
| (1) the rate's | [`v4-one-round`](../../../lab/restart-after-idle/rows/v4-one-round) | 3/8 / **4/8** | 4/8 / 5/8 | 2/8 / 2/8 | 782–851 (parent 743–854) | 103–148 ms |
| (2) the clean peak | [`v5-clean-peak`](../../../lab/restart-after-idle/rows/v5-clean-peak) | 4/8 / **2/8** | 5/8 / 4/8 | 5/8 / 3/8 | 723–857 (parent 830–859) | 146, 225 ms |

* Neither is slow (no fix visit under 535 packets), and neither keeps the flight inside the queue: the fix visits queue
  as many packets as the parent's in the 400 ms, and the overflow begins 100–225 ms after the restart.
* *Derived:* the restart's round ends at the first acknowledgement of a packet sent after it, about one minimum round
  trip (~40 ms here) while the queue is empty; BBR's window is then released at quinn's 1.25 windows per smoothed round
  trip. An overflow needs more in flight than the line holds plus its queue (~100 + 247 kB), so BBR's window after the
  idle is over that, and a cap that ends with a round only delays its release by one round. §4's cap 3 kept the flight
  inside because it outlived the restart (m1 of the review), which is what made it slow.
* **(3) fails on reading** RFC 7661 §4.4 (quoted): "A TCP sender that enters the non-validated phase preserves the cwnd
  (i.e., the cwnd only increases after a sender fully uses the cwnd in this phase; otherwise, the cwnd neither grows nor
  reduces)." Its reduction comes after the non-validated period, which "SHOULD NOT exceed five minutes", not after a 4 s
  idle; its §4.4.2 asks for pacing, which quinn's pacer does already.
* **Verdict:** no restart held for one round passes; none is adopted, and the branch's code (2) is not to be merged.
  *Scope:* r40 only, 16 visits a cap, one relay in a container; c725 and the 12-round check were not run for caps that
  failed the screen. *What would decide it* (**theory**): a window bound after the idle that lasts until the queue is
  known empty again, such as BBR's own estimate of the pipe (quinn does not expose it), or a bound on BBR's window in
  general rather than at the restart; neither is in this row's options.

## For the owner, in plain words

After a pause, the server used to restart with a burst that overflowed the 20 Mbit/s test link's buffer in almost half
the visits, and a lost packet near the end of the picture the reader waited for cost a tenth of a second.

The library's congestion control has no rule for restarting after a pause, so I added one: after a pause, send no faster
than the speed the connection last measured. That made the overflow rare (*corrected 2027-01-01*: not "stopped it completely" — a second run on new seeds still
saw it in 2 of 32 visits, against 15 of 32 without the rule). But the reader did not get the last
picture sooner: in one visit in six the "speed last measured" was far too low, because during the pause-free opening the
server was rarely sending flat out, so its measurements undercounted. Those visits restarted at half speed and were half
a second late, which cancels the gain.

So the fix is not ready and should not be merged. The next step is a better starting estimate for the restart; until
then nothing changes for readers. On the cellular test link nothing changed either way.

*2027-01-01, the second attempt:* holding the slower restart for one round trip only, as the specification does, does
not help: after that round trip the server lets its whole window go, and the buffer overflows as often as without the
rule (6 of 16 visits against 7 of 16). A rule that holds longer keeps the buffer safe but restarts slowly, as the first
attempt did. So no version of this rule is ready, and none should be merged; the gain it was after is small (a tenth of a
second, sometimes, after a pause, on the slow test link only).

