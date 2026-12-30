state: done
started: 2026-12-30 21:10 UTC
heartbeat: 2026-12-30 21:31 UTC
by: rpd46opR
outputs: claude/list-under-way-limit, fd01909a5, PR 1103

## Plan

The brief's own plan, made concrete. Decides the spec's §4 step 2 (the limit on what is under way) and what ORDERED-LIST-LIMITS-BUILD builds.
1. Theory, `docs/design/evidence/list-under-way-limit.md` on `claude/list-under-way-limit` (from `claude/list-two-gains` 6b5bc3e41): under way needed for a full link (the rate × the shortest round trip), what is only waiting (the rest), and each candidate at a jump by frame size (50 kB, 0.25, 2.1, 4.8 MB) and link. Candidates, simplest first: none (L alone); four frames; a fixed count of bytes (1 MB); quinn's own send window, set (2 MB; `Connection::set_send_window` exists, no patch); bytes that follow the rate and the shortest round trip (2 × in flight / srtt × min_rtt, from quinn's stats and the L patch). For each: what the server measures, patch or not, a rate fall, a round trip rise (quinn's min_rtt never expires), with the controller or against it. Sources quoted: RFC 9002, RFC 9438 §5.8, quinn 0.11.11 / quinn-proto 0.11.19 docs.
2. Predictions pushed, then the model's changes (a link-idle count arm-independent, bytes under way, a rate drop to a fifth at the gesture's middle, 0.5 % loss with a Cubic-like cut on c725 and none on c725q), then one grid: arms T, S, and S with each limit; links r40, r150, c725, c725q; cells of `run.mjs`; the four sizes; conditions base, drop, loss.
3. Verdict: the simplest never behind today on a gesture and never idling the link, or what each gives up; the owner's prose with a worked jump under each. Rules: interleaving is moot (the model is deterministic, one visit a cell); figures labelled model/derived/theory; grep `docs/app`, `docs/native`, `docs/client` for earlier figures of the bound.

## Resume

2026-12-30 21:30 UTC: 2026-12-30 23:05 UTC: page, rows, line doc pushed (claude/list-under-way-limit fd01909a5); ledger page copied. Gate stopped at its prerequisite (client WASM not built; building it installs binaryen: not done); comment budget, line-doc size, links (6 unresolved, the same 6 as the base) run by hand. Next: draft PR into claude/list-two-gains, then ledger.py done.
2026-12-30 21:23 UTC: 2026-12-30 22:15 UTC: model changes and the grid pushed (under-way.jsonl, 2436 visits, under_way.py). Next: read the rows, §3-§6 of docs/design/evidence/list-under-way-limit.md, the verdict, then the line doc and the ledger page.
2026-12-30 21:18 UTC: 2026-12-30 21:45 UTC: theory and predictions pushed (claude/list-under-way-limit 0cef06e49). Next: the model's changes in lab/want-message/model (limits unsent+frames/bytes/rate, link idle, drop/rtt/loss conditions), then run.mjs ARMS=T,S,S+4f,S+1MB,S+w2MB,S+rate over sizes and conditions into under-way.jsonl.
2026-12-30 21:10 UTC: claimed. Next: the brief.

## Result

Done. Page: docs/queue/LIST-UNDER-WAY-LIMIT/page.md (= docs/design/evidence/list-under-way-limit.md on claude/list-under-way-limit fd01909a5), draft PR 1103 into claude/list-two-gains. Theory and predictions pushed before any run (0cef06e49).
Model (2 842 visits; T, L alone, four frames, 1 MB counted by frames, quinn's send window 2 MB, a rate-following limit, and 4 MB after the predictions; four links, frames of 50 kB to 4.8 MB, as is / rate to a fifth / round trip x3 / 0.5 % loss): rows lab/want-message/model/under-way.jsonl.
Verdict (model): quinn's own send window, with L kept. It is a setting, needs no patch, never idles the link in any of 406 cells, and is never behind today except where L alone is too. At 2 MB, the Cubic-like c725 gets the short queue's stops (FLICK/JUMPS 400/337 ms; today 739/563; L alone 909/676). After a rate drop: 1.8 s against today's 3.5.
The others: four frames is today's figure under Cubic (739/563) and idles the link on 50 kB frames (up to 13 s on 600). 1 MB counted by whole frames idles a round trip after every larger frame. The rate-following limit overshoots, needs a patch, and with quinn's never-rising min_rtt idles the link 1-51 s after the round trip lengthens.
Prediction scores: 3 held whole; 1, 2, 4 and 7 held in part; 5 and 6 refuted. A model bug (the drop didn't slow packets already queued) was found in the first counted run, fixed, and the grid rerun.
Not the limit's: with 4.8 MB frames at 20 Mbit/s, TURN-CLOCK is a frame (1.9 s) behind today under every list arm. That is the finish rule's cost, already decided; no action.
Gate stopped at its prerequisite (client WASM not built; building it installs binaryen). Comment budget, line-doc size (12 288) and links (the base's 6) were run by hand. CI did not run.
Owner decision: the window's size, 2 MB (the model's best at 103 Mbit/s and below) or 4 MB (about a third of the jump gain given back, JUMPS 450 ms, but it fills 309 Mbit/s up to a ~100 ms round trip). A fixed window binds inside the field's fast tail, and this file runs no link over 103 Mbit/s, so a fast-link run decides it. ORDERED-LIST-LIMITS-BUILD can build the window as a setting either way.
