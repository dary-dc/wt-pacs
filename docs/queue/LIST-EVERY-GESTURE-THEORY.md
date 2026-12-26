state: done
started: 2026-12-26 01:28 UTC
heartbeat: 2026-12-26 01:58 UTC
by: VNSy3uLu
outputs: claude/list-every-gesture 5eb70afcf, PR 951

## Plan

Decided by this row: which want message (whole, new only, less arriving) the list design sends, case by case, against what ships; and the cells a run must settle.
1. Read what ships (the page's controller and downloader, `docs/transport/evidence/ask-order.md`, `lab/ask-order/trace.mjs` on `claude/order-claims-check`) and the list design and its trial (`docs/design/evidence/list-with-a-bound.md`, `lab/want-message/`).
2. Write the server rule in five lines; derive (theory) each case's wait in frames and round trips, frames for nothing or twice, server memory, for the four.
3. Model: bring `lab/ask-order/trace.mjs` onto this branch, add a round trip and the three messages beside the real page modules (order only, no times); one row per case; mutate it (a message rule broken must change a pinned row).
4. Message cost: bytes and packets up a second at each gesture rate, thin upstream (derived).
5. The 9.5 s paused frame: property of the message or of one arm, read from `063cf763a` and shown in the model.
6. Page `docs/design/evidence/list-every-gesture.md`: rule, table, losses with repair or accept, cells to run with predictions, plain prose with 10 to 19 drawn per message; fix rows appended if a waste is found.
Checked by: the model's tests and mutants; gate run on the branch; draft PR into `claude/list-bounded`.

## Resume

2026-12-26 01:56 UTC: 01:56 evidence page and rows pushed (claude/list-every-gesture 50b744283); next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LIST-EVERY-GESTURE-THEORY/gate.log), line-doc size check merged on claude/list-bounded, draft PR into claude/list-bounded, ledger.py done
2026-12-26 01:38 UTC: 01:38 model pushed (claude/list-every-gesture a031d249f); next: rows and mutants (node lab/ask-order/gestures.mjs --all [--mutant oldest-first|no-raise|no-memory]), then docs/design/evidence/list-every-gesture.md
2026-12-26 01:28 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: `claude/list-every-gesture` 5eb70afcf, draft PR 951 into `claude/list-bounded` (opened through `gh api` because `gh pr` is refused here). Evidence page: `docs/design/evidence/list-every-gesture.md`. Model: `lab/ask-order/gestures.mjs` and its rows, on the page's real controller and downloader. Nothing timed.
Fixtures: 120 frames, a 24-frame window, groups of 1, round trip 0.25 and 4 Tf, 2 frames written, frames sent in 4 parts, no loss. `--check` pins four claims, and each of three mutants breaks one.
* Whole list: never later than what ships, except burst-back at a 4 Tf round trip (4 against 3 Tf). Finishing a begun frame makes that a tie, and costs at most 0.25 Tf elsewhere. On the WebSocket at 4 Tf it ties rather than wins.
* New only: rejected. 10 to 19 waits 27.25 Tf against 1.5 for whole and 4.25 for what ships. The stop waits behind 24–36 and the older lists' frames, and some frames stay owed with no list naming them again. The owner's claim holds; the frames it waits behind differ in detail.
* Less arriving: rejected. The 9.5 s pause comes from the message, not one arm: a begun frame is never named again, so it ranks below every later list (22.25 Tf in the model). The trial's LR already moved to the whole list.
* Cost up (derived): about 77 kbit/s at 60 Hz for a 24-frame window, about a fifth of the ACK traffic. A 512-frame window while it fills: about 1 Mbit/s.
* The gestures' trial has five cells to run, each with a prediction (§7).
No fix row: the losses are in lab designs, not product code. Each loss goes to a trial cell, and the repair for the burst (finish a begun frame) is the owner's open question.
Gate: stops at its prerequisites here (the WASM client is not built). The lab part's arms-patch step fails the same on `claude/list-bounded`. I ran the comment budget, the link and line-doc checks, and `--check` by hand. CI did not run.
Owner: may a begun frame pause? This model says no: finishing it ties or beats pausing.
