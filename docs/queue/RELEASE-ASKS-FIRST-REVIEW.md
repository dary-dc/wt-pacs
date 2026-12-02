state: done
started: 2026-12-02 20:08 UTC
heartbeat: 2026-12-02 20:24 UTC
by: BXx3MiHt
outputs: draft PR 473 (claude/release-asks-first 0db4c658f into claude/eval-release), opened by this row; findings
  in PR 473's body and docs/queue/RELEASE-ASKS-FIRST-REVIEW/ (findings.md, gate.txt, mutants.txt, mut.sh); not
  merged (two blockers); RELEASE-ASKS-FIRST-FIX and -FIX-REVIEW appended
## Resume
Done. Next: RELEASE-ASKS-FIRST-FIX (a session that is not BXx3MiHt or XdygGod7), then its review, which merges.
docs/lines/release.md was not touched here (the branch is the writer's; the fix updates it).
## Result
* PR 473 opened (gh api REST; body pr-body.md with its gate line filled), then reviewed against its brief.
* **B1**: ships asks first uncapped (quinn's send window), but the evidence the ADR cites (page-runs WT-AF) is
  asks first under a 6 MiB send window, and row 211 measured the uncapped shape's fill +11 % at 103 Mbit/s behind a
  360 ms FIFO and +1.7 % at 18/800 (quic-compared 9.7, another rig); none of the PR's cells (CLEAN, LTE with 0.1 %
  loss, LOSS) is a loss-free deep FIFO. Fix: time those cells; if worse, the 6 MiB cap as the default, timed.
* **B2**: five doc passages still describe the shared stream as today's (WIRE.md x3, transport-conclusions,
  telemetry-server-pipeline).
* Holds: one shape in link.rs, simpler; tests rewritten without weakening what a client can observe; summary.mjs
  reproduces summary-1202.txt byte for byte; pre-registration ad7af8b57 16:48:48 before the first row 16:49:14.
* Mutants: asks at the fill's rank 3/3 fail, ranks swapped 3/3 fail, unmutated 3/3 pass.
* Gate full on the merged tree (6fe34cf6b): green, the decoders' rebuild via mirror.gcr.io after Docker Hub's
  429 (local, reverted); skips are the gate's own (ingest build, lavapipe, nginx, Firefox, fetched stacks).
* Fixtures and limits: the PR's (dbts_b1-q8-g8 and dbts_b1, one DBT volume, one 4-vCPU container, headless
  Chromium, software decode, relay link models assumed); row 211's (dbt10_ea1141, Chromium 141, decoding off). This
  review timed nothing.
* Owner: nothing to decide.

*For the owner:* the change gives each frame its own stream and sends a frame you jump to first; it is sound and
made jumps during a download two to seven times faster on the three simulated links it was timed on. It is held
for one reason: the evidence it cites was measured with the server capped at 6 MiB of unacknowledged data, and it
ships without that cap. Uncapped, earlier runs here found the download about 11 % slower on a fast link with a deep
router buffer, common on home Wi-Fi, which none of today's links had. The fix times that link and, if needed, the
cap. Five doc passages also still describe the old server.
