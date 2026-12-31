state: done
started: 2026-12-31 20:23 UTC
heartbeat: 2026-12-31 21:05 UTC
by: XdTAekhr
outputs: claude/link-data-audit, 999c6df38, PR 1106

## Resume

2026-12-31 20:59 UTC: all pushed: page b56cc74d3 on the ledger, branch 999c6df38, PR 1106 body updated; CI gate (lab), parts, deploy green, gate (product) running. Next: read gate (product), then ledger.py done
2026-12-31 20:47 UTC: page.md pushed on the ledger (b56cc74d3); branch at 648b35056b: §By where the server is, design.md line, line doc. Next: gate (--quick --brief), PR 1106 body, done
2026-12-31 20:42 UTC: a02e3c88c on claude/link-data-audit: out-options.txt (fixed W 4/6/8 MiB vs W from the handshake RTT at 200/400 Mbit/s). Next: papers on cloud RTT (surrounded.pdf), uplink arithmetic, page.md on the ledger, §By where the server is in docs/transport/link-conditions.md, design.md line
2026-12-31 20:39 UTC: dc88d2167 on claude/link-data-audit: lab/link-conditions restored with atlas_rtt.py (mesh+probe RTTs 2026-12-30), by_place.py (Ookla tiles by Natural Earth borders, W per place), out-*.txt. Next: cloud regions list from providers' pages, uplink, options (4), links (5), page.md on the ledger, doc section
2026-12-31 20:25 UTC: started: data fetched to scratch (Ookla 2026 Q3 tiles, hashes match; M-Lab 2024 for 15 countries; Natural Earth borders). Next: country_tiles.py by borders, RIPE Atlas anchor-mesh RTTs, cloud region list; outputs to lab/link-conditions/ on claude/link-data-audit
2026-12-31 20:23 UTC: claimed. Next: the brief.

## Result

Done 2026-12-31, research and arithmetic only: `docs/queue/LINKS-BY-WHERE-THE-SERVER-IS/page.md`; `lab/link-conditions/` (by_place.py, atlas_rtt.py, outputs, per-pair rows) and §By where the server is in `docs/transport/link-conditions.md` on `claude/link-data-audit` at `999c6df38`, PR 1106 (CI green: gate, parts, deploy).
Paths beyond the reader's near server (M, RIPE Atlas mesh, 2026-12-30), from Uruguay: Buenos Aires 11 ms, São Paulo 27, Santiago 45, Ashburn 133, Frankfurt 167. No provider lists a region in UY, AR, PY or BO (their pages, read 12-31); São Paulo is the nearest for all four.
Readers by borders (M, Ookla 2026 Q3 tile means): Uruguay's fixed uplink is narrow (p50 45 Mbit/s against 130–192 in its neighbours); business-line rates and loss under load not known.
W (derived): 6 MiB fills ≥ 89 % of tests, cellular and fixed, in every Mercosur member for a server anywhere measured in South America; 4 MiB falls to 71 % (server in Santiago). Another continent needs 8–10 MiB for 90 %; 6 MiB caps it at 230–301 Mbit/s.
Rules compared: one fixed W fits the region; per-deployment gains only abroad; a W from the handshake's RTT keeps coverage flat with distance, the one to try if a far region becomes a target.
Links proposed: r40, c725 kept; c55 new; f230 in place of f20; f140 new; r150 last. The lab host's ceiling at 230 Mbit/s is owed before f230/f140 run (the next trial's protocol step; no row appended).
No fix row: the finding is a proposed line for LIST-DESIGN §W (the page is the list's session's to edit); nothing in docs/app, docs/native or docs/client rests on the 4 MiB proposal (grepped).
Limits: tile means, not tests; datacenter anchors stand in for cloud regions; Paraguay's paths from ordinary probes, access included; no phone, no loss.
Owner: W of 6 MiB, fixed, in place of the proposed 4 MiB, and the six links above for judging the design — yours to accept.
