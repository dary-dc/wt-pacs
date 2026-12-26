# HOST-SERVES-THE-PROBE-PAGE-REVIEW: findings (2026-12-26)

Blind review of PR 986, `claude/host-serves-probe-page` at `9f6cd1d66` (contains `claude/release-v0` at `2c2fc1849`, so the
merged tree is the branch). Against the brief (`docs/queue-measure-2026-12-22.md` §HOST-SERVES-THE-PROBE-PAGE) and the
row's plan (`docs/queue/HOST-SERVES-THE-PROBE-PAGE.md`). Nothing was run on the lab host or a phone.

Fixtures, all measured in this cloud container: the branch's `lab/host/probe_page_test.py` (`docker` and `ss` stubbed, a
self-signed P-256 pair); `serve.py` started by hand on loopback ports 18460-18463 with `curl` and a bash `/dev/tcp` peer.
Limits: one Linux container, Python 3 of the container, loopback only; no internet scanner, no 1 GB host, no phone.

## What holds

* **The deploy need not go down** (derived, read again): `deploy/compose.yml` publishes 443 and 8765 on the web service and
  the server's 4433; 4434 is used only by `ceiling.sh` and `h3.sh`; the runner takes one job at a time. The job stops
  nothing of the deploy and asks docker only `run --rm`.
* **Claims rerun** (measured): the three tests pass. **Mutants redone** (measured), each with leftovers killed between runs
  (a `setsid` mutant leaves `serve.py` on 4434 for 600 s, which fails every later run spuriously): no `--for` killed,
  `setsid` killed, no port check killed, port 4435 killed, `serve.py`'s timer removed killed.
* **The image can read the key** (source): the `web` stage of `deploy/Containerfile` sets no `USER` (root), its base
  is alpine (busybox `cat`); `renew.sh` writes `cert.pem` and `key.pem` (0600, uid 10001) into `TLS_DIR`, the names read.
* **Nothing outside the brief changed**: `lab/host/` script and test, `serve.py --for`, the probe's README, `lab-host.md` §5,
  the line doc, one gate line. No simpler form found: no existing job serves this page; the script is 13 lines.
* **CI** (read, not run here): gate-passed, gate (lab, product, native), parts and deploy green on `9f6cd1d66`.

## Killed at each step: what is left, what is shown (derived from `runner.py` and the script)

`runner.py` runs `timeout --kill-after=30 <t> nice -n 10 bash lab/host/probe-page.sh`; GNU `timeout` without
`--foreground` is its own process group's leader and signals the group, SIGTERM then SIGKILL 30 s later.

| killed during | left running | shown in the job's output |
| --- | --- | --- |
| the argument or port check | nothing | the refusal line |
| the pair's read (`docker run --rm cat`) | nothing: the client is in the group; `--rm` is the daemon's (AutoRemove), and `cat` ends in milliseconds | docker's own error line at most; no path (`TLS_DIR` is in the `-v` argument, not printed) |
| serving | nothing: `serve.py` is in the group and dies on SIGTERM's default action; the kernel frees 4434 | `serving … from <UTC>` and `https://0.0.0.0:4434/coop/index.html`; no name, no address |
| SIGKILL after 30 s | nothing, as above | as above |

## Blockers

* **B1. Anyone can make the host allocate any size** (measured on loopback). `serve.py`'s `/frame/<bytes>` is
  `b"\0" * int(rest)` with no bound. On a laptop that was harmless; this job puts it on the public 4434 of the host that
  runs the product, under its trusted name, from a public repository that documents the path. `GET /frame/400000000`
  answered 200 with 400 MB; `GET /frame/2000000000` under `ulimit -v 600000` raised `MemoryError`. On the 1 GB host
  (`lab-host.md` §5) one such request may bring the OOM killer to the product's server (theory: which process it picks is
  not measured). The page asks only `/frame/262144` (`page/links.js:112`, `README.md` row `scheme`).
* **B2. One idle TCP peer stalls every page and the job's end** (measured on loopback). `context.wrap_socket` on the
  listening socket does the TLS handshake inside `accept()`, in the one thread that serves. With a peer connected and
  silent, `curl https://…/dip/index.html` got nothing in 12 s; `--for 3` ended after 11 s, when the 10 s peer left.
  Scanners hold such connections on open ports; a W3 page load that stalls would read as the web view's failure. The job
  still ends at the runner's timeout, so nothing is left running.

## Minors (for the gathering row, no fix row of their own)

* m1. Two claims the docs make have no test: no `TLS_DIR` path in the output, and the key never on disk. Mutants
  "echo the path" and "key written to `$RESULTS/key.pem`" both survive (the runner would withhold the latter, its
  `-----BEGIN` check). One assertion each in `probe_page_test.py`.
* m2. The job binds `0.0.0.0` only: a phone that reaches the host's name over IPv6 falls back to IPv4 (Happy Eyeballs,
  theory); worth one clause in the README's W3 line.
* m3. Any reply carries `Server: SimpleHTTP/0.6 Python/<version>`, the host's Python version; harmless, one line to blank it.

## Fix rows

HOST-SERVES-THE-PROBE-PAGE-FIX (B1, B2, m1) and its review, appended to `docs/queue-measure-2026-12-22.md`.
