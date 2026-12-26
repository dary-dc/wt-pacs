state: done
started: 2026-12-26 14:53 UTC
heartbeat: 2026-12-26 15:34 UTC
by: ZXK5K9nV
outputs: claude/reconnect-move-by-case, ee26d475a, PR 968

## Resume

2026-12-26 15:25 UTC: run 51965157404 read: emulator C1 holds (stale ACK 5.0 s sample, smoothed ~650 ms, paced), namespaces new address ties; nat job rerun at f15642c24 (its nft rule failed before any try). Next: download the nat rerun, commit rows under docs/native/evidence/move-after-an-outage/, §3 results, correct reconnect-after-a-loss.md §9, fix row
2026-12-26 15:03 UTC: run 51965157404 (move-after-an-outage.yml at c881a026f) in progress, jobs emulator + namespaces new/nat; next: gh run download 51965157404, read traces around 'migration initiated', write §3 results in move-after-an-outage.md, correct reconnect-after-a-loss.md §9 in place, fix row if C1 holds
2026-12-26 15:00 UTC: theory pushed at 3a9a7d381 (docs/native/evidence/move-after-an-outage.md §1-2, C1 the stale ACK's RTT sample kept by from_previous predicted); next: workflow move-after-an-outage.yml (emulator both trace + namespaces both, plain and masqueraded), by_case.py --arms/--cycles, emulated.py cell both + --nat + --trace
2026-12-26 14:53 UTC: claimed. Next: the brief.

## Result

Done. `docs/native/evidence/move-after-an-outage.md` on `claude/reconnect-move-by-case` (PR 968 updated): theory from quinn-proto 0.11.19 pushed at `3a9a7d381` before any run; run 51965157404 at `c881a026f` (emulator `both` fill traced, 6 rounds; namespaces with a new address, 8 rounds) and 51967928596 at `f15642c24` (masquerading router, 8 rounds; the first try of it failed at its nft rule before any try). No try void or failed.
(1) Cause, measured: C1. On the emulator the client's first packet after the outage acks a packet sent before the cut (6 of 6), a 5.0 s RTT sample (the reported 5 s ACK delay capped at 25 ms per RFC 9002 §5.3); smoothed RTT 8–35 ms -> 631–655 ms; one address, a new port, so `from_previous` keeps it and the pacer sends 73–534 kB in 0.5 s against the link's 1.25 MB. Move − reconnect +0.50 s median, 6 of 6 longer (§9: +0.42). PTO backoff, validation, window, late loss and the client refuted by the trace.
(2) Every move result of §6 and §9 was on the kept branch (one NAT). With a new address (`PathData::new`) the move tied, −0.010 s median, 8 of 8 within 0.1 s. Masqueraded, no stale sample came (the namespaces' cut keeps the link up, so the last ACK leaves): tie, −0.015 s; the prediction that it would wait is refuted as written.
Decides: not a property of moving; quinn's estimator after an outage on a kept path, mendable. §9's theory and recommendation corrected in place (the move's case now rests on its gain alone); design.md's line; native line.
Fix row and review appended: STALE-ACK-RTT-FIX, STALE-ACK-RTT-FIX-REVIEW (queue-measure-2026-12-22.md).
Gate: not run here (the container lacks the WASM build at the prerequisites step, docs/queue/MOVE-AFTER-BOTH-DOWN-CAUSE/gate.log); CI on PR 968 is the check. Line doc at 12 288 bytes on the merged tree.
Fixtures: GitHub ubuntu-24.04 runners; Android 16 emulator, 20 Mbit/s, 607 kB frames; namespaces netem 20/40 ms, 50 Mbit/s, 72–88 kB frames. No phone time.
For the owner: the half second the moving variant lost after both networks dropped was our test rig and the network library, not moving; on a phone, mobile data has another address and the two tie. A library fix is queued because a connection that survives a short outage on one network could still crawl for half a second.
