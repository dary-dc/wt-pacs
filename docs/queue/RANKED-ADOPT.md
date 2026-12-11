state: started
started: 2026-12-11 05:07 UTC
heartbeat: 2026-12-11 05:52 UTC
by: E2VB3RSp
outputs: claude/ranked-adopt 979546f78 (from claude/release-v0 62a084283)
## Resume
Done: `claude/ranked-adopt` from `claude/release-v0`: merged `claude/release-asks-first` (PR 473, arm A, conflicts resolved: stream mode and
`--ask-stream-priority` gone, lab/host arms allowlist without `stream-mode`), the downloader fix and its tests (mutants fail), `bbr` the
default controller (`tuning.rs`, tests); then merged `claude/decode-fail-ranked` (ADR sections, lab rows). Server builds with lab-levers.
Next: ADR §Adopted + status line, docs/defaults.md congestion row, docs/transport, lines/release; `scripts/gate.sh --quick`; then the
relay check: P = release-v0 62a084283 server, R = this branch, five forms (lab/ranked-deep-cause/run.mjs), every frame decoded and exact.
## The check's rule (written 05:52 UTC, before any row)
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
