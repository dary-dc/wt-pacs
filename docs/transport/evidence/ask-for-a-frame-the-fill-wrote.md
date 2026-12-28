# An ask for a frame the fill has already written: which side sends it twice

**Question.** On the scheme's check visit the server sent 1.07× to 1.25× the series (*derived*,
[`../../app/evidence/scheme-check-stops-short.md`](../../app/evidence/scheme-check-stops-short.md) §Why the bytes slow:
results). Which side writes a frame twice when the page asks frames its own fill has in flight: (1) the page's
downloader, (2) the server, or (3) the check's trace alone, no reader's gesture?

Read 2026-12-28 by the worker of the row that asked it, from run 52200230052's logs and the source at `d88c05ddec`.

## The reading (*measured*, run 52200230052 at `524dc72cf`; behaviour only)

Fixtures: `dbts_a1` (56 frames, 67 812 443 B), iOS 27.2 simulator on one `xcode-27` runner (3 cores), the app's
scheme through the loopback relay, the check visit `check=1&trace=sawtooth`, 24 visits in 26 relay sessions. Rows:
[`../../app/evidence/scheme-check-stops-short/runs/52200230052-524dc72cf-ios27/host/`](../../app/evidence/scheme-check-stops-short/runs/52200230052-524dc72cf-ios27/host/)
(`relay.log`, `server.out`), counted by [`ask-for-a-frame-the-fill-wrote/twice.py`](ask-for-a-frame-the-fill-wrote/twice.py).

