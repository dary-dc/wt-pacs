# Does a client keep-alive move C0's fill on Wi-Fi lost?

*Pre-registered 2026-12-24 23:00 UTC, before the first counted run, by the session that runs it (it wrote neither the
switch client's flag nor the arm it tests). It runs the cell [`quic-part-levers.md`](quic-part-levers.md) §1.6 names
(on `claude/native-transport-decision`) as written, on the switch client of this branch (`--keep-alive-ms`, at
`1bd3aa49f`). Labels: **source**, **derived**, **measured**, **theory**.*

## The decision

Which keep-alive arm the phone's sitting N runs, if any ([`native-migration.md`](native-migration.md) §5.3).

| outcome | leads to |
| --- | --- |
| C0 dies in at least 11 of 20 rounds and C0-ka ends `done` in at least 11 of 20 | N's keep-alive arm is `C0-ka` (C0 and the flag, unbound as C0) in place of `E-os-ka` |
| C0 dies in at least 11 and C0-ka ends `done` in at most 10 | `E-os-ka` leaves Sitting 3's `--arms` (1.2 GB and about 48 min less); no keep-alive arm |
| C0 dies in at most 10 | the cell does not reproduce the case it was written for: no arm chosen from it, `E-os-ka` leaves as above (its tie is predicted from source, §5.3) |

## The cell, as §1.6 writes it

§1.6: "C0 (`--mode none`) on a fill on Wi-Fi lost in the switch client's emulated run (`lab/switch-client/emulate.sh`),
with a keep-alive under the idle timeout, interleaved with C0 without it and with E-err."

* **Arms** ([`keep_alive_cell.sh`](../../../lab/switch-client/keep_alive_cell.sh)): `C0` = `--mode none`; `C0-ka` = C0
  and `--keep-alive-ms 1500` (*NM* §5.3's interval: above the 937 ms pace plus a round trip, 20× under both peers' 30 s
  idle timeout); `E-err` = `--mode migrate --trigger stall` (`--silence-ms` 300, its default). Each `--ask fill
  --frames 0-63 --timeout-s 60`.
* **The switch** (`emulate.sh`): two namespaces, two veth links, no shaping (this kernel has no `netem`); a's address
  removed once frame 0 is whole, the default route via b at once (the fill is owed). A synthetic series of 64 frames of
  256 KiB of random bytes; the server `--raw-quic` with its defaults; debug builds.
* **Rounds**: 20, each the three arms in an order shuffled by `random.Random(20261224)` (`order.tsv`).
* **Read from each run's rows**: the end (`done`, or `timeout` with `closed conn=0 timed out`); `pings=` on the end row;
  for C0-ka and E-err the **resume**, the first `last_byte` after the `change` row, in ms from it.

## Predictions

* **C0** (*source*, `migration-arms-emulated.md`: 78 of 80 fills stalled; `cells.sh`'s `none-os-fill`, `end timeout`):
  dies in 20 of 20, `closed conn=0 timed out` about 30 s after the switch. Nothing leaves the client once the fill is
  asked and nothing arrives, so nothing tells the server of b's address.
* **C0-ka** (*theory*, from source): ends `done` in 20 of 20, `pings=` at least 1. quinn-proto 0.11.19 (patched tree as
  built) arms the timer on each packet received ("`self.reset_keep_alive(now);`", `connection/mod.rs:1946`) and its
  firing sends a PING (`:1205`); 1.5 s after a's last packet that PING leaves from the unbound socket by the route now
  via b, the server validates b's address (RFC 9000 §9) and resends. Resume at about 1.5 s plus the validation and the
  server's resend, which waits on its own backed-off PTO (*derived*: 1.5 s to 3.5 s here; a check of the cause, not a
  number for a phone). **Refuted** if C0-ka dies in at least 11 of 20 rounds.
* **E-err** (*source*, `migration-arms-emulated.md`): ends `done` in 20 of 20, `change silence` then `move`; resume
  below C0-ka's in every round (300 ms of silence against 1.5 s).

Times here are from one cloud container, quoted only between arms interleaved on it; **no time from here is a phone's**.
A run that fails to start (the harness, not the arm) is reported and rerun once, in its place in the order.

## Results, 2026-12-24

**Measured**, 20 rounds × 3 arms, 60 runs, on one cloud container (4 cores, Linux, root, iproute2 installed for the run;
debug builds at `fdb7bcf47`, the page's own commit; no shaping). No run failed to start; none was rerun. Rows, `order.tsv`
and `runs.tsv` ([`keep_alive_rows.py`](../../../lab/switch-client/keep_alive_rows.py)):
[`rows/2026-12-24-keep-alive/`](../../../lab/switch-client/rows/2026-12-24-keep-alive/). **Where the host saturates**:
not read per second; the server and the client each held under one core (`cpu` rows), so not reached.

| arm | ends `done` | resume after the change, ms (between arms here only) | `pings=` |
| --- | --- | --- | --- |
| C0 | 16 of 20; 4 `timeout` (rounds 0, 10, 12, 17), `closed conn=0 timed out` | 35–45 in all 16 | 4 in all 20 |
| C0-ka | **20 of 20** | 34–44 in 16; **1 503–1 510 in 4** (rounds 1, 10, 11, 12) | 4 in those 16, **5 in those 4** |
| E-err | 20 of 20, each `move socket=1` | 0–47 in 19, 312 in 1 | 5 in all 20 |

* **The predictions.** C0 missed: it died in 4 of 20, not 20 of 20. C0-ka held: `done` in 20 of 20, not refuted. E-err
  held on `done` and missed on order: its resume was below C0-ka's in 14 of 20 rounds, not all 20, since C0-ka mostly
  moved as fast as C0.
* **Why C0 mostly lived** (*theory*, from the rows' order): here the route via b comes back 0–0.3 ms after the change, while
  an ACK the client owes for the packets it read before a's address went is still waiting (quinn's ACK delay), so that
  ACK leaves from b, the server sees b's address, and C0 moves without a keep-alive. The rows log failed sends only, so
  which packet carried the move is not read. *Corrected 2026-12-24:* this said the earlier netem emulation, where C0 died
  in 78 of 80, had the route back later. It did not: `emulated.py` adds the default via `cell` at once after Wi-Fi's
  address goes at `S_emul` 0 (*source*), and C0's fill died there in 38 of 40 (*measured*, `migration-arms-emulated.md`);
  its 20 and 40 ms are the links' one-way delays, not the route's return. So the route's timing does not set the two
  emulations apart; netem's delay and rate, the router or the per-network tables may (*theory*, untested). The cell is
  rerun on that emulation: [`client-keep-alive-netem.md`](client-keep-alive-netem.md).
* **What the keep-alive did** (*measured*, read after the run, not pre-registered): in the 4 C0-ka runs where one
  PING more left (`pings=5`), the fill resumed 1.50–1.51 s after the change, the interval to the millisecond plus the
  server's answer; in the 16 others C0-ka moved as C0 did. Every C0 that did not move by itself died.

**Verdict, as pre-registered: the third row.** C0 died in 4 of 20, at most 10: the cell does not reproduce the case it
was written for, so no arm is chosen from it, and `E-os-ka` leaves Sitting 3's `--arms` (its tie with E-os is predicted
from source, *NM* §5.3). *Scope:* this emulation (two namespaces, no shaping, the route back at once, quinn-proto
0.11.19 as patched, the server's defaults, debug builds, a synthetic series), not a phone and not a radio. Read after
the fact, the 4 runs in which C0-ka's own traffic did not move it are the case §1.6 means, and the keep-alive moved
all 4 at its interval. (*Corrected 2026-12-24:* this ended "a cell with the route back later than the ACK delay would
make every round that case", on the reason corrected above; the rerun uses the emulation where C0 already dies.)
