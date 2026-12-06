state: done
started: 2026-12-06 10:11 UTC
heartbeat: 2026-12-06 10:16 UTC
by: 9nAiFx7x
outputs: findings in this file (read at claude/exact-race-run a48c76c15); owed.py and owed.txt in docs/queue/EXACT-RACE-LOSS-REVIEW/; nothing merged, nothing pushed to the run's branch; EXACT-RACE-LOSS-FIX and its review appended
## Resume

Done 2026-12-06 10:16 UTC. One blocker (B1, text only), so the fix loop: EXACT-RACE-LOSS-FIX, then EXACT-RACE-LOSS-FIX-REVIEW. No run here: this
host has no `lab/av1/data` and no `lab/av1/.venv`, so the brief's optional `--drops` round was not run.

## Findings (blind: this session wrote neither arm, the re-dial nor the loss cells)

Fixtures and limits: the run's own rows only (`rows/race-*-loss1-1206.jsonl`, 240 rows, and the loss-free `race-18m-46-20`,
`race-103m-46-20` for contrast); `dbts_b1` and its view at Q 8 G 1, one 4-core cloud host, headless Chromium, the userspace link.
Nothing re-run; the code read at `a48c76c15`.

**Reproduced.** `race.py` over both loss files and `summary.mjs` over each give the committed `race-loss1-1206.race.md` and both
`.summary.md` byte for byte. The pre-registration (`4f4c06f06`, 07:42) precedes the first row commit (07:58). The rule is applied
as written: every one of the eight presses has C at its best resolved worse than A at its best, so "a loss cell where C is worse
makes it a trade-off for the owner" is what §The race's rule says. The *cut* marks agree with `summary.mjs` (9-10 cut on the first
presses, 0 on the second).

**B1 (blocker, text): the owner's paragraph and §Why name as most likely a mechanism the code excludes.** Candidate (1), "A's
exact session is idle before each press, and the servers' controller restarts slow start on a loss that closes a silence", and the
plain words "the server lets a quiet line start fast again": `server/src/transport/restart.rs` `on_sent` clears the silence
when nothing was in flight ("Nothing was owed before this send: an idle spell is no outage"), so an idle spell before a press is
never a restart. A first press runs on a fresh exact session's first slow start (no restart needed); a second press starts from
press 1's window (the README's own §The race: quinn does not restart it after idle; not checked here). Candidate (1) as written is
contradicted by the code and must not be the owner's "most likely reason".

**M1: under loss the "rest" presses were not at rest for A and `base`** (*derived*, `owed.txt`). The press comes 10 s after the
jump's first view frame; under 1 % loss the view's refill takes 13-21 s, so in **10 of 10** loads of `base` and `pauseIw` (8 of 10
once) the view still owed frames at the press, while under `Cpause` it had finished before the press in 8-10 of 10 (refill median
9.6 s against the press at 10.0 s). Loss-free, every arm: 0 of 10. So §Why's "(2) does not explain the rest presses, where the view
owes nothing" is false for A: A's rest presses shared the link with the view's tail (`base`) or paused it (`pauseIw`) and still
won; C's lost with the link to itself. That strengthens the result against C and weakens candidate (2) further: two windows
cannot explain C losing alone.

**M2: the "unexplained" earlier view at rest under C is explained by M1, and is no press effect.** Under C the refill ended before
the press; under A it ran past it and, under `pauseIw`, waited behind the exact frame. The Δ *view done* at rest (−2.3, −3.3 s)
compares a refill that finished before the press with one held by it; it should be reported so, not as a C gain.

**M3: the arms did not carry the same view work under loss** (*derived*). View frames counted in a jump's window, median: loss-free
15 in every arm and press; under 1 % loss `Cpause` 4 / 9 / 6.5 / 12 (during 1, 2, rest 1, 2) against `pauseIw` 7 / 11.5 / 10.5 /
14.5 and `base` 8 / 12 / 10 / 16 at 18 Mbit/s, the same pattern at 103. Why C's windows count fewer view frames is not known
(frames arriving before the jump or after the next one; a different ask pattern through `one-session.ts`). Every paired *view done*
Δ under loss compares unequal work and should say so.

**M4: the Mathis "confirmation" is weak.** 2.15 MB at 1.22 · 1200 B · 8 / 0.046 s / √0.01 ≈ 2.55 Mbit/s is 6.75 s (*derived*; the
README's ~6.9 s is close). But A and `base` beat that "bound" on every press (2.7-5.9 s), so it is not a bound for these transfers,
and C sitting near it does not show C loss-bound by its one window; it may be coincidence.

**What is left for the mechanism.** With (1) excluded by the code and (2) unable to explain C's loss with the link to itself, the
candidates are (3) the lab's C path (the relay's second QUIC leg and its forwarding, the guest's `BroadcastChannel` hop) and a
window-state difference not named (C's window has run the 20 s fill under loss; A's exact session starts each load fresh). The
control that separates them: A's own exact session routed through the relay with no ranking (A's traffic on C's path), one round
of the 18 Mbit/s loss cell, beside `--congestion cubic` on both. Until then "C is a trade-off" is the lab C's, as §Verdict scopes
it; whether a product C keeps the gap is not shown.

**m1**: the drop log of `link_impair.py --drop-log` counts every flow's drops (`drops.py` takes no flow), so `--drops` alone would
not separate the candidates either; a per-flow tally (the link's `window` control) would.

## Result

EXACT-RACE-LOSS-REVIEW, done. The rows reproduce and the pre-registered rule is applied correctly: on both 1 % loss cells the lab C
at its best is slower than A at its best on all eight presses, so C is a trade-off for the owner, provisional, reading B. One blocker,
text only (B1): the owner's paragraph gives as most likely a mechanism (an idle line allowed to restart fast) that
`restart.rs` excludes. Three more corrections in place: under loss A's "rest" presses overlapped the view's refill while C's did not
(M1), which explains the earlier view at rest (M2); the arms counted different view work (M3); the Mathis bound is beaten by A and
`base` (M4). Fix loop appended: EXACT-RACE-LOSS-FIX (text, no run), EXACT-RACE-LOSS-FIX-REVIEW. A control row for the mechanism is
recommended, not appended (one question per row; the owner's or the coordinator's call).

In plain words, for the owner: the numbers are right and the rule was applied as written: on a link that randomly loses one packet
in a hundred, the test version of the shared line was slower than today's separate line on every press, so the shared design is a
trade-off and not a winner. Two things in the write-up are wrong and are being fixed. First, its "most likely reason", that the
server lets an idle lossless line start fast again, is exactly what the server's code does not do: it ignores a quiet spell when
nothing was being sent. Second, the "at rest" presses were not really at rest on the lossy link: today's design was still
downloading the view when the press came and won anyway, while the shared line had the link to itself and was still slower. So the
gap is not explained by sharing the line; the likeliest remaining cause is the test build's own extra relay hop, which a real
shared-line product would not have. One more test (today's lossless line sent through the same relay) would tell whether the
loss result is about the design or about the test build.
