state: done
started: 2026-12-22 16:18 UTC
heartbeat: 2026-12-22 16:26 UTC
by: u9tXQRrX
outputs: findings on claude/work-ledger 311954d7f; PR 632 not merged; JUMP-WAIT-FIX appended

## Plan

Decides: whether PR 632 (claude/jump-wait, 0e5fd1813, into claude/htj2k-transports) is ready to merge, or which fix rows it needs.
1. The page was pushed before the first counted run: commit times of e558cdbeb/e939c902b against run 51080786196's start.
2. The rows are what the page says (arms, kinds, forms, rounds, seeded interleave); recompute the summary from the raw rows with the branch's script and by hand.
3. The claim stays inside its fixtures; H2/H3 arms not below their best; the rule (>=100 ms sooner on every form, fill and scroll not worse) applied as fixed.
4. Code: the diff against claude/htj2k-transports reread; the downloader test and contract clause rerun, the change mutated and the test seen to fail; nothing outside the brief; a simpler form looked for.
5. Docs: ADR corrected in place, design line, glossary names, comment budget.
Ends "ready to merge: branch, commit" or blockers with their fix row and its review appended.

## Resume

2026-12-22 16:19 UTC: 16:35 UTC: reading PR 632 (0e5fd1813) in /tmp/jw; code read (stopFrames, downloader call, contract clause); downloader test passes. Next: gate on 0e5fd1813, mutants, the page's push before run 51080786196, the rows recomputed
2026-12-22 16:18 UTC: claimed. Next: the brief.

## Result

Fix rows: PR 632 (claude/jump-wait 0e5fd1813) not ready to merge; JUMP-WAIT-FIX and JUMP-WAIT-FIX-REVIEW appended (findings: docs/queue/JUMP-WAIT-REVIEW/findings.md).
Holds: page e939c902b on the remote before counted run 51080786196; 960 rows as the page says, Williams order; summary.md and aa/ recompute exactly; J 0.70-0.92 s sooner (WT1) confirmed from the rows.
Code: stopFrames correct as read; dist matches a fresh build; downloader test and contract (TS 89/89, WS 71/71) pass; 6 of 9 mutants killed.
B1: the scroll is claimed unchanged (design T3, page plain words, line doc) but aa_rule says not conclusive (n=10, mdl 6.55 %); WT1's S medians are slower in 3 of 4 runs (c40 x1.022/x1.018, -0.29 s; c150 run 2 x1.038, refuting the page's own S prediction).
B2: the rule's scroll condition owed a decision: a scroll-only rerun, 20 rounds a run (mdl 4.4 %), page pushed first.
m1 waitedOn in the keep predicate untested; m2 the WebSocket's not-stoppable default and the per-envelope release untested; m3 "bytes sent twice" given as whole-visit packets.
Fixtures and limits: as the page's (dbts_b1, relay model at 20 Mbit/s, 40 and 150 ms, runners, Chrome 158, TS client only); nothing rerun on a runner here.
Gate: this container stops at the WASM prerequisite (wasm-pack absent, not installed); the steps above run by hand (handrun.md).
Owner, in plain words: the jump fix works (the far image shows about 0.7-0.9 s sooner), but the test could not tell whether it slows a plain scroll a little; one more, larger run of the scroll alone decides it before it is proposed.
