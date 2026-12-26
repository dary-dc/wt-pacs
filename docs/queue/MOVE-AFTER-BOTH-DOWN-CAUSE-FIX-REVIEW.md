state: done
started: 2026-12-26 15:52 UTC
heartbeat: 2026-12-26 15:55 UTC
by: 3RsfMPYs
outputs: claude/reconnect-move-by-case, 1cbe85068, PR 968 (reviewed, not merged); findings on claude/work-ledger 686a197f9

## Resume

2026-12-26 15:54 UTC: B1 marks read (§6, §9 rule, recommendation, design.md), M1 mutant rerun (fails, but by 3 ms, not the docstring's reason), m1-m6 checked, RFC quote verbatim, merged-tree size ok; next gate --quick, findings, done
2026-12-26 15:52 UTC: claimed. Next: the brief.

## Result

Done, blind, no blocker. ready to merge: claude/reconnect-move-by-case, 1cbe85068 (PR 968, into claude/reconnect-keeps-dead-wifi; not merged).
B1 closed: §6's move result, §9's table (one rule over every cell), the 0.20 s gain and the recommendation in reconnect-after-a-loss.md, and design.md's evidence line, each say one address at the server (the kept branch), the new-address gain labelled theory; nothing rerun; no other doc restates them.
M1 closed: the new test fails with the cap removed (rerun: 0.655 != 0.651875); all of lab/reconnect-by-case's tests pass.
m1–m6 as worded; RFC 9002 §5.3's two sentences checked verbatim; nothing else changed (5 files).
Minors for the gathering row: the test's docstring claims the uncapped value stays near 30 ms, but on its input quinn's guard keeps the sample whole (0.655), so the mutant dies by 3 ms; moving the last ACK to 5.30 s makes the claim true (checked: 0.661 against 0.038). §6's plain prose and Scope do not name the one address. docs/queue/MOVE-AFTER-BOTH-DOWN-CAUSE-FIX-REVIEW/findings.md.
Gate: stopped at its prerequisites (no WASM build here, gate.log); comment budget ok; line docs within size on the merged tree; CI ran no gate (PR 968's base is not a release branch).
Fixtures: none run; the reviewed rows are the Android 16 emulator and network namespaces on GitHub runners; no time is a phone's.
For the owner, in plain words: the fix does what the review asked. Every result where moving the connection won or lost now says it was measured with the server seeing one address, which a real phone's change does not give, and the smaller gain expected on a phone is marked as theory. The missing test now exists and catches the bug it was written for, though its description overstates by how much; a later cleanup can tighten it.
