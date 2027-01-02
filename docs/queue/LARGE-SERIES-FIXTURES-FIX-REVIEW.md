state: done
started: 2027-01-02 13:44 UTC
heartbeat: 2027-01-02 13:52 UTC
by: DFPbZoxw
outputs: ledger docs/queue/LARGE-SERIES-FIXTURES-FIX-REVIEW/ (findings.md, rerun.log); reviewed claude/large-series-fixtures c93c61da6e, PR 1120; not merged

## Plan

Decided: the brief's four checks, blind (by: 8nzkbt7R wrote the fix; this session wrote none of it).
1. Coded size: recompute 712 989 532 B and 4.82 : 1 from `docs/queue/LARGE-SERIES-FIXTURES-FIX/ingest.log` and the fetch's byte count; against the review's derived 0.69 GB.
2. Licence: fetch the collection's own page and find the quoted sentence verbatim; the index's licence field read again.
3. Rerun: fetch a spread sample (about 64 objects) of the series, `from_dicom.py` at c93c61da6e, pack, `check.mjs --client ts --preset on-demand`.
4. Diff: `dad878767f..c93c61da6e` on the branch and the ledger page's change at dada44eece hold only B1 and m1-m5; m4 mutated.
Ends "holds" or fix rows, in `docs/queue/LARGE-SERIES-FIXTURES-FIX-REVIEW/findings.md`.

## Resume

2027-01-02 13:48 UTC: Sample of 65 (every 29th key from the 8th) ingested twice at c93c61da6e: 24811735 B htj2k, every one exact, byte-identical; stored total 3437284480 B recomputed from the bucket listing; m4 checked and mutated. Next: check.mjs --client ts --preset on-demand on the sample bundle (scratchpad), then findings.md.
2027-01-02 13:45 UTC: Diff read (dad878767f..c93c61da6e, ledger dada44eece); coded size recomputed from ingest.log (4.82:1 holds); licence quotes found verbatim on the portal page (zenodo 429). One minor so far: page §1 CT row says the rest are 1.0-1.6 GB but m1.txt has a second single-frame VHP series, 1734 objects, 3432 MB. Next: sample rerun of from_dicom.py + check.mjs on demand in a worktree of c93c61da6e.
2027-01-02 13:44 UTC: claimed. Next: the brief.

## Result

Holds: B1 and m1–m5 of LARGE-SERIES-FIXTURES-REVIEW are closed on `claude/large-series-fixtures` c93c61da6e (PR 1120) and ledger dada44eece, nothing else changed; no fix row. Findings: `docs/queue/LARGE-SERIES-FIXTURES-FIX-REVIEW/findings.md`.
Coded size: 3 437 284 480 B stored (bucket listing summed, measured) ÷ 712 989 532 B (the fix's ingest.log) = 4.82 : 1, 0.713 GB (derived); a sample of 65 objects ingested here twice at c93c61da6e, "65 frames, 24811735 B htj2k, every one exact", byte-identical, 4.80 : 1, so 716 MB derived for the whole (0.5 % off).
Viewer check on the sample: on demand "3/65 received, 3 exact" and the default fill "65/65", each "every frame complete, exact and drawn (chromium, ts)".
Licence: both quotes found verbatim on the collection's page (fetched 2027-01-02); its Zenodo record answered 429 again, still unread.
m4 mutated (check removed: `--spread 1` packs; with it, exit 2). m5: 107.41 MB ÷ 50 = 2.148 MB (derived). CI on c93c61da6e green; links: the three pre-existing failures; comment budget ok.
Minors: m1 page §1's CT row omits a second single-frame VHP CT of 3 432 MB, 1 734 objects (in the fix's own m1.txt), so "largest" holds by stored bytes only; m2 the line doc names a queue row (older pattern).
Fixtures and limits: one whole-body cadaver CT, 65 of 1 877 objects, one 4-CPU 15 GB container, headless Chromium SwiftShader, TS client only; nothing timed is the product's. Line doc not touched (no output branch of this row's own).
Plain words: the correction is right: the public whole-body CT goes through our ingest, server and viewer as it is at 0.7 GB, and the licence words are on its page; the large-series run can start.
