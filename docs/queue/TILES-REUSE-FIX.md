state: done
started: 2026-12-07 08:10 UTC
heartbeat: 2026-12-07 08:12 UTC
by: Qqxaz7Tk
outputs: claude/tiles-reuse at 621a9cc27 (docs/htj2k-tiles.md §Beyond the preview corrected in place, docs/lines/codecs.md its line). Docs only, nothing built, no PR, nothing merged.
## Resume
Done 2026-12-07 08:12 UTC. Nothing to resume. Next: TILES-REUSE-FIX-REVIEW (a session that wrote neither TILES-REUSE nor this fix).
## Result
* **B1 fixed.** "What a zoom could save" is now a table by layout for dbts_b1 at 1:1 on 1080 x 2100 after the level-1 fit (*derived*, level-0 bytes even over the area): L (today) 0.73 of the frame; T3 = Layout 1 as proposed (ADR §8.8, strips of 1 120 rows, the last 1 088) 0.66-1.0 of the increment, 0.48-0.73 of the frame (2 strips at about a fifth of the positions, else 3); T9 0.44-1.0 (0.32-0.73); P or any 256-sample grid 0.35-0.46 (0.25-0.34). Each row sits beside §Predictions P5 (1080 x 2400) and cites P5, P6, P7 and §Theory 3-6 instead of re-deriving; on 1080 x 2400 three strips always fetch the whole rest, the ADR's "3.29 everywhere". The old sentence is kept as *Was*. "What a tile path would need" and "what removing costs" now say a third needs precincts or a finer grid, a store choice ADR §8.8 left at three strips.
* **m1**: about 285 product lines (htj2k.js 15 and index.html 1 added), 293 with dev-server.py's 8; listed, with what is not counted; old "about 270" kept as *Was*.
* **m2**: 1080 x 2100 is the canvas levelOn's test uses (2 400 less the browser's bars), said in one clause.
* **m3**: two viewers quoted verbatim, read 2026-12-07: OpenSeadragon [S8] and its DZI example (TileSize="256") [S9], tiles by level; Cornerstone3D's progressive loader [S10], "can load a smaller or lossy image", a level not a region. How either picks tiles is stated as not read.
* **m4**: "§Verdict's owed runs A1 and P1-P3".
* Checks: scripts/check_links.py 0 unresolved (392 files); comment budget and personal-path checks pass. The full gate was not run: docs-only change, no code touched.
* Fixtures and limits: dbts_b1 alone (the only timed DBT volume with a level to gain on an upright phone); every byte figure derived under an evenness assumption a breast image with background does not meet; nothing measured.

**For the owner, in plain words.** The earlier note said a zoom into a big DBT slice on the phone could fetch about a third of the picture instead of three quarters. That is only true if the stored frames are cut into small squares (about 256 pixels, or the codec's own "precincts"). The tiled store we have on paper cuts each frame into three horizontal strips, and with those a phone zoom fetches about half to all of the remaining three quarters, so little or nothing saved. The page now shows each layout's figure side by side and points to the predictions written in November that already said this. Deleting today's level path would cost about 285 lines that a later tile path would rebuild. Nothing to decide now; it matters only if removing the level path or building tiles comes up.
