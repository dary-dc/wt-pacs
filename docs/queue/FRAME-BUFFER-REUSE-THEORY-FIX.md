state: done
started: 2026-12-26 13:45 UTC
heartbeat: 2026-12-26 13:49 UTC
by: eciQVeQ4
outputs: claude/frame-buffer-reuse, 1e09c1d15, PR 987

## Resume

2026-12-26 13:48 UTC: edits pushed at d3c4c2255 on claude/frame-buffer-reuse; next: gate --quick in a scratch merge onto claude/release-v0, PR 987 note, done
2026-12-26 13:47 UTC: claimed 13:46; inputs checked (link-conditions rows 31-32, PR 931 row 6 on the wait only for frames not yet cached, av1-webcodecs.js:169, view-worker.js:50); next: edit frame-memory-ownership.md §1-§Verdict on claude/frame-buffer-reuse, design.md line 39, push, PR 987 body
2026-12-26 13:45 UTC: claimed. Next: the brief.

## Result

B1 closed on `claude/frame-buffer-reuse` at `1e09c1d15` (PR 987, draft into `claude/release-v0`), theory only, nothing built or run.
`frame-memory-ownership.md` §2: the first pass is split by link (*derived* from `link-conditions.md`, Ookla multi-stream rates; one stream is 27-85 Mbit/s): below ~430 Mbit/s (cellular p50-p90 world, Wi-Fi p50) it is link-paced, or partly decode-paced at 387 but capped at 22.5 slices/s, so nothing is seen. From ~430 (Wi-Fi p90 468/474/618, US cellular p90 625) `dbts_b1` is decode-paced: 20-28 -> 22-30 slices/s, the same crossing band (22.9-25, 26 %).
Verdict restated under the brief's rule: a first pass is a common gesture, so one gain may be seen in a common gesture (17 MB frames, fastest links, a quarter of a predicted band). The rule then asks for the cell, not a change: no change proposed, ring stays closed. The cell is unchanged except that it now names Chrome on Android (Chromium; WebKit untraced).
Minors taken: m1 (WebCodecs' `copyTo` buffer, av1-webcodecs.js:169), m4 (1.205 ms an upper bound at 4 MB), m5 (1.340/1.226 for bytes already here), m6, m7 (view-worker.js:50).
Beyond the brief's letter, same fact as m5: the jump and reopen rows recomputed with 1.340/1.226. A `dbts_b1` jump now crosses 100 ms in the band's lowest 12 % (105 -> 96 ms).
design.md's line changed (it said "no common gesture"); design.html untouched (its claim holds). Plain-prose paragraph rewritten.
Gate: --quick stops at prerequisites (WASM client not built). Docs steps run by hand, all green: line docs within size, comment budget, links (3 unresolved, also on the base), personal paths. CI did not run.
