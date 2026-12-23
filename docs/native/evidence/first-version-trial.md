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

## 5. Results

*Not run yet.*
