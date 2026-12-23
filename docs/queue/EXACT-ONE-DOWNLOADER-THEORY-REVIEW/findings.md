# EXACT-ONE-DOWNLOADER-THEORY-REVIEW: findings

Blind (§Reviews of `docs/queue-measure-2026-12-22.md`): this session wrote none of the work. Read 2026-12-23:
`docs/client/evidence/one-connection-for-both-series.md` §Under the new goal on `claude/one-connection-trial` at `d9e6158a4`
(PR 747), against its brief and against the code at that commit. Nothing built or run; every number below is **theory** or
**derived** from rows the page cites, labelled so. Not merged (the brief).

## What holds

* The brief's five parts are each answered; nothing was built; the two advocates read it before the trial row.
* §2's table recomputes: the bytes over the rate (2 113 277 B × 8 ÷ 90, 50, 20, 18 Mbit/s = 188, 338, 845, 939 ms), the
  floors (232, 418, 927, 1 027), and every "left over the floor" cell from the PR and REL medians quoted. The base round
  trip is the relay's delay both ways (1, 19, 20, 23 ms each way: 2, 38, 40, 46). §3's 100 ms in flight (1.1, 0.63, 0.25,
  0.23 MB) and "4.6 view frames" (`exact-unasked.md` §3.4's table) recompute.
* The code the page cites says what it says: `take_ask_priority` at `i32::MAX − n` (`link.rs:215`); `fill_resumes` exists as
  a lab flag and applies to every `Command::Frame` (`planner.rs:70-72,96-98`); an absent `to` is the last frame
  (`planner.rs:154-158`); `Media::send` awaits the whole `write_frame` before it returns (`link.rs:130-135`).

## B1 (blocker): the band does not cure J1 on E's one session; the serial send moves it there too

§2 names the serial send for the press only. It applies to J1 as well, and there it undoes §3's cure. `Link::send_frame`
calls `Media::send`, which opens the frame's stream, sets its rank and **awaits `write_all_chunks` of the whole frame**
(`link.rs:84,92,130-135`); the planner takes the next ask only after it returns (`planner.rs` "a fill checks it between
frames"; the asks wait in the reader's channel, `server.rs:243-245`). A rank orders bytes already written; J1's stream does
not exist until the exact frame's write has returned.

*Theory.* During a fill the send window is full (the fill writes until quinn's window, 10 MB by default (`docs/server/session-cost.md`),
or the peer's flow control, refuses; the pause run's 4.2-4.6 MB sent twice a press is the measured trace of how much was written ahead). The exact frame's
write then takes room only as acknowledgements free it, so it returns about its own bytes over the rate after it starts.
J1, sent 100 ms after the press, waits for that return before its stream is opened, then outranks what remains.

*Derived* (S/R − 0.1 s, with §2's S/R): J1 waits about **+0.09 s CLEAN, +0.24 LTE, +0.75 LOSS, +0.84 DEEP18** more than
under PR, where the exact session's sender is separate. That is the order of C's measured fault (+0.13, +0.12, +1.35, +0.82
against PR, §Results) and of the page's own derived 0.19-0.94 s for C. So §3's table ("J1 waits for: its bytes already in
flight and in the queue, ≤ 20-125 ms") and §4's prediction ("J1 ties PR") do not hold for E as §1 counts it, and the trial
pre-registered in §5 would be expected to fail E on J1 on LOSS and DEEP18 for a reason the theory can already name.

The same mechanism gives the press's serial term a bound now, which §2 leaves "not measured": one fill frame's bytes over the
rate, 0.46 MB on `dbts_b1` (2.11 MB ÷ 4.6): at most 41, 74, 184, 204 ms, about half that on average (derived), against
§5's margins of 10 % of PR's press (about 33, 57-61, 126, 139-149 ms). It is inside the margin on average and over it at its
bound on every form.

*What closes it.* The page, not code: (a) J1's wait under E written with the serial send, §3's J1 row and §4's prediction
corrected; (b) either E gains a part that lets an ask's stream open while a frame's write waits for room (for example the
frame's write not awaited by the session's loop, the frame's stream already ranked), counted in §1 with the rest, and its
test named for the trial's build row, or the page predicts E fails J1 and says what then decides; (c) the press's serial term
given the bound above; (d) §5 reads, under E, the ask's arrival to its stream opened for J1 as well as for the press. The
premise that the window is full at the press is read from the rows or a pilot's `ask written` logs (`cwnd`, `link.rs:71-73`)
before the count, and said so.

## M1: §5 is unlikely to read LTE, which the brief asks for

The brief: "enough rounds to read LTE". The trial it follows kept 6, 4 and 3 of 12 LTE X visits (REL, PR, C) and a top-up
voided 20 of 36 more; the relay's byte count, now off, explained part of it, "not the whole cause" (§Results). §5 adds rounds
on an interval's width up to 48 a form. *Derived*: at the measured keep rates (PR 4/12, E taken as C's 3/12) a round keeps
both arms about 0.08-0.11 of the time, so 48 rounds give about 4-5 paired rounds, under §5's 8: LTE would be named "not
decided" again. *What closes it:* the void's cause found in the pilot before the count (§5 already has a pilot in the trial
row), or the round cap set from the pilot's keep rate so 8 pairs are expected, or the void rule examined; whichever, written
in §5 before any counted visit.

## Minors

* m1: §1's table says the coded-frame cache under E is one key "256 MiB in memory where OPFS refuses, shared". Today each
  series' cache has its own `MEMORY_BYTES` (`client/transport/cache.js:5`), so where OPFS refuses E halves the room and the
  exact frames (2.11 MB each on `dbts_b1`) take it from the view's frames. Name it as a cost in §1.
* m2: the trial row's brief in the queue says "the review's corrections applied first"; with B1 the corrections are to the
  design, so the trial waits on this fix's review (done in the queue's table).

ready to merge: no (not merged by its brief); the trial waits on EXACT-ONE-DOWNLOADER-THEORY-FIX and its review.
