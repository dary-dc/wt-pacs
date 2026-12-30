state: started
started: 2026-12-30 19:25 UTC
heartbeat: 2026-12-30 19:41 UTC
by: 7qoCsj3L
outputs: claude/list-two-gains be92a6ed4; docs/queue/LIST-TWO-GAINS/page.md

## Resume

2026-12-30 19:41 UTC: Evidence page written and pushed (claude/list-two-gains 74e2d8c61). Next: gate (scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LIST-TWO-GAINS/gate.log), copy page to ledger, draft PR into claude/list-finish-or-cancel, ledger.py done
2026-12-30 19:38 UTC: All runs pushed (two-gains, acked, send-window-S on claude/list-two-gains). Next: write §4-§8 + owner prose in docs/design/evidence/list-two-gains.md, line doc docs/lines/transport.md, copy page to ledger, draft PR into claude/list-finish-or-cancel, gate
2026-12-30 19:35 UTC: Arms run (two-gains.jsonl/txt pushed on claude/list-two-gains). Next: step 4, acked vs again: node lab/want-message/model/run.mjs ARMS=S,S+acked,list+4,list+4+acked SEEN=x ACKDELAY=y; then write §4-§7 of docs/design/evidence/list-two-gains.md
2026-12-30 19:29 UTC: Theory and predictions pushed (claude/list-two-gains 8912d8c77, ledger page). Next: model arms T+shallow, list+4, twice acked, ackDelay/seen, c725q, OPEN-SCROLL in lab/want-message/model; run node lab/want-message/model/run.mjs ARMS=T,T+shallow,list+4,S,list > two-gains.jsonl
2026-12-30 19:25 UTC: claimed. Next: the brief.

## Result
