state: started
started: 2026-12-26 12:54 UTC
heartbeat: 2026-12-26 12:57 UTC
by: AJonpZym
outputs: (none yet)

## Plan

* Blind review (§Reviews, code) of PR 986, `claude/host-serves-probe-page` at `9f6cd1d66`, against its brief and its plan.
* Claims rerun: `lab/host/probe_page_test.py` here; its four mutants redone (no `--for`, `setsid`, no port check, port 4435),
  and one more per claim the tests leave unguarded.
* Kill at each step, read from `runner.py` (`timeout --kill-after=30`, its own process group) and the script: before the port
  check, during the key's read, while serving, at SIGKILL; what is left running and what the job's output shows of the host.
* Nothing outside the brief changed; the simpler form looked for; the merged tree's gate (`--quick`, the parts this container runs).
* Ends "ready to merge: branch, commit" or fix rows. Nothing runs on the lab host or a phone.

## Resume

2026-12-26 12:57 UTC: tests rerun green at 9f6cd1d66; found: serve.py on the public 4434 allocates /frame/<n> unbounded (MemoryError at 2 GB under ulimit), TLS handshake in the accept thread (one idle TCP peer stalls every client and delays --for's end). Next: mutants, merged-tree gate, findings, fix rows.
2026-12-26 12:54 UTC: claimed. Next: the brief.

## Result
