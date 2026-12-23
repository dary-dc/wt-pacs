state: done
started: 2026-12-23 16:17 UTC
heartbeat: 2026-12-23 16:21 UTC
by: 4uTGjuLf
outputs: claude/work-ledger, bc7e33ffb, findings.md; fix row + review appended; not merged

## Plan
Decided: whether §Under the new goal (claude/one-connection-trial d9e6158a4, PR 747) answers its brief's five parts soundly, and whether the trial it appends is ready to run.
Read blind (by: MNPXKMhv wrote it; this session wrote none). Simplest check first:
1. Each of the brief's parts (1)-(5) present and answered; nothing built.
2. Each derived number recomputed from the rows and pages it cites; theory/derived/measured labelled; fixtures named, nothing past the host's saturation.
3. The counts of parts and lines checked against the code at the branch (frame_store, planner, downloader, wire).
4. E's claims about ingest, metadata, cache keys, digests, series identity read against the code.
5. The trial protocol §5: decision, outcomes, predictions, refutation, interleaving, rounds for LTE, margins; the row's appended text matches.
Output: docs/queue/EXACT-ONE-DOWNLOADER-THEORY-REVIEW/findings.md; blockers append a fix row and its review; not merged.

## Resume

2026-12-23 16:18 UTC: 2026-12-23 16:25 UTC: plan pushed; reading §Under the new goal at d9e6158a4 against code and rows; next: findings.md in docs/queue/EXACT-ONE-DOWNLOADER-THEORY-REVIEW/
2026-12-23 16:17 UTC: claimed. Next: the brief.

## Result

Blind review of `docs/client/evidence/one-connection-for-both-series.md` §Under the new goal at `d9e6158a4` (PR 747), theory only, not merged: `docs/queue/EXACT-ONE-DOWNLOADER-THEORY-REVIEW/findings.md`.
* Holds: the brief's five parts answered; §2's and §3's figures recompute from the cited rows; the code the page cites says what it says.
* **B1 (blocker)**: the server writes one frame at a time and waits for each whole write (`link.rs:130-135`). After a press, a jump's ask cannot open its stream until the exact frame's write returns, so the band does not cure J1 (derived +0.09 CLEAN to +0.84 s DEEP18 over PR, the order of C's measured fault). The same mechanism bounds the press's serial term at one fill frame over the rate (41-204 ms, theory).
* **M1**: §5 is unlikely to read LTE (about 4-5 paired rounds at the last run's keep rates, under its 8; derived).
* m1: one shared 256 MiB memory cache under E halves today's room where OPFS refuses; m2: the trial waits on the fix.
* Appended: EXACT-ONE-DOWNLOADER-THEORY-FIX and its review; EXACT-ONE-DOWNLOADER-TRIAL now needs the fix review.
For the owner: the one-downloader design is still the simpler candidate, but as written it would likely lose the jump test for a reason visible in the code today: the server sends one picture at a time, so a jump right after a lossless press still queues behind the whole lossless picture. Either the design adds a small change to let a later request start while a picture waits, or it is expected to fail that test. The fix row decides which before anything is built or run.
