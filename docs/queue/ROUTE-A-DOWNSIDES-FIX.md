state: done
started: 2026-12-27 18:57 UTC
heartbeat: 2026-12-27 19:00 UTC
by: Ue8uLmZY
outputs: claude/route-a-downsides, 2ae664969, PR 1072

## Resume

2026-12-27 18:59 UTC: 7f472897c9: B1, m1-m3, S25-S27 in. Next: the older figures (README:54, decision.md:274, ways-into-an-app.md:777, client memory-window-by-device), then link check and line-doc size on the merge onto claude/app-docs-gather, PR 1072 body.
2026-12-27 18:57 UTC: claimed. Next: the brief.

## Result

Done 12-27, on `claude/route-a-downsides` 2ae664969 (PR 1072 updated, draft into `claude/app-docs-gather`); text only, nothing run.
B1: §1's iOS limit corrected in place (said / refuted by / now). The cited `MemoryPressureHandler` thresholds run only under `ENABLE(PERIODIC_MEMORY_MONITOR)`, which only the Linux ports turn on. On an iPhone, WebKit's UI-process `MemoryFootprintMonitor` checks every 30 s and ends the web content process above 2 GB. Its comment gives jetsam as "1.5GB (soft), 2GB (hard)" (*read*, WebKit `283b9ea4d`). Which iOS release ships it: not read.
The new figure also reaches the README (§A and the memory-signals row), *RR* §5, `decision.md`, `ways-into-an-app.md` §mem and the owner paragraph, each marked corrected 2026-12-27.
Not corrected: `docs/client/evidence/raw/memory-window-by-device-sources.md`, a raw sources file that quotes `MemoryPressureHandler`'s thresholds but does not claim they kill on iOS.
m1: §4 names the loopback's own costs (*PK* §1's ports other apps can dial; Android's cleartext leave, manifest:7), with a table row 4′.
m2: the fifth private reason (iOS 18.2) added. m3: the line doc says PR 1072, and "from that run's kit" is restored.
Two new downsides, each quote checked verbatim today:
- Android's 16 KB pages, item 9 and row 9′ (S25, S26). Most lab builds pin NDK r27 and nothing sets `max-page-size`; `readelf -lW` on the built `.so` decides it.
- iOS's 15 % origin quota for an app's web view against Safari's 60 %, item 7 and row 7′ (S27).
Checked on a scratch merge onto `claude/app-docs-gather`: the link check shows the same 3 unresolved links as before, none from this change, and `docs/lines/app.md` is 12 277 bytes. Full gate not run; CI did not run.
For the owner: we had first read a WebKit memory limit that applies only on Linux, so we wrote that the iPhone has no known limit. WebKit's own code ends the page's process at 2 GB on an iPhone. Two smaller costs are added: Google Play refuses updates from February 2027 unless our library is built for 16 KB pages, and an iPhone app's web view gets a quarter of the disk room Safari gets.
