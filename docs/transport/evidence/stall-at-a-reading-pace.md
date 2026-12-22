# Is a dead path found at the stall while a reader keeps asking, and what does giving the wait back cost?

The downloader calls a path dead after `stallMs` (3 s) with no byte while frames are owed
([`../../ARCHITECTURE.md`](../../ARCHITECTURE.md) §Detection by the bytes). Two defects in that rule, found on the way
by the handover tool's dry run ([`connection-migration.md`](connection-migration.md) §5, *A finding on the way*) and
by the recycle cells (`ARCHITECTURE.md` §Recycling before the stall):

* **(a)** each ask restarted the count, so a reader asking every 250 ms kept the silence under 3 s and the path was
  found dead only at Chromium's own close, 6.45 s after the cut;
* **(b)** each re-dial the silence caused doubled the wait for the next and nothing gave it back, so a page's later
  dead paths were found at 6, 12, 24 s ("the third costs 12.8 s", `ARCHITECTURE.md` §Recycling before the stall).

The change (branch `claude/stall-from-oldest-ask`, `9daad5fca`): (a) silence is counted from the oldest work still
owed, stamped when the session goes from owing nothing to owing something (and at a session's open); (b) the wait is
`stallMs` again once the session in hand has delivered a byte. Also the stall watch is re-read after a frame lands, so
it is not left armed after the last one. Two rig clauses hold (a) and (b), each failing on the release and each half
mutated (`aReaderAskingAtAPaceStillFindsADeadPath`, `aRedialThatDeliversGivesTheWaitBack`).

## The decision

*Decides:* whether (b) ships with (a), or (a) ships alone and (b) goes to the owner with its cells.

*Rule, fixed by the queue's brief before this page (2026-12-22), quoted:* "(b) is kept only if false re-dials and
completions are not worse in either cell (count and completed of 7, each round paired), else (a) ships alone and (b)
goes to the owner with its cells." Read here as: in each of the `radio` and `slow` cells, over 7 paired rounds, the
fix's total re-dials are no more than the release's, and its completed fills no fewer.

*Outcomes:*

* **Not worse in both cells:** (a) and (b) ship together; `ARCHITECTURE.md` §Detection by the bytes changes its rule.
* **Worse in either:** (b) is taken out of the branch before review, (a) ships alone, and (b) goes to the owner with
  the cells' rows.

## Protocol (written 2026-12-22, before any counted run, by the session that built the change)

*Arms.* `release`: the client at `claude/release-v0` `524e57ed0`, its `client/transport/*.js` copied to
`client/arm-release/` (not committed) with a `worker.js` beside it that imports that copy's downloader, and loaded
by the page's `client=`; `built`: the branch. One page each round,
the order rotated each round (the cells' own interleaving), one container, nothing else running.

*Cells.*

1. **The dry run as written** (`lab/session-survival/handover_dry.sh 3`, `DRY_ARGS="--arms built,release --clients
   release=/client/arm-release/consumer.js"`): a reader asking every 250 ms; two rebinds, a cut at 3 s, a rebind then
   a cut. 3 rounds an arm an event set.
2. **`radio` and `slow`** (`VARIANTS=built,release RUN_ARGS="--clients release=/client/arm-release/consumer.js"
   lab/session-survival/cells.sh radio|slow 7`): fills with no cut, so every re-dial is a false one.

*Fixtures and limits.* Random bytes, not images: the dry run's 40 frames of 100 KiB, the cells' 87 frames of 428 KiB
(`slow` fills 8). Headless Chromium on loopback through `lab/scripts/link_impair.py` (userspace, Python), one 4-core
cloud container. Behaviour and order, not a phone's time: a time here is quoted only between the two arms of the same
cell on this container. `radio`'s loss is drawn without a seed, so its rounds pair by position, not by draw.

*Predictions (theory, from the code).*

| cell | release | built | refuted if |
| --- | --- | --- | --- |
| dry, cut | re-dial ≈ 6.45 s after the cut (Chromium's close) | ≈ 3 s after the last byte, so 2.8–3.5 s after the cut | built ≥ 6 s, or release < 6 s |
| dry, rebinds | `moved`, no re-dial | the same | either arm re-dials on a rebind |
| radio | false re-dials as `ARCHITECTURE.md` measured: in about 3 fills of 7, all completed | the same fills; a second re-dial in a fill comes sooner (3 s, not 6) | built completes fewer, or re-dials more |
| slow | no re-dial, 7 of 7 | the same: the bytes never stop for 3 s | either re-dials |

(a) changes nothing in `radio` or `slow`: a fill asks nothing after its run. (b) acts only after a re-dial whose
session delivered.

*A defect found before the first counted run (measured, one smoke round an arm, not counted).* Since the page started
the downloader in its own worker (`lab/session-survival/worker.js`, 2026-12-21), `client=` swapped only the page's
half: the worker imported the product's downloader whatever `client=` named, so both arms ran the branch (re-dial
3 019 and 3 012 ms after the cut). The page now starts the `worker.js` beside the `client=` copy, and
`recycle_cells.sh` writes one beside its `late` mutant, whose rows since 2026-12-21 would have been the product's (its
table in `ARCHITECTURE.md` is of 2026-10-02, before the worker). With it, one smoke round: `release` re-dialled 6 426 ms
after the cut, `built` 3 016 ms.

*Added after the rule's cells ran (2026-12-22, outside the rule, which they do not change).* `radio` and `slow` gave
no re-dial in either arm, so (b)'s named risk was not provoked. Two more cells, same arms and interleaving: `deep`
(700 kbit behind a 4.1 s standing queue; `ARCHITECTURE.md` measured one re-dial a fill there) and a new `dark`: a
3.5 s blackout every 6 s on a 20 Mbit, 80 ms path, silences longer than the stall on a path that comes back, so every
re-dial is a false one. Prediction for `dark` (theory): `release` re-dials at the first blackout only, its wait then
6 s; `built` at every blackout after its session has delivered, so about one a blackout; whether that costs or saves
fill time is not predicted (a re-dial during a blackout opens when the light returns, and re-sends the frame in
flight). Written before `dark`'s first run.

## Results

*Pending: the counted runs follow this page's push.*
