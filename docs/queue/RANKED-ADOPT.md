state: started
started: 2026-12-11 05:07 UTC
heartbeat: 2026-12-11 05:35 UTC
by: E2VB3RSp
outputs: claude/ranked-adopt 0a4a18015 (from claude/release-v0 62a084283); no PR yet
## Resume
Done: `claude/ranked-adopt` (merges of `claude/release-asks-first` and `claude/decode-fail-ranked`, `bbr` default, lab/host arms
without `stream-mode`, ADR §Adopted, defaults, transport-conclusions and WIRE corrected) at `0a4a18015`; the downloader's tests
pass and fail on two mutants. Rig built; the check runs since 05:23 UTC (rows to `lab/ranked-adopt/rows.jsonl` on the branch, pushed after it). The gate, after the check: it failed so far on a missing `xxhash` module (installed) after the link and personal-path fixes; was: the rig (`R=/home/user/rig A=979546f78 bash
lab/ranked-adopt/build-rig.sh`: P and A servers with log.patch, the client, fixtures). Next: `scripts/gate.sh --quick`;
the check: `TREE=$R/client PARENT_BIN=$R/p/target/release/series-server AF_BIN=$R/a/target/release/series-server
DIR=$R/demo-series FORMS=CLEAN,LTE,LOSS,DEEP103,DEEP18 CELLS=J1,J3,K,X ARMS=P,AA,A RUNS=5 OUT=lab/ranked-adopt/rows.jsonl
NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/ranked-deep-cause/run.mjs`; then `levers.py`-style verdict A/P, the ADR's
§Adopted check paragraph, lines/release, draft PR into `claude/release-v0`.
## The check's rule (committed 05:12:16 UTC, `87ffa2754`, before any row; the stamp first written here, 05:52, was ahead of the clock, corrected)
* **Arms**: P the release's server (`claude/release-v0` `62a084283`: one shared stream, `cubic-restart`), AA P again (the noise
  rule's A/A), A this branch's server with no flag (ranked streams, `bbr` by default). Both built `--release` with
  `lab/ranked-deep-cause/log.patch` (a log line per frame written, quinn's counters at the session's end), nothing else.
  One client tree for all arms, this branch's (the downloader fix changes nothing on one stream: *theory*, DECODE-FAIL-RANKED item 6).
* **Rig**: `lab/ranked-deep-cause/run.mjs` unchanged (`AF_BIN` = A's server, `PARENT_BIN` = P's), the five relay forms CLEAN, LTE,
  LOSS, DEEP103, DEEP18; cells J1, J3, K, and X (the exact frame on request); 5 Williams rounds; `dbts_b1-q8-g8` with `dbts_b1`.
* **Firm differences checked first (by reading, every visit)**: A's server writes each frame on its own stream (its
  `stream_frames_tx` / per-frame log against P's one stream) and reports `congestion=bbr` in its banner, P `cubic-restart`.
  A run where they do not show counts for nothing.
* **Verdict**: A against P by `levers.py`'s rule (ratio of medians, bootstrap 95 %, floor max(5 %, 30 ms / median P,
  |AA/P - 1|), kept visits, `?` under 4 kept): **the check passes when A costs in none of the 30 readings (5 forms x J1, J3, K
  x jump, fill), no visit of A fails ("did not decode" or any error), and every X visit of A paints the exact frame.** Any
  cost or failure: the adoption is not merged; the row says which, with its rows.
* **Predicted (*theory*, RANKED-LEVERS AB against P)**: no cost; better on DEEP18, LOSS, LTE jumps and fills; CLEAN and DEEP103
  tie (this container's decode binds); X a tie; zero failures with the fix (DECODE-FAIL-RANKED-FIX-REVIEW: 0 of 30).
## Result
