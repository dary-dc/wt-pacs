state: done
started: 2026-12-02 05:46 UTC
heartbeat: 2026-12-02 05:49 UTC
by: bm79yK9p
outputs: claude/design-pages fbd0985f5 (docs/design/delivery.md; docs/lines/release.md), docs only, no PR (the brief: the last of -DELIVERY, -CLIENT, -WIRE to finish opens it)

## Resume

Done. Next: DESIGN-PAGES-CLIENT and -WIRE push their pages to claude/design-pages (branched from claude/eval-release
014822c5e); the last to finish opens one draft PR into claude/eval-release. DESIGN-PAGES-REVIEW then reviews it with
PR 465 and, when both merge, turns delivery.md's permalink to the map (line 8) into the relative README.md.

## Result

1. docs/design/delivery.md, three decisions one screen each, a Mermaid diagram each, a reader's question each:
   (1) which delivery first: V, E, R (?delivery=), T = max(bytes/G, N d); dbts_b1 crossovers phone 77, 97, 357 Mbit/s,
   stand-in 36, 45, 166 (derived); FIT-SWITCH's R first picture x0.59 clean, x0.92 LTE (measured); size moves no
   crossover, decides whether a fill fits (E 136, R 503, V 630 MB at 218 Mbit/s, 5 s, derived).
   (2) the phone's decode-bound fill: 1.74 s exact against 3.68 s view (measured 11-22), 2.41 s in round 2 (days
   apart); decoders busy 83 %, wire <= 0.32 s; 173 against 79 ms a slice; three cheap levers.
   (3) the Lossless mark: XXH3-64 against the ingest digest, one second route, then "Lossless check failed"; what it
   proves and where it stops; the view labelled AV1 view and claiming nothing (MQSA 88 FR 15126 quoted verbatim).
2. Quality beside the lossy pictures: R PSNR 46.1 dB, SSIM 0.990, e_N/sigma 2.67; V Q 8 PSNR 52.05 all-sample,
   47.43 in-window; V's SSIM at Q 8 not in the docs, said so.
3. Corrected, not copied: the 11-22 medians (1.84, 3.75 s) beside phone-decode-route's 1.74, 3.68 s; R's whole-slice
   check is on claude/fit-switch, not in the release; FIT-SWITCH's PR not open.
4. Checks: check_links 0 unresolved, comment budget, personal paths; gate not run (docs only; WASM prerequisites absent
   here, as DESIGN-PAGES-MAP found). Nothing measured.
5. Fixtures and limits (the page's §4): three timed DBT volumes, largest dbts_b1 107 MB; one premium phone, one home
   Wi-Fi link; a 4-core GPU-less container for desktops; relays, no radio, no 5G, no Safari, no lossless breast US.

*For the owner:* the page answers three things a reader will ask about what reaches the screen. Which form of a
series comes first depends on the link and the slice size: on a slow link the small AV1 view wins; on a fast link a
phone waits for its own decoder, so the exact series, or for large slices the resolution preview, gets everything on
screen sooner. Bigger series do not move those lines, they only decide whether the whole series can arrive in time,
which is why large series need the window. Finally, the Lossless mark is earned by a bit-for-bit check of each exact
slice, and the AV1 view promises nothing, by name. No owner decision needed.
