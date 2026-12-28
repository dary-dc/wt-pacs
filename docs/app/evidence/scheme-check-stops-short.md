# Why the scheme's check fill stops short on the iOS 27.2 simulator

Behaviour only, on GitHub's `xcode-27` runner; no time here is an iPhone's. The stalled visits' logs are read in
`docs/queue/IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE/page.md` on `claude/work-ledger`: in each, the server's frames reached
the relay seconds apart, and on the scheme the page's asks of a new session also reached the relay up to 12.9 s late; the
page closes a session after 3 s without a byte (`client/transport/downloader.js` `watch`), so each such wait costs a
re-dial, and `lab/viewer/hooks.js` judges the check's fill after 60 s.

## Decision

Where the waits are, so the fix lands there (dated 2026-12-28, the row's worker, pushed before the run).

| outcome | read from | leads to |
| --- | --- | --- |
| A. an ask's `up` task starts in the carrier more than 1 s after the page made it, the app's main thread not late | `carrier/<n>.log`: `up, page at` against the line's own time | a fix row: the page's asks reach the app without one scheme request each |
| B. the app's main thread is late (`main late`) across the waits | `carrier/<n>.log` | a fix row: the carrier off the main thread |
| C. the server writes an ask's frame late (its `ask written` seconds after the relay passed the ask on), the runner's CPU near its cores | `host/server.log`, `host/cpu.log`, `host/relay.log` | the runner saturates; no product fix; the check's limit is the lab's |
| D. the server writes on time and the relay gets it late, the path's losses rising | `host/path.jsonl`, `host/udp-*.txt` | a fix row on the loopback path (the relay's socket, the server's sending) |
| E. no visit stops short in 24 | — | the cause stays unsettled at a rate under 2 in 24 on this runner; said so |

**Predictions (*theory*, written before the run).** P1: outcome A on the scheme's ask waits (a request that waits in
WebKit before the handler starts, not in the carrier); refuted if every `up` starts within 1 s of its `page at`. P2:
outcome C on the server's silences: the runner's summed CPU near its cores while the frames are late; refuted if the
server's `ask written` follows the ask within 0.5 s in a silent stretch, or the summed CPU stays under half the cores.

## Protocol

* **Fixtures.** The demo's first series `dbts_a1` (`scripts/demo-series.sh`), the product's viewer page in the shell
  (`lab/viewer-shell/ios/`) at `claude/iphone-named-buffer-link` `3081a97d01`, the series server under `--raw-quic`
  (built with `telemetry`: path samples every 250 ms, `RUST_LOG=series_server=debug` for `ask written`), the loopback
  relay. iOS 27.2 on `xcode-27`, an iPhone 16. Workflow `iphone-scheme-check-stall.yml`, `named-link.sh` with
  `ARMS=scheme-repeat`.
* **Visits.** The scheme's check visit (`check=1&trace=sawtooth`), one arm, again until two stop short or 24 have run;
  each a fresh launch with a non-persistent store.
* **Stamps added for this run only.** The page puts `at=` (its clock, Unix seconds) on its carrier dial and each `up`;
  the shell writes `Documents/carrier.log`: each carrier's start, open, `up` start, its send's completion, each record
  handed to the page, stop and end, and the app's main thread whenever a 100 ms timer fires more than 250 ms late. The
  runner: `ps` each second (`host/cpu.log`, summed and the six busiest), `netstat -s -p udp` before and after each visit.
* **Read.** Per visit that stops short, per session: the page's ask time, the carrier's `up` start, the relay's
  "from the page", the server's `ask written`, the relay's "from the server", the carrier's record; the CPU and the
  path's losses over the same seconds. A visit that answers 56 of 56 is read the same way as a control.
