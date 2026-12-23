state: done
started: 2026-12-23 02:03 UTC
heartbeat: 2026-12-23 02:21 UTC
by: 95hZRGnu
outputs: claude/first-visit-h3-fair, c061fe6f8, PR 700

## Resume

2026-12-23 02:18 UTC: counted run done, rows pushed 2bbbd8b48; next: results + verdict section, design/ARCHITECTURE/line doc, PR
2026-12-23 02:13 UTC: counted run started ~02:55 UTC after protocol 9eb0a2e65 (84 visits, ~20 min); if lost, rerun the command in first-visit-round-trips.md §Re-run from scratch; next: results, verdict, design/ARCHITECTURE lines, line doc, PR into claude/first-visit-round-trips
2026-12-23 02:11 UTC: rig ea9e2faf7, protocol pushed 2ea890107 and 9eb0a2e65 before counting; next: the counted run (command in first-visit-round-trips.md §Re-run), rows to lab/page-open/rows/first-visit-tun-2026-12-23.json
2026-12-23 02:06 UTC: nginx image unpacked from the registry by digest (amd64 3bcf852a, nginx 1.29.8); iproute2 installed for --tun; next: TUN=1 in lab/page-open/run.mjs (servers per visit in the relay's server namespace), smoke run, then the pre-registered section in first-visit-round-trips.md pushed before counting
2026-12-23 02:03 UTC: branch claude/first-visit-h3-fair from claude/first-visit-round-trips faf356631; next: read lab/page-open/run.mjs and link_impair --tun, add a TUN plane to the rig
2026-12-23 02:03 UTC: claimed. Next: the brief.

## Result

Done. `claude/first-visit-h3-fair` at c061fe6f8, draft PR 700 into `claude/first-visit-round-trips`.
Rig: `run.mjs` TUN=1 (ea9e2faf7): browser, the release image's nginx 1.29.8 (TCP on CUBIC via tcp_cc.c for musl) and the server on `link_impair.py --tun`, 20 Mbit, 300-packet queue; protocol pushed 9eb0a2e65 before counting.
Measured (84 visits, 1 VOID, no queue or rig drop; 40/80/160 ms, 7 rounds, Williams order; downloader page, one 4-core container):
h3-record against today: page −1.01, config −1.06, session −1.08 round trips, won every paired round at every delay.
Without the decoder WASM preload (the product viewer's shape): config −0.51, session −0.54; won 5/7 at 40 ms (prediction 3 refuted there).
The preload itself costs 2.0 round trips of session on HTTP/2, 1.5 on HTTP/3; the viewer preloads no WASM, so the reader pays none of it.
The loopback rig's "HTTP/3 gives back two by the config" was the rig's flattery of HTTP/2; corrected in place in the evidence page.
Found: the downloader's config preload lacks crossorigin, so fetch() asks again a round trip later (lab page only, every arm alike).
Appended FIRST-VISIT-H3-VIEWER (+ review): the viewer's own cold open on both arms, and that lab-page fix.
Not run here: scripts/gate.sh stops at its prerequisite (client/transport/wasm/pkg needs wasm-pack; not installed by rule); comment budget and line-doc size pass; line doc transport trimmed to 12 288 B.
Limits: userspace relay, no loss but the queue's, stand-in resolver, downloader page not the viewer, browser TCP on BBR, CSP dropped.
For the owner: take deploy-h3-held.diff (HTTP/3 + HTTPS record); the reader's gain is ½ to 1 round trip until the viewer row says which.
