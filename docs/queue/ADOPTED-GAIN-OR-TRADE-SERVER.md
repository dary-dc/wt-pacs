state: done
started: 2026-12-25 17:26 UTC
heartbeat: 2026-12-25 17:33 UTC
by: MewBDEiZ
outputs: claude/work-ledger 2dcbe1a672, docs/queue/ADOPTED-GAIN-OR-TRADE-SERVER/page.md; no PR

## Resume

2026-12-25 17:31 UTC: evidence read (stream-shape.md §Adopted/§levers, transport/design.md T1 and sent-bytes item, WIRE.md admission, admission.md §2026-12-16, deploy/README CPU and keep-alive); writing page.md in /tmp/wt-ledger; next: append ADMISSION fix row + review, push, done
2026-12-25 17:27 UTC: claimed; listing server/transport/deploy behaviour commits on claude/release-v0 since 12-01 (git log --no-merges --since=2026-12-01 origin/claude/release-v0 -- server/src deploy docs/defaults.md); next: classify, write docs/queue/ADOPTED-GAIN-OR-TRADE-SERVER/page.md on claude/work-ledger
2026-12-25 17:26 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25. `docs/queue/ADOPTED-GAIN-OR-TRADE-SERVER/page.md` (ledger 2dcbe1a672): server, transport, wire and deploy behaviour merged into `claude/release-v0` since 12-01, read at 9c7399ff8; read only, nothing run, no product code changed.
Trades (2): T1 `bbr` as default (12-11): its rule counted time only and compared two changes at once; later rows measure ~2x the bytes needed at 150 ms, far jumps x2 in 56 of 80 sessions on a congested link, and `cubic-restart` faster in 9 of 10 pairs on the phone's Wi-Fi; blink and jitter never re-measured. T2 16 sessions an address: a guess that refuses the 17th reader behind one NAT, met in CI on 12-16.
Not shown (2): N1 ranked streams' numbers predate the 12-25 ask-behind-headers fix; N2 `SERVER_CPUS` 2, no load run (kept: the owner's ask).
About 35 other changes: gain or bounded, each with its evidence; the frame weighed (ranked streams, safety bounds, random loss).
Appended: ADMISSION-PER-ADDRESS-WHEN-CROWDED and its review (the per-address bound only past half the bound in all). T1's settling run is already pre-registered (Sitting C, PHONE-CONTROLLER-CELL); no row added.
Fixtures and limits: each cited document's own (dbts_b1-q8-g8 with dbts_b1, the rig's relay, one 4-vCPU container, n = 5, one phone sitting); commits named as refactors not opened. No line doc changed: the output is on this branch only, and no row pushes to the release.
Owner decision: T1, go back to `cubic-restart` with ranked streams kept until Sitting C says otherwise (recommended), or keep `bbr` until then.
