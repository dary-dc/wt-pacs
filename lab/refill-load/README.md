# refill-load

N raw-QUIC sessions to one server at once, each one `stream_frames` fill, session i from `127.0.0.1:(base + i)` so a
link can be shaped per session by its port; one JSON row per session: its bytes, first byte, fill span, the gaps
between reads summed over 0.5, 2 and 10 ms, the path's RTT, and `cwnd`, the client's own connection's (quinn's
initial window; nothing reads it). The question, protocol and results:
[`docs/transport/evidence/refill-when-busy.md`](../../docs/transport/evidence/refill-when-busy.md).

```bash
cargo build --release -p series-server -p pack-series --features series-server/lab-levers
(cd lab && cargo build --release -p refill-load)
lab/refill-load/run.sh OUT ROUNDS        # needs sudo for tc; .github/workflows/refill-when-busy.yml runs it
lab/refill-load/summary.py OUT/rows.jsonl
python3 -m unittest lab/refill-load/summary_test.py
python3 lab/refill-load/budget.py        # the page's §2 table
```
