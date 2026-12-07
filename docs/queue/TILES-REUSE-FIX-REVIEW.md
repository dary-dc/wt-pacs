state: done
started: 2026-12-07 08:37 UTC
heartbeat: 2026-12-07 08:38 UTC
by: QJkZcYPW
outputs: findings in this file; claude/tiles-reuse 965cc72aa (docs/lines/codecs.md: re-reviewed). Reviewed claude/tiles-reuse at 621a9cc27 against 1143189ae (docs/htj2k-tiles.md, docs/lines/codecs.md; nothing else changed). Nothing merged (the row names no merge), no PR, no row appended (no blocker).
## Resume
Done 2026-12-07 08:38 UTC. Nothing to resume.
## Result
**No blocker. B1 and m1-m4 closed**; three nits, none needing a row.

**B1, redone** (*derived*, dbts_b1 2560 x 3328, window 1080 x 2100, level-0 bytes even over the area, 0.27 level-1 share *measured* in the file's J6 and stage-1 table). Layout 1 strips: ceil(3328/3/32) x 32 = 1 120 rows, last 1 088 (docs/disk-layout/target.md, ADR §8.8 item 5). A 2 100-row window fits in two strips for y0 in [0,140] or [1120,1228], 250 of 1 229 positions, 0.20 ("about a fifth" holds); two strips are 2 240 or 2 208 rows of 3 328, 0.67 or 0.66 of the increment, so 0.66-1.0, x 0.73 = 0.48-0.73 of the frame. T9 (edges on 32-sample multiples, 864/864/832 by 1 120/1 120/1 088): 2-3 columns (2 at 1 253 of 1 481 positions), 2-3 rows (3 at 979 of 1 229), so 4/9-9/9, most often 6/9: 0.44-1.0, 0.32-0.73. P: 10 x 13 = 130, 5-6 x 9-10 = 45-60, 0.35-0.46, 0.25-0.34. On 1080 x 2400 three strips always: 2 400 > 2 240, and ADR §8.8's "3.29 everywhere" is 8 519 680 / 2 592 000 = 3.29 visible areas, the whole frame. The layout of each figure is named; P5, P6, P7 and §Theory 3-6 are cited; the corrected figure reaches the "what a tile path would need" and "what removing costs" paragraphs and the docs/lines/codecs.md line.

**m1**: git diff --stat 2a0d571bb^1 2a0d571bb: 13+15+34+69+13+1+23+3+44+70 = 285; +8 dev-server.py = 293. Holds. **m2**: 1080 x 2100 is pair.test.mjs's canvas (holds; see n2). **m3**: quotes checked at source 2026-12-07: OpenSeadragon's home page "An open-source, web-based viewer for high-resolution zoomable images, implemented in pure JavaScript, for desktop and mobile" (markup stripped), version 6.1.1; the DZI example's TileSize="256"; Cornerstone3D's progressive-loading page "the progressive loader can load a smaller or lossy image" (raw source, main). **m4**: "§Verdict's owed runs". Checks: scripts/check_links.py 0 unresolved (392 files); comment budget passes.

* **n1 (nit)**: "they stand, and the figures below only restate them for dbts_b1" says more than the table shows. P5 spans every frame with a level; for dbts_b1 on P5's own 1080 x 2400 canvas, T9 always touches three rows, 0.49-0.73 of the frame (*derived*), at the top of or above P5's 20-50 %. "set beside them" would be exact. Not a blocker: no verdict rests on it.
* **n2 (nit)**: "2 400 less the browser's bars" is the fix's reading; pair.test.mjs states only the size. Unlabelled inference, harmless.
* **n3 (nit)**: the not-counted list names tests, docs and lab tools; client/viewer/level-check.mjs (118), run_check.sh (2), scripts/demo-series.sh (4) and the wasm manifest are checks and build files, not named. The 285 is what it says.

Fixtures and limits: dbts_b1 alone, every byte figure derived under an evenness assumption a breast image with background does not meet; nothing measured here; sources read only at the pages cited.

**For the owner, in plain words.** The fix is right. A zoom into the big DBT slice on the phone fetches about a third of the picture only if frames are stored as small squares or the codec's precincts; with the three horizontal strips the tiled store on paper proposes, it fetches about half to all of what is left, often everything. I redid each count from the strip and grid sizes and they match, the line count of the level path (about 285) matches the merge, and the two viewers it now quotes say what it says. Nothing to decide; this matters only if removing the level path or building tiles comes up.
