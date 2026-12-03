Title: The scroll's backlog: the cache read as the decoders free, a frame the reader left dropped from the queue (SCROLL-BACKLOG)
Head: claude/scroll-backlog  Base: claude/eval-release  Draft

The scroll's backlog (queue row SCROLL-BACKLOG, `docs/queue-2026-11-30.md` on `claude/work-ledger`). Draft; its review is SCROLL-BACKLOG-REVIEW, which merges it by the queue's rule.

## What changes

`client/transport/downloader.js`, `serveKept`, called where the want was served and after each dispatch:

* at G = 1 the cache is read no further ahead than the decoders take (`decoders × perDecoder` frames beyond those decoding);
* a frame read from the cache for a want, not yet with a decoder, leaves the queue once it is outside the want's next frames. Its coded bytes stay in the cache, and it stays owed if the want still holds it;
* the queue follows the latest want's order, its first D_min at ask priority.

Untouched: a frame from the wire (never dropped, never asked twice), a frame asked by itself, and in groups a frame whose group a decoder has begun or whose group's later frame is wanted. At G > 1 the reads stay unbounded, because the bound slowed the fill there.

The reasons and the numbers are in `docs/client/evidence/cache-plan.md` §11.16.

## Tests

`client/transport/downloader.test.mjs` S1–S5 and S7–S9. Each was mutated: 13 mutants, every one failing a test. The parent fails S1–S4.

## Timed (measured on a node stand-in, not a device)

The real view controller and each arm's real downloader, three decoders at a fixed time per frame, 50 frames at `dbts_b1`'s size (a 15-frame window). The parent `b390ad038` against this change and an A/A arm, interleaved, 3 pairs per cell. Scrolls at 5, 9.4 and 25 slices a second, both ways, from the cache and on a first open; then a jump.

* **No slowdown in any cell.** First picture, fill, jump, and the 5/s and 9.4/s scrolls are equal within 3 ms.
* At 10 decodes a second and a 25/s scroll, the last step to its picture:
  * G 1: 2.00 s → 0.76 s;
  * G 8: 1.18–1.68 s → 0.86–1.36 s.
* At 21 decodes a second it is a tie, and no backlog forms.

Rows: `claude/work-ledger:docs/queue/SCROLL-BACKLOG/`.

## Limits

* A stand-in: fixed decode times, no OPFS read time, no paint cost, one fixture shape.
* The phone's stall is matched only at about 10 decodes a second, not at the brief's 21. So whether this moves the phone is the device round's G-scroll cell's to say.
* No headless-Chromium run with a slowed decoder was made.

## Gate

`scripts/gate.sh` on `7163378a0`: **GATE OK** in 278 s, with 13 steps skipped by name. One of those is the decoders' rebuild: Docker Hub refused the base image (429 Too Many Requests), so it ran without Docker and the committed builds were checked against their manifests alone. Log: `claude/work-ledger:docs/queue/SCROLL-BACKLOG/gate.log`.
