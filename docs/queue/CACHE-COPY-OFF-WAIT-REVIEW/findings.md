# CACHE-COPY-OFF-WAIT-REVIEW: findings on PR 992 at `db9ba4fe2`

Blind: this session wrote none of the work (`by: rFYjAqS9` on the reviewed row). Reviewed 2026-12-26 against the brief
and plan (1) in `docs/queue-measure-2026-12-22.md` §CACHE-COPY-OFF-WAIT.

## Checks (measured: this container, Node, `client/transport/downloader.test.mjs` with the XXH3 build present, so the cache's tests ran)

* **The copy off the wait.** `dispatch` posts `rec.bytes` with no copy (`client/transport/downloader.js:216`); the copy is
  `keep`'s `bytes.slice()` in the `done` handler, after `decoder.js:68` has posted the picture to the consumer, and before
  the buffer goes back to the ring (`downloader.js:873-874`). `slice()` of the view copies the frame's own length.
* **Nothing kept on a failed decode.** `keep` runs only on `done`, and only for `exact` `true` or `"unchecked"`.
* **The lost decoder's path as stated.** `bytesAgain` reads the cache, else asks the wire; with the copies gone, a frame
  lost with its decoder costs one ask (test 3, rewritten). A corrupt cache entry is still rewritten: `cache.read` drops it
  on a failed digest, so `keep`'s new `!cache.has(index)` holds then (`client/transport/cache.js:40-53`).
* **Only one sender.** `client/decode/decoder.js` is the only worker that posts `done`/`failed` with the buffer; the
  contract stand-in (`client/contract/fake-decoder.js`) posts none, as before, and its rigs open no cache.
* **No decoder writes into its input.** htj2k copies it into the WASM heap, dav1d too, WebCodecs copies at
  `EncodedVideoChunk`; so the bytes handed back are the bytes received.
* **Tests.** Whole file green at `db9ba4fe2`. Mutants redone here, each caught (exit 1): a copy taken at `dispatch`; the
  whole buffer kept; the buffer returned before the copy; a failed decode kept; a `false` decode kept.
* **Nothing else changed**: seven files, the downloader, `decoder.js`'s two replies, tests, three docs and the line doc.
  Merges onto `origin/claude/release-v0` without conflict (`git merge-tree`, 12-26 14:40 UTC). CI on `db9ba4fe2`:
  gate (product, lab), deploy, parts, gate-passed all success. The local gate was not run here (same container limit the
  row named: no wasm-pack, no decoder vendor).

## Minors (no fix row: §Rules of this file)

* **m1 (test gap, pre-existing, on a line this PR touched).** Dropping `session?.releaseWireBuffer(e.data.bytes.buffer)`
  survives every downloader test (mutant run here: exit 0), and `decoder.test.mjs` does not assert the reply carries
  `bytes`. The field was renamed `buffer` → `bytes` on both sides; it is correct by reading, but a mismatch would leak the
  ring with no unit test failing. On the base the same mutant has nothing to catch it either (the stand-ins post no buffer).
* **m2 (wording).** `docs/client/design.md` §Rules: the inserted clause puts "(`true`, or `unchecked` for the AV1 view …)"
  after "asked of the wire again", away from "did not fail" it qualifies.
* **m3 (pointer).** The derived gain (0.48 ms a frame, 4.5 % of the decode) lives in the row's Result only;
  `docs/app/evidence/copies-socket-to-screen.md` is not on `claude/release-v0` (PR 931 unmerged), so it has no home there yet.

ready to merge: claude/cache-copy-off-wait, db9ba4fe2
