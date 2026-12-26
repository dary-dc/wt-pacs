state: done
started: 2026-12-26 11:16 UTC
heartbeat: 2026-12-26 11:21 UTC
by: rXY68R3s
outputs: claude/callback-app-start-line cfde4f06b, PR 985

## Plan

Decided: where the app's start row comes from, so no hand puts it in.
Options, simplest first:
1. The page's order (logger before the app): no code, but the sitting's own driver starts phone_net.py mid-run, after the app; rules itself out as the only fix.
2. phone_net.py's logcat without `-T 1`: the log starts at the buffer's oldest line, so the app's start is in it while the buffer holds it; removes a flag. Two logs of one buffer repeat rows: callback_times.py drops a repeated logcat row.
3. The reader takes the start from elsewhere: it has only phone_net.py's rows, so it needs 2 anyway.
Taken: 2, and the page's order corrected in place.
Checked by: phone_net_test.py with a fake logcat that honours `-T N` (the app started before the log): the reader's switch heard and valid, failing on f238db911; callback_times_test.py: no start row anywhere still void; two logs of one buffer give one switch, no "no OS event". Each mutated. Gate.

## Resume

2026-12-26 11:20 UTC: b92c7f6bf pushed (fix, tests, mutants, page). Next: gate --brief --log /tmp/wt-ledger/docs/queue/CALLBACK-APP-START-LINE/gate.log, line-doc size on merge with release-v0, draft PR, done.
2026-12-26 11:16 UTC: claimed. Next: the brief.

## Result

Done: `claude/callback-app-start-line` cfde4f06b, draft PR 985 into `claude/release-v0`; CALLBACK-APP-START-LINE-REVIEW next.
Cause (sourced): phone_net.py ran logcat with `-T 1`; logcat's help (AOSP system/logging logcat.cpp): "-T N Print most recent <count> lines (does not imply -d)". The app's earlier start row was cut off, so every switch was void.
Fix: `-T 1` removed (the log begins at the buffer's oldest line, derived from "-d Dump the log and then exit (don't block)"); callback_times.py reads a repeated logcat line once (two logs of one buffer), ip's lines kept. Removes a flag, adds four lines.
Checked (hand-made lines and a fake logcat honouring -T N, not a phone's): the app started before the log is valid (fails at f238db911); no start row anywhere is still void; two logs, one switch; ip's repeated line is a second loss. Mutants -T 1, -T 2, no repeat check, the check on ip's lines, watch always true: all killed.
Limit: the start is seen only while logcat's circular buffer still holds it; past rotation the switch stays void, as it should. Switches from before the sitting now enter the log, each read by the same rules.
Page corrected in place (§On the phone's order, §The logger and the reader). Gate: gate.sh stops at its prerequisites here (wasm-pack absent, not installed); both Python tests, comment budget and line-doc size run by hand on the merge, green; CI did not run.
For the owner: the little phone app's "I started" note was written before the phone's log recording began, so the reader thought the app was not running and threw every measurement away. The recorder now starts from the oldest entry the phone still keeps, so the note is in it and no one has to paste it in by hand.
