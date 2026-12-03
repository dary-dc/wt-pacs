state: started
started: 2026-12-03 00:06 UTC
heartbeat: 2026-12-03 00:11 UTC
by: Qhb6Aw6J
outputs: (pending) docs/queue/WINDOW-V1-KEPT-READ.md and docs/queue/WINDOW-V1-KEPT-READ/ on claude/work-ledger
## Resume
Done (pushed): the claim; `WINDOW-V1-KEPT-READ/stamps.patch` (lab-only stamps on `claude/eval-release` 8233112a7: downloader
`mark()` per stage, cache.read's file/bytes/digest, controller's per-frame stamps, `metrics()` drains them,
`?cachemem=1` refuses OPFS so the cache holds memory) and `kept-read.mjs` (jump.mjs with arms P, V, M, J2 only).
Next: in a worktree of claude/eval-release at /home/user/er: `git apply stamps.patch`; `ingest/tools.sh`;
`cargo build --release -p series-server -p pack-series`; `OUT=lab/av1/data lab/av1/fetch_data.sh dbts_c1`; the two
client builds; `server/scripts/gen_dev_cert.sh`; ingest dbts_c1 (exact, --codec htj2k) and dbts_c1-q8-g8-cut
(`--lossy 8 8 --exact-series dbts_c1`) as scripts/demo-series.sh's ingest(); then
`PARENT=/home/user/er V0=/home/user/er DIR=<series> ID=dbts_c1-q8-g8-cut FORMS=LTE CELLS=J2 ARMS=P,V,M RUNS=9 OUT=rows-c1-lte.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node kept-read.mjs`.
