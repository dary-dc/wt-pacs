state: done
started: 2026-12-25 04:40 UTC
heartbeat: 2026-12-25 04:47 UTC
by: eJR8EHwy
outputs: claude/work-ledger: docs/queue/LIST-UNHELD-TRIAL-REVIEW/findings.md; LIST-UNHELD-TRIAL-FIX appended

## Plan

Decides: whether LIST-UNHELD-TRIAL's verdict (today's messages stay) and its numbers stand, or fix rows are owed. Not merged (the row says so).
1. Protocol before rows: the commit of `docs/design/evidence/list-without-a-hold.md` §1-2 is an ancestor of the first commit holding a counted row; diff the protocol between that commit and the tip (no rewrite after the rows).
2. Arms equal but for the message: diff `lab/want-message/run.mjs` and the server lever; every arm on the same relay, fixture, seed order, build; I is C+'s page plus the skipping server only; is any arm below its best (A* D_min, I's ask cadence).
3. Rows: recompute every quoted number (x bytes/needed, messages up, jump wait, slowest step) from `lab/want-message/rows/*.jsonl`; counts (128, one VOID) and the interleaving order.
4. Each refutation from §2 read against the rows: the cell, the threshold, the outcome; the claim kept inside the fixtures (one container, a relay overrun by the unheld arms).
5. Code: rerun the 4 server tests and 2 of the 6 mutants; nothing outside the brief changed (diff stat against the base).
Ends: "ready to merge: branch, commit" (for the record; the row is not merged) or fix rows with their reviews appended to the queue file.

## Resume

2026-12-25 04:43 UTC: 05:05 protocol before rows checked (d2094590d, additions only after); order balanced; summary rerun matches the table; found: I's x on r40 BURST likely the page dropping a finished frame no newer want names (frame-session.ts deliver). Next: server tests + 2 mutants, then findings.
2026-12-25 04:40 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25, blind. Reviewed `claude/list-unheld-trial` `ce02abf54` (PR 856); not merged, as the row says. Findings: `docs/queue/LIST-UNHELD-TRIAL-REVIEW/findings.md`.
Held: protocol pushed at `d2094590d` before the first counted row (`4066148f7`), only added to afterwards; arms in a balanced rotation every link, cell and round; the table recomputed from the raw rows by an independent script; the refutation code applies §2's bar as written; server tests pass with `lab-levers`, two mutants redone and caught.
B1 (blocker on the page's attribution, not on the verdict): the I arm's page throws away a whole frame that a newer want no longer names (`frame-session.ts` `deliver`, read), so a frame the server started and finished is written again when wanted later; arm A keeps it. Every r40 BURST I visit writes 3 frames twice (6.56 MB); x is 1.000 in every other cell but r150 BURST. So r40 BURST's x, and likely its sum (derived: 2.6 s of link time against a 1.2 s margin), are the build's; the page counts them as the list's.
Verdict stands: the list unheld does not replace today's messages (RETURN's messages, both links; r150's jump by its started bytes), scope one container, the relay at 20 Mbit/s, r40 and r150, 2.15 MB frames; no time is a phone's.
Minor: m1 a mutant lives (a page-stopped frame never leaves `OpenFrames`, `link.rs:160`; folded into the fix); m2 the messages refutation is a count (938 B against 740 B up); m3 a 78 MB rows file in the branch's history; m4 r150 overrun by the controller, as the page says.
Appended: LIST-UNHELD-TRIAL-FIX (B1 shown by a page test and corrected in place, m1's test) and its review. No line doc changed: this review has no output branch of its own and pushes only to the ledger. CI did not run; no gate run (no code written).
For the owner: the trial was run fairly and its verdict holds: your list, unheld, does not beat today's messages. One loss it was charged with, images sent twice on quick bursts, came from our test page throwing away an image the server had already finished, not from your list; that page will be corrected, and the verdict does not change.
