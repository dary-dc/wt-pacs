state: done
started: 2026-12-23 13:22 UTC
heartbeat: 2026-12-23 13:26 UTC
by: oKF3Fz21
outputs: claude/deploy-from-zero, c2f1663b8, PR 740 (draft, updated)

## Resume

2026-12-23 13:25 UTC: 13:25 B1,B2,M1-M3,m1-m7 pushed 24f0b981d on claude/deploy-from-zero; next: docs/lines/release.md entry, check_links, line-doc size on merged tree, PR 740 body
2026-12-23 13:24 UTC: 13:24 B1, M3, m1, m2, m5, m7 pushed 73fc69148 on claude/deploy-from-zero; next: B2 (B with nginx), M1, M2, m3, m4, m6, recommendation, line doc
2026-12-23 13:22 UTC: claimed 13:24; reading findings and page at fcdca3a34; next: re-read wtransport 0.7.2 lines, then edit docs/design/deploy-from-zero.md B1,B2,M1-M3,m1-m7
2026-12-23 13:22 UTC: claimed. Next: the brief.

## Result

Every finding of the blind review fixed on `claude/deploy-from-zero` at `c2f1663b8` (PR 740 updated, still a draft, not merged). Documents only; nothing built or run.
B1: `wtransport` 0.7.2 (crates.io, checksum matching `scripts/patch_crate.sh`) re-read here at the findings' lines: session.rs:225-231, driver/mod.rs:608-614, endpoint.rs:621-633, and the driver's stream loop at 330-358. A `GET` is reset inside the driver. A now has three routes for the page, each with its cost and the gains it keeps: a second patch to the crate, replacing it with `h3`/`h3-webtransport`, or the page on TCP only. The recommendation says the reading is done and the patch's spike is what remains.
B2: B beside today's nginx now has its own pieces, a row in the table, and a place in the recommendation weighed against D. The musl build is labelled as the advocate's report, not rerun. B's H13 restarter is native (theory).
M1-M3: D is about 795-810 lines, plus its added steps (UDP 443 rule, HTTPS record, an HTTP/3 check owed). C's set-aside reason is now its real costs. A's HTTP work is resized, and the reload is credited to every option.
m1-m7: 858 lines in 18 files, 12 steps with 11 by hand, the profile not counted as upkeep, README headings and ledger names counted by their pattern, `server-start.sh` writes the transport file, a step count per option, and the equivalence check re-pointed.
Checked: `scripts/check_links.py` on the tree merged onto `claude/release-v0` has the same 3 unresolved links as the base, none from this page. `docs/lines/release.md` is 12 131 bytes there, within 12 288.
For the owner, in plain words: the server's WebTransport library turns away ordinary web page requests, so "one program serves everything" needs a small change to that library first. Meanwhile two cheaper paths are laid side by side: today's two containers trimmed, or the same two programs run as plain services without Docker. Both give the measured faster first visit.
