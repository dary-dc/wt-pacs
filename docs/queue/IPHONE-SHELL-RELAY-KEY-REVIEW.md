state: done
started: 2026-12-28 15:12 UTC
heartbeat: 2026-12-28 15:45 UTC
by: QFAYsmkM
outputs: claude/iphone-shell-relay-key-review, e8a1a4773f, run 52323576707; ready to merge: claude/iphone-shell-relay-key, e27b70968e

## Resume

2026-12-28 15:35 UTC: 15:35 UTC: four cells read, rows at e15f14735f (docs/queue/IPHONE-SHELL-RELAY-KEY-REVIEW/run-52323576707/): before 6 x 403, after 56 of 56 exact, mutant 6 x 403, mutant-script 6 x 403. Waiting on all-links; then its rows, findings.md, ledger.py done.
2026-12-28 15:25 UTC: 15:25 UTC: (the two lines below carry guessed clock times; the heartbeats are right) series done, five iOS cells running in run 52323576707.
2026-12-28 15:15 UTC: 15:45 UTC: scratch merge into claude/app-routes-joined-2 (d12a3d8577, local): line docs within 12 288 bytes, comment budget ok, links 3 unresolved as on the base; gate --quick --no-browser stops at prerequisites (no WASM build). Waiting on run 52323576707; then gh api .../artifacts, unzip into docs/queue/IPHONE-SHELL-RELAY-KEY-REVIEW/run-52323576707/<cell>/, read verdict.txt.
2026-12-28 15:14 UTC: 15:33 UTC: claude/iphone-shell-relay-key-review 74574297d3 pushed; run 52323576707 (before, after, mutant, mutant-script, all-links). Next: comment budget and line-doc size on a scratch merge into claude/app-routes-joined-2; then read each cell's verdict.txt, commit its rows under docs/queue/IPHONE-SHELL-RELAY-KEY-REVIEW/.
2026-12-28 15:14 UTC: 15:25 UTC: read the diff (4 code lines in 3 files + workflow), the relay's key check (any key= field), run 52319138837's rows. Next: claude/iphone-shell-relay-key-review from e27b70968e with workflow iphone-shell-relay-key-review.yml (before, after, mutant rerun; after over all four links; mutant dropping the key in named-link.sh), read verdicts.
2026-12-28 15:12 UTC: claimed. Next: the brief.

## Result

Done, blind, no blocker. **Ready to merge: `claude/iphone-shell-relay-key`, `e27b70968e`** (PR 1095 into `claude/app-routes-joined-2`); not merged.
Rerun (*measured*, behaviour only): run 52323576707 of `iphone-shell-relay-key-review.yml` on `claude/iphone-shell-relay-key-review` (`74574297d3`), one macOS runner per cell, Xcode 27.3, iOS 27.2 simulator, fixture `dbts_a1` (56 frames, HTJ2K), one visit per link.
- before: 6 × 403, nothing received; after: 56 of 56 exact; mutant (key dropped in `Carrier.relay`): 6 × 403.
- New mutant, the script passing an empty key: 6 × 403.
- All four links on the fix: buffer, buffer-slots, ws 56 of 56 exact; scheme 50 of 50 exact at its deadline (the known short stop of `scheme-check-stops-short.md`, m2); no 403 in 18 sessions. The fix row's unmeasured claims (the named buffer, the ws file) hold on one visit each.
Read: nothing outside the brief changed; `run.sh`, `gone.sh`, `lean.sh` still pass the relay (it takes any `key=` field). Simpler form (the key from the transport file) looked for, not asked.
Gate on a local scratch merge into the base: line docs, comment budget, links as on the base; `gate.sh --quick --no-browser` stops at its prerequisites (no WASM build here); CI's gate does not run on this base.
Minors m1 (the workflow's refusal count also counts a handshake error), m2: `docs/queue/IPHONE-SHELL-RELAY-KEY-REVIEW/findings.md`, rows beside it. Line doc `docs/lines/app.md` updated on the review branch (`e8a1a4773f`).
In plain words: the iPhone test app's fix works. Rerun by a session that did not write it, the relay turns the old app away, lets the fixed app through with every frame exact, and turns it away again when the key is removed from the app or from the script; all four ways the app can carry frames now get through.
