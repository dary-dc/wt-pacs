state: done
started: 2026-12-02 14:06 UTC
heartbeat: 2026-12-02 14:30 UTC
by: gSkWfRRb
outputs: claude/window-v0-build 0bf51ca0e (7d83089d3 B1+N1, 01e340755 N3, 016009e00 merge of eval-release 8c72c59d5,
  0bf51ca0e ask-model §12.13); PR 468 body §Fix
## Resume
Done. Next: WINDOW-V0-BUILD-FIX-REVIEW, by a session that wrote neither PR 468 (j2nngHjf), its review (d3Ypu4ZC)
nor this fix (gSkWfRRb); then the merge behind `?window=v0`, so WINDOW-V0-SWAP can run.
## Result
* **B1 closed** (measured, node): a frame the cache did not keep stops the keep part (`keepStopped`), and the keep
  part asks a frame once (`unkept`). K7 is the review's probe (OPFS refused, 20 MiB frames, frame 21 40 MiB with 36
  MiB of room): runs end `…,20,21`, unfixed `…,21,21`. K9: a disk write failing without filling the store, asked once.
* **N1 fixed** by failing at once: only a kept keyframe is asked again after a failed decode; past it, the frame fails
  with its decode's reason (K8, g = 4). **N3 fixed**: a drop racing a write in flight wins (cache test, 3 checks);
  `store`'s early return removed. **N2, N4, N5 stated** in `ask-model.md` §12.13.
* `lab/window-v0/mut.sh` 27 of 27 killed, on the fix and on the merged tree; `scripts/gate.sh --quick` GATE OK in
  598 s on `0bf51ca0e` (eval-release `8c72c59d5` merged in, two conflicts resolved: controller.js, lines/client.md).
* Fixtures/limits: node stand-ins (transport, decoders, OPFS); no browser run of keep-ahead past its window, no DBT,
  link, phone or Firefox; gate on one cloud container, nginx, ingest, numpy and Mesa steps skipped by name.

*For the owner:* with "download ahead" (`?window=v0`) on, a slice the browser could not store was downloaded again
forever; now the first slice that cannot be stored stops downloading ahead, and no slice is downloaded ahead twice.
A damaged stored slice mid-group now fails at once with the true reason, and a slice deleted while being written
cannot come back. Each fix has a test seen failing on the old code; with the switch off nothing changes.
