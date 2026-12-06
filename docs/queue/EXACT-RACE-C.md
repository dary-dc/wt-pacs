state: started
started: 2026-12-06 01:21 UTC
heartbeat: 2026-12-06 01:24 UTC
by: oPKmTCPh
outputs: claude/exact-race (from claude/exact-levers), lab only; this file
## Resume

Plan (01:40): C in the lab, the product untouched. Server end: `lab/exact-race/` a Rust relay (lab workspace) that a browser dials once;
it holds one WebTransport session toward the browser with the product's transport tuning, dials the two product servers of
`scripts/demo-pair.sh` on loopback, and maps each client control stream (its first byte names the series: 0 view, 1 exact) to the
matching backend session; every backend media stream is relayed on a browser uni stream that starts with the series byte, the exact
one at a quinn priority above the view's (`--exact-rank`, 0 = unranked). Client end: `lab/exact-race/one-session.ts`, bundled, put in
place of the TS session module by the runner (Playwright route), owner (the view downloader, owns the WebTransport) and guest (the
exact downloader, relayed over a BroadcastChannel). Runner: C arms in `lab/exact-levers/run.mjs`. Floors for C committed before rows.
