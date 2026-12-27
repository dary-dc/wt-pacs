state: done
started: 2026-12-27 01:07 UTC
heartbeat: 2026-12-27 01:15 UTC
by: yieaZrsn
outputs: claude/cubic-on-a-deep-queue a5ae4a590, PR 1019

## Resume

2026-12-27 01:15 UTC: 2026-12-27 02:05 UTC: page, model (.py/.out), design.md line pushed a5ae4a590 on claude/cubic-on-a-deep-queue; next: merged-tree line-doc size check, gate, PR 1019 body, done
2026-12-27 01:10 UTC: 2026-12-27 01:25 UTC: read findings, page, quinn 0.11.19 cubic.rs; next: probe round model docs/transport/cubic-on-a-deep-queue.py on claude/cubic-on-a-deep-queue (60fde01df), then page §1/§5/§6, design.md line, line doc, PR 1019
2026-12-27 01:07 UTC: claimed. Next: the brief.

## Result

Done, theory only: `docs/transport/cubic-on-a-deep-queue.md` corrected in place on `claude/cubic-on-a-deep-queue` a5ae4a590, with a round model beside it (`cubic-on-a-deep-queue.py`, `.out`); design.md's §Open line corrected; PR 1019 (draft, into `claude/release-gather-13`) body updated.
B1: no smoothed-RTT test can tell our queue from a neighbour's (Little's law, theory). The let-go is now a drain round (BBR's ProbeRTT, to one estimated BDP): every 2 s, or at once past 3 × least; least sample ≤ 1.25 × least holds; a fail resets the rate filter and reads once more; a second fail lets go for the session.
Its steady state against its threshold (derived): the read round's RTT is m · r̂/r, under 1.25 m while the filter reads < 25 % over the link; the alarm sits above the cap's own 2.0–2.2 m.
Model (one flow, fluid, rate noise ±0–10 %, jitter 0–8 ms, both assumed; base RTT constant but where stepped): no let-go on the reader's own queue on any of §1's four links over 30 s; own queue 23–28 ms (median), 47–54 (slow tail), 7–11 (Wi-Fi), 17–21 (wired), so 914 → 215 and 1 710 → 1 037 ms hold over a whole fill; fill cost 0.0–0.4 %, under K1's ×1.02 tie (measured); rate halving: no let-go; base ×3: let-go 0.36 s after; a Cubic neighbour: let-go 1.0–3.0 s, share 45–49 % against 50 %.
M1: said so (read): quinn's Cubic `t` runs while capped, so after a let-go it regrows ~a doubling a round, as it does today after any quiet read; resetting `t` on the public trait costs a ×0.7 cut or a slow start, not taken.
m1 ×10 case ≈ 231 ms (not 250); m2 buffer's scope stated (the source gives time); m3 IPv4-only rebinding, pacer's 1.25 stated; m4 IMC quotes still not rechecked (both copies refused 2026-12-27), said on the page; m5 per-link cells for §2–§4 added.
Predictions: 1 now logs let-go and its refutation is read by that log; 3 is "back to the link within 2.5 s". The candidate stands, so CUBIC-QUEUE-CAP-PROTOCOL is not retired.
Gate: stops at prerequisites (no `wasm-pack`, not installed by rule); comment budget ok; line docs within 12 288 B on the merged tree (transport.md unchanged, 12 285 B); CI did not run.
For the owner: the first version's safety rule would have switched the limit off on the phone's own line within a few seconds, because the limit keeps the delay at exactly the level the rule read as "not ours". The corrected rule briefly sends only what the link carries and watches whether the delay drops: if it does, the line was ours and the limit stays; if not, twice, the server goes back to today. On a simple model it keeps the 0.9 s → 0.2 s saving for the whole load, costs the load under half a percent, and steps aside within 0.4–3 s when the delay is someone else's. Nothing is run yet; the lab trial decides.
