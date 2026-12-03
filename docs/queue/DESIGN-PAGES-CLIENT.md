state: done
started: 2026-12-02 07:46 UTC
heartbeat: 2026-12-02 07:50 UTC
by: N7nUAxKu
outputs: claude/design-pages d1a059839 (docs/design/client.md; docs/lines/release.md), after edbeec599 (claude/eval-release d15ef333c merged in, one conflict in docs/lines/release.md resolved as the union); docs only, no PR (the last of -DELIVERY, -CLIENT, -WIRE opens it)

## Resume

Done. Next: DESIGN-PAGES-WIRE pushes wire.md to claude/design-pages and, as the last of the three, opens one draft PR
into claude/eval-release; DESIGN-PAGES-REVIEW then reviews it with PR 465. The page's Mermaid diagrams were not
rendered (a render in headless Chromium was refused by this session's permissions): the review renders them. When
PR 466 (one view) or window v0 lands, client.md §2's "still defaults to ?view=page" and §3's state change.

## Result

1. docs/design/client.md, four decisions one screen each, a Mermaid diagram and a reader's question each:
   (1) View, the app's one entry: show(i), exact(), setDisplay(d), play(fps); everything below may change unseen.
   (2) The view worker, decided 12-02 by round 2 (measured, dbts_b1-q8-g8, 32 ABBA pairs a device): busy-page cine
   worker - page -6.0 [-9.0,-6.0] frames of 100 on the phone, -5.5 [-6.0,-4.0] on the laptop; fill, frame change,
   exact slice tied; the cell-M memory read and PR 466's x1.26 SwiftShader fill finding stated as open.
   (3) The window: 256 MiB, 16 of dbts_b1's 50 view slices (derived); v0 from ask-model §12 (theory): one rule, the
   fill its case, G*T with T = 10 s assumed, the jump cost +0.33 s CLEAN to +4.9 s at 6 Mbit/s, a predicted refusal;
   PR 453's 34 against 58 slices, 0.7 against 11.4 s waited (measured, stand-in).
   (4) The cache, merged (PR 458): coded 0.46 against decoded 17.0 MB (37x); phone cell S coded 9.9 MB/s kept up,
   decoded 127 MB/s 40 behind (measured, n 6); no cloud cell differs from the A/A; +257 -998 lines.
2. Checks: check_links 0 unresolved; no code changed; gate not run (docs only); diagrams not rendered (above).
3. Fixtures and limits (the page's §5): three timed DBT volumes, largest dbts_b1 107 MB; one phone and one laptop on
   one home Wi-Fi link; a 4-core GPU-less container with 200 small HTJ2K slices over loopback; the stand-in on an
   emulated LTE relay; window v0 theory only; no Safari, Firefox timing, radio, large series or breast US clip.

*For the owner:* this page explains the browser side in four steps. Your application talks to one small object,
View, so everything underneath can change without touching it. The view runs in its own worker because, with the
page kept busy, the old page view dropped about six cine frames in a hundred and the worker none, on the phone and
the laptop alike. The viewer can only keep about 256 MiB of decoded slices, so it works in a window ahead of the
reader; the new window design makes the full download simply the case where the window reaches the series' end, but
its own prediction is that a far jump during the download gets slower, so it is expected to stay a switch for next
week. Finally, every slice that arrives is kept compressed on the device, so nothing is sent twice. One owner
question stands, from the window's design (recommended yes): keep a slice downloaded ahead before its first decode,
checked at that decode.
