# Which change moved C0's fill on Wi-Fi lost, where it died on 12-22?

*Pre-registered 2026-12-25 00:38 UTC (`b22b2cdf4`), before the first counted run, by the session that
runs it (it wrote neither the switch client, the server's patch nor the emulation). Labels: **source**, **derived**,
**measured**, **theory**.*

## The decision

Whether the phone's sitting N runs C0 fill rounds again ([`native-migration.md`](native-migration.md) §5.3 runs none,
on [`migration-arms-emulated.md`](migration-arms-emulated.md)'s "C0 is a dead arm during a fill on Wi-Fi lost"), and
that finding's scope. On one cell C0's fill died in 19 of 20 at `b76b09bcc` (12-22, an Intel runner) and moved by
itself in 20 of 20 at `b231eb140` (12-25, an AMD runner, [`client-keep-alive-netem.md`](client-keep-alive-netem.md)):
the builds and the machine both changed between the two.

| outcome (C0's fill ends `done` in N of 20, per build) | leads to |
| --- | --- |
| `old` done in at least 10 of 20: 12-22's deaths not reproduced | the runner, not the build, set 12-22's deaths; no change is named; the dead-arm finding is scoped to that machine |
| `old` done in at most 9 and `new` in at least 18 | the builds differ; the cause is read from the crossed builds, below |
| `old` done in at most 9 and `new` in at most 17 | 12-25's 20 of 20 was the machine or chance; the dead-arm finding stands at both commits |

With the builds differing, by the crossed builds (*a build moves* = done in at least 18; *dies* = done in at most 9):

| `old-client` (12-22 client, 12-25 server) | `old-server` (12-25 client, 12-22 server) | named cause |
| --- | --- | --- |
| dies | moves | the client: its 31 commits under `lab/switch-client/src` (`b76b09bcc..b231eb140`) halved, one run each, until one moves C0 |
| moves | dies | the server: `new-nopatch` dies → the quinn-proto patch `ad291e2c1`; `new-nopatch` moves → another server commit, halved the same way |
| any other pair | | no single side; reported, nothing halved |

**What N does.** C0 fill rounds return to N's schedule (`lab/switch-client/phone.py`, held by `phone_test.py`) only if
`new`, the build N runs, moves (done in at least 18 of 20) and the named cause is in the product or the client N runs,
not the machine. Otherwise N keeps no C0 fill round. Either way the one line of `migration-arms-emulated.md` and of
`native-migration.md` §5.3 that the verdict moves changes in the same commit.

## The cell

* **The emulation**: `lab/switch-client/emulated.py` as `migration-arms-emulated.md` §The run fixes it — three
  namespaces (client, router, server), netem 20 and 40 ms each way and 50 Mbit/s on `wifi` and `cell`, a table per
  network with an unreachable rule after it; the server `--raw-quic` with its defaults; `dbts_a1-q8-g8-cut`'s 56 frames
  by their sizes; release builds; a fresh connection per run warmed by 8 frames. The driver is this branch's for every
  build (its only changes since `b76b09bcc` add arms and builds, not steps: *source*, `git diff b76b09bcc -- emulated.py`).
* **Cell**: Wi-Fi lost at `S_emul` 0 (`lost-0`), loss 0, a fill (`--ask fill --frames 0-55 --timeout-s 120`), the
  switch at once after the 8th frame is whole: the cell where C0 died in 19 of 20 on 12-22.
* **Arm**: `C0` alone (`--mode none --trigger os`, the socket unbound).
* **Builds** (`round --builds`, each a `switch-client` and a `series-server`): `old` both at `b76b09bcc`; `new` both at
  `b231eb140`; `old-client` the client at `b76b09bcc`, the server at `b231eb140`; `old-server` the reverse;
  `new-nopatch` both at `b231eb140` with `bbr-min-rtt-from-start` taken off `scripts/patch_crate.sh`'s quinn-proto list
  (checked: that tree's `a_new_bbr_starts_in_startup_not_probe_rtt` fails, `patch-check.txt`). One `pack-series`, at
  `b231eb140` (unchanged between the two: *source*, `git diff --stat`).
* **Rounds**: 20, each the five builds in an order shuffled by `random.Random(20261225)` (`order.tsv`); the server
  started afresh for each run with its build's binary (on 12-22 one server served a cell's 80 runs).
* **Machine**: GitHub's standard Linux runner (`ubuntu-24.04`, `sch_netem` and `nfnetlink_log` loaded), all 100 runs on
  one machine, by `.github/workflows/c0-fill-moves.yml` on this branch, pushed after this page.
* **Who sent first, timed from the client's side**: besides the router's `r-srv` capture, each run's client namespace
  logs the datagrams to and from the server on `cell` through netfilter (`--client-capture`: an `nft` rule in the
  output and input hooks, `log group 7 queue-threshold 1`, the first 100 each way then 200 a second, read by
  `tcpdump -i nflog:7`). The output hook sees a send before the client's netem
  delays it, where a tap on `cell` would see it 40 ms later (*source*: Linux runs the qdisc before the device's taps).
  Its timestamp is libpcap's on reading the log, so it trails the send by the log's delivery (*theory*: well under 1 ms
  on an idle host; not measured).
* **Read from each run** by [`fill_moves_rows.py`](../../../lab/switch-client/fill_moves_rows.py) into `runs.tsv`:
  `keep_alive_rows.py`'s end, resume after the change and after the client's netlink `del_addr`; from the client's
  capture, the first datagram sent from `cell` and the first received on it, in ms after `emulated.py`'s `wifi_lost`
  step (CLOCK_REALTIME), and the sends from `cell` before that receipt; the server's `migration initiated` lines.

* *Amended 2026-12-25, before the counted run.* The first attempt (CI run 51695380216, `75611048d`) stopped after 2
  of 100 runs: the second run's server (`old-server`) found port 4433 still held by the first run's, which was still
  closing after the driver had killed its shell, logged "dual-stack bind failed" and never started, and the driver
  exited 1. `emulated.py`'s `stop_server` now waits until the server's port is closed (at most 10 s), and the cell runs
  again whole on a new runner (`ATTEMPT: 2` in the workflow); the attempt's one finished run is kept with the rows and
  not counted. Its client capture showed the log as first written unfit to time a send: 762 datagrams of a fill of
  about 4,000, up to 22 on one timestamp (the kernel batches the log's messages, and libpcap times a message when it reads
  it), so the rule now logs `cell` only, flushes each message at once, and is rate-limited past its first 100.

## Predictions

* **`old`** (*source*, `migration-arms-emulated.md`: 19 of 20 at this cell): done in at most 2 of 20, the connection
  closed at quinn's 30 s idle timeout and the run ended at 120 s. **Refuted** (the first table's first row) if done in at
  least 10.
* **`new`** (*source*, `client-keep-alive-netem.md`: 20 of 20): done in 20 of 20, its first send from `cell` 69–97 ms
  after Wi-Fi lost (*derived* there from the router's capture less 40 ms), now measured from the client's side.
* **Dying runs** (*theory*, `migration-arms-emulated.md`'s reason): no datagram sent from `cell` before the idle
  timeout: nothing ack-eliciting in flight, so no probe; the server's `migration initiated` count 0. **Refuted** if a
  dying run sends from `cell` and the server never validates it: then the move fails at the server, not for want of a
  send.
* **Moving runs** (*theory*, `client-keep-alive-netem.md`): the client sends first, from `cell`, a probe about one probe
  timeout of the old path after the last packet acknowledged, and the server's first datagram to `cell` follows a round
  trip later.
* **The cause** (*theory*, low confidence): the client. A C0 move needs the client to send something after the change;
  the server's patch shapes what the server sends (its window at the start), not what the client sends, so `old-server`
  moves, `old-client` dies, and `new-nopatch` moves. Refuted by any other pair.

Times here are from one runner, quoted only between builds interleaved on it; **no time from here is a phone's**. A run
that fails to start (the harness, not the arm) is reported, not rerun; a build whose client cannot talk to the other
build's server is reported as such and its row of the table not applied. *Where the host saturates*: `cpu.tsv` per
second; nothing is claimed from a second above 80 % on any core.
