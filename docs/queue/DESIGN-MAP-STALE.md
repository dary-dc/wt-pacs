state: done
started: 2026-12-03 23:26 UTC
heartbeat: 2026-12-03 23:29 UTC
by: z8v2wcid
outputs: claude/design-map-stale d7346b4b5 (from main cf8e0176a; docs/design/README.md, docs/lines/release.md); draft PR 486 into main, not merged; row DESIGN-MAP-STALE-REVIEW appended

## Result

1. docs/design/README.md read against the code (client/viewer/viewer.js, head.js, scripts/demo-series.sh) and delivery.md, client.md, wire.md at main cf8e0176a; corrected in place, state dated 2026-12-03 23:45 UTC.
2. Row 1: the delivery switch merged (PR 474, ?delivery=exact|level). Row 5: the page view removed (PR 466; ?view=page refused, tag view/page-last), no longer "the release defaults to the page view".
3. Row 3: PRs 471 and 478 added. Row 4: the phone reopen (16 of 16 from the cache, measured, DEVICE-ROUND-RELEASE) replaces "untimed on a phone". Row 9 and Open: the demo's sets (PR 479, DBT views at G 1 and G 8).
4. What it does: a host of several series opens on its list (PR 476). The one-sentence system: the downloader keeps the coded bytes, not the view worker.
5. Rows 2, 6, 7, 8, What we do not know and the other Open questions: true at main, unchanged.
6. Seen, not changed (outside the brief's page): docs/design/client.md §4 Open still says a phone's revisit is untimed.
7. Checks: check_links 0 unresolved. gate.sh --quick --no-browser did not run: transport_wasm_bg.wasm missing, wasm-pack not installed in this container. No code changed.
8. Fixtures and limits: none; nothing measured. The page states main; claude/release-2026-12-03 (study list, lossless stays, live strip, visit report, finger scroll) will move rows 1, 3 and What it does again once it merges.

**For the owner, in plain words.** The design's front page still described the release as it was on 12-02 afternoon: it said the switch between the three ways of sending a series had no PR yet and that the page still used the old in-page view. Both were merged before PR 450 reached main. The page now says what main does: the AV1 view by default with the exact series and the resolution preview a URL setting away, the view worker as the only view, the two scroll fixes, the list of several series, and the cache's one phone measurement. Nothing was measured or decided here; it is a correction of text, in a draft PR for review.
