state: done
started: 2026-12-31 18:12 UTC
heartbeat: 2026-12-31 18:48 UTC
by: 34NCNWmm
outputs: claude/link-data-audit eb56ede9d5, draft PR 1106 into claude/release-v0; ledger docs/queue/LINK-DATA-AUDIT/page.md 33d80f4e69

## Resume

2026-12-31 18:31 UTC: 18:31 PR 1106 draft into claude/release-v0 (eb56ede9d5); page final on the ledger (33d80f4e69), no fix row (why in page §5). CI gate running on the PR; local gate stops at prerequisites (WASM client not built here). Next: read CI, then ledger.py done.
2026-12-31 18:25 UTC: 18:25 page on the ledger (1ada7f9c97); link-conditions.md, transport design.md and line doc corrected on claude/link-data-audit e111ea0bf1, pushed. Next: gate --quick --brief, draft PR into claude/release-v0, fix rows LINK-DATA-SLOW-TAIL + review in docs/queue-list-2026-12-30.md, done.
2026-12-31 18:22 UTC: 18:22 raw rows on the ledger (docs/queue/LINK-DATA-AUDIT/: joint, wneeded, cond, reruns, fetched hashes). Sources read: Ookla methodology (2025-10-15) and tiles README, M-Lab blog 2019, MacMillan et al. SIGMETRICS 2023, Ray et al. 2026; Ofcom 2026 403; M-Lab stats API has no 2025/2026. Next: page.md on the ledger, link-conditions.md corrected on claude/link-data-audit, fix rows.
2026-12-31 18:17 UTC: 18:25 pins fetched to scratch (parquets, M-Lab JSON, FCC, 5 papers OK; walelgne, commag-ho, gimenez-ho PDFs differ from SHA256SUMS; sui2016 403); ookla_tiles.py and mlab_stats.py rerun: every page figure reproduces. Next: sources' warnings, joint and per-test checks on the tiles, LatAm/Spain boxes, newer sources; branch claude/link-data-audit from claude/release-v0 not yet pushed.
2026-12-31 18:12 UTC: claimed. Next: the brief.

## Result

Done. The link figures are reliable copies of their sources: the pins hash as pinned (three PDFs re-served with other bytes, their quotes re-found) and both summaries rerun give every figure. Ookla's 2026 Q3 tiles are the newest; M-Lab's are Q1 2024 and nothing newer is served.
Valid for one reader on one far connection: the medians, at ~0.8–1.0x (one flow, MacMillan et al. 2023, lab and 126 US homes); not the tails or pairings.
Corrected: tile means hide the slow tail (per test the cellular p10 is 4.4–18 Mbit/s, 30 % vs 11 % of tests under 20; M, single-test tiles); a p90 rate and a p90 RTT are not one link (fastest tenth: idle 20 ms median, 38 p90; slowest tenth 36 / 85 ms, 1.8 s loaded; M).
W (send window), per tile: p90 needs 2.0 MiB cellular, 2.1 Wi-Fi to a near server, not 3.1; 4 MiB covers 96–99 % of tests with the server ≤ 20 ms beyond the near one, 81–91 % at +50 ms, 55–79 % at +100 ms (world). The server's distance decides W; the 4 MiB proposal holds for a server in the reader's region. Proposed lines for the spec's W table are in page.md §5.
Spain and Latin America added as boxes (Mexico/Central America/Caribbean cellular median 52 Mbit/s).
Lab links: r40/r150 at 20 Mbit/s are the per-test p25, not the slow tail; c725 and the 218 Mbit/s link hold. No fix row: the choices the slow tail could move already rest on theory with a 5 Mbit/s column.
Fixtures: Ookla open tiles 2026 Q3 (phone apps, GPS, means per ~610 m tile, many connections, near server), M-Lab NDT stats 2024-01-01..03-26; nothing timed on any rig or device.
Gate: local gate stops at its prerequisites (WASM client not built in this container); CI green on PR 1106 at eb56ede9d5 (gate, parts, deploy).
Owner: whether a reader's server is in their region, which is what sizes W.
