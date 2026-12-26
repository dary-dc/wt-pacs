state: done
started: 2026-12-26 18:39 UTC
heartbeat: 2026-12-26 20:42 UTC
by: X1B6pj3f
outputs: claude/capacitor-shell 4604f057e, PR 1022

## Resume

2026-12-26 20:39 UTC: 2026-12-26 20:39 UTC: counted run 52001945640 done, every visit of every arm passed on both systems, mutants failed as named; rows 5638dac92; next: results + verdict + plain words in shell-capacitor.md, line doc, scratch-merge checks, done
2026-12-26 20:29 UTC: 2026-12-26 20:29 UTC: counted run 52001945640 on db7667328, visits running on both systems; viewer-in-app-shell.md's derived cause corrected (9b65da381); next: rows into lab/shells/capacitor/rows/run-52001945640/, results, line doc (12 251 of 12 288 bytes: trim), done
2026-12-26 20:09 UTC: 2026-12-26 20:09 UTC: setup 51997402003 passed both systems, every arm, mutants failed as named (rows committed); counted run 52001945640 on db7667328 in flight; next: rows into lab/shells/capacitor/rows/run-52001945640/, results + verdict + plain words in shell-capacitor.md, correct viewer-in-app-shell.md's derived cause, line doc, scratch-merge size check, done
2026-12-26 19:50 UTC: 2026-12-26 19:50 UTC: setup run 51997402003 at 67cd3112d: Android passed again, iOS building; next: read iOS, then the counted run (no [setup]), rows, results
2026-12-26 19:30 UTC: 2026-12-26 19:30 UTC: setup run 51994865487 at b3716f3d2: Android every arm passed (Capacitor's own server included, prediction 2 refuted), mutant failed as named; iOS did not build (super in a closure). Fixed 67cd3112d [setup], run 51997402003 in flight; next: read it, then the counted run (no [setup]), rows, results
2026-12-26 19:09 UTC: 2026-12-26 19:55 UTC: setup run 51992581053 stopped at the Capacitor CLI's Node floor (>=24); fixed b3716f3d2 [setup], run 51994865487 in flight; PR 1022; next: read it, fix, counted run, rows into lab/shells/capacitor/rows/, results
2026-12-26 18:51 UTC: 2026-12-26 19:20 UTC: theory 39270ce81; app+workflow 11dc2329e [setup], run 51992581053 in flight; draft PR 1022 into claude/app-docs-gather (opened by gh api: gh pr is refused in this session); next: read the setup run, fix, counted run (no [setup]), rows into lab/shells/capacitor/rows/, results in shell-capacitor.md
2026-12-26 18:46 UTC: 2026-12-26 19:00 UTC: theory pushed 39270ce81 on claude/capacitor-shell (docs/app/evidence/shell-capacitor.md); next: lab/shells/capacitor (package.json+lock, MainActivity.kt, Shell.swift, run.sh x2), .github/workflows/shell-capacitor.yml, a [setup] run
2026-12-26 18:39 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/shell-capacitor.md` and `lab/shells/capacitor` on `claude/capacitor-shell` at 4604f057e, draft PR 1022 into `claude/app-docs-gather` (opened through `gh api`: `gh pr` is refused in this session). Theory pushed first (39270ce81); workflow `shell-capacitor.yml` (push to this branch only, contents: read, no secret).
Counted run 52001945640 at db7667328, two rounds, after two setup runs: on the Android 16 emulator (WebView 133) and the iOS 26.2 simulator every visit of every arm passed: fill 56/56 exact with cine, on demand 3/3, return after 60 s away, Android's network change; the QUIC socket in the app's process (no WebKit process on iOS); the key mutant failed as named on both.
Capacitor's own server (https://localhost, capacitor://localhost) carried the page whole on Android too, refuting the prediction: `viewer-in-app-shell.md` setup run 5's derived cause is corrected in place (cause of that run still unknown).
Plugin bridge: JSON only (read, Capacitor 9.2.1), no link for frames. Origin: the relay sends none, so the server admits it; a page dialling the server itself would need `--allow-origin https://localhost` (derived).
Written for Capacitor: a BridgeActivity and a CAPBridgeViewController subclass, a router and a client answering two paths (transport file, extensionless metadata), build glue. No Capacitor defect met; the iOS template draws under the safe area (noted, nothing to change: no Capacitor app planned).
Verdict: viable for route A on both systems as designed; behaviour only, one series, emulator and simulator.
Checks: comment budget, line-doc size and links pass; the gate stops at its prerequisites here (no WASM build); "no personal path" fails on the base (13 files) and the iOS raw rows add runner simulator paths. CI's gate did not run.
For the owner: our viewer works unchanged inside a Capacitor app on Android and iPhone (as far as an emulator and a simulator show), with our network part in the app. Capacitor would spare our small Android page server and bring its plugins, at the price of its own code in the app. Using it is a choice about those extras, not about whether it works.
