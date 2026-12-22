state: done
started: 2026-12-22 15:01 UTC
heartbeat: 2026-12-22 15:08 UTC
by: o3gQApTL
outputs: claude/emulator-data-off, f16f7a738, PR 626

## Resume

2026-12-22 15:06 UTC: f16f7a738: B1 and m1-m4 pushed; next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/EMULATOR-DATA-OFF-FIX/gate.log), PR 626 body, done
2026-12-22 15:05 UTC: 3e371c866 dials subcommand + tests + dials.jsonl pushed; next: B1 corrections on switch-event-order.md, then m1/m2/m4 on emulator-network-switch.md, line doc, gate
2026-12-22 15:01 UTC: claimed; branch claude/emulator-data-off at 5630adad8; next: recount script for return dials in emulator_networks.py, then page corrections B1, m1-m4
2026-12-22 15:01 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22: `claude/emulator-data-off` at `f16f7a738`, PR 626 (draft, into `claude/emulator-pilot`) updated. No run, and no counted row changed.
B1: `switch-event-order.md` is corrected in place, with a dated note. The results table, Answer (2) and §For the owner no longer say "20 of 20 on the `change` naming `wifi`" or "wait for the notice that names Wi-Fi". (2) stays not shown, 17 of 20. Recounted by the new `emulator_networks.py dials` (rows in `dials.jsonl`): 24 return dials (measured, order only), every one directly after a `change` naming `cellular` and none after one naming `wifi`. The 3 misses (rounds 1, 6, 15) are among the 4 earliest first dials; round 5's left over Wi-Fi. Every later dial left over Wi-Fi. A Chromium source quote at `c3980b7950b4` (theory) sits beside Answer (2): the network service passes `kInvalidNetworkHandle`, and the socket is made at the dial.
m1, m2 and m4 are on `emulator-network-switch.md`'s data-off section:
- m1: the order holds in 10 of 10 with the clocks unpaired and in 8 of 10 paired by `clocks.txt`. In rounds 5 and 6 the paired re-dial falls 0.13 s and 0.15 s after the first absent reading.
- m2: in rounds 3, 4 and 7 the first dial failed. The times are measured from the switch command.
- m4: one `built` return was `kept` in the event-order run, so 29 of 30 `built` returns `died` across the two runs.
m3: two tests added, plus one for `dials`. Each of 9 mutants fails a test.
Fixtures: one CI runner, `android-36` x86_64, Chromium 162 snapshot, the emulator's NAT. Behaviour only; no time is a phone's.
Gate: it stops at the WASM prerequisite (no wasm-pack in the container; log in `docs/queue/EMULATOR-DATA-OFF-FIX/gate.log`). The lab tests and the comment budget pass. The link check shows 3 unresolved links, the same 3 as before this change.
For the owner: the emulator re-check still stands. What changed is the claim that reconnecting early on Wi-Fi's return works if the page waits for a notice that says "Wi-Fi". The data show every reconnect was started on a notice that still said "cellular", and the three that went over mobile data were simply the earliest ones. So no rule for when to start "connect first, then let go" is shown yet.
Owner decision: whether to queue a pre-registered run of a trigger for "connect first" (a new question).
