state: started
started: 2026-12-26 01:28 UTC
heartbeat: 2026-12-26 01:56 UTC
by: VNSy3uLu
outputs: claude/list-every-gesture 50b744283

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
