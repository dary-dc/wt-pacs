state: started
started: 2026-12-06 09:26 UTC
heartbeat: 2026-12-06 09:30 UTC
by: PhwzL1CX
outputs: `claude/ask-bound` at `bcb5dd1e6` (from `claude/release-2026-12-04` `abc59e2c7`)
## Resume
2026-12-06 09:30 UTC: pushed `bcb5dd1e6`: the protocol (`docs/client/evidence/ask-during-a-fill.md` §Ranked streams' extra bytes, written before any
row), the rig `lab/ask-bound/run.mjs` and `summary.mjs` (from `claude/release-asks-first:lab/asks-first/`, one lab-levers binary,
arms P, AA, R ranked streams, W send window follows cwnd), and a debug line a frame written in `server/src/transport/link.rs`.
Setup running (the session's `/tmp/claude-0/ab/setup.sh`): wasm-pack, openjph, xxh3, dev cert, `cargo build --release -p series-server
--features lab-levers`, transport WASM, meson, venvs, `lab/av1/fetch_data.sh dbts_b1`, `ingest/tools.sh`, `scripts/demo-series.sh
/home/user/demo-series dbts_b1`. If resumed: redo that setup, then
`BIN=$PWD/target/release/series-server TREE=$PWD DIR=/home/user/demo-series ID=dbts_b1-q8-g8 FORMS=LTE,LOSS CELLS=J1,J3,F ARMS=P,AA,R,W RUNS=9
OUT=lab/ask-bound/rows-1206.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/ask-bound/run.mjs`, pushing rows as they land.
