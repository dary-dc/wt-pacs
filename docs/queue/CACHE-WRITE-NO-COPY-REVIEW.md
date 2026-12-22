state: done
started: 2026-12-22 20:18 UTC
heartbeat: 2026-12-22 20:32 UTC
by: 2jumK3Gb
outputs: ledger docs/queue/CACHE-WRITE-NO-COPY-REVIEW/findings.md fac2fe2a6; branch claude/release-cache-write-no-copy (gate run 51160301651); fix rows appended

## Plan
Blind review by §Reviews of `claude/cache-write-no-copy` at `196204a61` (PR 638) and its page `docs/queue/CACHE-WRITE-NO-COPY/page.md`.
Measurement: page commit before the first counted row (git log times, `rows/log.txt`); rows recomputed with `rows/compare.py`
into the page's table; claims inside the fixture; the fix arm against its best form (one write of a Blob, `write({type, data})`).
Code: `cache.test.mjs` rerun on the fix; the new test's mutant (parent's `store`) redone, plus a reversed-order mutant;
nothing outside the brief changed; the full-store and no-store fallbacks still tested; the simpler form looked for.
No new run unless a number cannot be recomputed from the rows. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-22 20:21 UTC: findings draft pushed (docs/queue/CACHE-WRITE-NO-COPY-REVIEW/findings.md); waiting on gate run 51160301651; then fill GATE_LINE/VERDICT_LINE and done
2026-12-22 20:20 UTC: rows recomputed (all page numbers reproduce; compare.md's R13 shows writes only), test rerun ok, mutants M1-M6 killed; gate run 51160301651 on claude/release-cache-write-no-copy at 196204a61 in progress. Next: wait for it, write findings, done
2026-12-22 20:19 UTC: plan pushed; next: page-before-rows times, compare.py recompute, test rerun and mutants on 196204a61
2026-12-22 20:18 UTC: claimed. Next: the brief.

## Result

Done: one blocker, not ready to merge. Findings: `docs/queue/CACHE-WRITE-NO-COPY-REVIEW/findings.md` (ledger `fac2fe2a6`).
B1: CI's gate on `196204a61` (run 51160301651, pushed by this review to `claude/release-cache-write-no-copy`, the same commit; no gate runs on a PR into `claude/release-v0`) fails at the line-doc size check: `docs/lines/client.md` 12 527 bytes, over 12 288 (parent 12 282). The gate's later steps did not run.
Held as checked: the page pushed (`3528279b0`, 16:32:58) before the first counted round (16:37:33); the seeded order reproduces; every number on the page recomputed from the rows with `table.py`'s `visit` (`recompute.py`); the spec quote verbatim; `cache.test.mjs` passes and six mutants are killed (parent's `store`, order swapped, little-endian, a copied slice, no digest, the whole buffer).
Minors, no fix row: `compare.md`'s R13 row prints writes only (the 600 reads are right on the page); the row's Result named a CI run that did not exist.
Appended: CACHE-WRITE-NO-COPY-FIX (trim the line doc entry, gate green) and its review. No other row waited on this review.
Fixture, as the page's: one synthetic 600-frame 512² lossless HTJ2K series, headless Chromium, 4-core container, loopback; shares between interleaved arms only.
In plain words: the change itself is sound and its measurement is honest: the cache no longer builds a throwaway copy of each frame, and on this machine that costs about 12 % more CPU in the downloader. What stops it merging is a page of notes that grew past its size limit, which stops the automatic checks before they test the code.
Owner decision (carried from the row): keep the two writes (no copy, more CPU here) or revert to the one assembled write.
