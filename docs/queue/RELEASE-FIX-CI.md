state: done
started: 2026-12-01 17:26 UTC
heartbeat: 2026-12-01 18:02 UTC
by: nkZXSJF7
outputs: claude/release-fix-ci 6b9f97296, draft PR 455 into claude/eval-release (CI green)
## Resume
Done. Next by the queue: RELEASE-FIXES-REVIEW reviews PR 455 with the other RELEASE-* PRs.
## Result
CI's gate job on claude/eval-release 1fdb51eb7 (run 45963539616) was red with GATE OK: the unlisted line "SKIPPED the
pair's invariants: no writer to hold them against", printed by ingest/coded-frames/pair_contract_test.py beside its
own KNOWN GAP mark (ingest.py has no pair writer): a product gap, not a runner limit. e83ad8022 removes the SKIPPED
print; the mark stays and still fails the test once a writer lands (mutant: a fake writer gives "gap closed", 18
failures). No allowed-list change, no product code, nothing timed. Draft PR 455 into claude/eval-release.
Measured: CI run 46703603731 on 6b9f97296 green (gate GATE OK 888 s, "0 claims fail, 7 known gaps"; deploy ok);
local gate --quick green, 721 s (4-core cloud container; the pair step skipped there for lack of the ingest build).
Fixtures: CI's runner and its cached stacks (usb_cine, usb_cine_rgb, dbts_a1); pair_invariants() alone on a venv.
Open, not a blocker: ingest-optimal-quality 1 (yes) makes the Rust ingest the pair's writer, so T3 against ingest.py
may never run; moving T3 to the Rust writer is a follow-up (SIMPLIFY-AUDIT I2's neighbourhood).
For the owner: the release's CI was red although every test passed, because one test said "skipped" about a feature
that does not exist yet; it already recorded that as a known gap, so the extra word was a duplicate. Removing it
turns CI green without hiding anything: the test still fails the day the feature arrives.
