state: started
started: 2026-12-26 14:53 UTC
heartbeat: 2026-12-26 15:25 UTC
by: ZXK5K9nV
outputs: claude/reconnect-move-by-case, 3a9a7d381, PR 968

## Resume

2026-12-26 15:25 UTC: run 51965157404 read: emulator C1 holds (stale ACK 5.0 s sample, smoothed ~650 ms, paced), namespaces new address ties; nat job rerun at f15642c24 (its nft rule failed before any try). Next: download the nat rerun, commit rows under docs/native/evidence/move-after-an-outage/, §3 results, correct reconnect-after-a-loss.md §9, fix row
2026-12-26 15:03 UTC: run 51965157404 (move-after-an-outage.yml at c881a026f) in progress, jobs emulator + namespaces new/nat; next: gh run download 51965157404, read traces around 'migration initiated', write §3 results in move-after-an-outage.md, correct reconnect-after-a-loss.md §9 in place, fix row if C1 holds
2026-12-26 15:00 UTC: theory pushed at 3a9a7d381 (docs/native/evidence/move-after-an-outage.md §1-2, C1 the stale ACK's RTT sample kept by from_previous predicted); next: workflow move-after-an-outage.yml (emulator both trace + namespaces both, plain and masqueraded), by_case.py --arms/--cycles, emulated.py cell both + --nat + --trace
2026-12-26 14:53 UTC: claimed. Next: the brief.

## Result
