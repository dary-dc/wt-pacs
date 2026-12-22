# CACHE-WRITE-NO-COPY-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`), 2026-12-22 20:20 UTC, by a session that wrote none of the
work. Read: `claude/cache-write-no-copy` at `196204a61` (PR 638, draft, into `claude/release-v0`, parent `55da266aa`),
`docs/queue/CACHE-WRITE-NO-COPY/page.md` and its `rows/`.

## Measurement

* **Page before the first counted run: yes.** Page commit `3528279b0` at 16:32:58 UTC; the first counted round started
  16:37:33 (`rows/log.txt`). The order `ABABAABBBAAB` reproduces from `random.Random(20261222)` over `AAAAAABBBBBB`.
* **Rows are what the page says: yes.** 6 cold and 6 reopen rows an arm, every one shown and filled, no miss.
* **Recomputed (derived from the rows)** with `lab/waste-client/table.py` `visit` at `0acec6f46`
  (`recompute.py` here): every figure in the page's table reproduces. Cold `cache.js` copies 1.0 → 0.0; downloader busy
  2 724.5 (2 571–3 205) → 3 047.5 (2 797–3 230); `store` inclusive 1 553.5 (1 422–1 601) → 1 734.0 (1 672–1 816), the
  arms fully separated (parent's highest below fix's lowest); +180.5 samples × 200 µs = 36 ms a visit, 60 µs a frame;
  12 % on medians. Reopen: 600 OPFS reads (600–600), 0 frames on the wire, both arms.
* **Inside the fixture: yes.** One synthetic 600-frame 512² lossless HTJ2K series, headless Chromium, 4-core container,
  loopback; shares between interleaved arms only. The page names what it did not measure (a phone, GC pauses, a one-write Blob).
* **Source checked:** "let dataBytes be a copy of data." is verbatim in the File System Standard's write steps
  (fs.spec.whatwg.org, read 2026-12-22): the browser copies the bytes in both arms.
* **Is an arm below its best?** Not shown. The one other form (`out.write(new Blob([bytes, sum]))`, one write) also copies
  at the Blob's construction; the page lists it as not measured. Theory only: it could recover the second write's cost.

## Code

* The diff is the brief's: `store` and its test, plus the line doc. Nothing else changed.
* `node client/transport/cache.test.mjs` on `196204a61`: ok (the xxh3 WASM present, not skipped).
* Mutants, each killed: M1 the parent's `store` ("not copied" fails); M2 digest before bytes; M3 little-endian digest;
  M4 `bytes.slice()` written; M5 the digest not written; M6 the view's whole buffer written (the format check).
* The full-store and no-store fallbacks keep their tests and pass. A failure between the two writes leaves the writable
  unclosed, so nothing is committed: the same as the parent's failed single write (pre-existing, not new).
* Simpler form: none simpler found; the fix is four lines.
* Comment budget ok. Gate: **red**, B1 below.

## Blocker

* **B1. CI's gate fails on `196204a61`.** Run 51160301651 (branch `claude/release-cache-write-no-copy`, the same commit),
  job `gate`, step "every line doc in docs/lines/ is at most 12 288 bytes": "docs/lines/client.md is 12527 bytes, over
  12 288". The parent's file is 12 282 bytes; the row's three-line entry adds 245. The gate stops there, so its later
  steps (client tests in the browser, server tests, decoders) did not run on this commit. The `deploy` job passed.
  Fix: CACHE-WRITE-NO-COPY-FIX, appended.

## Minors (no fix row)

* **m1.** `rows/compare.py` labels `R13 OPFS writes / reads` but prints only its first element (writes, which the probe
  counts as 0 in both arms: it does not see `createWritable`); the page's "600 reads" is the second element, which
  `recompute.py` prints. The page is right; `compare.md`'s row reads wrong. A ledger file, not the branch: no fix row.
* **m2.** The row's Result says "CI's run on PR 638 is the gate"; `gate.yml` runs on no PR into `claude/release-v0`, and
  no run existed on `196204a61`. This review pushed the same commit to `claude/release-cache-write-no-copy` (§Merges of
  `queue-network-change-2026-12-20.md`) to get it.

## Verdict

Not ready to merge: one blocker (B1, the line doc's size; the code, its test and the measurement hold as checked
above). Appended to `docs/queue-measure-2026-12-22.md`: CACHE-WRITE-NO-COPY-FIX and CACHE-WRITE-NO-COPY-FIX-REVIEW; no
other row needed this review. The trade the page reports (the JavaScript copy gone, about 12 % more downloader CPU on
this host) stays the owner's decision, as the row's Result asks.
