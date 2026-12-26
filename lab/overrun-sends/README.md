# overrun-sends

Chrome's loopback fill of 800 × 250 KB against the server at `--congestion bbr`, `bbr-bound` and `cubic`, interleaved,
with the reader's UDP socket drops read around each fill:
[`docs/transport/evidence/sends-to-a-receiver-behind.md`](../../docs/transport/evidence/sends-to-a-receiver-behind.md).
The series, the page and the Chrome arm are `lab/recv-cost/run.py`'s, copied unchanged from PR 922.

```bash
cargo build --release -p series-server -p pack-series
python3 lab/overrun-sends/run.py make DIR
python3 lab/overrun-sends/run.py run DIR --rounds 7 --out rows.jsonl
python3 lab/overrun-sends/run.py summary rows.jsonl
```

Linux only (`/proc/net/udp`, `/proc/net/snmp`); needs `psutil`, `openssl`, `xvfb-run`, `taskset`, `ss`; `CHROME_PATH`
names the browser. CI: `.github/workflows/receiver-overrun-sends.yml`.
