state: done
started: 2026-12-26 12:54 UTC
heartbeat: 2026-12-26 13:05 UTC
by: AJonpZym
outputs: findings in docs/queue/HOST-SERVES-THE-PROBE-PAGE-REVIEW/ on claude/work-ledger; reviewed claude/host-serves-probe-page 9f6cd1d66, PR 986: not ready (B1, B2)

## Plan

* Blind review (§Reviews, code) of PR 986, `claude/host-serves-probe-page` at `9f6cd1d66`, against its brief and its plan.
* Claims rerun: `lab/host/probe_page_test.py` here; its four mutants redone (no `--for`, `setsid`, no port check, port 4435),
  and one more per claim the tests leave unguarded.
* Kill at each step, read from `runner.py` (`timeout --kill-after=30`, its own process group) and the script: before the port
  check, during the key's read, while serving, at SIGKILL; what is left running and what the job's output shows of the host.
* Nothing outside the brief changed; the simpler form looked for; the merged tree's gate (`--quick`, the parts this container runs).
* Ends "ready to merge: branch, commit" or fix rows. Nothing runs on the lab host or a phone.

## Resume

2026-12-26 13:02 UTC: findings.md pushed (B1 unbounded /frame/, B2 handshake in the serving thread, m1-m3); FIX and FIX-REVIEW rows appended. Running: scripts/gate.sh --quick --parts lab --brief in a detached tree at 9f6cd1d66. Next: gate log, line doc note, ledger.py done --state done.
2026-12-26 12:57 UTC: tests rerun green at 9f6cd1d66; found: serve.py on the public 4434 allocates /frame/<n> unbounded (MemoryError at 2 GB under ulimit), TLS handshake in the accept thread (one idle TCP peer stalls every client and delays --for's end). Next: mutants, merged-tree gate, findings, fix rows.
2026-12-26 12:54 UTC: claimed. Next: the brief.

## Result

Done, two blockers: PR 986 (`claude/host-serves-probe-page` at `9f6cd1d66`) is not ready to merge; HOST-SERVES-THE-PROBE-PAGE-FIX and its review appended. Findings: `docs/queue/HOST-SERVES-THE-PROBE-PAGE-REVIEW/findings.md`.
* Holds (derived from `deploy/compose*.yml`, `runner.py`): the deploy need not go down; the job stops nothing and asks docker only `run --rm`. Killed at any step (GNU `timeout` signals the job's whole group, SIGKILL 30 s later) nothing is left running and the output shows no name, address or `TLS_DIR` path.
* Measured here (the branch's stubbed test, self-signed pair, loopback, this container only): 3 tests pass; mutants no `--for`, `setsid`, no port check, port 4435, no timer all killed. CI green on `9f6cd1d66`; gate `--quick --parts lab` OK here (gate.log).
* B1 (measured on loopback): `serve.py`'s `/frame/<bytes>` has no bound; 400 MB was served, 2 GB raised MemoryError. On the public 4434 of the 1 GB host that runs the product, one request could bring the OOM killer to the product (theory). The page asks 262 144 only.
* B2 (measured on loopback): the TLS handshake runs in the one serving thread; one silent TCP peer stalled every page for 12 s and made `--for 3` end after 11 s.
* Minors: m1 two documented claims untested (no `TLS_DIR` path in output, key never on disk: both mutants survive); m2 IPv4-only bind; m3 Python version in the `Server` header. The line doc (12 284 of 12 288 B) is on the PR's branch, not this row's: left to the fix row.
For the owner: the job itself is sound — it leaves the product running and cleans up when it ends or is killed. But the small test web server it borrows was written for a laptop, and on the public lab host it can be made to eat all the memory by one crafted address, and any idle connection freezes it. Both are a few lines in that server; the fix row is queued, then its review.
