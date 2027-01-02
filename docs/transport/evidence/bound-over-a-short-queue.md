# Does `bbr-bound` keep a window that a queue shorter than the round trip can hold?

*2027-01-02, by the session that built the fix. Theory and the rows on file first; a model only where the rows cannot
answer, and no new run on a link. Labels: **read** (code), **sourced** (quoted), **measured** (rows), **model**,
**derived**. Rows, model and scripts: `claude/work-ledger:docs/queue/BBR-OVER-A-SHORT-QUEUE/` at `061bd9a769`.*

**Why asked.** Through the relay at r150 (20 Mbit/s, 150 ms, 170 packets) every visit of both list trials overflowed the
queue under `bbr-bound`, and a small frame's jump paid a loss round for it (the trials' rows at `44aaa7deb7` and
`382e57a91e`; in the small-frame model the jump goes from 284 to 852 ms once the window passes 621 KB).

## 1 · What window the controller keeps (read, quinn-proto 0.11.19)

* quinn paces at 1.25 × window ÷ smoothed RTT (`connection/pacing.rs:92`), so BBR's pacing rate is reported, not used:
  in flight reaches the window and **the network queue is window − R × m** (derived).
* BBR's window (`congestion/bbr/mod.rs` `calculate_cwnd`): in ProbeBw 2 × R̂ × m + the ack height; in Startup it grows by
  every acknowledged byte and never shrinks; losses leave both alone (`window()` ignores recovery in Startup, and Startup
  ends only on a bandwidth plateau, `check_if_full_bw_reached`). `BbrConfig` has one setting, the initial window.
* `bbr-bound` (`server/src/transport/loss_bound.rs`) caps that at 0.85 × `inflight_hi` after a round losing over 2 %,
  `inflight_hi` = max(the in-flight when the round closes, 0.7 × BDP), regrown 1, 2, 4… packets a clean round.
* **No drop needs 2 × R̂ × m + h ≤ R × m + B**, i.e. a queue of at least m in time when R̂ = R (derived). r40 holds
  100 + 246 KB against 200 KB; r150 holds 375 + 246 = 621 KB against **750 KB: still over, by 129 KB a round**, with an exact
  bandwidth estimate (the sample of PR 1108). In Startup the window doubles a round and overflows any queue short of
  several BDPs; closing a lossy round on its in-flight caps it at 0.85 × an overshoot already past the path.

## 2 · The rows (measured; both list trials' rows, r40 and r150, every non-VOID visit)

Fixtures: `lab/want-message/` trials at `44aaa7deb7` and `382e57a91e`, the Python relay, headless Chromium, one 4-core
container, `--congestion bbr-bound`, quinn's BBR as published; 2.1 MB frames, and 600 × 50 KB for SMALL.

