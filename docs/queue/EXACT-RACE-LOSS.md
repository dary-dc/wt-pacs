state: done
started: 2026-12-06 07:41 UTC
heartbeat: 2026-12-06 09:55 UTC
by: CVw9T4UN
outputs: claude/exact-race-run a48c76c15 (pre-registration 4f4c06f06; rows and summaries lab/exact-race/rows/race-*-loss1-1206.*, race.py lab/exact-race/rows/race-loss1-1206.race.md; results and verdict b8bb5aa23, README §The loss cells; docs/lines/client.md a48c76c15). No PR (lab). EXACT-RACE-LOSS-REVIEW appended (queue 3d154178e)
## Resume

Done 2026-12-06 09:55 UTC. Nothing left; EXACT-RACE-LOSS-REVIEW is due (blind). `scripts/gate.sh --quick` green at `a48c76c15`, 55 steps, with
lab/av1/.venv on PATH (skipped by the gate, by name: the decoders' rebuild and absence checks, the native painter and window,
the stacks end to end, the viewer's cross-codec arm and Firefox, nested workers under Firefox, nginx).

## Result

C at its best (`Cpause`) against A at its best (`pauseIw`), `base` the anchor; 10 Williams rounds a cell, both loads, `--after 6000`,
1 % iid loss, 46 ms, 20 ms queue; 240 rows, every exact frame exact, no load failed. Total press to *Lossless*, median, C - A [95 %]
(*measured*):
- 18 Mbit/s: first press during 4712 -> 5863 ms, +1334 [+342, +2747] (+28 %); second during +2408 (+61 %); first at rest +1991
  (+41 %); second at rest +3373 (+90 %).
- 103 Mbit/s: +1389 (+32 %), +1823 (+43 %), +1663 (+39 %), +3123 (+116 %); every interval wholly above 0.
- Loss-bound: 103 Mbit/s no faster than 18 for any arm; C ~6 s, at the one-connection Mathis bound (~6.9 s); A 2.7-4.8 s, under it.
- View refill (presses not cut): later under C on the second press during (+1.6, +2.2 s); earlier at rest (-2.3, -3.3 s), unexplained.
- Why A is faster: theory, not tested (A's idle exact session restarting slow start, server/src/transport/restart.rs; one window
  cut by the view's losses; the lab's guest and re-dial). The drop log and a `--congestion cubic` run would separate them.
Verdict: by the pre-registered rule a loss cell where C is worse makes **C a trade-off for the owner**, not the candidate
(provisional, reading B). Fixtures: one 4-core cloud host, headless Chromium, the userspace link (iid loss both ways), `dbts_b1`
and its view at Q 8 G 1; not shown: bursty or lighter loss, a phone, memory, the mechanism.

In plain words, for the owner: on a link that drops one packet in a hundred at random, pressing Lossless took about 6 s when the
lossless frame shared the view's line (C) and about 4 s on today's separate line with its two improvements (A), on every press,
at 18 and at 103 Mbit/s alike. On clean links C was about twice as fast on the first press during a download. So C is a trade:
faster on good links, slower on lossy ones. The likely reason, still a theory, is that today's separate line is idle before a
press and the server lets an idle line start fast again, while the shared line stays at the slow pace loss forces.
Owner decision (when the race is brought to you): whether the gain on clean links is worth the loss on lossy ones, or whether
the mechanism is tested first (the drop log, one more row).
