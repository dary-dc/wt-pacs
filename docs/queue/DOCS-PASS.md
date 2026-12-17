state: done
started: 2026-12-17 00:06 UTC
heartbeat: 2026-12-17 00:09 UTC
by: s6ZSVaxq
outputs: claude/docs-pass aecbecb28, draft PR 561 into claude/release-v0

## Resume

2026-12-17 00:07 UTC: claimed; claude/docs-pass from claude/release-v0 a3ac5c27e. Reading sources: dk-simplify.md §3 (partial last group), PAINT-EDGE-ROW (PR 508), list-preload evidence, deploy CSP. Next: write the three entries, link check, push, draft PR.
2026-12-17 00:06 UTC: claimed. Next: the brief.

## Result

Done: `claude/docs-pass` aecbecb28 (from `claude/release-v0` a3ac5c27e), draft PR 561 into `claude/release-v0`; docs only.
* Known limits, `docs/client/design.md` §Known limits: the painter's edge row (*measured* on PR 506: SwiftShader, Chromium 141, 16 of 40 edge cells, and two GPUs; the fix on PRs 506/508 unmerged, `paint-worker.js` the parent's here, *derived*); a partial last group not asked ahead (*derived*, re-run on this tip's `wantOrder`/`decodedCount`: n 50 g 8 window 50 → frames 48, 49 not wanted; n 25 g 8 window 27 → 24; none at window 56, g 1, n 9 window 9; no fixture reaches it).
* "Narrow-preset case" read as DK-SIMPLIFY §3's only edge (a memory window that just holds the series); the review should say if the owner meant another.
* Warm list on cellular, `list-preload.md`: 434 383 B ≈ 35 ms at ~100 Mbit/s, ≈ 0.19 s at p10 18 Mbit/s, 434 KB per empty-cache list visit (*derived* from measured bytes and others' link figures; no radio, T10 open).
* Demo by link, `deploy/README.md`: `frame-ancestors 'none'` → a link, never an embed; nothing changed.
* `docs/lines/release.md` one clause, 12 179 B. Check: `check_links.py` 0 unresolved; the gate not run (docs only), CI on the merge.
Fixtures and limits: one tree (a3ac5c27e); the edge from the functions alone, not a browser run; no host fact.

For the owner, in plain words: the release's two known rough edges are now written where the viewer's design lives. One is a single row of screen pixels the graphics chip may draw or drop when the picture's edge lands exactly mid-pixel; the other is that, on series that barely fit in memory, the last few frames are fetched only when you get near them. The list's head start costs a phone about 0.4 MB of data per first visit, a fraction of a second on cellular. The demo is reached by a link, which the server already requires.
