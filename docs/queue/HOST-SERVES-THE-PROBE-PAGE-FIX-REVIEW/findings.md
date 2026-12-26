# HOST-SERVES-THE-PROBE-PAGE-FIX-REVIEW: findings (2026-12-26)

Blind review of PR 986, `claude/host-serves-probe-page` at `1a96ec486` (contains `claude/release-v0`, so the merged tree is
the branch), against `docs/queue/HOST-SERVES-THE-PROBE-PAGE-REVIEW/findings.md` and the fix row's plan
(`docs/queue-measure-2026-12-22.md` §HOST-SERVES-THE-PROBE-PAGE-FIX). This session wrote neither the job, its review nor the fix.
Nothing was run on the lab host or a phone.

Fixtures, all measured in this cloud container: the branch's `lab/host/probe_page_test.py` (`docker` and `ss` stubbed, a
self-signed P-256 pair, port 4434 on loopback, Python 3.13); `serve.py` started by hand on loopback 18470-18471 with a
raw-socket peer and `urllib`; `node smoke.mjs` with the container's Chromium. Limits: one Linux container, loopback only;
no internet scanner, no 1 GB host, no phone.

## What changed since `9f6cd1d66`

Two commits, four files: `serve.py` (+25/-3: `FRAME_MAX_BYTES`, `PEER_TIMEOUT_S`, `TlsServer`), `probe_page_test.py`
(two tests, m1's two assertions, `$RESULTS` moved to its own folder), `docs/design/lab-host.md` §5 (one sentence on both
fixes), `docs/lines/native.md` (W3's line dated; two clauses shortened, wording only). Nothing else; `probe-page.sh`,
the runner and the gate unchanged.

## Closed (each measured here)

* **B1.** `/frame/<bytes>` answers 404 past `FRAME_MAX_BYTES = 4 << 20`, named once; the route is otherwise as it was.
  By hand: `/frame/4194304` 200 with 4 194 304 B, `/frame/4194305` 404. No allocation precedes the check (`int(rest)` compared first).
* **B2.** The listening socket stays plain; `TlsServer.finish_request` sets a 30 s timeout and does the handshake in the
  connection's own thread (`ThreadingHTTPServer`, daemon threads); a failed handshake (`ssl.SSLError`, `TimeoutError`, both
  `OSError`) returns, and `process_request_thread`'s `shutdown_request` closes the raw socket. What it removes: the handshake
  in the serving thread. By hand: a silent TCP peer was closed by the server after 30.0 s.
* **m1.** The whole output is read for the `TLS_DIR` path; `$RESULTS` must hold only `calls`.
* **Tests:** five pass (11 s). **Mutants redone**, each run with the file restored and `serve.py` leftovers killed between runs:

| mutant | result |
| --- | --- |
| bound removed | killed: "a 400 MB frame was served" |
| handshake back on the listening socket (the old code) | killed: the page fetch's handshake timed out behind the silent peer |
| `daemon_threads = False` on `TlsServer` (the job waits on the peer's thread) | killed: the job did not end within 10 s |
| `TLS_DIR` path echoed to stderr | killed |
| key written to `$RESULTS/key.pem` | killed: `['key.pem', 'calls']` |
| `request.settimeout(PEER_TIMEOUT_S)` removed | **survives** (m1 below) |

* **Smoke test:** `node smoke.mjs` exits 0 on the fix and on `9f6cd1d66` alike (its "no echo" line is its own planned case,
  `noEchoOk`). It serves plain HTTP, so it exercises B1's route but not `TlsServer`.
* **Gate:** `--quick --parts lab` green in this container (219 s; skipped: the fetch rate test, no pydicom/FFmpeg; the link
  profile namespace test, no root netem), log beside this file. CI on `1a96ec486` (read): gate-passed, gate (product, lab,
  native), parts and deploy green.

## Minors (for the gathering row, no fix row)

* m1. The 30 s timeout has no test: the mutant removing it survives, since daemon threads let the job end on time without
  it. Without it a silent peer's thread lives until the job ends (up to 3000 s); with many such peers, threads pile up
  (theory: not measured how many the 1 GB host holds). One test with `PEER_TIMEOUT_S` set low, or none if the owner judges
  the job's own end enough.
* m2, m3 of the first review (IPv4 only; the `Server:` header) still open, as the fix row said.

No blocker.

Ready to merge: claude/host-serves-probe-page, 1a96ec486.
