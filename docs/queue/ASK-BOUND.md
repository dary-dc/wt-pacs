state: done
started: 2026-12-06 09:26 UTC
heartbeat: 2026-12-06 10:37 UTC
by: PhwzL1CX
outputs: `claude/ask-bound` at `15281e056` (from `claude/release-2026-12-04` `abc59e2c7`): `docs/client/evidence/ask-during-a-fill.md` §Ranked streams' extra bytes (protocol, results), `lab/ask-bound/` (rig, rows, summaries), one debug line in `server/src/transport/link.rs`, `docs/transport/design.md` one line, `docs/lines/client.md`; no PR (the brief names none); not merged; ASK-BOUND-REVIEW appended
## Result (2026-12-06 10:37 UTC)

1. **Why ranked streams cost the fill on a deep queue** (*measured*, DEEP18 J1, 18 Mbit/s behind an 800 ms FIFO, 9 rounds): reproduced,
   fill x1.099, packets 8 398 against 7 784 (PR 473: 8 392 against 7 783). **Not frames sent twice**: none was written twice; my
   pre-registered reading is refuted. The server's log, every visit: the shared stream stops the opening fill at Chromium's 6 MiB
   stream credit (14 frames, 6 446 965 B handed to quinn before the jump); a stream a frame has a credit each, so all 16 (7 378 024 B)
   are handed over, and the two the jump made useless still go out: 931 059 B, the relay's extra 951 221 B. Floor 0.41 s (*derived*)
   against 0.56 s measured; the rest likely the extra queue drops (2 007 against 1 720), not attributed.
2. **Ranked streams (R) against the send window that follows cwnd (W)**, P today, AA, interleaved, LTE and LOSS, J1, J3, F, 9 rounds
   (*measured*): both beat P on every jump (R x0.15-0.47, W x0.28-0.61) and fill after one (R x0.48-0.60, W x0.57-0.69); F and first
   picture tie; R beats W directly (jump x0.53-0.79, fill x0.80-0.87).
3. **What each removes** (a recommendation, the wire is the owner's): R removes the shared stream's 6 MiB wait and `StreamMode`,
   `--stream-mode`, `--ask-stream-priority`, the send-window lever; W removes nothing. Untested next step: reset the ended fill's unsent
   streams on an ask (needs the client to accept a reset stream), timed with W on DEEP18 and 103 Mbit/s.
4. Gate `--quick` green on `4ac538940`+line doc (56 steps; skips the gate's own; the first run failed only on system python's xxhash).
   Fixtures and limits: `dbts_b1-q8-g8` and `dbts_b1` only; one 4-vCPU container, headless Chromium, software decode, the relay's forms
   assumed; the client of `claude/release-2026-12-04`; W not run on DEEP18; the protocol written by the session that ran it.

No owner decision asked now; the wire choice is the owner's once the reset is timed. Owed: ASK-BOUND-REVIEW.

**For the owner, in plain words.** When you jump during a download, the server today has up to 6 MiB of the old download queued in
front of your frame, so the jump waits for it. Sending each frame on its own stream with your frame ranked first makes jumps 2 to 7
times faster on the simulated mobile and lossy links, and finishes the rest sooner too; a cheaper fix that only shortens the queue
(the send window that follows the congestion window) helps, but less. The one place ranked streams lost, a slow link behind a very
deep router queue, is now explained: without the single stream's 6 MiB limit, the server hands the network the whole opening download
at once, and after you jump, two frames you no longer need still travel, about 0.9 MB, half a second at 18 Mbit/s. Cancelling those
unsent frames when you jump should remove that cost; that is the next thing to build and time.

## Resume
2026-12-06 09:30 UTC: pushed `bcb5dd1e6`: the protocol (`docs/client/evidence/ask-during-a-fill.md` §Ranked streams' extra bytes, written before any
row), the rig `lab/ask-bound/run.mjs` and `summary.mjs` (from `claude/release-asks-first:lab/asks-first/`, one lab-levers binary,
arms P, AA, R ranked streams, W send window follows cwnd), and a debug line a frame written in `server/src/transport/link.rs`.
Setup running (the session's `/tmp/claude-0/ab/setup.sh`): wasm-pack, openjph, xxh3, dev cert, `cargo build --release -p series-server
--features lab-levers`, transport WASM, meson, venvs, `lab/av1/fetch_data.sh dbts_b1`, `ingest/tools.sh`, `scripts/demo-series.sh
/home/user/demo-series dbts_b1`. If resumed: redo that setup, then
`BIN=$PWD/target/release/series-server TREE=$PWD DIR=/home/user/demo-series ID=dbts_b1-q8-g8 FORMS=LTE,LOSS CELLS=J1,J3,F ARMS=P,AA,R,W RUNS=9
OUT=lab/ask-bound/rows-1206.jsonl NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/ask-bound/run.mjs`, pushing rows as they land.

2026-12-06 09:39 UTC: setup done (fixtures `dbts_b1-q8-g8` 23 208 296 B and `dbts_b1` as PR 473's). Pilot (not counted): no frame written
twice in any arm on this client; DEEP18 J1 (P, AA, R) added to the protocol before the counted rows (`9710aed9b`). Counted run
started in the background: LTE, LOSS x J1, J3, F x P, AA, R, W, 9 rounds, then DEEP18 J1. If resumed: setup as above, then
`/tmp/claude-0/ab/main.sh`'s two commands with `FIRST=<next round>` and the same OUT (rows already pushed are kept).

2026-12-06 10:27 UTC: run done (243 visits, 1 void), results in the evidence file at `4ac538940` on `claude/ask-bound`, the line doc after it.
Gate `--quick` re-running with the ingest venv on PATH (the first run failed only at `merge_test.py`: system python has no
xxhash). If resumed: `PATH=$PWD/.venv/bin:$PATH PYTHON=$PWD/.venv/bin/python scripts/gate.sh --quick`, then finish the status file.
