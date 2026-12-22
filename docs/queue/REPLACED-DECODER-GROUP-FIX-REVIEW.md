state: done
started: 2026-12-22 20:15 UTC
heartbeat: 2026-12-22 20:25 UTC
by: 3LQTDqnX
outputs: claude/replaced-decoder-group, c683e86e6, PR 659 (reviewed, not merged); findings on claude/work-ledger

## Resume

2026-12-22 20:18 UTC: 2026-12-22 20:18 UTC: read c683e86e6 vs 574f52385; node suite green; B1 test fails on 574f52385 and on mutants removed / mark-then-return; M7,M8 killed; mutant 'index===0' survives (test covers group 0 only). Next: dispatch rig (ts), findings, done.
2026-12-22 20:15 UTC: claimed. Next: the brief.

## Result

Done: PR 659 (`claude/replaced-decoder-group`, `c683e86e6`) reviewed blind against the fix brief; no blocker, not merged.
B1 closed: `fromKeyframe` returns first on a keyframe; `aLostKeyframeSpendsNoReask` fails on `574f52385` (its 3 checks only) and kills the line removed and the mark-then-return mutants.
m1 closed by a test (M7, M8 now killed); m2-m5 closed as worded (once a group a visit; design.md one line; the retracted sentence struck in place, "a draft" gone; the counters' line in consumer.js). Nothing else changed.
Measured, this container (node stand-in decoders, headless Chromium; no phone, no throttled CPU): node suite green; dispatch and downloader rigs (ts) 7 of 7 runs each exit 0, two openjph-dependent dispatch checks skipped (no vendor fetched); comment budget ok; links: the base's 3.
Not run: scripts/gate.sh (no wasm-pack, nothing installed), the -wasm rigs; no CI ran on the commit (not a claude/release-* branch).
n1 (no row): the new test loses group 0's keyframe only, so an `index === 0` mutant survives; the shipped `isKey` line is right.
Findings: `docs/queue/REPLACED-DECODER-GROUP-FIX-REVIEW/findings.md`.
For the owner, in plain words: the fix for a group that lost its retry without retrying is right and tested, the doc corrections are in, and the branch is ready for you to merge.
ready to merge: `claude/replaced-decoder-group`, `c683e86e6` (PR 659).
