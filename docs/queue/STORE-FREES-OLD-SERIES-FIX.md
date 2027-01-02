state: done
started: 2027-01-02 12:52 UTC
heartbeat: 2027-01-02 12:56 UTC
by: tzqZCLKC
outputs: claude/store-frees-old-series, 1b64fc57c, PR 1121

## Resume

2027-01-02 12:54 UTC: 2027-01-02 13:05 UTC: fcab154aab pushed: freeing() for frame, manifest, recent; 4 tests (P1, P2 fail on 2ab444294; m1's two), 5 mutants caught; next: cache-plan §11.20 corrected in place, other node tests, gate, PR 1121 body, line doc
2027-01-02 12:53 UTC: 2027-01-02 12:58 UTC: on claude/store-frees-old-series at 2ab444294; the FS spec (fs.spec.whatwg.org, 21 Dec 2026) sets a file's modification timestamp only at creation, not at write: option (1) ruled out, building (2): one helper frees-and-retries for frame, manifest and recent writes; next: cache.js, P1/P2 tests, m1's two tests, mutants, gate
2027-01-02 12:52 UTC: claimed. Next: the brief.

## Result

B1, m1, m2 closed on `claude/store-frees-old-series` (fcab154aa code, 1b64fc57c docs), draft PR 1121 into `claude/ordered-list-only` updated, not merged.
B1: the open's `manifest` and `recent` writes free the least recently opened other series and retry as a frame's write does, one helper `freeing` for the three; no new setting.
m2, option (1) ruled out by the source: the File System Standard (read 2027-01-02, last updated 21 Dec 2026) sets a file's modification timestamp only at creation, "Set child’s modification timestamp to the current time." (`getFileHandle()`), and a write's close sets only "stream’s [[file]]’s binary data"; so option (2): `recent` kept, written through the helper.
Tests (node, the OPFS stand-in only, no browser): P1 (full open keeps a new series on disk) and P2 (a refused `recent` still puts it last, the older series freed next) fail on 2ab444294 (5 checks); m1's two (unlisted directory freed first, one write freeing two series) added. Mutants each caught: manifest not freeing, `recent` not freeing, unlisted sorted last, one free a write, series being read freed (test 6).
Lines: product `cache.js` +19 −12; test +75 −1; docs `cache-plan.md` §11.20 corrected in place (+17 −1), client line.
Gate: stops at prerequisites here (no wasm-pack, not installed): `docs/queue/STORE-FREES-OLD-SERIES-FIX/gate.log`; cache, consumer, downloader, dial-link, screen, strip, telemetry node tests and the comment budget pass by hand. CI's gate does not run on a PR into this base.
Limits (theory): a series open in another tab can be freed; two tabs opening at once can lose a place in `recent`; how often the open's writes are refused in a browser is not measured.
For the owner, in plain words: the review found that when the phone's storage was already full, opening a new study could still fall back to memory, or mark the wrong old study as the next to delete. Now opening a study makes room the same way saving an image does, so the study you just opened stays on the phone and the oldest one goes first.
Owner decision: unchanged, taking eviction at all (§11.11 question 5, N7) is yours, after STORE-FREES-OLD-SERIES-FIX-REVIEW.
