state: done
started: 2026-12-23 01:27 UTC
heartbeat: 2026-12-23 01:31 UTC
by: fXMdqCSQ
outputs: findings docs/queue/APPLE-NETWORK-CHANGE-FIX-REVIEW/findings.md on claude/work-ledger; PR 680 not merged; FIX-2 rows appended f2f523d4e

## Plan

Decides: whether PR 680 (`claude/apple-network-change` at the fix's tip) is ready to merge, or which fix rows it needs. Not merged.
Checks, simplest first:
1. Diff 2a77eaabd..tip: only the page, its rows, the quiet cell's lab code and workflow, design.md, the line doc; nothing else.
2. B1 correction in place: every line reading the close as Safari noticing the loss now reads "failed at its first send", disk-access §2's way.
3. Quiet cell pre-registered (35748ed1f) before run 51212532825's start (API created_at vs commit push time); protocol unchanged after.
4. Rows byte-identical to the run's artifact; rows are what the section says (arms, losses, rounds, seed, both runners); verdict recomputed with my own script.
5. The cell's code does send nothing from the cut until 1 s after restore (read the page code; a mutant if cheap).
6. M1-M5, m1-m6 against findings.md wording; m6's skip justified by the byte limit.
7. Links, comment budget; CI on the tip read.

## Resume

2026-12-23 01:30 UTC: 2026-12-23 01:30 UTC: findings pushed (n1, n2; all else holds). Next: append FIX-2 and its review to queue-measure, then done.
2026-12-23 01:27 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge, by two wording slips only; fix row APPLE-NETWORK-CHANGE-FIX-2 and its review appended (f2f523d4e). Findings: docs/queue/APPLE-NETWORK-CHANGE-FIX-REVIEW/findings.md. Reviewed: claude/apple-network-change 2a77eaabd..6cc8d62a2, PR 680.
Holds (checked): B1's correction in place with dated notes on every line the findings named but one; the quiet cell's section committed at 35748ed1f before the run 51212532825 (00:51:48, at 8688247a0, page and code in one push, the page first) and unchanged after but for its results; 3 rounds a cell an arm, seed 1223, both runners as briefed.
Rows: rows.jsonl, where.txt, page.log byte-identical to the artifacts, server.log identical with ANSI codes stripped (as stated); no ask between the cut and R+1 s in any of 24 rounds; every table range, the 0.50-0.51 s own close, the 0.026 s nearest frame and §2's corrected 0.002-0.012 s recomputed by my own script.
M1 to M5, m1 to m5 as worded; Apple's eight multipath and better-path quotes, MDN's online_event and PlatformHave.h re-fetched and verbatim; m6's skip accepted (the line doc is at the gate's 12 288 bytes). Links (3 pre-existing), comment budget, paths green; docs and lab only.
n1: §5 still asks for "the same early close on an iPhone", the retracted reading. n2: the quiet results say all 12 wt sessions ended "closed by peer" on the server; macos-26's six ended "stream reset by peer", each at the page's own close (the point, none timed out, holds).
Not done: the transport line doc, on the work's branch and at its byte limit.
In plain words: the fix does what the review asked. The new silent test was registered before it ran, its data are exactly what GitHub produced, and every number on the page checks out. Safari keeps the connection through a 3- or 20-second drop when the page sends nothing. Two sentences still need fixing: one still calls Safari's close "early", and one says the server logged every closed session the same way when one Mac logged them differently. Neither changes a conclusion. A small fix row and its review are queued.
