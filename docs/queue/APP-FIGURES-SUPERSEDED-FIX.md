state: done
started: 2026-12-27 19:04 UTC
heartbeat: 2026-12-27 19:07 UTC
by: FkkjrMJ8
outputs: claude/app-figures-superseded, a688975d78, PR 1073

## Resume

2026-12-27 19:07 UTC: fix at 53546b953b, line doc at a688975d78; next: gate --quick --no-browser, then done
2026-12-27 19:06 UTC: B1, M1, m1-m3 done at 53546b953b on claude/app-figures-superseded; next: line doc, scratch-merge size check, done
2026-12-27 19:04 UTC: claimed. Next: the brief.

## Result

Done, text only, nothing run. `claude/app-figures-superseded` 53546b953b (pages) and a688975d78 (line doc); PR 1073 updated by the push.
B1: `docs/app/README.md`'s Tauri trial cell (§The shells of A), §What is not in yet ("read and not run") and §In plain words ("read, not built") corrected in place, old words quoted. Each now names viewer-in-tauri.md's counted runs (iOS 51683813039, 12-24; Android 51718621527, 12-25; measured, behaviour only, Android with its page server replaced) and what they did not cover (the paint check passing on Android, our link, a phone). §Read across ("the two run" becomes three) and row 10's run cell carry the same run ids.
M1: 1.90 × (and 1.49 × after), recomputed 2026-12-25 with other apps' processes out, now sits beside 1.98 × in decision.md, routes-compared.md, routes-without-a-link.md and resources-by-route.md §4. §4's arithmetic keeps 1.98 and is labelled the raw reading.
m1 to m3: row 6 names its runs (the 12-22 phone-sitting-1 probe, and sitting-cellular LTE 12-10 for the network). Row 2 says the scheme's place is the owner's rule only. Row 11 reads "behaviour only (B and C exact on the iOS 26.2 simulator); nothing ranks them".
Checked: the grep over docs/app's .md files. Every Tauri hit and every 1.98 hit is corrected or labelled raw (client-cost-emulated.md's raw table and its P1 line come before its own §Recomputed). The other "not run" hits are about other shells and routes, outside B1. No other docs/app page says Tauri was not run. check_links: 3 unresolved, the same 3 as before the change. Comment budget ok. Line doc 12 266 bytes (limit 12 288); the target branch is already in this branch, so the scratch merge is this tree.
Not run: `scripts/gate.sh --quick --no-browser` stops at its prerequisite (no built WASM client in this container; log in docs/queue/APP-FIGURES-SUPERSEDED-FIX/gate.log). CI did not run.
In plain words: the app page said three times that Tauri was never tried. It was tried, on an emulator and a simulator, and now says so, with the runs named and the limits of those runs. The emulator's memory ratio now gives its corrected figure, 1.90 ×, beside the old 1.98 ×. No choice moves.
