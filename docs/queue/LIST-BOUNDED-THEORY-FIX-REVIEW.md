state: done
started: 2026-12-25 16:45 UTC
heartbeat: 2026-12-25 16:59 UTC
by: JjtjeL9d
outputs: findings docs/queue/LIST-BOUNDED-THEORY-FIX-REVIEW/findings.md; claude/list-bounded 65689270a (PR 891) not merged; no blocker

## Plan

Blind review of `claude/list-bounded` 754de0bfb..65689270a (PR 891) against LIST-BOUNDED-THEORY-REVIEW's findings.
B1: each corrected place (list-with-a-bound §1 pt 1, §4 r40 JUMP, §7; list-without-a-hold §4 (a); protocol-metrics'
correction) read against `rows/unheld.jsonl` (recompute the drop-split medians) and `walk-fixed.jsonl` (13 832).
B2: read both quinn patches and the server's reading; build, run the accessor's unit test, redo its 3 mutants plus one
of my own; check the bound itself reads the accessor (not `udp_tx`). U's reading: recompute every figure the Result
quotes from `rows/unsent-check.jsonl`. Nothing else: the diff's every file against the brief (link_impair.py,
patch_crate*.sh, run.mjs). Simpler form looked for. Server tests with/without lab-levers, comment budget, gate
--quick; line docs on the target. Ends "ready to merge: branch, commit" or the fix rows; here "not merged".

## Resume

2026-12-25 16:59 UTC: 142a85acb: findings pushed; next: done
2026-12-25 16:55 UTC: accessor test passes; mutants: offset, 0, buffered() fail; retransmits added and first-stream-only survive (test gaps, minors); quinn-proto source read: discard() and retransmit() leave unsent exact. Next: server tests both features, patch checks, comment budget, gate --quick, line docs on target, findings
2026-12-25 16:46 UTC: B1 recomputed (table, 13 832/4 519 hold); U rows rerun: zero at f15 after 508/1 775 drops and 32.1 MB, not 1 635/2 640 and 40 MB; later U min 6.61 MB not 7.0 (minors). Next: build list-bounded in /tmp/claude-0/lb, run unsent test, 3 mutants + own, server tests both features
2026-12-25 16:45 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/list-bounded` 754de0bfb..65689270a (PR 891), not merged (the brief): `docs/queue/LIST-BOUNDED-THEORY-FIX-REVIEW/findings.md`.
B1 closed: r40 JUMP's drop split (A 2 418/901/1 038/2 512, I 2 814/899/901/900 ms) and r40 BURST at the fix (13 832, slowest 4 519) recomputed from the rows; every place corrected in place and dated.
B2 closed: quinn-proto's source read (retransmissions and resets leave `offset − unsent` exact); the accessor's test passes and fails on 3 of this review's mutants.
U's reading rerun on `unsent-check.jsonl` (n = 1 a link, not counted): 0 at both bursts' first begins, far over cwnd elsewhere: no drift.
Nothing outside the brief changed; server tests 195 / 226 (lab-levers) passed, comment budget and patch checks ok, line docs within size on the target. Gate --quick stops at prerequisites (no WASM here); CI did not run.
Minors, for the gathering row (no fix row: none moves a decision or costs a reader): m1 §3's check misquotes three figures (the zero was read after 508/1 775 drops and 32.1 MB, not 1 635/2 640 and 40 MB; later U 6.6–9.6 MB, not 7.0); m2 §1's table counts datagrams, labelled bytes; m3 the test has one stream and no loss (two mutants survive), the fix's mutants are unnamed.
For the owner: both mistakes are fixed and the numbers check out; the server's limit now reads the network library's own count of bytes waiting to go out, which resent packets cannot fool. A few figures in its check are slightly off and one test could be stronger; none changes the plan, so the trial can go ahead.
