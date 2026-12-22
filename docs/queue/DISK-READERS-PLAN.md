state: started
started: 2026-12-22 17:24 UTC
heartbeat: 2026-12-22 17:39 UTC
by: EVkKbGnB
outputs: claude/disk-readers b178be614

## Plan

Decided by the brief: theory, a pre-registered protocol and the arms behind lab levers on `claude/disk-readers`; nothing timed for a verdict, no run here.
1. Arms from code that exists, simplest first: each is (ring or pool) x (reads at once) x (names advised), so one lab lever, the asked-frame reader's slots, plus a forced miss that keeps the ring (today's `--force-pool-reads` turns the ring off, so it cannot force a ring arm's miss). Arm 1 pool/1, 2 pool/1 + `WILLNEED` on names (`--advise-tile-names` at one slot advises every name), 3 pool/4, 4 ring/1, 5 ring/4 (today); 1' pool/2 noted as the fill reader's own shape.
2. The client gains a threads column (peak, `/proc`), beside its CPU, RSS and p50/p99.
3. Theory page `docs/disk-access/evidence/asked-frame-readers.md`: the two questions apart; scale (pool's 512 threads by device, miss share, sessions); the session count where arms can separate; the fill (today's and what theory says can beat it); the 8-ask planner and channel; a name for `TileReader`/`TILE_SLOTS`.
4. Protocol and one command per host (`lab/disk-readers/run.sh`): budget printed first, nice and pinned, forced-miss and past-RAM regimes, arms in `order.py` order, 1/16/64/256 cold sessions.
5. Mutate each new lever's test; gate; draft PR into `claude/release-v0`; ADR pointer; codecs line.
Checked by: unit tests per lever, `run.sh --plan` and a `--quick` smoke here (untimed, proves it runs).

## Resume

2026-12-22 17:39 UTC: ADR pointer and codecs line pushed (b178be614); gate --quick running. Next: gate log to ledger, draft PR, done
2026-12-22 17:39 UTC: page and smoke pushed (5be62c505); server_ab fixed to one stream a frame. Next: ADR pointer, codecs line, gate, draft PR
2026-12-22 17:34 UTC: run.sh and summary.py pushed (3305a65ce). Next: run.sh --quick smoke here (untimed), then the page docs/disk-access/evidence/asked-frame-readers.md
2026-12-22 17:30 UTC: levers pushed (598b08324 on claude/disk-readers: --force-misses, --ask-slots, tests mutated). Next: threads column in server_ab, lab/disk-readers/run.sh, then the theory page docs/disk-access/evidence/asked-frame-readers.md
2026-12-22 17:24 UTC: claimed. Next: the brief.

## Result
