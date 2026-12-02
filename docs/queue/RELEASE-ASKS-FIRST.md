state: blocked
started: 2026-12-02 16:28 UTC
heartbeat: 2026-12-02 18:15 UTC
by: XdygGod7
outputs: claude/release-asks-first 0db4c658f (merged with claude/eval-release 86f19817d), gate green; the draft PR
  not opened (refused by this session's permissions), its body docs/queue/RELEASE-ASKS-FIRST/pr-body.md;
  RELEASE-ASKS-FIRST-REVIEW appended (it opens the PR first)
## Resume
Done but the PR. Blocked only on opening the draft PR into claude/eval-release: `gh api repos/dary-dc/wt-pacs/pulls
-X POST` was refused by this session's permission check. Anyone allowed: open it from claude/release-asks-first with
the title and body in RELEASE-ASKS-FIRST-REVIEW's brief, then the review proceeds. Nothing else is left.
## Result
* **The server now has one media shape**: a QUIC uni stream a frame, an ask's ranked above every fill's
  (`link.rs` `Media`); `--stream-mode`, `StreamMode`, the shared stream and the lab's `--ask-stream-priority` removed
  (shared stream's last commit `5d0d454cc`). WebSocket unchanged. Tests rewritten for one frame a stream; new
  `an_ask_finishes_ahead_of_the_fill_queued_before_it` kills both mutants (asks at fill rank; ranks swapped), which
  the old suite let through.
* **Timed interleaved against the parent (measured)**, `lab/asks-first/` (P, AA, A; 9 Williams rounds; 324 visits,
  318 kept): a jump during the fill LTE x0.57 / x0.49 (1599->914, 2374->1169 ms), LOSS x0.15 / x0.26 (9972->1463,
  12419->3213 ms), CLEAN x0.98 / x0.90; fill alone, first picture, exact frame: ties. **Nothing worse.**
* Docs: stream-shape ADR §Asks first (pre-registered before the counted rows, then results; superseded status),
  WIRE §Media streams, ARCHITECTURE, glossary, defaults, server README, devices, design/wire and the map, lines/release.
* Gate (full) green on 0db4c658f, 411 s; skips are the gate's own (numpy, DICOM ingest, fetched stacks, nginx, Firefox).
* Fixtures and limits: dbts_b1-q8-g8 + dbts_b1 exact (one DBT volume, 107 MB; no ultrasound); one 4-vCPU container,
  headless Chromium, software decode (decode-bound on CLEAN); userspace relay, link models assumed; no phone, real
  link, Firefox or Safari; WebSocket not timed.
* Owner: nothing to decide; the PR needs opening by a session or person allowed to.

*For the owner:* until now the server put all of a session's frames on one ordered stream, so a jump made while the
series was still downloading waited behind everything already handed to the network. Now each frame has its own
stream and a frame you ask for goes first. On the simulated mobile link a jump during the download came about twice as
fast; on the lossy link about four to seven times as fast (10 s down to 1.5 s). The first picture, the full download
and the exact frame on request timed the same as before. The old mode and its switch are gone, kept in history.