* **Every r150 visit of every cell and arm dropped**, first at 0.53–1.36 s after the first ask (medians 0.68–0.79 s under
  L2 and L6, 1.01–1.09 s under D, the first trial's list arm, and 0.99–1.14 s today: only L2 and L6 come earlier, so the list
  alone does not explain it), **693–1 409 packets in the first 2 s** (medians by cell and arm), 0 (today's SMALL, T and TS)
  or 79–238 in the next 3 s, then 0 (today's SMALL, which idles the link) to 1 721 over a fill. Packets dropped per packet sent: 4.9–12.1 % at r150,
  0–3.5 % at r40 (medians by cell).
* **r40 drops mostly in Startup**: first at 0.30–0.46 s in 42 of 48 cells and arms (medians), at 0.62, 0.75, 4.63, 8.39 and 8.89 s
  in five, none in FLICK L6; in 0 of 10 to 10 of 11 visits a cell. Later drops are not rare: medians past 5 s of BURST TS 1 577,
  BURST D 479, SMALL L6 446, SMALL D 440, NORMAL TS 329 and NORMAL L2 316 packets (`drops.txt`).
* **What the reader pays, by frame size.** A 2.1 MB jump at r150 took 1 014 ms under the list and 1 010 today with no drop
  under way, the link's own 2.1 MB ÷ 2.5 MB/s + 150 ms ≈ 1.0 s (derived). With a drop under way, minus without, JUMP, JUMPS
  and RETURN run −242 to +267 ms (list +75, +267, +103; today +242, +48, −242; n 3–8 with a drop; `steps.txt`), not randomised:
  not a cost shown. A 50 KB jump pays a loss round on a wait of frames ahead: 86–112 ms over them, median.

## 3 · The model (quinn-proto's own BBR, pacer and loss rules; `wsim.rs`)

A pretend link and receiver (MTU 1 200, so 170 packets are 204 KB and r150 holds 579 KB; an ACK every 2 packets; W 6 MiB),
deterministic, arms repeated and equal. Loss over the first 2 s · the next 10 s:

| link, BBR | `bbr` | `bbr-bound` | bound by delivered bytes | and regrown 1 packet a round |
| --- | --- | --- | --- | --- |
| r150, published | 37 · 59 % | 11 · 2.5 % | 9.7 · 1.8 % | 9.7 · 0.1 % |
| r150, PR 1108 | 51 · 43 % (window 752 KB) | 31 · 4.7 % | **22 · 2.0 %** | 22 · 0.0 % |
| r40, published | 41 · 57 % | 6.1 · 5.0 % | 4.2 · 11 % | 3.2 · 0.2 % |
| r40, PR 1108 | 0 · 0 | 0 · 0 | 0 · 0 | 0 · 0 |

c725 (9.3 MB queue) loses nothing in any arm. Loss and window do not change with the frame size (1.64 MB or 50 KB).
**A rate that falls to a quarter for 5 s and returns** (r150, PR 1108): the link's use over the 5 s after is 0.925 under
`bbr-bound` and the delivered bound, **0.659 regrown by one packet**: that variant trades the loss for a third of the link.
The model's Startup losses are lower than the rows' (11 against about a quarter of the first 2 s): it shows the mechanism.

## 4 · Verdict and fix (scope: the relay's tail-drop links at 20 Mbit/s, the model; no phone, no real queue)

* **PR 1108's 2 R × m still overflows a queue shorter than m** (derived, and the model: 43 % under plain `bbr`). Where
  the queue is longer than m, as at r40, PR 1108 alone removes the drops in the model.
* **A queue shorter than the round trip is a tail, not a common link** (sourced, [`../link-conditions.md`](../link-conditions.md)):
  loaded minus idle RTT at the p10s is ≈ 390 ms on cellular and ≈ 110 ms on Wi-Fi (derived from Ookla's tile means,
  which run narrower than single tests, and not a joint percentile);
  r150's 98 ms behind 150 ms is under both p10s, and 20 Mbit/s with a far server is itself a tail.
* **Built** (`claude/bbr-bound-delivered`, off by default as `bbr-bound` is): a lossy round's `inflight_hi` is the bytes that round
  delivered, not the in-flight when it closes. That is the draft's rule for Startup only (draft-ietf-ccwg-bbr-04 §5.3.1.3, fetched 2027-01-02),
  set once when Startup exits on loss: "a safe level of in-flight data suggested by these losses, which is max(BBR.bdp, BBR.inflight_latest), where
  BBR.inflight_latest is the max delivered volume of data (RS.delivered) over the last round trip." In ProbeBW the draft keeps
  "BBR.inflight_longterm = max(RS.tx_in_flight, BBRTargetInflight() * BBR.Beta))", where "RS.tx_in_flight is the C.inflight value when
  the most recently ACKed packet was sent" (§5.5.10.2), nearer the old rule: past Startup the fix departs from the draft, and its
  2–12 s gains are that departure's. It removes one field and its store.
* **It is a trade** (model, `model.tsv`; *corrected 2027-01-02*: the bullet above said "use after a fall unchanged" and called the r40 cost moot).
  Gains: r150 loss 31 → 22 % (0–2 s) and 4.7 → 2.0 % (2–12 s) with PR 1108, 11 → 9.7 % and 2.5 → 1.8 % published; r150's 2–12 s use
  0.949 → 0.989 with PR 1108; r40 after a fall, published, 7.9 → 2.7 % (15–20 s). Costs: r150's 0–2 s use 0.718 → 0.677 with PR 1108
  and 0.808 → 0.795 published, the same for 1.64 MB and 50 KB frames, ≈ 80 ms (PR 1108) and ≈ 26 ms (published) of the link's time in 2 s (derived; the model gives no
  frame's time); r40's 2–12 s loss 5.0 → 11 % with the published sampler, the one that ships (its doubling regrowth runs longer).
  Unchanged: r40 with PR 1108, c725, r150's use after a fall with PR 1108 (0.925). The gains are on r150, a tail by the second bullet; the
  r40 cost is on a link that counts. **Sound only on top of PR 1108, which is not merged, and with a cost there too.**
* **Not built:** the one-packet regrowth (above); a loss exit in quinn's Startup (the draft's `BBRCheckStartupHighLoss`),
  a patch of quinn-proto that the bound already stands in for. What stays is Startup's last doubling and the bound's
  doubling regrowth, both under 2 % past the first 2 s in the model.
