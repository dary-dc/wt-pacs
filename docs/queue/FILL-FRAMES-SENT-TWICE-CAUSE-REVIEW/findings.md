# FILL-FRAMES-SENT-TWICE-CAUSE-REVIEW: findings

Blind review, 2026-12-28, of `claude/fill-frames-sent-twice` `7116106679` (draft PR 1090 into
`claude/iphone-scheme-check-stall`), against the brief, its plan and §Reviews of `docs/queue-measure-2026-12-22.md`.
The reviewer wrote none of the work. No new run.

**Verdict: no blocker. Ready to merge: `claude/fill-frames-sent-twice`, `7116106679`.** M1 and m2 go to the appended row
FILL-FRAMES-ASKED-THEN-ACKED (and its review), by the same-day rule; m3 and m4 are minors.

## What was rechecked

* **Twice-sent frames, run 52200230052, recounted from `relay.log`** with `recount.py` (here, written for this review, not
  `twice.py`): 26 relay sessions; **181 frames twice, 181 of them asked by the page in that session**; every one under the
  fill's k (`fill_misses` in `server.out`, by session order); no asked frame at or over k came twice; 19 asked frames under k
  came once, in sessions 2, 9, 15, 17, 18, 19, 21. All as the page says (*measured*, recomputed).
* **The side named, read against the source.** `client/transport/ts/frame-session.ts` `deliver` settles an ask's waiter
  by frame index whatever stream brings it, so the fill's copy answers the ask; `downloader.js` `askFor` asks only a frame
  that is not being read and not in hand, and the page cannot see what the server has queued. On the server, at
  `d88c05ddec`, `pipeline.rs` `serve` reads and writes an asked frame on a new stream whatever the fill wrote, and
  `link.rs` `send` returns once quinn holds a fill frame's bytes. The server's (2) stands (*read*).
* **The test fails on the parent.** `an_ask_finishes_ahead_of_the_fill_queued_before_it` with `link.rs` and `pipeline.rs`
  at `d88c05ddec`: "frame 63 carried 2 times, 65 streams in all". At the tip: passes. Mutants redone: re-rank skipped but
  write skipped → "frame 63 was not among the frames the first datagrams carried"; the fill stream never kept → "carried 2
  times". Both fail, as the page says.
* **Counts of run 52209410254 recomputed** another way: each visit's bytes from `path.jsonl` inside its own server
  process's window (`server-N.out`, first to last log line), not the relay sessions' windows; frames twice from
  `recount.py`'s rule per `visits.txt` session range; `ask ranked up` counted in `server-N.out`. Every visit's three
  numbers equal `counts.txt`; `base` 0 to 14 (median 7), 1.041× to 1.290× (1.157×); `fix` 0 to 4 (median 0), 1.023× to
  1.100× (1.042×), ranked up 4 to 7. 24 of 24 visits `exact` 56, `inexact` 0 (`rows.jsonl`). The arms' order is
  `random.Random(20261227 + pair)` as the protocol says (recomputed, equal to `visits.txt` and `rows.jsonl`). The
  protocol commit `3981210102` (02:11:51Z) is an ancestor of the run's `072562f9d6`; the run started 02:25:51Z; the
  protocol's text is unchanged since but its heading. Both arms were built the same way (workflow lines 89 to 96; `base`
  is `d88c05ddec`'s `server/` on the tip's patched crates).
* **Merged onto the target's tip** `dcc6b77b79` (the target moved 10 commits since `d88c05ddec`): no conflict, merge
  `f98b288fd5` in a scratch tree. There: comment budget ok; line docs within 12 288 B; links 3 unresolved, all already on
  the target; `cargo test -p series-server` 193 passed, with `--features telemetry` 199 passed; `--no-default-features
  --all-targets` checks (its three warnings predate the change). `scripts/gate.sh --quick --no-browser` stops at its
  prerequisites here (no WASM build), so the gate did not run whole; CI ran none on the tip (no check run). Log:
  `hand-checks.log`, `gate.log`.
* **Nothing outside the brief**: `server/src/transport/{link,pipeline,server}.rs`, the measuring job and its scripts
  (`fill-frames-sent-twice.yml`, `named-link.sh`, `serve.sh`), the evidence page and its rows, and one line each in
  `WIRE.md`, `transport/design.md`, `scheme-check-stops-short.md`, `lines/transport.md`. The simpler form: none found;
  keeping the fill's stream by frame until its ack is the least state that lets an ask move it instead of copying it.

## M1: the residual's reading is wrong for 6 of its 11 frames (*measured*, run 52209410254's rows)

The page (§results, "What the fix leaves", and the verdict's last sentence) says each frame the `fix` arm still sent
twice had its fill copy "already whole at the relay, so acknowledged, when the page asked it", an ask "after the relay
already holds the fill's copy". From `relay.log` and `server-N.out` (one host clock):

| visit | frame | page's ask at the relay | relay has the fill's copy whole | server writes the ask |
|---|---|---|---|---|
| 3 | 7 | 02:41:57.171 | 57.329 | 58.782 |
| 14 | 3 | 02:49:50.476 | 50.691 | 51.028 |
| 16 | 5 | 02:51:32.483 | 32.561 | 32.636 |
| 16 | 6 | 02:51:32.483 | 32.637 | 32.653 |
| 17 | 6 | 02:52:19.392 | 19.544 | 19.665 |
| 22 | 11 | 02:56:22.989 | 23.692 | 25.563 |

In these 6 the ask reached the relay *before* the fill's copy was whole there; the server served the ask 0.15 to 2.57 s
after it, by when the copy was whole, and wrote the frame again. The other 5 (visit 3 frames 5, 6; visit 22 frames 8, 9,
10) are as the page says: the relay had passed the copy to the page 0.41 to 1.66 s before the page asked. So the residual
is two causes, not one: (a) the server decides at serve time, not when the ask arrives, so an ask queued behind others
finds its fill copy acknowledged and copies it; (b) the page asks a frame the relay has already handed on (the scheme's
hop). (a) is the server's and was in scope. Not a blocker: the fix's verdict (outcome A) stands on the median either way.

## m2: the forgetting path has no test, and a stop can race it (*read*, *theory*)

Mutant D, `forget_acked` never removing a frame from `unacked_fills`, passes every server test: nothing tests that an ask
after the fill's stream is acknowledged or stopped is written again. With quinn 0.11.19 an acknowledged stream is freed,
so `set_priority` errs and the frame is written (*read*, `quinn-proto` `streams/mod.rs` `set_priority`), and D may be
equivalent for that case. A stopped stream is not freed (`streams/state.rs` `received_stop_sending` marks it stopped);
if the peer's stop and its ask for that frame are read before the `stopped()` task is joined, `ranks_up` re-ranks a
stopped stream, writes nothing, and the ask waits for its timeout. No client path is known that stops a fill stream and
asks its frame at once (`frame-session.ts` cancels only a stream left unread, after its frame failed); *not measured*.

## m3 (minor): one prediction not reported

The protocol predicted `fix` "as many `ask ranked up` as `base` has frames twice"; the results give the counts (4 to 7
against 0 to 14, median 7) and do not say whether that held.

## m4 (minor): the old choices not grepped

§Rules of this file, "A new figure reaches the old choices": the page names no grep of `docs/client`.
`docs/client/evidence/exact-frame-behind-the-fill.md` lines 53 and 115 to 116 count P's 1.6 to 2.3 MB "sent twice", frames
an ended run had in flight and asked again; whether they are re-asked by `request_frame` (then this fix moves them) or by a
new fill (then it does not) is not said. Folded into the appended row.
