state: done
started: 2026-12-26 13:03 UTC
heartbeat: 2026-12-26 13:06 UTC
by: h5GUJfCc
outputs: review of claude/callback-app-start-line cfde4f06b, PR 985: ready to merge, not merged

## Plan

Decided: whether PR 985 (claude/callback-app-start-line cfde4f06b) closes CALLBACK-APP-START-LINE as briefed; not merged (its row).
Checks, per §Reviews (code): rerun both Python tests; the claim "fails on f238db911" redone (new tests on the old code);
the mutants redone (-T 1, no repeat check, repeat check on ip's lines); the void-when-no-start test still holds;
nothing outside the brief changed (diff against its base); the simpler form looked for (is the repeat filter needed;
does dropping -T 1 change anything else the reader or driver relies on); the page corrected in place; logcat's -T help quoted right.
Ends "ready to merge: branch, commit" or blocker fix rows with their review.

## Resume

2026-12-26 13:40 UTC: review complete, no blocker, ready to merge cfde4f06b (not merged by the row). Gate log in CALLBACK-APP-START-LINE-REVIEW/gate.log (stops at prerequisites). Next: done.

2026-12-26 13:03 UTC: claimed. Next: the brief.

## Result

Done: no blocker. Ready to merge: claude/callback-app-start-line, cfde4f06b (PR 985, draft into claude/release-v0); not merged, as the row says.
Rerun: callback_times_test.py and phone_net_test.py pass on cfde4f06b. Fixtures: hand-made lines and a fake adb whose logcat honours -T N; none is a phone's log.
Claim redone: with the reader and logger from f238db911, the new test fails ("the app started before the log": the switch is void with "no OS event").
Mutants redone (all killed): -T 1 restored, -T 2, the repeat check removed, the repeat check applied to ip's lines, the watch rule always true ("no start row anywhere: void" fails, along with three older tests).
Source checked: AOSP system/logging logcat/logcat.cpp on main, blob 7e79c6d7 (matches the page): "-T N Print most recent <count> lines (does not imply -d)." and "-d Dump the log and then exit (don't block)." are quoted verbatim.
Scope: only the brief's files changed. phone_net.py's other users (viewer_cells.py, session-survival/switches.py, switch-client/phone.py, collector.py, emulator_run.py) read only ip rows by host_ms, so the full buffer dump leaves them unchanged. The page is corrected in place, §On the phone marked "Corrected 2026-12-26".
Simpler form: dropping -T is the simplest fix. The repeat check is needed because phone_net.py appends: a second start into the same file repeats the buffer.
Minors, none blocking: m1 (theory) two genuinely identical logcat lines from one thread in the same millisecond would be read once; not seen. m2 docs/lines/native.md is 12 284 of 12 288 bytes, so the next entry must trim.
Gate: gate.sh stops at its prerequisites here (the WASM build is absent; nothing installed). By hand: both tests, the comment budget and the line-doc size are green. check_links.py finds the same 3 dead links at 2c2fc1849 as on the branch, so none comes from this change. CI on cfde4f06b is green: gate (product), gate (lab), gate-passed, deploy, parts.
For the owner: the fix for the phone's "I started" note is right. The recorder now begins at the oldest entry the phone keeps, so measurements are no longer thrown away and nobody pastes the line in by hand. A note older than what the phone keeps still makes its measurement void, as it should. Start the app shortly before each sitting.
