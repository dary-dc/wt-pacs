# recv-cost

Receive CPU per 10⁶ B and the fill's ceiling, Chrome (the product's `session.js` in a worker) against a quinn client at
its best, on Linux, macOS or Windows: [`docs/native/evidence/computer-receive-cost.md`](../../docs/native/evidence/computer-receive-cost.md).
The first version (wtransport and web-transport-quinn, Linux only) is N1 of [`docs/native/quic.md`](../../docs/native/quic.md) §6, at `e0dd6d4fb`.

```bash
cargo build --release -p series-server -p pack-series --features series-server/lab-levers
(cd lab/recv-cost && cargo build --release)        # outside the workspace: Cargo.toml says why; lab/.cargo/config.toml puts it in target/
python3 lab/recv-cost/run.py make DIR              # 800 x 250 KB and 800 x 32 KB of random bytes, their SHA-256s, packed
python3 lab/recv-cost/run.py run DIR --rounds 7 --out rows.jsonl
python3 lab/recv-cost/run.py summary rows.jsonl
```

Needs `psutil`, `openssl`, and on Linux `xvfb-run` and `taskset`; `CHROME_PATH` names the browser. On macOS and Windows
`portable_build.py` first replaces the server's Linux-only calls, and macOS builds a second client with
`--features apple-fast --target-dir ../../target/apple-fast`. CI: `.github/workflows/computer-receive-cost.yml`.
