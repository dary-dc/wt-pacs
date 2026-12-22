# DEFECT-HUNT: the product at the release's tip, read for defects

Read 2026-12-22 at `claude/release-v0` `aa8e4958e`: the server (`server/`), the browser client (`client/` but `native/` and
`contract/`), the ingest (`ingest/`, `carrier/`, `common/`). Known defects first read so as not to repeat them: `docs/reviews/`
(pre-main, pr-450, demo-blind, demo-tests-mobile, hidden-page-decode, ingest-oq), `docs/adr/disk-access.md` §Known defects and
§Kept, and the client, metadata and native line docs. The client and the ingest were read by two subagents in worktrees; every
test they wrote was run again here on the branch and seen failing.

**A defect counts only with a failing test.** Each one is on `claude/defect-hunt`: a Rust test is `#[ignore = "defect: …"]`
(run with `-- --ignored`), a client test runs only under `DEFECTS=1`, so the gate stays green until the fix lands. For each,
the smallest fix was applied, the test seen passing with the rest of its suite green, and the fix reverted; nothing in the
product changed. **No fix here** (the brief): the fix rows are the review's to append.

## Confirmed, worst first

| id | where | what goes wrong, and for whom | test (fails today with) | smallest fix |
| --- | --- | --- | --- | --- |
| **I4** must-fix | `ingest/receiver/src/merge.rs:86`, `study_db.rs` `record` | An update that lowers a stored instance's Number of Frames (2 → 1) makes the next addition's merge take the served bundle (3 frames = 2 stored + 1 added) as already merged: a real frame is dropped from the served series, answered `Stored`. Stored data lost; a reader never sees that frame. | `test/addition.rs` `defect_an_update_to_number_of_frames_makes_a_merge_drop_a_frame`: `left: 2, right: 3` | Refuse an update whose instance group changes Number of Frames (and Instance Number, which reorders display without reordering the bundle). |
| **I2** must-fix | `ingest/receiver/src/merge.rs:133-141` | An addition's attributes are compared over its own keys only: an addition that omits `codec` (read as HTJ2K) is merged into an AV1 series, and so for `lossy`, `signed`… The reader is served frames under the wrong codec label. | `test/addition.rs` `defect_addition_omitting_a_key_is_merged`: `Stored: the served bundle now says codec "av1"` | Compare over the union of both key sets. |
| **C2** should-fix | `client/transport/downloader.js:714` (`toWire`) | A frame whose decoder was lost and whose re-dial then failed (session closed while idle, network down) is failed as *refused*, not *lost*: that slice stays black for the session after the network returns, while its neighbours are asked again. Default reconnect settings. | `downloader.test.mjs` `defectALostDecodeWhoseRedialFailsIsLost`: `"lost":false` | `fail(index, reason, true)`, as the command path already does (`:938`). |
| **C3** should-fix | `client/view/controller.js:473-480` with `:367-373` | Under `?delivery=level`, a whole frame whose check reads false withholds entry n+i, but painting looks up slice i: the level picture stays painted under its preview mark and no `withheld` event names NOT EXACT (`docs/client/design.md` §Rules). | `controller.test.mjs` `defect: a level series' whole checked false clears its slice`: `painted: htj2k-level` | In `#failedCheck`, when `k !== k % n`, drop the level picture and withhold slice `k % n` too. |
| **I1** should-fix | `ingest/receiver/src/study_db.rs:112-115`, `lib.rs:349` | The latest stored revision sent again is checked against the package's own rows, not the stored ones: after a study-level update it is answered `refused` and its next resend quarantined. Likely after a crash (a restart takes updates first). The PCS and the operator suffer; the receiver ADR §3 says `stored`. | `test/receive.rs` `defect_resend_after_study_update_is_refused`: `Refused("… exam … reads back as e4bd… not c3fb…")` | In the no-op branch, verify the rows as currently stored. |
| **I3** should-fix | `carrier/sender/src/lib.rs:53` | A series with no instances yet builds revision 1 as a `series` package, which the receiver refuses; every later call resends it first and the late instances become additions to a unit never stored: the series never arrives. | `carrier/sender/tests/build.rs` `defect_a_series_without_instances_builds_revision_1`: `Ok(Some(1)): recorded revisions [1]` | `if new.peek().is_none() { return Ok(None) }`, without the revisions condition. |
| **S2** low | `server/src/media/read_path.rs` `FillReader::settle` | A fill that seeks (a new fill after an ask) waits on the read it named before; when that abandoned read fails on the device, its error becomes the new frame's and ends the session, though the frame asked for reads fine. | `defect_a_seek_is_not_failed_by_the_read_it_abandoned`: `frame 3 failed for frame 2's read` | `settle` drops the error of a read whose span is not the one asked for. |
| **S3** low | `server/src/media/read_path.rs` `TileReader::read` | The same in the tile reader: recycling a slot whose abandoned read failed fails the frames asked now. Shown on the pool path; the ring path takes the same line (*theory*). | `defect_a_tile_read_is_not_failed_by_a_read_it_abandoned`: same text | In the recycle loop, ignore the wait's error (the slot is unnamed by construction). |
| **C1** low | `client/transport/downloader.js:86`, `:102-109`, `:665` | Cache writes wait for `quiet()`, which only a decode's end wakes: when the downloader falls quiet by a failure (a short run, a refusal, re-dials given up) decoded frames are never written to disk and stay in memory. | `downloader.test.mjs` `defectAWriteIsWokenByAFailedRun`: `on disk false` | At the end of `fail()`, resolve `quietNow` when quiet. |
| **S1** low | `server/src/transport/loss_bound.rs:81` | `--congestion bbr-bound` (lab arm, not default): after one lossy round, ~55 clean rounds take `growth × mtu` past `u64` — a panic in a debug build; release wraps harmlessly because `inflight_hi` has already saturated. | `defect_a_long_clean_run_after_a_loss_does_not_overflow`: `attempt to multiply with overflow` | `growth.saturating_mul(mtu)`. |
| **C4** nit | `client/view/controller.js:463` | A lost whole frame on a level series is reported as frame n+i ("frame 4" of 3); the refused path reports `i % n`. Status text only. | `controller.test.mjs` `defect: a lost whole is named by its slice`: `4 !== 1` | `i: i % this.#n`. |

