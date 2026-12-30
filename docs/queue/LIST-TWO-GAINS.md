state: done
started: 2026-12-30 19:25 UTC
heartbeat: 2026-12-30 19:43 UTC
by: 7qoCsj3L
outputs: claude/list-two-gains 51e380da1, PR 1100 (draft into claude/list-finish-or-cancel); docs/queue/LIST-TWO-GAINS/page.md

## Resume

2026-12-30 19:41 UTC: Evidence page written and pushed (claude/list-two-gains 74e2d8c61). Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LIST-TWO-GAINS/gate.log), copy page to ledger, draft PR into claude/list-finish-or-cancel, ledger.py done
2026-12-30 19:38 UTC: All runs pushed (two-gains, acked, send-window-S on claude/list-two-gains). Next: write §4-§8 + owner prose in docs/design/evidence/list-two-gains.md, line doc docs/lines/transport.md, copy page to ledger, draft PR into claude/list-finish-or-cancel, gate
2026-12-30 19:35 UTC: Arms run (two-gains.jsonl/txt pushed on claude/list-two-gains). Next: step 4, acked vs again: node lab/want-message/model/run.mjs ARMS=S,S+acked,list+4,list+4+acked SEEN=x ACKDELAY=y; then write §4-§7 of docs/design/evidence/list-two-gains.md
2026-12-30 19:29 UTC: Theory and predictions pushed (claude/list-two-gains 8912d8c77, ledger page). Next: model arms T+shallow, list+4, twice acked, ackDelay/seen, c725q, OPEN-SCROLL in lab/want-message/model; run node lab/want-message/model/run.mjs ARMS=T,T+shallow,list+4,S,list > two-gains.jsonl
2026-12-30 19:25 UTC: claimed. Next: the brief.

## Result

Done 2026-12-30: the two gains apart, in the model of `claude/list-finish-or-cancel` with four arms on r40, r150, c725 and c725q (c725 with `bbr-bound`'s measured 51 ms queue as a fixed window), a scroll during the opening fill added; theory and predictions pushed first (`8912d8c77`). Page: `docs/queue/LIST-TWO-GAINS/page.md` (the branch's `docs/design/evidence/list-two-gains.md`).
* **The list alone** (four frames unacknowledged) is never slower than today on a 2 MB gesture and 0.3–0.9 s faster on jumps, bursts and r150's flick (the server picks at the write, today's page at the ask); on 600 small frames it idles the link, twice S's time at r150 and c725. Prediction 1 held on 17 of 18 cells, refuted at r150 FLICK in the list's favour.
* **The shallow buffer alone** changes no wait on any gesture (today's page already holds its asks to four) and costs 0.5 s on the opening scroll; its own gain is bytes: today's opening frames sent twice fall to none (scroll) and from 41–141 to 2 (small frames).
* **Together** (S): 1.3–2.6 s off today's stops at r40 and r150; 0.1–0.3 s at c725q; at c725 under Cubic one frame behind today, since L never binds there: quinn's send window at 2 MB (run after the predictions) gave c725q's figures and moved nothing else.
* **`again` over acknowledged:** quiche acknowledges on receipt, quinn's `stopped` "not necessarily the processing of it" (sourced); in the model acknowledged sends 13–95 frames twice when the page sees a frame 10–50 ms after the browser acknowledges it, `again` none; no frame failed to come under either.
* **SMALL:** the model lacked the downloader's `forgetEnded`, the rows' jump time and window, and a 3 MB in-flight cap at the opening; with them it gives c725's jump in both arms and today's bytes twice at r40 and r150 (1.09, 1.07 against 1.08, 1.07); still not r40 today's slow mode, r150's jump, c725 the build's 1.072.
* Model fixes, named after the predictions: the server reads every arrived message (moved S+deep's flick, corrected in place in `list-finish-or-cancel.md`); `acked` judged at a list's arrival. Nothing here needs a fix row: the faults found were the model's and are fixed, and today's double send already has its fix (`claude/fill-frames-twice-release`).
* Scope: a model, one visit a cell, fixed windows standing for Cubic and `bbr-bound`, fitted send windows, no loss, no decode, no phone; no time here is a reader's. Proposed `LIST-DESIGN` lines in the page's last section, not edited there.
**For the owner:** take the list and the shallow buffer together, with `again`; and under any controller that floods the queue, lower quinn's send window too (2 MB in the model). The trial decides.
