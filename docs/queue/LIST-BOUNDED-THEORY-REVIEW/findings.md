# LIST-BOUNDED-THEORY-REVIEW: findings

Blind review of `claude/list-bounded` at `754de0bfb` (PR 891), 2026-12-25, against the brief's six points and
`docs/design/evidence/list-with-a-bound.md`. The reviewer wrote none of the work. Fixtures: the rows committed on the
branch (`lab/want-message/rows/unheld.jsonl`, `walk-*.jsonl`, `bound.jsonl`), one 4-core cloud container; no visit was
run by this review; nothing here is a phone's time.

## Rerun

* `summary.py rows/unheld.jsonl`: every A, A\*, A\*+, I median and ratio §1 quotes recomputes (I/A: r150 JUMP 1.006,
  r40 JUMP 0.521, RETURN 0.975 / 1.121, SCROLL 1.001 / 0.984, BURST 1.093 / 1.116 sum, 1.152 / 1.301 slowest).
* Defect 4 (`walk-twice.jsonl`, read): the last want naming frame 18 left at 18 350 ms, still owed; its acknowledgement
  at 20 445; the next want, 22 536, does not name it. The page did not ask again: the point's refutation holds.
* `a_frame_delivered_is_not_served_again_by_a_want_that_crossed_it`: passes; both named mutants redone (delivery not
  kept: fails at `planner.rs:335`; deliveries forgotten at once: fails at `:337`). `series-server` tests with and
  without `lab-levers`: 419 passed, 0 failed. Comment budget ok.
* `scripts/gate.sh --quick` stops at its prerequisites (no `transport_wasm_bg.wasm`; the container has no wasm32
  target, and installing one is a tool change a worker may not make). CI did not run.

## Blockers

**B1. Point 1 is wrong on r40 JUMP, and §4's r40 JUMP prediction rests on it.** "Halves r40's (900 against 1 728)"
compares a median over visits the relay dropped with one over visits it did not (measured, `unheld.jsonl`, r40 JUMP):

| arm | round 0 | 1 | 2 | 3 |
| --- | --- | --- | --- | --- |
| A | 2 418 (45 953 drops) | 901 (0) | 1 038 (178) | 2 512 (41 809) |
| I | 2 814 (49 115) | 899 (0) | 901 (0) | 900 (0) |

Without drops the two tie (A 901 and 1 038, I 899–901); with drops they tie too (2 418 / 2 512 against 2 814). The
gain is point 5's overrun landing on two A visits and one I visit, not the list. So A had nothing begun ahead of r40's
jump in its drop-free visits (0.90 s ≈ RTT + Tf, derived), and §4's "A measured 1.73 s (1–3 owed at the jump)" and
"L wins, ≈ 0.8" do not follow: under `bbr-bound` theory now predicts a tie for L at best (≈ 0.9 s each) and a loss
when one begun frame is ahead (up to 1.8 s). The same "halves" is in `list-without-a-hold.md` §4 (a), in
`protocol-metrics.md`'s correction and in §7's "tied or won". Also: §1 and that page's (a) say I "loses BURST"
on both links; on r40 its sum without the walk's second copies is about 13 500 ms (that page's own derived figure)
against A's 13 966, and at the fix 13 832 / slowest 4 519 (`walk-fixed.jsonl`, n = 2, not interleaved) against A's
13 966 / 4 570: r40 BURST's loss is the walk's, not the list's; r150's (+12 % sum, +30 % slowest) stands.

**B2. The bound as derived does not read the unsent bytes.** §3: `U = W − T`, `T` the connection's `udp_tx.bytes`.
Read: quinn-proto 0.11.19 adds each datagram's whole length to `udp_tx` (`connection/mod.rs` 875, 1001, 1066,
`stats.udp_tx.on_sent(.., buf.len())`): headers, AEAD tags, ACK-only packets and every
retransmission, cumulative over the session. Measured (`rows/bound.jsonl`, `bbr-bound`, r150): 2 540–4 693 of
52 135–80 107 datagrams lost, 5–6 %, each resent and counted again. Derived: `T` runs ahead of the frame bytes
actually sent by roughly 5–8 % of everything written, so `U` falls under cwnd for good after about 375 kB ÷ 0.07 ≈ 5 MB
written at r150 and 100 kB ÷ 0.07 ≈ 1.4 MB at r40, inside the opening's first frames; from then on every begin passes
and L and B are the unbounded list and A. Under the `bbr` leg `T` is about 2 × `W` (`walk-twice.jsonl`'s path: 140 484
sent, 77 434 lost). The page's "U reads low by a few per cent" is a few per cent of the total, not of U. The trial as
registered would race the unbounded list again and credit or blame the bound. The fix names a reading with no drift,
simplest first: (1) the connection's unsent stream bytes from the patched quinn-proto (the repository already patches
it at build; its send streams hold their unsent length), one accessor; (2) a begin-to-begin delta of `W` against `T`
less lost and header bytes (approximate; ACK-only packets still drift); and checks it on one debug visit per link
(U at each begin against the relay's queue) before the trial.

## Minors

* m1. `list-without-a-hold.md`'s correction describes the intermediate fix (`6abf83126`, "since the want came", one
  visit each) as the fix; the fix is `a2372eeb8` (a round trip's window), checked on 8 visits.
* m2. §5's "if it is not ≤ 0.90 on r150's JUMP or BURST" reads both ways (either cell, or both): say which.
* m3. The advocates' texts are summarised in §4 but not committed; the session that wrote the page started them.

## Kept

Points 2, 3, 5 and 6 as the page states them; point 4 as refuted (the server's walk). §5's arms, cells, rounds and
deciding metrics are fair as written once B1 and B2 are fixed; no counted run preceded the page (`a44994911`; the
`walk-*` rows are check visits).

## Verdict

Two blockers: LIST-BOUNDED-THEORY-FIX and its review appended; not merged.

For the owner: the work is mostly right. The list's first trial was judged against settings we don't ship, the
double-sent images were our test server's bug and are fixed, and the server running ahead is the real cost of a jump.
Two things are wrong. First, "the list halves the jump on the short link" is luck: the test link dropped packets in two
of today's four runs and in one of the list's, and on clean runs both take 0.9 s. Second, the new limit on how far the
server runs ahead reads a counter that also counts packet headers and every resent packet since the visit began; after
a few megabytes the limit thinks nothing is waiting and stops limiting, so the next trial would race the unlimited list
again. Both are fixed on paper before the trial runs.
