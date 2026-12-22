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

## Results (2026-12-22, 16:37–16:48 UTC, measured)

Twelve rounds as registered, order `ABABAABBBAAB`, no miss. Rows: `rows/parent.jsonl`, `rows/fix.jsonl`; the
order and times: `rows/log.txt`; the table: `rows/compare.md` (`rows/compare.py`, which reads them with
`table.py`'s `visit`). One deviation from `make_series.sh`: its `digests.mjs` needs a vendored hash-wasm absent here,
so the frame digests were made by `rows/digests.mjs`, the same script on the product's `client/decode/xxh3.js`
(XXH3-64 both); the viewer's own exact check passed every frame in every round. Series 158 169 107 B, as WASTE-CLIENT's.

| cold visit, 6 rounds an arm | parent, median (range) | fix, median (range) |
| --- | --- | --- |
| shown and filled | 6 of 6 | 6 of 6 |
| copies of each coded byte, `cache.js` `store` | 1.0 (1.0–1.0) | **0.0** (0.0–0.0) |
| copies, `session.js` `take` / `downloader.js` `dispatch` | 0.99 / 1.0 | 0.99 / 1.0 |
| downloader busy samples (200 µs) | 2 724.5 (2 571–3 205) | 3 047.5 (2 797–3 230) |
| of which `cache.js` `store` inclusive | 1 553.5 (1 422–1 601) | 1 734.0 (1 672–1 816) |
| memory held after the stop | 264 MiB | 264 MiB |

Reopen, both arms, every round: 0 frames on the wire, 600 OPFS reads, shown and filled: the file format is unchanged
(also by the new test, which compares the stored file to bytes then digest, big-endian).

**Verdict, by the registered rule: adopt** (no `cache.js` copy, shown and filled, 600 reads on reopen, the fix's
downloader median inside the parent's range). **The CPU prediction failed:** the fix's busy samples are not lower;
by medians they are 12 % higher, and `store`'s inclusive samples are above the parent's in all six rounds (+180 samples,
about 36 ms a visit, 60 µs a frame on this machine). Derived, not measured: the File System Standard has every
`write()` copy its buffer ("If data is a BufferSource, let dataBytes be a copy of data.", fs.spec.whatwg.org, the
FileSystemWritableFileStream write steps, read 2026-12-22), so both arms still copy the bytes once inside the browser;
the fix removes the JavaScript copy (158 MB of garbage a cold visit) and adds a second `write()` round trip a frame,
which on this host costs more CPU than the memcpy it saves. Scope: one synthetic 600-frame series, headless Chromium on a
4-core container over loopback; shares between interleaved arms, never a phone's time; the host was not saturated
(rounds 48–55 s each, no miss). Not measured: a phone, garbage-collection pauses, `out.write(new Blob([bytes, sum]))`
(one write; the Blob's construction copies too).
