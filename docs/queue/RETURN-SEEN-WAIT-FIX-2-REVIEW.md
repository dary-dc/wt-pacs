state: done
started: 2026-12-22 22:37 UTC
heartbeat: 2026-12-22 22:42 UTC
by: DjYeXdYW
outputs: claude/work-ledger 4702d2474 findings; reviewed claude/return-seen-wait d9a2d3697, PR 663, not merged

## Resume

2026-12-22 22:37 UTC: 22:45 UTC: claimed; reviewing PR 663 at d9a2d3697 (diff 941e0aac1..). Next: push times vs rows' t, rank test recomputed, order checked, findings to docs/queue/RETURN-SEEN-WAIT-FIX-2-REVIEW/findings.md
2026-12-22 22:37 UTC: claimed. Next: the brief.

## Result

Done. Ready to merge: claude/return-seen-wait, d9a2d3697 (PR 663, draft, into claude/release-v0; not merged; release tip 524e57ed0 is its base, no conflict). No blocker; findings in `docs/queue/RETURN-SEEN-WAIT-FIX-2-REVIEW/findings.md`.
Blind review: m4 closed as marked (§6's 601 and 578 checked on its rows); nothing else in the page changed but §11, §12 and two marked "superseded" clauses; no code change since 941e0aac1, no revert made.
§11 and ranks.py pushed 21:49:45, the smoke 22:00:50, the first counted visit 22:00:55 (GitHub activity log against the rows' t); every round in lab/order.mjs's order.
Rank test recomputed independently (own U count, own permutation, normal approximation): RETURN P 0.642, p 0.017; JUMP p 0.94; noise as the page; ranks.py's summary reproduced byte for byte. The change's test redone with its mutant: fails without waitsForWant.
m1: JUMP's two modes are the link's overflow under bbr (far-jump-two-modes.md, PR 661), not undiagnosed; the same split runs through RETURN, and stratified by it F's gain holds or grows (clean sessions p 0.002), JUMP rises in neither (derived, post hoc). The page should point there; no fix row, as that cause has its own row and owner decision. m2: §11 said 32 against 64, the run kept 28 against 56 (voids, filter pre-registered in ranks.py). n1: PR body footer still there. n2: the effect is 75.5 ms on medians pooled (57 Hodges-Lehmann), not "about 80". n3: rows pushed at the run's end, not as they landed.
Gate: --quick stops at its prerequisites (WASM client not built here, nothing installed); client unit tests 45/45, comment budget ok, links: the base's three misses only.
Fixtures: as the page's §3 and §12: one series dbts_b1-q8-g8, one 20 Mbit/s 40 ms relay link, a 4-core cloud container, headless Chromium; no phone.
For the owner, plainly: the third run's result stands when checked from scratch. The change makes returning to a frame you already saw about 60 to 75 ms faster on this test rig without slowing the jump, and it may help more once the server stops flooding the link (the separate congestion-control decision). It is ready to merge into the release branch on your word.
