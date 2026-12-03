state: done
started: 2026-12-02 15:07 UTC
heartbeat: 2026-12-02 15:13 UTC
by: 2UdvB3Dy
outputs: claude/design-pages a0083616e (PR 469), claude/design-pages-map 0192fd8e0 (PR 465); §Fix in both PR bodies
## Resume
Done. Every blocker corrected in place (W1-W4, D1-D4, C1-C6 on PR 469; R1-R3 on PR 465), nits taken where cheap,
what changed written finding by finding under each body's §Review as §Fix. Next: DESIGN-PAGES-FIX-REVIEW (a session
that wrote none of it) re-reads and merges 465 then 469 by the rule; the docs/lines/release.md first-line conflict
keeps both sides.
## Result
* Fixed against the state of 12-02 15:10 UTC: window v0 built and refused as default (WINDOW-V0-TIMED), PR 458 and
  464 merged, PR 466 awaiting its rebuild, the carriers timed (WS-VS-WT-CELLS), CACHE-INV-* this release's rows.
* Each number re-read at its source: Chromium's dial 2.1-2.5 RTT (native 2.12), AV1's 0.51-0.77, two fill cells, the
  ring's three hosts; the owner's level rule against the build's level 1; crossovers 77/97/357 as link profiles §5;
  V 2.4-6.9 s on LTE; the hardware fact from frame-integrity §5; the re-ask bound ~57 s (§3.6).
* "frame" for "slice" on all four pages (the glossary's word), defined once on the map; pages linked relatively.
* Checks on a trial merge (eval-release 8c72c59d5 + 465 + 469): check_links 0 unresolved, check_links_test,
  comment_budget, personal paths OK; 23 of 23 permalinks resolve by git cat-file. Gate not run (docs only; no WASM
  build here); the merging review runs it.
* Not taken: the one-screen nits on delivery §1, client §3, wire §1 (no label or fixture dropped); the row names in
  each page's provenance line.
* Fixtures and limits: nothing measured; every number quoted from its linked source, fixtures as each page's §limits
  (three DBT volumes, largest dbts_b1 107 MB; one phone, one home Wi-Fi link; cloud stand-in, relays; no Safari, 5G).
* No owner decision.

*For the owner:* the design pages for this release had fallen behind the day: they still said the "download ahead" window
was being built and the cache under review, when the first was built, timed and kept off in this release and the second
merged. A few numbers were also borrowed from the wrong place (the native client's connection time quoted as the
browser's, one test host's CPU saving quoted as if every host agreed). Each is now corrected against its source, with
the label saying whether it was measured, computed or only predicted; the pages also say "frame" everywhere, the
glossary's word. Nothing new was measured. A separate session now re-checks the fixes and merges the four pages.
