state: done
started: 2026-12-07 07:38 UTC
heartbeat: 2026-12-07 07:40 UTC
by: JVt9kKzJ
outputs: claude/tiles-reuse at 1143189ae (from main ab2cc0fb0); docs/htj2k-tiles.md §Beyond the preview; one Open line in docs/design/delivery.md §1; docs/lines/codecs.md; no PR (the row names none); nothing built
## Result
Theory only; code read at main ab2cc0fb0; sources read 2026-12-07 (DICOM PS3.18, PS3.3, PS3.5 2026e; IIIF Image API 3.0), quoted verbatim.
1. Today the level path is Layout 1's band axis with one tile and one band boundary: decodeLevel in the product's OpenJPH build, the downloader's prefix join, the store's replace-by-entry rule, the fit rule (levelOn), the ingest's exactness check (level-series.mjs). About 270 changed product lines (measured, git diff --stat of PR 474's merge, tests and lab not counted).
2. No tile axis exists anywhere: the bundle is version 1 with no layout field; Layout 1 (disk-layout/target.md) is proposed; OpenJPH has no region decode; the painter draws one texture a frame.
3. A 1:1 zoom on dbts_b1 on an upright phone canvas (1080 x 2100) with 256 x 256 regions fetches 0.25-0.34 of the frame after a level-1 fit, against 0.73 for the whole rest (derived, bytes assumed even over the area, which a breast image does not meet). Decode saving unverified.
4. Prior art: DICOMweb Retrieve Frames names whole frames only; rendered retrieval has a viewport crop but renders to consumer media types (not exact); JPIP is DICOM's lossless region route and needs a stateful server (15444-9 not read); WSI stores tiles as frames (TILED_FULL) and pyramids as separate images; IIIF serves a tile grid by resolution. All hand out addressable whole units, as Layout 1 would.
5. Removing the level path costs a later tile path its first half (the ~270 lines above, rebuilt more generally); the tiled store and the region decode are owed either way. If removed, its commit should name the section so history restores it.
Fixtures: the three timed DBT volumes (dbts_a1, dbts_b1, dbts_c1, one dataset); only dbts_b1 has a level on an upright phone; no FFDM For Processing, raw projections or CR/DX over 12 bits in the lab.
For the owner, in plain words: the resolution preview's code is small and is exactly the half of a future zoom-into-a-region feature that deals with "coarse first, finer later". The other half, cutting frames into tiles on disk and decoding only the tiles on screen, does not exist yet. Removing the preview now would save about 270 lines but a tile feature would write them again. A zoom on our largest DBT volume would fetch about a third of a frame instead of three quarters (an estimate, not measured), so tiles pay mainly on larger frames than our targets today. No decision is asked.
## Resume
Done. Next: TILES-REUSE-REVIEW.
