state: done
started: 2026-12-26 11:15 UTC
heartbeat: 2026-12-26 11:25 UTC
by: 9v2RB5x6
outputs: claude/host-serves-probe-page 9f6cd1d66, PR 986

## Plan

* Decided first: the deploy need not go down. It holds TCP 443 and TCP/UDP 4433 in every mode (`deploy/compose*.yml`);
  TCP 4434 is open at the host and the provider and used only by `ceiling.sh` and `h3.sh`, which the runner's flock
  keeps one at a time. So the job stops nothing and has nothing of the deploy to put back; what it must give back is 4434.
* No existing job serves the probe page (`h3.sh` serves its own page with nginx, without `/stream/` or `/dip/`'s header),
  so a new one is needed: `lab/host/probe-page.sh <seconds>`, a few lines like `ceiling.sh`.
* The key is `0600`, the server's user's (`deploy/renew.sh`): read through the deploy's own image (`docker run --rm cat`, as
  `h3.sh` mounts `TLS_DIR`) into a pipe (`<(...)`), so it never lands on disk, even on a kill.
* `serve.py` gains `--for <seconds>` (shutdown after); it runs in the job's process group, so the runner's timeout signal
  reaches it; no inner `timeout` (which would move it to a group of its own).
* Checked by `lab/host/probe_page_test.py` with `docker` and `ss` stubbed, a self-signed pair: served then stopped at its
  time; SIGTERM to the group frees 4434 and leaves no process, docker called only for `run --rm`; a taken 4434 refused
  before docker. A mutant per claim. Gate line beside `h3_test.py`; README's one-line job for W3.

## Resume

2026-12-26 11:22 UTC: 2026-12-26 12:00 UTC: draft PR 986 into claude/release-v0 (claude/host-serves-probe-page, line doc pushed). Running: scripts/gate.sh --quick --parts lab --brief (wasm-pack missing, product part cannot start). Next: commit the gate log, ledger.py done.
2026-12-26 11:19 UTC: 2026-12-26 11:45 UTC: probe-page.sh, serve.py --for, probe_page_test.py (3 claims, 4 mutants killed), lab-host.md §5, README W3 line pushed at 14f3589ce on claude/host-serves-probe-page. Next: line doc, gate --brief, draft PR into claude/release-v0.
2026-12-26 11:15 UTC: claimed. Next: the brief.

## Result

Done: `lab/host/probe-page.sh <seconds>` serves the probe's `serve.py` page on TCP 4434 under the deploy's certificate; draft PR 986 into `claude/release-v0` (`claude/host-serves-probe-page` 9f6cd1d66).
* The deploy need not go down (derived from `deploy/compose*.yml`): it holds TCP 443 and 4433 in every mode; TCP 4434 is open at host and provider and only `ceiling.sh`/`h3.sh` use it, one job at a time. The job stops nothing and refuses a taken 4434. No existing job serves this page (`h3.sh` serves its own, without `/stream/` or DIP), so a new 12-line script.
* The key (`0600`, the server's user's) is read through the `wt-pacs-web` image into a pipe, never onto disk; `serve.py` gains `--for` and runs in the job's process group, so the runner's timeout signal ends it.
* Measured (this container, `docker` and `ss` stubbed, self-signed P-256 pair; no host, no phone): served with DIP's header and stopped at its time; group SIGTERM leaves no process, 4434 free; a taken 4434 exits 3 before any certificate read; docker only `run --rm`. Mutants killed: no `--for`, `setsid`, no port check, port 4435.
* Gate: `--quick --parts lab` OK (gate.log); the product part cannot start here (no `wasm-pack`); CI did not run. Line doc trimmed to 12 284 B.
* Limits: never run on the lab host; that the deploy's image has `cat` and runs as root is theory from `h3.sh`'s use of it; a traceback naming a phone's address would withhold the job's output (§3), not W3's row.
* W3's job: hold the host, then `host.py run <ROW> w3 probe-page 900 --commit <REV> --timeout 960`, and type `https://<the host's name>:4434/dip/index.html`.
For the owner: a phone sitting can now get the probe's test page served from the lab host by asking a job, with no shell there and without stopping the product. It uses a port only lab jobs use, borrows the product's certificate without copying the key to disk, and cleans up when it ends or is killed. It has been tested here with stand-ins, not on the host; its review (HOST-SERVES-THE-PROBE-PAGE-REVIEW) is next.
