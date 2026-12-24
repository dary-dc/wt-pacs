state: done
started: 2026-12-24 06:19 UTC
heartbeat: 2026-12-24 06:26 UTC
by: 9kiYzVvd
outputs: review of claude/old-session-closed afb5c5a1d (PR 813); findings docs/queue/OLD-SESSION-CLOSED-REVIEW/findings.md

## Plan

Blind review of PR 813 (`claude/old-session-closed` afb5c5a1d into `claude/release-v0`) by §Reviews and the brief of
OLD-SESSION-CLOSED. Measurement: page pushed (c42397579) before run 51518379978's counted rows; the rows committed are what
the page says; the ratios (1.012/1.014/1.014, fill 120 s ÷ 118 s, the measured tree's 1.44–1.80) recomputed from the
committed raw rows; claims inside the fixtures (one emulator, one runner). Code: the diff read against the plan (the
simplest form: close on drop, the trials' loops unchanged); the test rerun and its mutant redone (drop removed must
fail); nothing outside the brief changed; the gate's native,lab parts rerun here; CI runs on the branch read. Ends
"ready to merge: branch, commit" or appends -FIX and -FIX-REVIEW.

## Resume

2026-12-24 06:22 UTC: 06:40 UTC: read PR 813 at afb5c5a1d; test rerun passes, mutant (drop removed) fails; ratios and sessions.jsonl recomputed from the rows, all match; page c42397579 is the run's parent. Next: scripts/gate.sh --parts native,lab --brief on afb5c5a1d (release-v0 8d8f81d40 is its ancestor, so the merged tree is the branch's), then findings and done.
2026-12-24 06:19 UTC: claimed. Next: the brief.

## Result

Done, no blocker: PR 813 (`claude/old-session-closed` into `claude/release-v0`) reviewed blind at `afb5c5a1d`.
Page `c42397579` is the parent of run 51518379978's commit, the branch's only run; predictions unchanged after it.
Every ratio recomputed from the committed rows: bytes ÷ twin 1.440/1.592/1.804 (measured), 1.012/1.014/1.014 (closed); `sessions.py` reproduces both `sessions.jsonl`.
The closed tree differs from PR 806's `91cd4ac4e` only by `Session`'s `Drop` and its test; no holder of a `Session` expects its connection to outlive it.
Test passes; mutant (drop removed) fails. Gate `--parts native,lab` green here (product part not run: no wasm-pack); line doc 10 767 bytes, within 12 288.
Fixtures: dbts_a1, one x86_64 Android 16 emulator on a GitHub runner, one host NAT, rate-only bucket; Compose only; behaviour, no phone timings.
Minors m1 to m3 (a miss on the measured tree's predicted 1.37–1.49 not reported; the mutant fails on who closed, not on an open connection; the test is at `Session`, not the loop): `docs/queue/OLD-SESSION-CLOSED-REVIEW/findings.md`.
For the owner, in plain words: the fix is right and small. When the app drops a connection it now hangs it up, and the rerun shows the extra download falling from 44–80% to about 1%. Nothing blocks merging.
Ready to merge: claude/old-session-closed, afb5c5a1d.
