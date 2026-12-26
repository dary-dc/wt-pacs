state: started
started: 2026-12-26 11:16 UTC
heartbeat: 2026-12-26 11:20 UTC
by: rXY68R3s
outputs: claude/callback-app-start-line b92c7f6bf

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
