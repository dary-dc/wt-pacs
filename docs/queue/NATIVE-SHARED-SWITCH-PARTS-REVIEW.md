state: done
started: 2026-12-24 01:24 UTC
heartbeat: 2026-12-24 01:44 UTC
by: 7sPfydgy
outputs: docs/queue/NATIVE-SHARED-SWITCH-PARTS-REVIEW/findings.md (ledger 1ce505f3c); reviewed claude/native-shared-switch-parts 1847dba7b, PR 788, not merged

## Plan

Blind review (§Reviews, code) of PR 788, `claude/native-shared-switch-parts` 1847dba7b against `claude/native-nearby-depth` 2f8e2b6ad.
1. Brief vs work: the seven shared parts of switch-cases.md §4 are in client/native, taken from lab/switch-client, no more; nearby's frames untouched; nothing in the browser's client.
2. Claims rerun: client/native and lab/switch-client tests here; the shared-parts summary recomputed from the raw rows (runs.tsv, rows, cpu.tsv) with shared_parts_rows.py and independently.
3. Mutants redone: each of the 11 named mutations reapplied, the test seen to fail; one more of my own on redial.rs.
4. Page pushed before the run (7e5463048 before run 51476455108's start); the workflow's rules (push-only, contents: read, pinned actions).
5. Simpler form looked for in redial.rs and transport.rs; comment budget; gate --quick --no-browser on the tip; CI's run read.
6. Findings to docs/queue/NATIVE-SHARED-SWITCH-PARTS-REVIEW/findings.md; end "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-24 01:37 UTC: mutants redone: 8 of the row's kinds killed, 3 of mine survive (a frame restarting the tries, moved resetting them, a refused fill's range); lab suite at the tip failed 6 of 8 runs here, the base 0 of 3, interleaved: more rounds running (task bi2civhxb); no CI gate ran on this branch. Next: findings.md, fix rows
2026-12-24 01:28 UTC: B1 shown (silent accepted sessions spend no try: 13 sessions, never GaveUp; test in scratch), M2 shown (a failed bind leaves nothing to dial again); rows recomputed: summary identical, 888/888 exact, 84/84 done; page 7e5463048 in the run's push. Next: mutants redone, lab tests, findings
2026-12-24 01:26 UTC: client/native lib tests green here (26, 1 ignored) at 1847dba7b in /tmp/rv; reading redial.rs: a candidate blocker (silent accepted sessions spend no try: the browser's 2026-10-03 defect again), test to demonstrate it next; then mutants, rows recomputed
2026-12-24 01:24 UTC: claimed. Next: the brief.

## Result

Blind review of PR 788 (`claude/native-shared-switch-parts` 1847dba7b): two blockers, not merged; NATIVE-SHARED-SWITCH-PARTS-FIX and its review appended. Findings: `docs/queue/NATIVE-SHARED-SWITCH-PARTS-REVIEW/findings.md`.
Holds: scope (nothing in the browser's client or nearby's code), the rows (summary.txt recomputed byte for byte; 888/888 frames exact, 84/84 native runs done), the page pushed before run 51476455108, 8 of 8 of the row's mutant kinds killed again.
B1: an accepted session that closes or stays silent spends no try, so a server that accepts and never sends is re-dialled for ever: shown, 13 sessions and no give-up in 15 s, where the browser gives up after 6 (the defect ARCHITECTURE.md corrected 2026-10-03). No trial cell reaches this path.
B2: the lab suite turned flaky at this change: `a_frame_slower_than_the_silence_is_no_change` failed 7 of 12 runs at the tip, 0 of 7 at the base, run alternately on one container.
M1: the tries' timing is not the browser's (1 s counted from the failure, not from the dial's start; the deadline doubles on every failure, 160 s by the sixth). M2: a failed bind leaves nothing to dial again (shown). M3: no CI gate has run on this commit (gate.yml does not cover this branch or PR).
m1: three surviving mutants (a frame resetting the tries among them); m2: `next()`'s write is not cancel-safe at a window's edge (theory); n1, n2.
The native line doc is on PR 788's branch, so the fix row updates it, not this review.
For the owner: the native client's new reconnect code works on every emulated switch the trial tried. But if the server accepts the connection and then sends nothing, it retries for ever and never tells the reader the image failed, where the browser stops after six tries. One fix row covers this and the rest. No decision is asked of you.
