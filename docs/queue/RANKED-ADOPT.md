state: done
started: 2026-12-11 05:07 UTC
heartbeat: 2026-12-11 06:37 UTC
by: E2VB3RSp
outputs: claude/ranked-adopt 9c8091f6a (from claude/release-v0 62a084283), draft PR 517 into claude/release-v0; lab/ranked-adopt/ (build-rig.sh, rows.jsonl, verdict.txt, check.py, check.txt)
## Resume
Done. Next is RANKED-ADOPT-REVIEW (a session that wrote none of it), which merges PR 517 `--no-ff` by the rule.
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
1. **Built** on `claude/ranked-adopt`: PR 473's ranked streams merged whole (`--stream-mode`, `--ask-stream-priority` gone),
   `bbr` the default (`cubic-restart` a flag; its initial window is quinn's 240 000 B), the downloader's decode fix with its
   three tests (fail on two mutants), the evidence branch `claude/decode-fail-ranked` merged, docs corrected in place.
   W (`--send-window-follows-cwnd`) stays lab: its rows do not favour it.
2. **The check passes its rule** (*measured*, 05:23-06:00 UTC, rule committed 05:12): A against the release costs in 0 of
   30 readings, helps in 18 (LTE, LOSS, DEEP18: jump x0.08-0.48, fill x0.16-0.70), CLEAN and DEEP103 tie; 0 of 300 visits
   failed; exact frame 25 of 25. Firm differences read: banners (shared/cubic-restart against bbr), DEEP18 loss 2.5 MB to 0.
3. **Beside the rule**: X on CLEAN x1.19 [0.91-1.37], a tie, but 3 of A's 5 above every P visit; LOSS K, A sent 28.8 MB
   and lost 13.6 (P 14.4, 0.16). Not re-measured under `bbr`: the blink, the clean and jitter cells (2-13 % costs, §1).
4. **Fixtures and limits**: `dbts_b1-q8-g8` with `dbts_b1` (one DBT volume, 50 frames); the userspace relay's five forms;
   one 4-vCPU cloud container, headless Chromium, software decode (binds CLEAN, DEEP103); n = 5; no phone, real link, host.
5. **Gate** `--quick` OK, 564 s; skipped: decoders' rebuild and absence checks, the audit, DICOM ingest and native checks,
   the namespace test, Firefox, nginx. Fixed on the way: a link, `lab/frame-size-scale/run.sh`'s personal paths, three tests.
6. **Owner**: none needed to merge (the review's); worth a row: a blink cell and an X-on-CLEAN rerun under `bbr`.

*For the owner, in plain words*: the release now sends each frame on its own stream, with the frame you jump to ranked
ahead of the background fill, and uses the BBR sender instead of the restarting Cubic. I timed it against the release as it
stood this morning on the five simulated links, 300 page visits: it was never slower on a jump or a fill, it was much
faster on the lossy and deep-queue links (the frame after a jump arrives in a tenth to a half of the time), and no visit
failed to show a frame now that the client waits for a frame it knows is still coming. The cost is on the network, not
your screen: on the random-loss link BBR pushes about twice the bytes and loses half of them. Two things are not yet
checked under BBR: recovery after a short dropout, the case the old default was chosen for, and the exact frame on the
clean link, which looked a little slower in three of five visits.
