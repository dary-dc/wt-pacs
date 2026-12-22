# The cache's write without the copy: parent against fix, interleaved

Row CACHE-WRITE-NO-COPY, `docs/queue-measure-2026-12-22.md`. Written 2026-12-22 16:40 UTC by the row's session,
**pushed before the first counted run**. Parent: `claude/release-v0` at `55da266aa`. Fix: `claude/cache-write-no-copy`
at `9d922df42` (only `client/transport/cache.js` `store` and its test differ). Harness: `lab/waste-client/` copied
unchanged from `claude/waste-client` at `0acec6f46` into a work tree of each arm; one `series-server` build (the
server is the same in both arms).

## The decision

Adopt the two writes (bytes, then the 8-byte digest, on one writable) in place of assembling the file in a new buffer?

* **Adopt** when, in every fix round: no copy is counted in `cache.js`; the cold visit shows and fills; the reopen reads
  the 600 frames from the cache (600 OPFS reads, no want for a miss). And the downloader's busy CPU samples are not
  above the parent's range.
* **Do not adopt** when any of those fails: the change is reverted and the result says which.

## Predictions (theory, from WASTE-CLIENT's R6)

* Copies of each coded byte in the downloader, cold: parent 3.0 (`take`, `dispatch`, `store`), fix 2.0; refuted if the
  fix still counts a `cache.js` copy or the parent counts none.
* The downloader's busy samples, cold: fix at or below the parent; the 158 MB copy is a memcpy of ~tens of ms against
  ~570 ms of busy samples (2 852 × 200 µs, WASTE-CLIENT), so a drop within the rounds' spread is expected. Refuted if the
  fix's median is above the parent's range.
* Reopen: both arms read 600 frames from the cache; refuted if the fix keeps fewer (the file format changed).

## The run

Six rounds an arm, the arms' order shuffled with Python's `random.Random(20261222)` over `AAAAAABBBBBB`, each round one
`count.mjs --rounds 1` (a fresh profile: cold visit, then the reopen), the protocol of `docs/queue/WASTE-CLIENT/page.md`
otherwise unchanged. Misses reported. Rows: `docs/queue/CACHE-WRITE-NO-COPY/rows/`.

## Fixture and its limits

`lab/waste-client/make_series.sh` with N = 600: 512 × 512 12-bit CT-like synthetic frames, lossless HTJ2K, about
158 MB. Headless Chromium on a 4-core cloud container, loopback only: times are shares between arms on this machine,
never a phone's or a reader's wait. One series, one preset (*nearby*).
