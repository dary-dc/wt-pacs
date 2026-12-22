# WASTE-TRANSPORT-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/waste-transport` at `3c0a0e7a4`, PR 631:
`docs/transport/evidence/transport-waste.md`, `lab/transport-waste/`, the `design.md` and line-doc changes. 2026-12-22.

## What was checked, and held

* **Pushed before its runs** (commit times and each row's `t` and `commit`): protocol `8f15a43d2` 15:32:37; amendment 1
  and rig `a28b16173` 15:35:39, first counted row 15:35:52; amendment 2 `508389a3f` 15:42:46, first split row 15:43:00;
  amendment 3 `5bcd5d601` 15:46:32, first idle row 15:46:44; amendment 4 `b2f0a814f` 15:50:43, first memory row
  15:51:06. Each row carries the commit of the amendment it ran under. Smoke rows ran on the uncommitted rig, not counted.
* **Recomputed**: `summary.py` on all four row files, 144 visits, 0 misses. Every §6 median checked matches: CPU a MB
  3.53/0.831, 5.07/0.964 (counted), 3.34/0.810, 4.30/0.976 (split); user/kernel ms; switches; `sendmsg` 54.4–60.4,
  56.7–59.3; segments a call 11.7–13.8; ACKs 71.4, 74.6; GSO price 2.98 and 3.81 µs a call, +59 % both; memory 11.27,
  11.18, 3.70 (view) and 16.14, 16.16, 11.96 (exact) MB; idle 21.8 against 3.0 ms; 5 000-session products.
* **Interleaving**: Williams square by round in every run (memory run's orders listed and checked).
* **Sources**: quinn-proto 0.11.19 `upper_bound: 1452`, `send_window: (8 * STREAM_RWND)` = 10 MB with
  `STREAM_RWND = 12 500 000 / 1000 × 100`; quinn 0.11.11 `MAX_TRANSMIT_SEGMENTS` 24 after
  `patches/quinn-0.11.11-mtu-gso.patch`, `65 527 ÷ mtu` clamped; the product sets no `send_window` (`tuning.rs`, `None`).
* **Gate**: not runnable here (`missing client/transport/wasm/pkg/transport_wasm_bg.wasm`, the prerequisites step;
  nothing installed). No product code changed; `scripts/comment_budget.sh` ok.

## Blockers (each corrected in place by the fix row)

* **B1 · The memory held is not shown to be the slow link's.** Amendment 4 says on loopback "the window drains at
  once"; §6 calls the memory "on any link slower than the server". The page's own loopback rows give a fresh server's
  first session the same rise: exact 15.47 (counted r0 WT), 16.33, 15.54, 15.29 (split r0 WT, L-off, L-on); view 10.77,
  10.88, 8.80, 10.05; against 16.1 and 11.3 MB through the relay (`summary.py` on `memory.jsonl`). The waste may hold on
  every link, the fastest included; the floor, the 7×/19×, the 5 000-session products, the plain words, the
  `design.md` line and the line doc all say "slow link". Whether the lever cuts it on loopback is not measured. The
  queued fix's forms then need a fast link too (added to its brief).
* **B2 · The relay run's fixture is not named.** Through `link_impair.py` at its defaults the server declared lost
  46–77 % of what it sent on view and 58–64 % on exact (exact 119 000–160 000 of 206 000–252 000 datagrams; medians
  2 101–2 205 datagrams a MB, 3× the floor; view 1 473–1 665, up to 3 357) and ran at MTU 1 200 in 33 of 36 visits
  (1 452 in L-cwnd view r0, r3, r5 only). "20 Mbit/s, 40 ms" alone is not the link measured.
* **B3 · A source not verbatim.** §Amendment 4 quotes `send_window` as "Maximum number of bytes to transmit to a peer
  without acknowledgment"; quinn-proto 0.11.19 `config/transport.rs` reads: "Maximum number of bytes retained from
  application writes across all streams of a connection", and further "Slices of larger allocations can retain more
  memory than this limit accounts for." The second sentence bears on why exact holds above 10 MB plus a frame.

## Minor (the same fix row)

* m1 Loss on loopback unreported: WT lost packets in 6 of 24 counted and all 6 split-exact WT visits (1 686–15 889);
  split-exact WT sent 759.7 datagrams a MB (717–860, up to 1.22× the floor). §3 says "no loss"; the table cites the
  counted run only.
* m2 Floor arithmetic: 1 452 − 1 − 0 − 1 − 4 − 16 = 1 430 stream bytes at most, not 1 422; the floor is 699–708 a MB.
  The measured 1 426 bytes a datagram sits above the stated maximum.
* m3 The user/kernel split rests on 10 ms ticks: WS on view has 2–3 a visit (user share 0–0.5); say so where WS's user ms
  and the WT − WS user difference are derived.
* m4 `patched/quinn/src/connection.rs` is not in the repository: quinn 0.11.11 `src/connection.rs` with
  `patches/quinn-0.11.11-mtu-gso.patch`.
* m5 §6's per-function attributions (`poll_transmit` building, sealing, walking ACK ranges; GSO's cut) are code
  reading under a "measured unless labelled" heading: label them theory.
* m6 `design.md`: the CPU and `sendmsg` answer is a decision ("needed"), filed under *Open* with "Decides: nothing
  open"; move it to *Decided*, leaving the memory under *Open*.

## Verdict

Not ready to merge. The CPU and wire answer (needed, QUIC's per-packet work) holds and recomputes; the memory finding
stands as a waste but its cause and scope do not. Fix rows WASTE-TRANSPORT-FIX and WASTE-TRANSPORT-FIX-REVIEW appended;
WINDOW-FOLLOWS-CWND-FIX's brief gets a fast-link form.
