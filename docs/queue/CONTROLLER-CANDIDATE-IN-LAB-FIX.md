state: done
started: 2026-12-26 04:42 UTC
heartbeat: 2026-12-26 04:49 UTC
by: PxovCd2S
outputs: claude/controller-candidate, 75e913092, PR 963

## Resume

2026-12-26 04:46 UTC: B1 d003f2b47 (clamp 4–16 ms, tests 20/80/200, 6 mutants caught: docs/queue/CONTROLLER-CANDIDATE-IN-LAB-FIX/mutants.txt, uncommitted in /tmp/wt-ledger). B2 71719a502 (evidence §1/§3/§5 corrected in place, line doc). Next: gate --brief --log, correct CONTROLLER-CANDIDATE-IN-LAB.md Result line, PR 963 body, done.
2026-12-26 04:45 UTC: B1 code pushed at 17eaee60d (clamp 4–16 ms, tests 20/80/200 ms), 6 mutants caught (docs/queue/CONTROLLER-CANDIDATE-IN-LAB-FIX/mutants.txt). Next: evidence §2/§3/§5 for B1 and B2, then gate, PR 963 body, done.
2026-12-26 04:42 UTC: claimed. Next: the brief.

## Result

B1 closed: `queue_threshold` is RFC 9406 §4.2's `RttThresh`, `(min/8).clamp(4 ms, 16 ms)` (d003f2b47); `the_threshold_is_rfc_9406s` checks 20, 80 and 200 ms (bars 24, 90, 216). Six mutants (ceiling removed, 32 ms ceiling, no floor, fixed 10 and 16 ms, min/4) all fail it: `docs/queue/CONTROLLER-CANDIDATE-IN-LAB-FIX/mutants.txt`. Line counts unchanged (147, 114 code). `lab/cc-classify` untouched.
B2 closed in `candidate-on-a-relay.md` (71719a502), corrected in place and marked: §5's table splits the plan's registered predictions (03:54) from the model's (04:05:50, after the run began); the 1 % registered prediction refuted (3.08 of 19.40); the model's agreement labelled after the fact; the 0.1 % queue sentence corrected from the rows (p50 1.1 against clean 17.2; p99 22.9 against 27.7). CONTROLLER-CANDIDATE-IN-LAB's Result line corrected in place. No new run; the relay rows are unaffected (50 ms: 6.25 ms either way, derived).
Fixtures: unit tests only (this container); the relay rows are the original row's (one 20 Mbit/s, 50 ms, tail-drop relay).
Checks: `cargo test` green with and without `lab-levers` (229, 206 passed); comment budget, unset settings, line docs within limits (branch merged onto `claude/release-v0` in a scratch tree, clean); `scripts/gate.sh` stops at its WASM prerequisite here, those steps run by hand (gate.log); the link check's 3 unresolved are in files this branch does not touch. CI on 75e913092 running when the row ended (parts green). PR 963 body updated.
For the owner: the candidate's "is there a queue?" test now uses the published 16 ms cap, so on long phone or satellite paths it no longer mistakes a queue for none; nothing changes on the link we tested. The page now says plainly that the one prediction written before the run was wrong, instead of counting a model written afterwards as a pass. Nothing for you to decide here.
