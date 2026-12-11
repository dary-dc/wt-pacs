state: started
started: 2026-12-11 03:14 UTC
heartbeat: 2026-12-11 03:25 UTC
by: XrmdXA5J
outputs: claude/decode-fail-ranked 62db037ba (fix, test, docs/adr/stream-shape.md §Decode failures under ranked streams, docs/lines/release.md) (from claude/frame-size-scale f4590fb47)
## Resume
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
