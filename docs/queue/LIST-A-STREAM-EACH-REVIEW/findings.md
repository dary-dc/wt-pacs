# LIST-A-STREAM-EACH, reviewed blind

2026-12-31, LIST-A-STREAM-EACH-REVIEW (session `tud2S2K4`; the work is `yizxFR3f`'s, none of it mine). Read:
`docs/queue/LIST-A-STREAM-EACH/page.md` (ledger, at `ea5d9c8359`), `claude/list-a-stream-each` at `07213739a6`
(PR 1112, draft, into `claude/ordered-list`), its rows `lab/want-message/rows/stream-each.jsonl` (305 rows: 300 visits and
5 of the exploratory r40 0 % cell) and `stream-each-two.jsonl` (6). Counted again by [`recount.py`](recount.py), written
without the row's reader (output: [`recount.txt`](recount.txt)). Labels: **read**, **derived**, **rerun**.

**Ends: fix rows** (`LIST-A-STREAM-EACH-FIX` and its review). The carrier does what it says on the server's side; the
verdict's second condition, the reader's tail, rests on the rounds run under the relay's one seed.

## The five questions of §Reviews

1. **The page before the first counted run: yes** (**read**). Protocol `da55d5ff6b` at 18:41:50 UTC; the first rows (the
   TWO check) at `2d0a716f06`, 19:03:57; block 1's first visit 19:04. The seed amendment (`fd9bbe6be6`, 20:15) came after
   block 1 and is stated as such on the page.
2. **The rows are what the page says: yes, but for one cell** (**read**). Arms TS/D/DS (A/L/S), one tree and the same flags
   for all; Williams order by round, the arms' order alternating within each round; FLICK c725 3 % rounds 0–11 without
   `seed` (the one seed), 100–107 with their own; every later cell seeded but FLICK c725 1 % round 0 and FLICK r150 3 %
   (all twelve, the one seed, as the table says). r40 0 %: 4 visits of L in the rows, the page says 3 (stop p50 1518, not
   1521).
3. **The numbers recompute: yes, but for TWO** (**derived**). Every cell's held count and every hold of §4's table come
   out the same from my own reading (the last `want` before the stop's frame, against the server's last `list read`
   after it, no upper bound at the stop): 13/40 L and 0/40 S over the lossy c725 flicks, 5 of 40 a frame late on L.
   **TWO:** L's second list was read 108, 131 and 136 ms after *its own* write (held 88–116 ms, less one way); the page's
   131/154/158 and "held 111–138" are from the *first* list's write. S's 20 ms is from its own write. Kind unchanged.
4. **The claim inside its fixtures: not quite.** §6 takes the first outcome, whose rule asks for the held share beyond the
   interval *and* the stop's tail on the short-frame link. Split by seed (**derived**, one-sided Fisher):

   | lossy c725 flicks | L held | S held | p | a frame late L / S | p |
   | --- | --- | --- | --- | --- | --- |
   | all (40 a arm) | 13 (20–48 %) | 0 (0–9 %) | < 0.001 | 5 / 0 | 0.027 |
   | own seed (27) | 6 (11–41 %) | 0 (0–12.5 %) | 0.011 | 2 / 0 | 0.25 |
   | the one seed (13) | 7 (29–77 %) | 0 (0–23 %) | 0.003 | 3 / 0 | 0.11 |

   The held share passes the page's own rule on the independent rounds alone (L's point, 22 %, above S's interval). The
   reader's tail does not: 3 of the 5 frame-late stops are one-seed rounds, and on own seeds 2 against 0 is chance. The
   one-seed rounds share one drop sequence by packet index, so they are not 13 independent draws (the page's own §5
   finds that cell's share moved with the seed, p ≈ 0.02). The verdict's "the stop's tail on c725 showed it" and the
   owner paragraph's "5 of 40 flicks with one lane and none with a lane each" are therefore **not shown beyond chance on
   independent losses**; the server-side claim stands.
5. **An arm below its best: not shown, one doubt** (**read**). A, L and S share the build and flags. S's page writes a list
   overtaken during a slow open onto the stream just opened, then opens one more for the newest (`session.ts`
   `sendList`; the test `aSlowOpenIsNeverOvertaken` pins `uni:1,uni:3`), while `docs/WIRE.md` §A stream for each list
   says "only the newest is sent". Taking the waiting list *after* the open resolves sends one list, not two, and makes
   code and WIRE.md agree. Whether it touches S's slower cells is the cause row's to read (its option 3).

## Code (§Reviews for code)

* **Rerun** (this container): the page's tests (`client/transport/ts/test/run.mjs`) pass; the server's
  `a_list_on_an_older_stream_read_late_is_dropped` passes, `transport::server::tests::` 83 pass. Not rerun:
  `link_impair_check.sh` (its timing checks fail on the base here, as the row said).
* **Mutants redone, my own:** page — one open at a time removed, the waiting list cleared unconditionally, lists back on
  the control stream, the retry removed: each fails a test. Server — the newest check removed, the newest never kept,
  uni lists not forwarded: each fails the new test.
* **Blocker for any merge:** `client/transport/ts/manifest.sha256` was not repinned. The rebuilt `dist/session.js` equals
  the committed one (`a4fabe15…`), the manifest still names the base's (`2a94069d…`): the gate's "session.js rebuilt to
  its pin" step fails on the branch. CI did not run (the PR is into `claude/ordered-list`).
* **Nothing outside the brief** (**read**, `git diff origin/claude/ordered-list...07213739a6`): the carrier, the relay's
  levers, the trial's rig and the rows, WIRE.md, the evidence page, the line doc (12 273 bytes, within 12 288). Comment
  budget ok.
* **Minor:** `read_lists`' `JoinSet` is never joined, so each list's finished task is kept for the session's life (one
  entry a list); `tokio::spawn` with the session's abort, or `try_join_next` in the loop, does not keep them. The order
  between a list on its own stream and a `request_frame`/`end_stream` on the control stream is no longer the page's;
  WIRE.md does not say what the server does when they cross (not measured, not seen).

## Fix rows appended

`LIST-A-STREAM-EACH-FIX` and `LIST-A-STREAM-EACH-FIX-REVIEW` in `docs/queue-list-2026-12-30.md`, after the cause row's
review (the rerun times the carrier as that row leaves it).

## For the owner, in plain words

The work was done in the right order and its numbers are what its rows say. A lost list really does hold the next one
back on one lane and not with a lane each: that part holds, even counting only the runs where the losses were drawn
fresh. What does not hold yet is the claim that you would *see* it: of the five flicks where the picture came one frame
late on one lane, three were runs that repeated the same pattern of lost packets, and on the fresh runs it was two
against none, which chance gives easily. So "a lane each saves a reader a frame on about one flick in eight" is not
shown. One more run of the same two cells with fresh losses settles it; it is queued after the row that explains why a
lane each was sometimes slower. Two smaller things: a file the gate checks was not updated, and the page's small
lab case quotes the wait about 20 ms too long. Nothing here changes what you would decide today: the proposal stays
provisional.