* **Every frame sent twice is one the fill had written and the page then asked: 181 of 181.** Each session opens one
  fill, `stream_frames 0..55` (two sessions of visit 9's redial open none), and the page asks up to 54 frames by name. The server's own count (`session reads`,
  `fill_misses`) says its fill wrote frames `0..k-1`, k from 9 to 19, before an ask ended it; the frames the relay
  carried twice are exactly the asked ones under k (session 1: k = 11, frames 2 to 10 twice). 19 asked frames under
  k came once, the fill's copy cut or the ask's never sent (sessions 2, 9, 15, 17 to 19, 21).
* **The page asks first and the fill's copy comes after.** Session 1: the page asks frames 2 to 5 at .683, after the
  head of frame 2 at .499; the server writes the ask's frame 2 at 26.551 (`ask written`), while the fill's copies of
  frames 5 to 10, written earlier and ranked below every ask, reach the relay 10 to 15 s later (140.473 to 147.007).
* **Why the fill was k frames ahead.** A fill frame's write returns once quinn holds its bytes
  (`link.rs` `send`, `write_frame`), so the fill's loop writes into quinn's send buffer far ahead of the wire, and
  the planner sees the ask only between two of those writes (`planner.rs` `next`). The ask then ends the fill
  ([`../../WIRE.md`](../../WIRE.md) §An ask during a fill) and is served as a new stream, though the fill's stream for
  that frame is still queued.

**Verdict: the server's (2).** It writes an asked frame again while the stream it wrote it on is unacknowledged and not
stopped. The page's ask is the documented way to move a frame ahead of the fill (`downloader.js` `askFor`, "Still
owed by the fill: to the wire"); it cannot know what the server has queued, and PR 774's `owes` guards a different
case (a fill issued while one of its run is in flight), which this branch's base has. Not (3): the sawtooth trace is
a reader scrolling the series while it loads, and any ask for a frame the fill has queued pays the same.

## The fix (`971ad2cd40`)

An ask for a frame whose fill stream the peer has not yet all acknowledged ranks that stream as an ask's and writes
nothing (`link.rs` `Media::ranks_up`, the serve's first step in `pipeline.rs`); the frame is not read again either. A
stream that the peer has acknowledged or stopped is forgotten, so an ask after it is served as before. It relies on
the quinn-proto patch that moves a stream when it is ranked ([`ask-behind-fill-headers.md`](ask-behind-fill-headers.md)).
WebSocket sessions are unchanged.

Test: `an_ask_finishes_ahead_of_the_fill_queued_before_it` (`server.rs`) now also lets every datagram through after
the ask and counts each frame once, 64 streams for 64 frames. It fails with the rank-up disabled ("frame 63 carried 2
times, 65 streams in all") and with the rank-up skipping the write but not re-ranking ("frame 63 was not among the
frames the first datagrams carried"), on a cloud container.

## The count rerun (protocol, 2026-12-28, pushed before the run at `3981210102`)

**Decision.** Whether the fix stands in this branch as the product's behaviour.

* **Arms.** `base`, the server at `d88c05ddec`; `fix`, the server at this branch's tip. Same page, relay, runner,
  simulator; the server restarted for each visit on the same port and certificate.
* **Order.** 12 pairs; each pair's order from `random.Random(20261227 + pair)`; 24 check visits
  (`check=1&trace=sawtooth`), the scheme.
* **Counted per visit.** Frames the relay passed twice (`twice.py`); the server's bytes over 67 812 443 B (each path
  session's last `sent_bytes` in the visit); the page's frames received; the server's `ask ranked up` lines.
* **Predictions (*theory*).** `base`: 5 to 12 frames twice a visit, 1.07× to 1.25×, as in 52200230052. `fix`: 0 to 2
  twice a visit (an ask that reaches the server after the relay acknowledged the fill's copy is served again), at most
  1.04×, and as many `ask ranked up` as `base` has frames twice. Both 56 of 56.
* **Outcomes.** A: `fix`'s median twice under a quarter of `base`'s and no `fix` visit short where its pair's `base`
  is whole: the fix stands. B: `fix`'s median at least half of `base`'s: the reading above is wrong, the fix is
  withdrawn and the page corrected. C: a `fix` visit short or waiting on a ranked-up frame where `base` is whole: the
  fix is withdrawn and the lost frame read. Anything between A and B is reported as it is, no verdict.
* **Limits.** Behaviour only: no time from the simulator is an iPhone's, and no wait is compared.

## The count rerun: results (*measured*, run 52209410254 at `072562f9d6`, after the protocol at `3981210102`; behaviour only)

Fixtures as the protocol: `dbts_a1`, iOS 27.2 simulator on one `xcode-27` runner, the scheme through the loopback
relay, 24 check visits in 12 seeded pairs. Rows, logs and the counts:
[`ask-for-a-frame-the-fill-wrote/runs/52209410254-072562f9d/`](ask-for-a-frame-the-fill-wrote/runs/52209410254-072562f9d/)
(`counts.txt` is `twice.py relay.log path.jsonl visits.txt`). The job's first run, 52207809574, built no base server
(its macOS swaps were undone by the checkout) and ran no visit.

| arm | visits whole | frames twice a visit | median | the server's bytes over the series | median | `ask ranked up` a visit |
|---|---|---|---|---|---|---|
| `base` | 12 of 12 | 0 to 14 | 7 | 1.041× to 1.290× | 1.157× | 0 |
| `fix` | 12 of 12 | 0 to 4 | 0 | 1.023× to 1.100× | 1.042× | 4 to 7 |

* **Outcome A.** `fix`'s median twice (0) is under a quarter of `base`'s (7), and every visit of both arms answered 56
  of 56, none inexact. The fix stands.
* **What the fix leaves.** 7 of 12 `fix` visits sent no frame twice; 5 sent 1 to 4. ~~Read in visits 3, 16 and 22: each
  such frame's fill copy was already whole at the relay, so acknowledged, when the page asked it (visit 3, frame 5:
  whole at .698, asked at 717.162), and the server served the ask as a new frame. That is the case the protocol
  named, but more of it than predicted: P's 0 to 2 and at most 1.04× are refuted at the top (4, 1.100×; the median
  1.042×). It lives in the scheme's hop, where the page learns of a frame after the relay has it; it is not read here.~~
  *Corrected 2026-12-28* (review M1, every frame read): of the 11, **5** were asked after the relay had passed the
  fill's copy to the page (visit 3 frames 5, 6; visit 22 frames 8, 9, 10: 0.41 to 1.66 s after), the case the
  protocol named, which lives in the scheme's hop and is not read here; **6** were asked *before* the fill's copy was
  whole at the relay and served 0.15 to 2.57 s after, by when the client had acknowledged it, so the fix forgot the
  stream and wrote the frame again (§Why an ask is served late). P's 0 to 2 and at most 1.04× are refuted at the top
  (4, 1.100×; the median 1.042×).
* **Base visits that redialed** (1, 7, 13, 21: 2 to 5 sessions) sent no frame twice, as in 52200230052's visit 9.

**Verdict (scope: 12 visits an arm, one simulator runner, the scheme's check visit; behaviour, no iPhone's time).**
The server's second write of a frame its fill had queued was the waste; ranking the queued stream up instead of
writing it again takes the median visit from 7 frames twice to 0 and the server's bytes from 1.157× to 1.042× of the
series, with no visit short. ~~The rest, 1 to 4 frames in 5 visits, is an ask the page sends after the relay already
holds the fill's copy.~~ *Corrected 2026-12-28:* the rest, 1 to 4 frames in 5 visits, is two cases: 5 frames asked after
the relay had passed the fill's copy on, and 6 asked while it was on its way but served after the client acknowledged
it (§Why an ask is served late; the arrival fix below).

## Why an ask is served late (*read*, run 52209410254's rows and the source at `7116106679`, 2026-12-28)

The six frames the review found asked before the fill's copy was whole at the relay and written again after it
(visit, frame): the times are the relay's `from the page` line, the relay's `from the server` line for the fill's copy,
and the server's first `ask written` or `ask ranked up` line after the ask (`server-N.out`; one host clock). The
server logs a frame's `ask written` after its read, before its write (`link.rs` `send_frame`).

| visit, frame | ask at the relay | fill's copy whole | the server's next step | its own serve | the wait: the write under way, asks ahead |
|---|---|---|---|---|---|
| 3, 7 | 57.171 | 57.329 | 57.560 | 58.782 | 0.389 s, then asks 5 and 6 (0.913, 0.308 s) |
| 14, 3 | 50.476 | 50.691 | 51.027 | 51.027 | 0.551 s, none |
| 16, 5 | 32.483 | 32.561 | 32.636 | 32.636 | 0.153 s, none |
| 16, 6 | 32.483 | 32.637 | 32.636 | 32.652 | 0.153 s, then ask 5 (0.016 s) |
| 17, 6 | 19.392 | 19.544 | 19.665 | 19.665 | 0.273 s, none |
| 22, 11 | 22.989 | 23.692 | 23.943 | 25.562 | 0.954 s (1.206 s from ask 9), then asks 9 and 10 (0.139, 1.480 s) |

* **The loop decides an ask only between two writes** (*read*). `server.rs` `steps` awaits each `serve` whole; the
  planner takes asks from the reader's channel only between steps (`planner.rs` `next`). The ask reader reads and
  forwards each message at once; what waits is the loop.
* **A write waits for room in quinn's send window** (*read*). `write_all_chunks` returns once quinn holds the frame's
  bytes, and quinn holds at most `send_window` unacknowledged bytes (quinn-proto 0.11.19 `write_limit`; the default
  `8 × 1 250 000` = 10 000 000 B; the server sets none). `dbts_a1`'s frames average 1 210 937 B (*derived*,
  67 812 443 B over 56), so once the fill is about 8 frames ahead every write, the fill's or an ask's, waits for the
  peer to acknowledge about one frame. In 4 of the 6 the ask was first in line and its whole wait, 0.15 to 0.95 s, was
  the write under way (a fill frame's: the fill was still running); in the other 2 one or two asks ahead each took
  their own frame's worth of acknowledgements, up to 1.48 s. `ASKS_AHEAD` and the tile reads did not delay them: at most
  7 asks were outstanding at once in these visits, under its 8, and an `ask written` line follows the step before it by under 20 ms where no
  write waited (visit 16, frames 5 and 6).
* **So the fix decides at the ask's serve, by when the fill's copy is acknowledged** and forgotten (`Media::ranks_up`
  at `7116106679`), and the frame is written again. The ask's arrival is the moment that tells: a copy still under way
  when the ask arrives answers it (`frame-session.ts` `deliver` settles an ask's waiter by frame, whatever stream
  brings it).

## The arrival fix (`db93d4a3d7`)

The ask reader marks an ask as it arrives when the fill's stream for its frame is still on its way, neither
acknowledged whole nor stopped (`link.rs` `FillStreams::ask_arrived`, called from `server.rs` `read_asks`). When the
loop comes to the ask: a stream still on its way is ranked as an ask's, as before; one delivered since a marked ask
arrived answers it, and nothing is written; any other ask is written. The stream's state is read from quinn at both
moments (`stopped()` polled once), so no task's bookkeeping stands between a stop or an acknowledgement and the
decision: the fix's `forget_acked` is gone. WebSocket sessions are unchanged.

Tests (`server.rs`), each mutated:

* `an_ask_that_arrives_while_the_fill_carries_its_frame_is_not_written_again`: the server's datagrams lost, the send
  window one frame wide, the ask for frame 0 arrives while the server is held writing frame 1; once all pass, frame 0
  comes once. Fails at `7116106679` ("frame 0 carried 2 times") and with the arrival's mark not made.
* `an_ask_after_the_fill_delivered_its_frame_is_written_again`: fails when the arrival marks every stream written,
  delivered or not ("frame 2 was not written again").
* `an_ask_after_the_fill_stream_is_stopped_is_written_again`: the client stops frame 1's stream at its head and the
  server's reset is held unacknowledged; then the ask. Fails with review m2's mutant D on `7116106679` (3 of 3 runs,
  "frame 1 was not written again: [2, 3]"), and here with the serve taking every stream as on its way or with the
  arrival marking every stream. At `7116106679` unmutated it passes, as does the delivered test: they hold the
  forgetting path, which that commit already had.

**The stop-then-ask race of review m2 is closed in code** for a stop the server reads before the ask: the stream is
read as stopped at the ask's arrival and at its serve, and the frame is written. **An ask and then a stop of the same
stream** (the server ranks the stream up, then the stop drops it, and the ask waits for its timeout) **is not one this
client sends** (*read*, `client/transport/ts/frame-session.ts` `pumpFramedStream`): the page stops a stream only after
reading it failed, a truncated envelope or a read error, and a stream the server wrote whole and finished fails only
when the session itself fails; the relay and the native client stop no stream.

*Theory.* What it saves is the 6 of the 11 frames the earlier `fix` arm still sent twice: about 6 × 1 210 937 B over
12 visits of 67 812 443 B, 0.009× of the series a visit on average, up to 0.036× in a visit that had two (visit 16).

## The arrival fix's count rerun (protocol, 2026-12-28, pushed before the run)

**Decision.** Whether the arrival fix stands on this branch.

* **Arms.** `base`, the server at `7116106679` (the fix the review passed); `fix`, the server at this branch's tip. Same
  page, relay, runner, simulator, job and fixtures as the rerun above; the server restarted for each visit.
* **Order.** 12 pairs, each pair's order from `random.Random(20261227 + pair)` (the job's own), 24 check visits.
* **Counted per visit** by `twice.py relay.log path.jsonl visits.txt`: frames the relay passed twice, those the page asked
  before the fill's copy was whole at the relay ("asked before whole"), the server's bytes over 67 812 443 B, the
  page's frames received; and from `server-N.out` the `ask ranked up` and `ask answered by the fill's stream` lines.
* **Predictions (*theory*).** `base` as the earlier `fix` arm: 0 to 4 twice a visit, about half of them asked before
  whole, 1.02× to 1.10×. `fix`: no frame twice asked before whole; the ones asked after whole as many as `base` has;
  `ask answered` lines in `fix` visits only, about as many as `base`'s asked-before-whole frames. Both 56 of 56.
* **Outcomes.** A: no `fix` frame twice asked before whole, `fix`'s total twice under `base`'s, and no `fix` visit short
  where its pair's `base` is whole: the arrival fix stands. B: a `fix` frame twice asked before whole: the reading above
  is wrong for it; it is read from the rows and the fix kept or withdrawn by what it shows. C: a `fix` visit short, or a
  frame answered by the fill's stream that never reaches the page: the arrival fix is withdrawn and that frame read.
* **Limits.** Behaviour only: no time from the simulator is an iPhone's, no wait is compared. The relay is a stand-in
  for the app's scheme hop; the asks it carries are the page's.

## The arrival fix's count rerun: results (*measured*, run 52221653610 at `758352d816`, after the protocol at `02d801a651`; behaviour only)

Fixtures as the protocol: `dbts_a1`, iOS 27.2 simulator (WebKit 8625.2.8.10.7) on one `xcode-27` runner, the scheme
through the loopback relay, 24 check visits in 12 seeded pairs; `base` the server at `7116106679`, `fix` at
`db93d4a3d7` (the job's tip `758352d816` changes only the job). Rows, logs and the counts:
[`ask-for-a-frame-the-fill-wrote/runs/52221653610-758352d81/`](ask-for-a-frame-the-fill-wrote/runs/52221653610-758352d81/)
(`counts.txt` is `twice.py relay.log path.jsonl visits.txt`). Run 52221507454 (at `db93d4a3d7`, its base still
`d88c05ddec`, started before the protocol) was cancelled in its first job and is not counted.

| arm | visits whole | frames twice, all visits | asked before whole | median twice a visit (whole visits) | the server's bytes over the series, whole visits | median | `ask answered by the fill's stream` |
|---|---|---|---|---|---|---|---|
| `base` | 9 of 12 | 11 (in 6 visits) | 4 | 1 | 1.023× to 1.118× | 1.042× | — (no such line in its code) |
| `fix` | 12 of 12 | 5 (in 3 visits) | 0 | 0 | 1.023× to 1.103× | 1.042× | 2 (visits 14, 17) |

* **Outcome A.** No `fix` frame sent twice was asked before the fill's copy was whole at the relay; `fix`'s total, 5, is
  under `base`'s, 11; every `fix` visit answered 56 of 56. The arrival fix stands.
* **What it leaves.** The 5 `fix` frames are all asked after the relay had passed the fill's copy on: the scheme's hop,
  as above, not read here. The bytes' medians tie (1.042×): 1.023× is the floor of a visit that sends nothing twice,
  and the 4 frames `base` sent twice that the fix would save are under one frame a visit on average.
* **Three `base` visits short** (1, 4, 15: 0, 34 and 14 frames reached the page over 15, 9 and 10 relay sessions). Each
  is a run of redials whose path RTTs reached 18.5, 3.8 and 1.2 s (`server-N.out` `session path`), on a host the
  runner's own processes held at over 200 % (`cpu.log`); in visit 1 no frame reached the page at all, so no frame a
  fill answered was lost there. They are the scheme check's stops ([`../../app/evidence/scheme-check-stops-short.md`](../../app/evidence/scheme-check-stops-short.md)),
  not read here; `fix`'s four redialing visits (2, 5, 10, 22) were whole. The host saturated in those visits: nothing
  is claimed from them.
* Predictions: `base`'s 0 to 5 a visit and about half asked before whole hold (4 of 11); `ask answered` came 2 times
  against `base`'s 4 asked-before-whole frames, in other visits (the arms do not share visits).

**Verdict (scope: 12 visits an arm, one simulator runner, the scheme's check visit; behaviour, no iPhone's time).**
Deciding at the ask's arrival removes the frames the fix still wrote twice because their ask waited behind a write:
none of `fix`'s were asked before the copy was whole, against 4 of `base`'s 11. What is left, 5 frames in 3 of 12
visits, is the page asking a frame the relay has already handed on.
