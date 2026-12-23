state: started
started: 2026-12-23 00:31 UTC
heartbeat: 2026-12-23 00:33 UTC
by: xg8VzXPo
outputs: (none yet)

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
