state: done
started: 2026-12-06 08:11 UTC
heartbeat: 2026-12-06 09:17 UTC
by: spbC1bwe
outputs: `claude/group-hold-loss` at `59d73c70d` (from `claude/release-2026-12-07` `972b5fe3b`: the fix `d964a3d8f`, `docs/av1/adr-unit.md` `337676aa8`, `docs/lines/client.md` `59d73c70d`); rows, summary, gate lines and the harness copy in `docs/queue/GROUP-HOLD-LOSS/`; no PR (the brief names none); not merged
## Result (2026-12-06 09:17 UTC)

1. **Cause confirmed** as MODES-ONE-RUN-REVIEW stated it (*measured*, a node stand-in over the real downloader, one decoder, G = 8): an
   ask landing drops an ended run's wire record (`forgetEnded`); `holdsAGroup` then frees the decoder whose `d.next` was that frame;
   a keyframe takes it; the frame, asked again, fails "frame 18 of its group did not decode", the run's message exactly.
2. **Fix** (`d964a3d8f`, one line): `holdsAGroup` also counts `order.has(d.next)`, the want still owing the frame. Chosen over
   re-decoding from the keyframe: one condition, no second fetch, no new path; `adr-unit.md` §3 already stated the rule.
3. **Test and mutants**: `client/view/window.test.mjs` *a decoder owed the rest of a wanted group takes no keyframe meanwhile* fails on
   the parent; mutants `order` alone and no keyframe check killed; `decodeOrder` for `order` survives, likely equivalent (it adds only
   frames in hand, which keep a record).
4. **Gate** on `337676aa8`: 58 steps green; the decoders' rebuild refused by Docker Hub (HTTP 429) on this host, the change touches no
   decoder; the three absence checks after it OK by hand.
5. **Timing** (*measured*, interleaved, P and AA the parent's page, H the fix's; one 4-core cloud host, userspace relay, headless
   Chromium; `dbts_b1` only, 50 frames, its Q 8 views): `g8` RT LTE 15 a side, tie on R, T and first picture; `g8` RT LOSS 15 a
   side, tie, but **saturated**: every reading step passes in all arms (37 of 37, 15 of 15), so LOSS cannot show a reading-time change;
   `g1` RT CLEAN 9 a side, tie (1 visit void). **Failed visits on `g8` LOSS: parent 3 of 30 (AA rounds 5, 7, 14, the same message),
   fix 0 of 15** (on its own p = 0.29, Fisher: the test, not this count, is the proof). Rows `rows.jsonl`, calls `summary.txt`.

No owner decision is asked. Owed: GROUP-HOLD-LOSS-REVIEW.

**For the owner, in plain words.** On a lossy link the viewer sometimes lost one slice for the whole session. The reason: frames of a
group (8 slices compressed together) must be decoded in order by the same decoder. When you move, the download in progress is cut;
the slice it had not yet delivered was forgotten by the bookkeeping, so its decoder looked free and was given another group; when
the forgotten slice came again, nobody could decode it any more and it was dropped for good. Now a decoder keeps waiting while
what you are viewing still needs its next slice. A test reproduces the old failure and passes with the change; on a simulated lossy
link the old viewer failed 3 visits of 30 and the new one none of 15; and reading speed is unchanged on the three links timed.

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

09:17 UTC: done. Rows pushed (117 visits), summary written, line doc updated on the branch.
