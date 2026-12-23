state: done
started: 2026-12-23 00:31 UTC
heartbeat: 2026-12-23 00:35 UTC
by: xg8VzXPo
outputs: findings docs/queue/APPLE-NETWORK-CHANGE-REVIEW/findings.md on claude/work-ledger; PR 680 not merged; fix rows appended

## Plan

Decides: whether APPLE-NETWORK-CHANGE's page (PR 680, `claude/apple-network-change` 2a77eaabd) stands as written, or which fix rows it needs. Not merged (the row's line).
Checks, simplest first, each by §Reviews:
1. Pre-registered first: the page at fe9aa98e0 against the first counted run 51186222014's start; predictions and protocol unchanged after but for results.
2. Rows are what the page says: cells, rounds, order, both runners, in lab/apple-network-change/rows/.
3. Recompute every number on the page from the rows (my own script), and the derived 0.2–0.56 s from the product's numbers it cites.
4. Sources: re-read the WebKit and Apple passages it quotes at the cited commit; verbatim, labelled theory/measured/derived.
5. Claims inside fixtures: loopback, lo0 address removal, Macs only, 3 rounds; no phone time quoted.
6. Arms at their best: WebSocket against WebTransport cell, and the native arm (`.handover`, own QUIC) argued fairly: two advocates, one for the web and one for native, from sessions that wrote none of it.
7. Nothing outside docs/ and lab/ changed; comment budget; links; CI's run on the branch read.
Ends: "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-23 00:33 UTC: pre-registration and rows checked; B1 found: every Safari close coincides with the page's first send after the cut (confound); next: budget/links, advocates' findings, findings.md, fix rows
2026-12-23 00:32 UTC: plan pushed; two advocates (web, native) running as subagents; next: pre-registration, rows, recompute, then findings.md
2026-12-23 00:31 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; one blocker, fix rows APPLE-NETWORK-CHANGE-FIX and its review appended. Findings: docs/queue/APPLE-NETWORK-CHANGE-REVIEW/findings.md (advocates for the web and for native, each a session that wrote none of it).
Holds (checked): the page was pushed at fe9aa98e0 before both runs, its protocol unchanged after; the rows are what it says (18 a runner, every frame exact) and byte-identical to run 51186222014's artifacts; every close time, the WebSocket times, the server's 5 + 5 time-outs and the derived 0.2-0.56 s (0.20-0.57) recomputed from the rows; the WebKit, Apple EU and Japan, MDN and WWDC22 quotes verbatim; the CI cell meets the file's rules; budget, links (3 pre-existing) and paths green.
B1: the run cannot tell "Safari closes when its path dies" from "Safari closes at its next send": the page asks at once after the cut, and in 11 of 12 closed rounds the close follows that ask by 2-8 ms (the twelfth fits Safari's own ACK). So "Safari tells the page at once", "D_wt about 0.1 s" and "every short loss costs a re-dial" (page and design.md line) are not shown; a `quiet` cell (nothing sent across the gap) is the fix's measurement.
Majors: M1 the 0.2-0.56 s is a floor, not the most a move saves, and S and D are not split on any device; M2 §4 omits .interactive, .aggregate and the better-path event; M3 an in-app WebTransport framing on Network.framework QUIC keeps the wire; M4 the web's best re-dial omits online/offline, a warm WebSocket, partial-frame resume; M5 a blip's re-dial cost is outside §5's sums. Minors m1-m6.
The top verdict ("must be native" does not follow, on L3 and the unknown Apple share) stands.
Not done: the transport line doc, which is on the work's branch, not this row's.
In plain words: the page's main conclusion holds, but its run showed only that Safari drops the connection the moment the page tries to send after the network address vanishes, not that Safari notices the loss by itself; one more small run on the same Macs settles that. Both advocates also found native's gain written as a ceiling where it is a floor, and the web's best reconnect written short.
