state: done
started: 2026-12-26 01:27 UTC
heartbeat: 2026-12-26 01:35 UTC
by: FEnAAZYS
outputs: findings docs/queue/COPIES-SOCKET-TO-SCREEN-REVIEW/findings.md on claude/work-ledger; PR 931 not merged; fix row appended

## Plan

Decided: blind review by §Reviews of PR 931 (`claude/copies-socket-to-screen` b68f3234c into `claude/app-docs-gather`); not merged.
1. Measurement: the protocol commit 8a67d1a43 precedes the counted run 51851180616 (commit times, run's head sha at 922998be9).
2. The rows are what the page says: recompute every ratio in the page and table.md from rows.jsonl (own script, not read.py).
3. Claims inside fixtures (one runner, Chromium headless, SwiftShader, one series); no arm below its best (warm-up, order, sizes).
4. Code: read.py test rerun and mutated; the bench's two mutants reproduced from their jsonl; nothing outside the brief changed.
5. The source table: spot-check file:line citations that can be checked here (client, OpenJPH vendored); engine lines checked by their quoted text where reachable.
6. Gate on the branch (scripts/gate.sh --brief); CI's state read.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file with their reviews.

## Resume

2026-12-26 01:29 UTC: 01:45 UTC: protocol-before-run checked, rows recomputed (match), code read; next: read_test mutants, gate on b68f3234c, findings file
2026-12-26 01:27 UTC: claimed. Next: the brief.

## Result

Done, not ready to merge: PR 931 (`claude/copies-socket-to-screen` b68f3234c into `claude/app-docs-gather`), blind review; findings in `docs/queue/COPIES-SOCKET-TO-SCREEN-REVIEW/findings.md`.
Holds: protocol 8a67d1a43 pushed before the counted run 51851180616 (the setup run stopped at its mutant step; 922998be9 changes the mutant only); every figure recomputed from rows.jsonl by my own script (280/280 exact; per-frame pricing gives the copy out 14.9 % vs 14.6 %, the paired fresh-buffer share 11.7 % vs 12 %); read_test passes and fails on three read.py mutants; both bench mutants' files show what the page says; client line citations and two §3 sources match.
B1 (blocker): the pre-registered decision counts a copy as showing at 5 % of the decode "or [when] it is on the wait for a frame painted at once"; the verdict weighs only the 5 %. Rows 6 (the cache's slice) and 13 (the hash's copies), both removable by us, sit on that wait in the code, so "none shows" does not follow from the page's own rule.
m1-m6: memory-control's BYOB-for-WebAssembly.Memory sub-proposal missing from §3; an unlabelled theory in the verdict; the fixed ring named as remedy after the owner ruled a fixed ring out; "about ten copies" uncounted; the upload's scope; a doubled import.
Gate: stops at prerequisites (wasm-pack not in the container); its docs steps by hand green (3 unresolved links, the same as on the base); CI's gate did not run. The bench was not rerun.
Appended: COPIES-SOCKET-TO-SCREEN-FIX and its review (no new run needed).
In plain words: the measurement is sound and its numbers check out, but the page set itself two ways a copy could matter and only answered one; the fix row answers the other from the rows already taken.
