state: done
started: 2026-12-16T02:21Z
heartbeat: 2026-12-16 02:38 UTC
by: Zy2NVeSB
outputs: claude/host-cmd 1b91d9d73; draft PR 535 into claude/work-ledger (not merged); docs/queue/host.py, host_test.py, docs/queue/HOST-CMD/
## Resume
2026-12-16 02:38 UTC: done; PR 535. (The previous line's time, 02:47, was typed by hand and wrong: it was written at 02:23, by the commit.) host.py pushed (7cb4e3498); host_test.py 10 tests pass locally (14 s); mutants running (docs/queue/HOST-CMD/mutants.sh, 9 of 14 killed so far). Next: push tests+mutants, README, line doc, draft PR into claude/work-ledger, done.
Claimed. Next: read worker-usage.md §10 N6, ledger.py, queue-2026-12-09.md §The host is one at a time; build docs/queue/host.py and its tests.

## Result

Built (claude/host-cmd 1b91d9d73, from claude/ledger-cmds 002c7477a; draft PR 535 into claude/work-ledger, not merged): docs/queue/host.py hold/free/run/wait, host_test.py, docs/queue/HOST-CMD/ (README.md, mutants.sh, mutants.txt); ledger.py's fetch/publish take a branch and copy a Blob by object name.
Measured: 10 tests pass (about 15 s) on a throwaway local origin with fake lab-host/jobs and lab-host/results branches: a job answered and copied byte for byte, a job still running at the limit then waited on, a stale hold taken and a 59-minute one refused, two holders racing through a real pre-push race, run without the hold, six inputs the runner would refuse, the hold beaten when 40 min old, a refused job. 14 of 14 mutants killed. ledger_test.py still passes (11).
Limits: local origin, not GitHub, not the real runner; the timings use 1 to 30 s in place of 30 s and 9 min; gate.sh --quick --no-browser stops at prerequisites here (no client wasm); docs/queue and one line doc only. Nothing it writes or prints names the host.
For the owner: a host row now takes the lab host, asks it a job, waits for the answer and frees it with four short commands instead of editing, pushing and polling by hand; each wait costs one step per 9 minutes, and the answer lands in the row's folder by itself.
Owner decision, after its review (HOST-CMD-REVIEW): whether the worker's procedure names these commands, with ledger.py's.
