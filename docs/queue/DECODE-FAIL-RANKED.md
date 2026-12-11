state: done
started: 2026-12-11 03:14 UTC
heartbeat: 2026-12-11 03:52 UTC
by: XrmdXA5J
outputs: claude/decode-fail-ranked 6335e5a41 (from claude/frame-size-scale f4590fb47): the fix in client/transport/downloader.js (`waitedOn`, `forgetEnded`), its test `aFrameOvertakenWhenTheRunEndsStillDecodes`, lab/decode-fail-ranked/ (run.sh, rows-on.jsonl, rows-off.jsonl), docs/adr/stream-shape.md §Decode failures under ranked streams (and two dated pointers in the earlier sections), docs/lines/release.md. No PR (the brief names none).
## Resume
2026-12-11 03:52 UTC: done. Nothing to resume. Next: DECODE-FAIL-RANKED-REVIEW.
2026-12-11 03:25 UTC: rig built (servers, ingest tools, fixtures dbts_b1 and dbts_b1-q8-g8 in /home/user/demo-series, dev cert in rdc and copied to rdc0). Running `RUNS=5 bash /home/user/dfr/run.sh` (driver: arm AB, LONG, J1+J3, rdc0 = cause on and rdc = cause off, alternating first; rows to /home/user/rdc/lab/decode-fail-ranked/rows-{on,off}.jsonl). A resume rebuilds by the earlier line and reruns with FIRST= the next round. Then: count failures per tree, commit rows and the driver to claude/decode-fail-ranked, the ADR's intervention paragraph, state done.
2026-12-11 03:20 UTC: rows read (C1 fits all 14: below, §Readings); reproduced in `client/transport/downloader.test.mjs` (`aFrameOvertakenWhenTheRunEndsStillDecodes`), fixed in `forgetEnded` (`waitedOn`), three mutants fail it; pushed `claude/decode-fail-ranked` ff24583fe. Now building the relay rig for the browser intervention: worktrees /home/user/rdc (the fix) and /home/user/rdc0 (f4590fb47, no fix), servers A = 83d56fb8c + log.patch in /home/user/tgt-a and P = d5def12b7 + log.patch in /home/user/tgt-p, ingest tools in /home/user/rdc/ingest/.build (`bash /home/user/dfr/build.sh`); then fixtures dbts_b1 and dbts_b1-q8-g8 into /home/user/demo-series (scripts/demo-series.sh's ingest()), dev cert, then arm AB on LONG J1,J3 with TREE=rdc0 (cause on) against TREE=rdc (cause off), interleaved. A resume re-runs the build script (cargo is incremental) and continues.
2026-12-11 03:15 UTC: theory written (below), before any row was read but one failing row of rows-1211.jsonl (its error text and written list, seen while locating the rows). Next: every failing visit read against it; then a deterministic reproduction in client/transport/downloader.test.mjs (ranked order on the stand-in transport), the intervention, the fix on claude/decode-fail-ranked from claude/frame-size-scale (release-asks-first line).
2026-12-11 03:14 UTC: claimed. Next: the failing visits' rows and logs (RANKED-LEVERS-REVIEW, HOST-ASK-QUEUE-L, FRAME-SIZE-SCALE), theory written first.

## Theory (written before the rows, *theory*)

Code read: `client/transport/downloader.js` at `claude/frame-size-scale` `f4590fb47` (the release-asks-first line). The message
"frame N of its group did not decode" has one source, `pump()` (:166-168): a queued non-key frame `i` is failed when
`orphaned(i)`: no record of `i - 1` and no decoder whose `next` is `i`. `N` is the absolute index `i - 1`, not a place in the group.

What removes the record of `i - 1` while `i` sits queued, each with the reading that tells it apart:

* **C1. A run ended between two frames that overtook each other** (the leading candidate). The fill asks a run; an ask (a jump)
  ends it on the server (`serveWant` moves `wanted` into `ended`). When the ask's frame arrives, `arrived` calls
  `forgetEnded()`, which deletes every ended record still `wire`. On one shared stream (P) frames of a run arrive in order, so
  a `wire` frame never has a queued successor. On ranked per-frame streams frame `i` can be whole and queued while `i - 1` is
  still on its stream (or reset by the run's end): `i - 1`'s record is forgotten, the next `pump()` fails `i`. Predicts:
  failures only on ranked arms, only on visits with an ask during a fill (the J cells), the failed frame a fill frame of the
  ended run (not the jump's), its predecessor never written or written after the ask; more under `bbr` and loss (more
  overtaking: a lost packet holds one stream, not the others). Intervention: deliver one run's frames out of order and end
  it by an ask between them; with C1 the successor fails, with `forgetEnded` dropping the queued successors too it does not.
* **C2. A frame's bytes from two streams mixed.** The transport assembles each frame on its own stream; a mix would give a
  decode error (`decode failed`) on the frame itself, not this message. Ruled out by the message, unless both occur.
* **C3. A re-asked frame replacing one being decoded.** `askFor` promotes a record in hand and never replaces it; a
  replacement would leave the record present, so `orphaned` would be false. Not this message.
* **C4. The chain check keyed on the index after D1.** `orphaned` and `decoderFor` key on `index - 1` and `d.next`; a
  decoder freed by `holdsAGroup` (its `next` not in records) taking another keyframe moves `next`; reached only once
  `i - 1`'s record is gone, so it is C1's second half, not a separate cause.
* **C5. A decoded and acknowledged predecessor whose decoder moved on.** After `ack` deletes `i - 1`'s record the decoder's
  `next` is `i`; it moves only by a dispatch, and `holdsAGroup` keeps it while `i` has a record. Fails only if `i` had no
  record when the decoder was free (asked after it), then `i` queued: possible on both arms, so it predicts P failures too.
* **C6. A predecessor failed by name** (`fail` deletes it): the successor then fails by this message correctly, after a
  first failure with another reason. Told apart by the visit's first failure reason.

## Readings (*read*)

14 failed visits in three rows, each on a ranked arm (RANKED-LEVERS A 1, AB 2, AWB 4; FRAME-SIZE-SCALE AB 5; HOST-ASK-QUEUE-L R 2) and in a jump cell, none on P, AA or PB. In the 12 relay visits the frame named (2, 5, 10 or 12) is a frame of the opening fill that the server wrote before the jump's first ask (`written`); the host's two carry no server list. The rig keeps a visit's first `failed` event, so each is the visit's first failure: C6 ruled out by the reading. C2, C3 ruled out by the message (one source, `pump()`'s orphan check). C5 predicts failures on P too: none in 330 P, AA and PB visits. C4 is C1's second half. C1 fits each reading and is the one the intervention switches.

## Result

1. **Cause (C1, *read* and *reproduced*)**: with ranked streams a fill frame can land before the one ahead of it (a lost packet holds only its own stream). When a jump's ask then lands, `forgetEnded()` deleted the record of the frame still on the wire, and `pump()` failed the later frame, already in hand, as "frame N of its group did not decode". Frame N still arrived, because the server finishes every stream it wrote, and was dropped. On one stream this order never occurs, which is why only ranked arms failed.
2. **Fix** on `claude/decode-fail-ranked`: `forgetEnded()` keeps an ended frame's record while a later frame of its group is in hand (`waitedOn`, 5 lines). The new test fails without the fix and on two other mutants, and its in-order control passes either way.
3. **Intervention on the relay (*measured*)**: arm AB, `dbts_b1-q8-g8`, LONG, J1+J3, 15 rounds, the client before and after the fix alternating first each round. Before: 5 of 30 visits failed (all "frame 2", written before the first ask). After: 0 of 30 (one-sided Fisher p 0.026). Kept visits' medians are within 2 % (read, not a timing verdict).
4. **Fixtures and limits**: one DBT volume (`dbts_b1`, 50 frames, 2560x3328 10-bit, groups of 8; `dbts_b1-q8-g8` 23,208,296 bytes, 43 under the README's table), one form (LONG: 150 ms each way, 50 Mbit/s, 300 ms queue, 0.1 % loss), one arm (AB, A = 83d56fb8c with log.patch, `bbr`). The rig's userspace relay, one 4-vCPU cloud container, headless Chromium 141 via Playwright, software decode. No phone, no real link, not the lab host. The rate before the fix (1 in 6) is below FRAME-SIZE-SCALE's 5 of 10 in the same cell on another container.
5. **Gate**: `scripts/gate.sh --quick --no-browser` OK in 439 s on the branch. Browser steps were skipped, and so were two checks (no nginx; the ingest comparison build). It needed `lab/frame-size-scale/run.sh`'s personal paths neutralized locally: that file is inherited from `claude/frame-size-scale` and fails `check_personal_paths.sh` there too (pre-existing, not changed here).
6. **For the coordinator**: AB's adoption no longer has the decode failure against it once this fix is in the client it runs with. The fix is client-only and also applies under the release's one stream, where it changes nothing. Whether to carry it into `claude/release-v0` with the ranked arm, or on its own, is the gather's call after the review.

**For the owner, in plain words**: the "frame did not decode" failures that appeared only with ranked streams were not a decoding problem and not the server's. Each frame travels on its own stream, so a frame can arrive before the one ahead of it when a packet of the earlier one is lost and resent. If you jumped elsewhere at that moment, the client forgot the earlier frame was still coming and then gave up on the later one, which needs it to decode. The client now waits for the earlier frame, which always arrives. On the test link, the unfixed client failed 5 of 30 visits and the fixed one 0 of 30, with no change in speed.
