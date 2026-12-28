state: done
started: 2026-12-28 14:48 UTC
heartbeat: 2026-12-28 15:09 UTC
by: HdRaM3pC
outputs: claude/iphone-shell-relay-key, e27b70968e, PR 1095

## Resume

2026-12-28 15:01 UTC: Waiting on run 52319138837's three iOS cells (series done). Then: verdicts, evidence section, done.
2026-12-28 14:51 UTC: d9c6f2e2f6 + line doc pushed, PR 1095. Waiting on run 52319138837 (before/after/mutant). gate here stops at its prerequisites (no WASM client build in this container; not installed): comment budget ok. Next: read each cell's verdict.txt, add a dated section to docs/app/evidence/page-whole-android.md §The iOS shell's scheme link behind the keyed relay, ledger.py done.
2026-12-28 14:50 UTC: d9c6f2e2f6 on claude/iphone-shell-relay-key, draft PR 1095 into claude/app-routes-joined-2: the key passed as --relay-key, Carrier.relay keyed; workflow iphone-shell-relay-key (before/after/mutant) running. Next: gate --quick, read the workflow's verdict.txt per cell, result into docs/app evidence + line doc, ledger.py done.
2026-12-28 14:48 UTC: claimed. Next: the brief.

## Result

Done: `claude/iphone-shell-relay-key` at `e27b70968e`, draft PR 1095 into `claude/app-routes-joined-2`.
Fix: `named-link.sh` reads the key from the relay's `ws_url=` line (each relay of `relay-pair` too) and launches the shell with `--relay-key`; `Carrier.relay` carries `?key=`, the scheme's and named buffer's dials append the page's query after `&`, the `ws` transport file gets the keyed address. Relay and page unchanged; no keyless mode.
Measured (behaviour only; run 52319138837, workflow `iphone-shell-relay-key.yml`, one scheme check visit per cell, own macOS runner each, Xcode 27.3, iOS 27.2 simulator, fixture `dbts_a1` 56 frames HTJ2K):
- before (joined tip `9997bf093`'s shell): relay log 6 × `403 Forbidden`; page "the app's scheme answered 502", nothing drawn.
- after: 1 session, no refusal, 56 of 56 exact.
- mutant (key dropped from `Carrier.relay`): 6 × 403, nothing drawn.
Evidence: `docs/app/evidence/page-whole-android.md` §The iOS shell's scheme link behind the keyed relay, rerun 2026-12-28; rows beside it. Line doc `docs/lines/app.md` updated.
Not run: `scripts/gate.sh` stops at its prerequisites here (no WASM client build in this container, not installed); comment budget and link check run by hand, green (link check's 3 unresolved predate this). CI's gate does not run on a PR into this base.
In plain words: the iPhone test app was knocking on the relay's door without the key the relay now demands, so every iPhone run on the joined branch would have failed at once. The test scripts now hand the app the key, and one check visit shows the door refusing before the fix and with the key removed, and the whole series arriving exactly after it.
