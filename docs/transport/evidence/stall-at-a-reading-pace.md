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

## Results (2026-12-22, *measured*; Chromium 159.0.8154.112 headless, the 4-core container, nothing else running)

Rows in [`../../../lab/session-survival/rows/stall-pace-2026-12-22/`](../../../lab/session-survival/rows/stall-pace-2026-12-22/).

| cell | `built` (the change) | `release` | prediction |
| --- | --- | --- | --- |
| dry, a cut at 3 s, a reader asking every 250 ms | re-dial **3 010–3 019 ms** after the cut, 6 of 6 (cut; rebind then cut), 40/40 frames | **6 418–6 435 ms**, 6 of 6, 40/40 | held |
| dry, two rebinds | `moved`, `moved`, no re-dial, 3 of 3 | the same | held |
| radio, 7 fills | **0** re-dials, 7 of 7 completed, 14.9 s [14.8–14.9] | **0**, 7 of 7, 14.9 s [14.8–15.0] | refuted for both arms: no false re-dial at all |
| slow, 7 fills | 0 re-dials, 7 of 7, 42.1 s | 0, 7 of 7, 42.1 s | held |
| deep, 7 fills (outside the rule) | 0 re-dials, 7 of 7, 41.5 s | 0, 7 of 7, 41.9 s | not predicted; `ARCHITECTURE.md` had one re-dial a fill |
| dark, 7 fills (outside the rule) | 9–11 re-dials a fill, **7 of 7**, **66.1 s** [59.9–71.7] | 10–12 a fill where completed, **4 of 7**, 155.7–198.1 s | held for `built` (a re-dial a blackout); `release` re-dialled about as often, not once |

*Misses.* In `dark`, `release` did not finish in 3 of 7 rounds (`done: false`, ended by the 600 s timeout, no error);
`built` finished 7 of 7. *Corrected 2026-12-22, in place:* this said those pages delivered nothing. Their "0/80
delivered, 0 resumes" is `run.mjs` reading an unfinished page's missing result as an empty one, so how many frames
they had is not recorded; where it was, in `docs/transport/evidence/start-under-a-blackout.md` on
`claude/start-under-blackout` at `b8436ca0f` (#681), two such `release` pages had 56 and 72 of 80 frames at 300 s. `dark`'s first run
(`dark-first.txt`, at `944864579`: it names a checkout path the release's personal-path check refuses; 12 fills printed, then stopped by its own 50-minute timeout before writing rows) agrees: `built`
65.5–71.3 s, 10–11 re-dials in its 4 started pairs, `release` 143.6–215.0 s, 8–13; there one `built` page failed to
start ("Opening handshake failed.", a blackout poked at a page's end outlived it into the next page's first dial,
which `run.mjs` now waits out) and two `release` pages did not finish in 600 s, with no error.

*How the release spends `dark`* (*measured*, the re-dial times; the cause not traced). Its re-dials come 13, 18, 18,
10, 20 and 40 s apart in round 0, against about 6 s for `built`: once its wait has doubled past a blackout, a session
that the blackout left silent is kept far longer than the blackout itself. Why the session stays silent after the
light returns (the transport's own recovery after a long loss, or Chromium's close with data owed, `ARCHITECTURE.md`
§Detection by the bytes) is *theory* here.

*The stall watch after a fill* (`lab/waste-client/count.mjs` from `claude/waste-client` `0acec6f46`, the viewer on its
600-frame 512² CT-like lossless series, one round an arm, `built`, `release`, `built`): timers fired in the 5 s after
the fill, cold, **`built` 0 from the downloader** in both rounds; `release` 1 (`downloader.js` `watch`); the page's 5
telemetry polls in every round (`?telemetry=1`, by design). Rows: `r11-timers.jsonl`.

## Verdict, with its scope

* **(a) holds:** at a reading pace a dead path is re-dialled ≈3.0 s after the cut, not at Chromium's close 6.4 s after
  it (loopback, a cut, the dry run's 100 KiB frames; not a phone).
* **(b) is kept by the rule as written:** in `radio` and `slow` neither arm re-dialled and both completed 7 of 7, so
  (b) is not worse there. **The rule had nothing to compare**: neither cell made a false re-dial on this container,
  unlike the 3 of 7 `ARCHITECTURE.md` measured in `radio` on its own day. Where silences longer than the stall were
  forced (`dark`), (b) re-dialled once a blackout and, among fills that completed, finished in about a third of the
  release's time (66.1 s against 155.7–198.1 s). *Corrected 2026-12-22, in place, three times:* this line first gave
  the release's 4 of 7 as the release's own, then said the `release` arm "hung silently at the start in 5 of 13 starts",
  then that it "did not hang". *Measured:* counting both runs (`dark-first.txt`, `dark.txt`), 5 of 13 `release` pages
  were unfinished, with no error, when the 600 s timeout ended them (`built`: none but the one below that failed to
  start), and `run.mjs` printed each as "0/80 delivered" because an unfinished page publishes no result. That these 5
  were still loading, not hung, is *inferred*, not shown: their frames were not recorded; in #681's run (that page)
  the two such pages had 56 and 72 frames. *Theory* (from `downloader.js` at `524e57ed0`, as #681's page labels it): the release's
  slow fill under repeated blackouts is the wait that (b) resets. `built`
  failed to start in 1 of 13 ("Opening handshake failed."): a first dial the blackout ended was never tried again, the
  product's in both revisions, fixed by #681, not by this change. A link whose silences are long and whose session would have come back by itself without
  the transport's backoff is not among these cells.
* The stall watch no longer fires after a fill (R11 = 0 from the downloader, one series, loopback).

## For the owner, in plain words

When a reader steps through a study one image at a time and the network dies, the viewer used to notice only after
about six and a half seconds, because every new request it made reset its "how long has it been quiet" clock. It now
counts from the oldest request still unanswered, so it notices at three seconds and reconnects. Separately, after each
reconnection the viewer used to wait twice as long before calling the next silence a death, and never shortened that
wait again, so a page that lost its network three times waited 3, then 6, then 12 seconds; now the wait goes back to
three seconds once the new connection delivers anything. The worry was that this would make the viewer reconnect too
eagerly on a flaky but alive link. On the two flaky links the rule named, neither version reconnected at all, so that
worry was not tested by them; on a link that goes dark for 3.5 seconds every 6 seconds, the new version reconnected
once per blackout and finished loading in about a minute, while the old one took about three minutes. *Corrected
2026-12-22, three times:* this paragraph first said the old one failed to start in 3 of 7 tries, then that it hung at
the start in 5 of 13, then that it was still loading in those 5. What was measured: in 5 of 13 tries the old version
had not finished, with no error, when the test gave up after ten minutes, and the test tool printed that as "nothing
delivered". That it was still loading rather than stuck is inferred, not shown: those pages' frames were not counted,
though a later run that counted them found two such pages with most of their frames. If so, it is the same slowness as
above, which by our reading of the code (theory, not measured) is the old version's wait after each blackout doubling. The new version finished 12 of 13. The 13th failed to start, because a blackout covered its first
connection attempt and neither version tried that attempt again; that is fixed separately (#681).
