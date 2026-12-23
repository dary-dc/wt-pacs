state: done
started: 2026-12-23 02:34 UTC
heartbeat: 2026-12-23 02:55 UTC
by: K6syFhzU
outputs: claude/first-visit-h3-viewer, d0f8aa8bb, PR 704 (draft, into claude/first-visit-h3-fair)

## Resume

2026-12-23 02:53 UTC: results, verdict, design and line doc pushed; next: gate (--quick --no-browser), the line-doc size check merged onto claude/release-v0 in a scratch tree, draft PR into claude/first-visit-h3-fair, done
2026-12-23 02:45 UTC: counted run at 45/84 visits (protocol d83294345); next: rows, report and tallies into docs/transport/evidence/first-visit-round-trips/, results and verdict, crossorigin check round, line doc
2026-12-23 02:41 UTC: protocol pushed at d83294345 before counting; counted run started (7 rounds, 4 arms, 40/80/160) writing lab/page-open/rows/first-visit-viewer-2026-12-23.json; on resume, if the rows file is absent, rerun the command in the evidence file's viewer section
2026-12-23 02:38 UTC: 565283ea7 pushed (VIEWER=1 plane, crossorigin fix); next: bring-up one round, then the protocol section in first-visit-round-trips.md pushed, then 7 rounds; nginx rootfs from registry by digest into /tmp/ngx-img/rootfs (see the fair re-run's Needs line)
2026-12-23 02:34 UTC: claimed. Next: the brief.

## Result

Measured on the product viewer, the fair re-run's TUN plane (20 Mbit, 300-packet queue, CUBIC, release nginx 1.29.8), protocol pushed at d83294345 before counting; 84 visits, 1 VOID; one 4-core container; a 12-frame synthetic HTJ2K series; the queue dropped packets in every visit at 80 and 160 ms.
HTTP/3 with the HTTPS record, reader's page (no lab parameter): page -0.99, config -1.01 round trips, won 7/7 at 40/80/160 ms; frame 0 -1.16 by slope (12, 60, 140 ms) but won 5/7 at 160 ms.
Verdict by the pre-registered rule: narrowed to the page and the config; the held diff stands as the fair re-run took it; the half round trip the downloader without its WASM preload lost is not the viewer's.
Found: the viewer's lab hook puts 3 round trips before the config (3.03 / 3.06); cold-open cells now use the reader arms, so no fix row. The downloader's (and cell.html's) config preload now asks with crossorigin: one request, two in the mutant.
Nothing else to act on: the queue's drops are the plane's link, alike in both arms; the missing decoder vendor and WASM client are this container's build products.
Gate: stops at its prerequisites here (WASM client, decoder vendor; no wasm toolchain, no docker daemon); CI's gate does not run on this base. Comment budget passes; line-doc size passes on a scratch merge onto claude/release-v0 (release.md over already there).
For the owner: turning on HTTP/3 for the page with its DNS record makes the real viewer's page and its connection settings arrive one network round trip sooner on every paired visit. The first picture is about one round trip sooner on average as well, but at the slowest link tried it lost 2 of 7 paired visits while the simulated link was dropping packets, so by the rule set before the run that part is not proven. The earlier guess of half a round trip came from the test page, not the viewer.
