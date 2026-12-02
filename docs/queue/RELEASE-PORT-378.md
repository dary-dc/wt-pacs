state: done
started: 2026-12-02 00:06 UTC
heartbeat: 2026-12-02 00:25 UTC
by: 3tr9FK15
outputs: claude/release-port-378 0b17603d2 (tests 7048b1fa8 failing first, fix 460706a3c, docs c4ae18d23); PR 463, a draft into claude/eval-release; timing RELEASE-PORT-378/exact-bench.{mjs,jsonl}; PR 378 told
## Result

1. PR 452 had already carried the transport half (the downloader's `lost`, the consumer's `{ lost }` rejection) and the
   view frames' one re-ask; only `Controller.showExact` failed a lost exact ask at once (derived, code at `014822c5e`).
2. Ported PR 378's one re-ask, 1 s later, while the reader stays, keyed on `err.lost === true`; refusals and failed
   checks are not asked again. One file of code (+24 -8); client README item 7, design.md §Open, line doc.
3. Five tests (two fail on the release), 61/61; 7 of 7 mutants killed (one, the unbounded re-ask, by a hang).
4. Timed (measured, node 22, 4-core cloud container, ABBA 30 rounds): `showExact`+back 1.02-1.04x the parent,
   about +0.05-0.08 us a press, A/A 0.99-1.01; no fill, step or paint path touched. Named for the review.
5. Gate --quick OK in 733 s at c4ae18d23, the three absence checks OK by hand; skips as PR 463 lists.
6. Fixtures and limits: node only, a scripted fake exact client, delays 0/20 ms; no browser, no real lost session, no phone.
7. PR 458 (the cache) unmerged; its `showExact` uses the same `exactClient.requestFrame`, so nothing moves when it lands.

For the owner: pressing `l` while the connection drops used to read *Lossless check failed* at once, though no check
had failed. Now a lost ask waits a second and asks once more, still *fetching lossless…*, while you stay on the slice;
a refusal or a wrong checksum is not asked again. Owner question, carried, not new: whether one re-ask is enough.

## Resume

Done. RELEASE-PORT-378-REVIEW appended to the queue so the merge rule has its reviewer.
