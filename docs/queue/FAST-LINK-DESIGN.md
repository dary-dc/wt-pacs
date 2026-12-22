state: started
started: 2026-12-22 14:30 UTC
heartbeat: 2026-12-22 14:39 UTC
by: vgNCJRix
outputs: claude/fast-link-design 0efbd7688

## Plan

Decides: which open transport claims a link above 100 Mbit/s would change, and the smallest run that settles them.
1. Collect the open transport claims and the numbers that bound them: `STREAM_RWND` and the send window in `server/`,
   Chrome's flow-control windows (source quoted), `rig-limits.md` §1 (Chrome's receive path), decode rates, fixture bytes.
2. Theory per arm x {100, 300, 1000} Mbit/s x {5, 40, 150} ms: the binding limit (min of link, window/RTT, controller
   ramp, receive path, decode) and the floor time for a fill, a jump and the gap. A small script computes the grid so it
   can be rerun; every input labelled sourced / measured / assumed.
3. If every arm ties above 100 Mbit/s, say so and propose no run. Otherwise the rig: arms, seeded interleaved order,
   checks that host and client are not the limit, bytes sent (SENT-BYTES's definition), a real path's queue vs the relay's.
Checked by: the script reproduces every number on the page; nothing names, reaches or changes a host.

## Resume

2026-12-22 14:39 UTC: 15:10 UTC: page docs/transport/evidence/fast-link.md + design.md Open line + line doc pushed (0efbd7688). Next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/FAST-LINK-DESIGN/gate.log; draft PR into claude/release-v0; ledger.py done.
2026-12-22 14:36 UTC: 14:55 UTC: floors.py + tests pushed (6b6b25632, claude/fast-link-design). Next: docs/transport/evidence/fast-link.md (theory table from lab/fast-link/floors.txt, claims changed, the rig), design.md Open line, docs/lines/transport.md; then draft PR into claude/release-v0.
2026-12-22 14:30 UTC: claimed. Next: the brief.

## Result
