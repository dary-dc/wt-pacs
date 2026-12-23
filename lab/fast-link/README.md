# fast-link: a link above 100 Mbit/s, its floors and its run

[`docs/transport/evidence/fast-link.md`](../../docs/transport/evidence/fast-link.md): §2's floors (`floors.py`) and §4's stage A
on GitHub's `ubuntu-24.04` runners (`.github/workflows/fast-link.yml`, on a push to `claude/fast-link-run`). Nothing here is a result.

| file | what |
| --- | --- |
| `floors.py [ARM=MS_PER_MB …]`, `floors.txt` | §2's model and its table; with measured receive costs, each arm's floors from them |
| `run.mjs --cell C --seed S --page P` | one cell: under `unshare -rn`, a server namespace joined to this one by a veth pair, §4's qdiscs each way, `tcp_rmem` and `tcp_wmem` at 64 MiB in both, `bbr` and `tcp_notsent_lowat` 16384 in the server's (refused: the run stops); check 1 (`lab/host/ceiling.py`, 25 s a blast, UDP 40 datagrams a send) written to `rows/NAME.check1.json`; then the five arms of `lab/htj2k-transports/` (its page, carriers, nginx and the series-server's GET path) in the seeded order, a fresh server and browser a visit; rows to `rows/NAME.jsonl` as they land |
| `checks.mjs` | the cells, the qdiscs, the seeded order, the thread CPU, check 1's verdict and a visit's VOID and stop reasons; `checks.test.mjs` |
| `summary.py OUTDIR ROWS…` | per cell and arm the medians of F, G, J and the receive cost, F predicted by `floors.py` from that cost, `aa_rule.py`'s verdict against WT′, P1, P2, P3, P5 (P2 and P3 also against the floors as registered), and at 40 ms each arm's visits by start |
| `windows.sh VERSION` | check 3: Chromium's QUIC and HTTP/2 receive windows read at the runner's tag |
| `plan.json`, `plan.py` | what the workflow runs: `mode` `off`, `smoke` (one round a cell) or `counted` (ten); `seed` and `page` written in every row |

```bash
lab/htj2k-transports/fixture.sh lab/htj2k-transports/.series && lab/htj2k-transports/runner-setup.sh lab/htj2k-transports/.series
sudo modprobe sch_netem sch_tbf
cargo build --release -p series-server --features lab-get && bash lab/htj2k-transports/build.sh
NODE_PATH=$(npm root -g) node lab/fast-link/run.mjs --cell 1000-40 --seed fast-link-2026-12-22 --page COMMIT --chrome /opt/google/chrome/chrome
python3 lab/fast-link/summary.py /tmp/fast-link lab/fast-link/rows/*-run-1.jsonl
```

**A row** (one JSON line a visit): `cell run round arm kind prev seed page at`; `banner`, `browser`, `switches`; the
page's stamps (`dial`, and in ms from it `askAt`, `end`, `lastByte` by frame index), `failures`, `error`, `timedOut`;
the metrics `F0 F G gaps` (plain) or `J JF` (jump); `exact`, `protocols`; `cpu` (`ioMs`, `ioShare`: the network
service's IO thread over the visit; `busiestOther`: the three busiest other threads' shares), `busiestCore`, `softirq`
per core; `deliveredBytes` and `receiveMsPerMB` (the IO thread's ms per 10⁶ B of envelopes delivered); `counters` each
direction's qdisc packets, bytes and drops and both namespaces' UDP counters over the visit; `tcpCongestion`,
`tcpBytesSent`, `upgrade` (TCP arms); `void`, `crash`.
