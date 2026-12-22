state: done
started: 2026-12-22 14:30 UTC
heartbeat: 2026-12-22 14:41 UTC
by: vgNCJRix
outputs: claude/fast-link-design 667a42e17, draft PR 625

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

Done: a theory page and its model, nothing run, nothing on a host. `docs/transport/evidence/fast-link.md`, `lab/fast-link/floors.py` (8 tests, 6 mutants killed; within −1 to +4 % of PR 603's clean 20 Mbit/s fill medians), on `claude/fast-link-design` 667a42e17, draft PR 625 into `claude/release-v0`.
Theory: up to 300 Mbit/s the link holds every arm (WT, H3, H2, WS) at 5, 40 and 150 ms; they part only by first-byte round trips, as today.
At 1 Gbit/s and ≤ 40 ms Chromium's receive path holds QUIC at 478–816 Mbit/s against TCP's ~900 (sources; one measured box): H2/WS fill ×0.57–1.00 of WT's, so "WT beats TCP on the fill" may reverse.
At 1 Gbit/s and 150 ms slow start and windows bind: H3/H2 at 336 Mbit/s on Chromium's 6 MiB stream window (source, tags 141 and 158), WT 533 on quinn's 10 MB send window; WT stays ahead.
J, G, the 150 ms overflow, T1 and the phone's crossovers need no fast cell (§3).
Proposed (§4): four kernel-shaped cells on a CI runner (1000·5, 1000·40, 1000·150, control 300·40), five predictions with refutations, shaper/host/window/bytes checks; a real 1 Gbit/s path only for what the runner confirms, its own queue against the relay's.
Not run: gate stops at prerequisites here (no WASM build), `docs/queue/FAST-LINK-DESIGN/gate.log`; links, comment budget, personal paths pass; no CI runs on PRs into `claude/release-v0`.
Plain words: a faster host shows the same ranking until ~300 Mbit/s. At 1 Gbit/s on a short path the browser itself may read our QUIC slower than TCP, so a plain web server could load ~40 % sooner on a fast hospital LAN; one small CI run tells. The default view on a phone gains nothing above ~77 Mbit/s: its decoders set the pace.
Owner: whether to queue the §4 run (and the optional 38 400 B initial-window arm).