## Suspicions, not proven

* `common/series-bundle/src/writer.rs:306,350`: `f.len() as u32` truncates a frame of 4 GiB or more, and both checks pass on
  the truncated value (a test needs 4 GiB of disk).
* `ingest/receiver/src/merge.rs:22`: an update changing Instance Number reorders display without the bundle (I4's fix covers it).
* `ingest/from-parser/src/group.rs:21` keeps the last copy of a repeated tag, the receiver's `group.rs:212` the first.
* `ingest/from-parser/src/htj2k.rs:42`: `w*h*comps` in `u32` overflows at 65535×65535 RGB.
* `ingest/receiver/src/lib.rs:344,353`: an `unplace` error replaces the original one; the tree's state is then unknown.
* Two receivers on one root with different `incoming/` are not locked against each other (the ADR says one worker).
* `check_frames` never checks one `digests.frames` entry per frame: a short list is stored and every later addition refused.
* `client/view/view-worker.js:44-45` with `client/paint/paint-worker.js:108-109`: `lastPainted` set before the paint succeeds.
* `client/paint/paint-worker.js:195-199`: a lost WebGL context is never restored; one GPU reset on a phone, no paint until reload.
* A stream cut mid-run fails its run as refused (`frame-session.ts:220`, `downloader.js:572-575`): `docs/CLIENTS.md`
  §A truncated frame says so, `docs/client/design.md` line 108 says lost. The documents disagree; not counted.
* `client/viewer/viewer.js:419-420`: the `errors` list grows about one entry a second through a long outage.
* `client/decode/htj2k.js:61-68`: a decode failing after a valid header could hand on the decoder's previous pixels.
* `client/transport/consumer.js:112`, `:201-205`: a worker that dies without "closed" leaves `telemetry()` unsettled.
* `client/view/controller.js:448`: `#wait`'s timers are not cleared on close.
* `server/src/transport/link.rs` `Media`: the fill rank counter is per session, so a second fill ranks below a first fill's
  streams still queued (*theory*; `docs/adr/stream-shape.md` already says nothing takes back a frame written).

## Fixtures and limits

Unit and module tests only: synthetic SBND bundles of 1 to 5 frames (server), the receiver's and sender's test packages,
the downloader's stand-in transport and decoders and the controller's rig (client). No browser, no network, no phone, no
lab host. The server's reader faults come from the store's test levers (`force_pool_reads`, `fail_blocking_reads`); the
io_uring path was not exercised. Read, not exhausted: `client/native/` and `lab/` were out of scope; the `telemetry`,
`lab-frame-cache` and `lab-levers` features were read only where the default build reaches them.

The gate: `scripts/gate.sh --quick` stopped at its prerequisites in this container (`client/transport/wasm/pkg/` not built;
its build needs a wasm target the container lacks, and a worker installs nothing). Run instead on `fe10877b3`: `cargo test`
for `series-server`, `pacs-receiver`, `sender` (all green, the 7 defect tests ignored), both changed client test files
(exit 0; 4 failures under `DEFECTS=1`), `scripts/comment_budget.sh` (ok). The branch's gate workflow does not run on it.

## For the owner, in plain words

Reading the product for real bugs turned up eleven, each now pinned by a test that fails until it is fixed; nothing in
the product was changed. Two matter most and are in the ingest: after a study update that changes how many frames an
image has, the next added image can silently drop a frame from what the viewer serves; and an added image that leaves out
a label such as its codec can be merged under the series' label, so the viewer is handed frames under the wrong one. Four
more would show as stuck or refused work: a resent package refused after a study update, a series that never arrives
when its first send had no images, and in the viewer a slice that stays black for the session after a lost network, or a
preview left painted under the "level" delivery when the exact frame fails its check. The rest are small: two server
reads where a failed read nobody wanted any more ends the session, decoded frames not saved to the cache after a
failure, an overflow in a lab-only congestion setting, and a wrong frame number in one message. A review next re-runs these
and adds the fix rows for the serious ones; no decision is asked of you.
