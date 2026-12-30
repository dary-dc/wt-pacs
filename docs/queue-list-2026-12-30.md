# 2026-12-30: the ordered list, its spec and what it lost

Opened by the list's session at the owner's word. The spec is [`queue/LIST-DESIGN/page.md`](queue/LIST-DESIGN/page.md), draft 2; a row that finds it wrong says so and proposes the line, it does not edit the page.
The rules of [`queue-measure-2026-12-22.md`](queue-measure-2026-12-22.md) §Rules of this file and what it refers to hold here unchanged. No row builds the list in the product.

Closes 2026-12-31 23:59 UTC. (Not later: `due.py` reads a row's `12-30` in the current year, so in January it would wait eleven months. A row left over is moved to a new file.)

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| LIST-LOSSES-TRACED | 12-30 15:00 | — | `docs/queue/LIST-LOSSES-TRACED/page.md` on the ledger; the model on `claude/list-losses-traced` from `claude/list-under-cubic` | 12-31 12:00 |
| LIST-LOSSES-TRACED-REVIEW | 12-30 15:00 | LIST-LOSSES-TRACED done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 20:00 |
| LIST-LOSSES-TRACED-FIX (appended by LIST-LOSSES-TRACED-REVIEW, 12-30) | 12-30 18:00 | — | B1 and m1–m4 of `docs/queue/LIST-LOSSES-TRACED-REVIEW/findings.md` on `claude/list-losses-traced`, PR 1098 updated; the ledger page copied again | 12-31 16:00 |
| LIST-LOSSES-TRACED-FIX-REVIEW (appended by LIST-LOSSES-TRACED-REVIEW, 12-30) | 12-30 18:00 | LIST-LOSSES-TRACED-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 22:00 |
| LIST-FINISH-OR-CANCEL | 12-30 15:00 | LIST-LOSSES-TRACED done | `docs/queue/LIST-FINISH-OR-CANCEL/page.md` on the ledger; the model's arms on `claude/list-finish-or-cancel` from `claude/list-losses-traced` | 12-31 20:00 |
| LIST-FINISH-OR-CANCEL-REVIEW | 12-30 15:00 | LIST-FINISH-OR-CANCEL done | blind, §Reviews; ends "holds" or fix rows; not merged | 12-31 23:00 |
| LIST-FINISH-OR-CANCEL-FIX (appended by LIST-FINISH-OR-CANCEL-REVIEW, 12-30) | 12-30 18:00 | — | B1 and m1–m5 of `docs/queue/LIST-FINISH-OR-CANCEL-REVIEW/findings.md` on `claude/list-finish-or-cancel`, PR 1099 updated; the ledger page copied again | 12-31 16:00 |
| LIST-FINISH-OR-CANCEL-FIX-REVIEW (appended by LIST-FINISH-OR-CANCEL-REVIEW, 12-30) | 12-30 18:00 | LIST-FINISH-OR-CANCEL-FIX done | blind, §Reviews; ends "holds" or blocked for the owner; not merged | 12-31 22:00 |

## Briefs

### LIST-LOSSES-TRACED

*Found (derived, 12-30, by the list's session):* the causes in `LIST-DESIGN/page.md` §7, from the landing order alone. The burst and the bytes sent twice are not explained.
*Question, one:* in each case where the built list was worse than today, which of its rules caused it, and does any loss remain under the spec's rules?
*Decides:* a loss that remains is the design's own, and the owner hears it before anything is built; one that goes is the build's.
*Plan, simplest first.*
(1) Rows only, nothing run: every kept visit of every cell where L is over T in `fixed-tip-gestures.jsonl` and `fixed-tip-small.jsonl` at `b16e123c4` (TURN-CLOCK r40 and r150; FLICK, JUMPS, BURST at c725; the bytes twice of SMALL c725 and of the three gesture visits):
the frames ahead of the stop's frame, and why each was, by the code (`server.rs` `steps`, `link.rs` `walk_priority` and `begin_after`, `planner.rs` `walk_step`, `open_frames.rs`). Correct §7's causes where they are wrong. Say which cells lost visits to VOID.
(2) A model: the page's real want code (`client/view/controller.js`, `store.js`, the downloader's `sendWant`) with a pretend link (rate, round trip, buffer) and a server loop written from the rules. **It must first give the landing orders of the rows** for today and for the build, or
it proves nothing: say where it does not. Predictions pushed before it is run. Then the build with one rule changed at a time: ranks first written first sent; begin only under the limit after a message; a shallow limit; `again` for the timer. Then the spec's §4 whole.
(3) The page: one table, case by rule, the loss gone or not; then what remains under the spec, by gesture and link, in frames ahead and in time *derived*. The gestures where the list won are run too: a rule that loses them is named.
*Limits to state:* `dbts_b1` padded and 600 small frames, three simulated links, `cubic-restart` and not the deployed `bbr-bound`, no loss, no phone. No time from the model is a reader's.
Ends with the plain-prose explanation for the owner.

### LIST-LOSSES-TRACED-FIX (appended by LIST-LOSSES-TRACED-REVIEW, 12-30)

*Plan.* Decided: nothing is rerun; the page's claims are scoped to what was shown. Simplest first: (1) §4 gains SMALL's row from `arms.txt` (r40 T 139, L 136, L+fifo 262, S 162; r150 T 236, L 232, L+fifo 444, S 264; c725 all 625) with the rows' medians beside it and the line that the model does not give today's SMALL (`check.txt` has none); (2) §5's "No stop under S is slower than today's", "none lost under S against today", the Result and the owner's prose scoped to the six gesture cells, and the list's SMALL wins (r40 126 against 1 160 ms; bytes 1.000–1.001 against 1.074–1.078 at r40 and r150) said not shown under S; (3) §4 names the second change after the predictions (SMALL's stop, the first step, as `under_cubic.py` `measure`); (4) m1–m4. Ruled out: making the model's SMALL match today's — only if (1)–(4) cannot be written without it. Checked by: the fix review recomputing each added number from `arms.txt` and the rows. Ends with the plain-prose explanation for the owner.

### LIST-LOSSES-TRACED-FIX-REVIEW (appended by LIST-LOSSES-TRACED-REVIEW, 12-30)

Blind, §Reviews: B1 and m1–m4 closed by the findings' words, each added number recomputed, nothing else changed. Ends "holds" or, the second round, blocked for the owner.

### LIST-FINISH-OR-CANCEL

*Decided by the owner, 12-30, to be tested:* a frame written is finished even if the reader has left it, since a shallow buffer should make that short, and a cancel wastes a disk read, a copy and the bytes sent.
*Question, one:* is there a link, a frame size and a gesture where pausing or cancelling saves the reader enough to be worth its code?
*Decides:* finish stays the rule; or pause, or cancel, replaces it, named with the case that pays and how common it is.
*Plan.* (1) Theory: the wait after a jump under each, from rate, round trip, frame size and L; then what each costs: server memory, disk read again, bytes sent for nothing when the reader comes back, code (what a reset or a changed rank needs of quinn, by its source at the
version we carry). Frame sizes from the series the repository names, lossy and exact; rates 5, 20, 100, 300 Mbit/s. (2) L: the least that keeps the link full, by the time to refill (wake, disk read cold and warm from the numbers in `docs/adr/disk-access.md`), and what the congestion window's growth asks of it;
whether the server must count the buffer itself (`quinn-proto-0.11.19-unsent-stream-bytes.patch`) or quinn's own send window can hold it, the simpler named. (3) The model of LIST-LOSSES-TRACED with the three as arms, all gestures. (4) Only if theory and model leave the choice open: a pre-registered trial on
the server, written and not run. Whether a shallow buffer alone takes most of the gain is answered with a share, not a word. Limits as above. Ends with the plain-prose explanation for the owner.

### LIST-FINISH-OR-CANCEL-FIX (appended by LIST-FINISH-OR-CANCEL-REVIEW, 12-30)

*Plan.* Decided: nothing already run is rerun; the 0.5 MB rows stand as pushed. Simplest first: (1) §5 states how §3's rule reads "no other cell", per frame size or across sizes, with the reason; per size, the case that pays is named (pause, 0.5 MB, r40 FLICK −221 and JUMPS −122 ms, no 0.5 MB cell slower, 1.000 bytes a byte, held 4.40–6.00 MB against 0.85–1.09) and the verdict changes accordingly, or says why that memory or a size-gated pause's code makes it not worth it; across sizes, it says a pause gated on frame size was not tried and what it would need (a mixed-size fixture); the Result, the owner's prose ("under a fifth" is false at 0.221 s) and the proposed §8 lines follow; (2) m1–m5, m4's two arms cited as the reviewer's, not pre-registered, or rerun from `review-arms.patch` and committed with their rows. Ruled out: a new pre-registered model run, unless (1) cannot be written without one; then its predictions are pushed first. Checked by: the fix review recomputing each added number from the `.txt` and rows. Ends with the plain-prose explanation for the owner.

### LIST-FINISH-OR-CANCEL-FIX-REVIEW (appended by LIST-FINISH-OR-CANCEL-REVIEW, 12-30)

Blind, §Reviews: B1 and m1–m5 closed by the findings' words, each added number recomputed, nothing else changed. Ends "holds" or, the second round, blocked for the owner.
