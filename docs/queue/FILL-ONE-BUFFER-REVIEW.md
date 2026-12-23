state: done
started: 2026-12-23 04:50 UTC
heartbeat: 2026-12-23 05:12 UTC
by: hJjeTSA4
outputs: claude/fill-one-buffer f78f47dff reviewed (PR 705), not merged; findings on claude/work-ledger docs/queue/FILL-ONE-BUFFER-REVIEW/

## Resume

2026-12-23 05:11 UTC: 2026-12-23 05:35 UTC: mutants M1-M7 run (M4 Sessions::pipeline dropping the lever survives; M7 default-on survives, default build refuses flag); flake an_ask_finishes... also on parent (1/8 each); next: gate --quick --no-browser at tip, findings
2026-12-23 04:57 UTC: 2026-12-23 05:10 UTC: tests at f78f47dff: lab-levers 184 pass; default 173/1 fail (an_ask_finishes_ahead_of_the_fill_queued_before_it, passes 5/5 alone); next: interleaved full-suite reruns parent vs tip, then mutants
2026-12-23 04:51 UTC: 2026-12-23 04:58 UTC: diff read at f78f47dff (wiring via Sessions::pipeline covers WT and WS sessions); next: tests default+lab-levers in /tmp/claude-0/rev, mutants, run.sh/page read
2026-12-23 04:50 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/fill-one-buffer` at `f78f47dff` (PR 705), not merged: one blocker, so not "ready to merge". FILL-ONE-BUFFER-FIX and its review are appended.
What holds (read, then rerun on a 4-vCPU cloud container, untimed): every session's pipeline is built by `Sessions::pipeline`, on WebTransport's ask and fill paths and on WebSocket's. It gives the lever to the planner's fill reader and not to the asked frames' reader. The default build can't set the lever and refuses the flag. The `peak_named` edit gives the same value as today in both of today's cases.
Tests: series-server passes in the lab-levers (184) and telemetry (180) builds. The default build passes too, apart from one flaky test, `an_ask_finishes_ahead_of_the_fill_queued_before_it`: it failed 2 of 9 runs on the tip and 2 of 8 on the parent. That flake is already known and FLAKY-CHECKS-FIX owns it.
Mutants M1, M2, M3, M5 and M6 each fail a test.
B1: M4 survives. Deleting the line in `Sessions::pipeline` that passes the lever on leaves every test green, and the smoke would miss it too, because the warning is logged before any pipeline exists.
The gate stops at its prerequisites (the WASM package is missing, and nothing was installed). The comment budget and line-doc size pass.
m1, a minor for the row that gathers minors: the trim of codecs.md cut why the element comparison was unfair. Findings: `docs/queue/FILL-ONE-BUFFER-REVIEW/findings.md`.
The line doc is unchanged: the branch isn't this row's.
In plain words: the test-only switch does what it says, and normal servers can't turn it on. But nothing tests the one line that hands the switch from the server's settings to each streaming session. If that line broke, the lab's "one buffer" arm would quietly run as today's server, and the runs would show exactly the tie the theory predicts. Adding that one test is the fix row.
