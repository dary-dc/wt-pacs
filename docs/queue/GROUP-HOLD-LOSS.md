state: started
started: 2026-12-06 08:11 UTC
heartbeat: 2026-12-06 09:04 UTC
by: spbC1bwe
outputs: `claude/group-hold-loss` (from `claude/release-2026-12-07` at `972b5fe3b`), `d964a3d8f`, `337676aa8` (`docs/av1/adr-unit.md`: what "owed" covers)
## Resume
Claimed 08:11 UTC (the claim first read 08:14; the clock read 08:11, 18 min after MODES-ONE-RUN-REVIEW's push, the branches it reads
unmoved for 40 min and more).

Done, `d964a3d8f` on `claude/group-hold-loss`:
* **Cause confirmed** (node stand-in, `client/view/window.test.mjs`, the real downloader, one decoder, G = 8): want 16-23, the run
  paused before 19, 16-18 decoded and acknowledged; the want moves to 32-39 then 19-23; the ask for 32 lands, `forgetEnded` drops
  19's wire record, `holdsAGroup` frees the decoder, 32 takes it; 19 asked again arrives and fails "frame 18 of its group did not
  decode", then 20-23 the same: the run's message exactly.
* **Fix**: `holdsAGroup` also counts `order.has(d.next)` (the want still owes the frame). Chosen over re-decoding from the keyframe:
  one condition, no second fetch of the keyframe, no new path.
* **Mutants** (400 s limit; the suite takes 62 s, so a first pass at 40-50 s limits was void and is not counted): parent (M1) killed
  by the new test; `order` alone (M2) killed; no keyframe check (M4) killed (19 never decoded); `decodeOrder` for `order` (M3)
  survives, likely equivalent (it differs from `order` only on frames in hand, which keep their record).
Next: `scripts/gate.sh` on the branch; then the timing, interleaved P (parent `972b5fe3b`) against the fix: g8 RT on LTE and LOSS,
15 a side, g1 RT on CLEAN, 9, with `claude/modes-one:lab/modes/run.mjs` (an arm for the fix's tree like its H_TREE); rows into
`docs/queue/GROUP-HOLD-LOSS/`.

08:28 UTC: the first gate stopped at its prerequisites (no transport WASM build). Setting up, in the background: dockerd, wasm-pack,
`fetch_openjph.sh`, `fetch_xxh3.sh`, `.venv` from `ingest/requirements.txt`, meson 1.9.1, `client/transport/wasm/build.sh`,
`ingest/tools.sh` (README.md §Prerequisites; the preinstalled Playwright 1.63 used); the parent tree `/home/user/p-tree` at
`972b5fe3b` with `gen_dev_cert.sh` and `cargo build --release`. If resumed: redo these, then `scripts/gate.sh` on the branch,
then fixtures with `scripts/demo-series.sh /home/user/demo-series dbts_b1` from the parent tree, then the timing.

08:33 UTC: setup done (docker up, transport WASM, ingest tools, parent server built); `dbts_b1` fetched into the parent tree.
Running together: `scripts/gate.sh` (full) on `337676aa8`, and `BUILD=/home/user/wt-pacs/ingest/.build scripts/demo-series.sh
/home/user/demo-series dbts_b1` from the parent tree. Next, alone on the host: the timing with `claude/modes-one:lab/modes/run.mjs`
unchanged, PARENT=/home/user/p-tree, H_TREE=/home/user/wt-pacs (arm **H here is the fix's page**, not the head-first patch),
ARMS=P,AA,H: ID=dbts_b1-q8-g8 FORMS=LTE,LOSS CELLS=RT RUNS=15, then ID=dbts_b1-q8-g1 FORMS=CLEAN CELLS=RT RUNS=9; rows to
`docs/queue/GROUP-HOLD-LOSS/rows.jsonl`, pushed per block.

08:51 UTC: **gate on `337676aa8`**: 58 steps green (`PYTHON=.venv/bin/python`; the first try lacked it and stopped at
`merge_test.py` for want of xxhash), then *the decoders rebuilt from their pins* failed on the host: Docker Hub answered the
pinned base image's HEAD with `429 Too Many Requests`. The change touches no decoder; the committed builds passed their manifest
check at the gate's start. The three absence checks after it, run by hand: all OK. Skipped by name: the native painter and window
(no lavapipe, Xvfb), the stacks end to end (fixtures not fetched), the viewer's cross-codec arm and Firefox, nginx's check.
Log lines: `docs/queue/GROUP-HOLD-LOSS/gate-337676aa8.txt`.
Fixtures: `dbts_b1` (50 frames, 2560x3328, 10-bit), its `-q8-g8` and `-q8-g1` views, built by `demo-series.sh` from the parent tree.
**Timing started 08:51 UTC** in `/home/user/rig` (a copy of `claude/modes-one:lab/modes/run.mjs` at `6d444fa14`, unchanged, also
copied to `docs/queue/GROUP-HOLD-LOSS/run.mjs`): g8 RT LTE+LOSS 15 rounds, then g1 RT CLEAN 9, arms P, AA (both the parent's page),
H (**the fix's page**, `/home/user/wt-pacs` at `337676aa8`); servers, relay and order from the parent tree. Rows to
`/home/user/rig/rows.jsonl`, pushed to `docs/queue/GROUP-HOLD-LOSS/rows.jsonl`. If resumed: the container is gone, so redo the
setup above and rerun the blocks not in the pushed rows (FIRST= the next round).

09:04 UTC: 52 g8 visits pushed (about 15 s a visit); g8 ends near 09:15, g1 CLEAN near 09:23.
