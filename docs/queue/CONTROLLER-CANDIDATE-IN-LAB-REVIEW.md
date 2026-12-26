state: done
started: 2026-12-26 04:31 UTC
heartbeat: 2026-12-26 04:40 UTC
by: VsLXddE1
outputs: findings on claude/work-ledger ba4f2aa6d; PR 963 not merged

## Plan
Blind review of claude/controller-candidate cf33ad156 (PR 963) against its brief, its plan and §Reviews; not merged.
1. Code: the diff against claude/release-v0 stays inside the brief (lab-levers only, no default change); `cargo test` with and without `lab-levers`; the ten tests read against RFC 9406, RFC 9438 and draft-ietf-ccwg-bbr-04 as quoted (quotes checked against the sources).
2. Mutants: the twelve redone from the evidence's log, plus any the log misses (the bound's `>`, the round reset, the q* test).
3. Measurement: the page's protocol commit against the first counted row; the 41 rows recomputed into the page's table; the claim inside its fixture (one relay, iid, debug build); is the baseline arm below its best.
4. Simpler form looked for; lines carried recounted; the quinn-upgrade claim read from the trait's diff.
Blockers append a fix row and its review in the queue file; minors listed. Ends "ready to merge: branch, commit" or the fix rows.

## Resume

2026-12-26 04:34 UTC: 04:50 UTC: cargo test green with and without lab-levers on cf33ad156 (216/194). Next: mutants redone in /tmp/wt-cand, rows recomputed, findings to docs/queue/CONTROLLER-CANDIDATE-IN-LAB-REVIEW/findings.md
2026-12-26 04:31 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: blind review of `claude/controller-candidate` cf33ad156 (draft PR 963). Not ready to merge: two blockers, and CONTROLLER-CANDIDATE-IN-LAB-FIX plus its review are appended.
Checked: `cargo test` with and without `lab-levers` (216 and 194 pass); the twelve mutants redone and all caught; nine new mutants, of which five are caught and four survive (m1); every quote checked verbatim against RFC 9406, RFC 9438, draft-ietf-ccwg-bbr-04 and quinn 72f03d4; the 40 relay rows recompute to every number on the page; lines carried recounted (114 code). No default changed.
B1: the queue test lacks RFC 9406's 16 ms ceiling, yet its comment and test name the RFC (225 ms against the RFC's 216 at 200 ms). Above a 128 ms minimum RTT it skips more cuts (theory). The relay at 50 ms is unaffected.
B2: the only prediction pushed before the counted run (the plan, 03:54) said "near the link rate at 1 %". The run refutes it, yet the page marks 1 % "holds" against a model written as the run began. The 0.1 % "standing queue as designed" sentence misreads the rows (p50 1.1 against 17.2 clean).
Minors: m1 the trait's wiring is untested (clone_box covered by nothing); m2 two copies of the classifier; m3 the line doc loses a branch pointer.
CI on cf33ad156: native, lab, parts and deploy green; product gate still running when read. The full gate was not run here.
No line doc updated: a review row with no output branch.
Findings: docs/queue/CONTROLLER-CANDIDATE-IN-LAB-REVIEW/findings.md on claude/work-ledger ba4f2aa6d (with mutants.txt).
For the owner: the candidate's code does what it says, and its measurements are what the rows show. Two things need fixing first. Its "no queue" test drops the standard's 16 ms cap, which makes it pushier on long round trips. Its write-up also calls the 1 % result a confirmed prediction, when the forecast made before the run actually failed. Both fixes are small and need no new run.
