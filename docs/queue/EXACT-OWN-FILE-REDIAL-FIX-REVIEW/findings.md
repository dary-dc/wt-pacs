# EXACT-OWN-FILE-REDIAL-FIX-REVIEW: findings (2026-12-25)

Blind review of draft PR 846, `claude/exact-own-file-redial` `7676b9ad2` (code `ce6899bb4`) into `claude/exact-own-file-dial`
`92f58ab4d`, against the brief's form (b) and B1 of `docs/queue/EXACT-OWN-FILE-BUILD-REVIEW/findings.md`. No blocker.

## What was rerun (measured, this container)

* `node client/transport/downloader.test.mjs`: ok, `aRedialKeepsTheExactFile` included.
  Mutant `keepExact` returning `url`: both its checks fail ("a re-dial kept exact=", "its WebSocket URL kept exact=").
  Mutant: the transport file's `ws_url` taken as is (`wsUrl: ws_url`): the WebSocket check fails.
* `cargo test --release a_websocket_session_of_a_paired_view_reads_the_exact_file`: passes; mutant the WebSocket pipeline
  built with `None`: fails (`server.rs:2462`, the exact ask got no frame). `cargo test --release exact`: 9 passed.
* `scripts/comment_budget.sh`: ok. The branch merged `--no-ff` onto `claude/exact-own-file-dial` in a scratch tree: no
  conflict, the tree equal to the branch's; every line doc within 12 288 bytes (`docs/lines/transport.md` 12 283).
* CI: none to read. `gate.yml` runs on pushes to `main`, `claude/release-*` and three others, not this branch; the fixer's
  gate log was read (`docs/queue/EXACT-OWN-FILE-REDIAL-FIX/gate.log`: GATE OK in 863 s, its skips named). The full gate was
  not rerun here.

## Read

* B1 closed: a re-dial takes `keepExact(wt_url, dial.url)`, so `exact=` rides every later transport-file URL (the chain
  holds: each re-dial reads it from the last `dial.url`); a failed read leaves `dial` as it was; `websocket.rs` builds its
  pipeline with `exact_for(&url)`, the same `path?query` form `store_for` already reads there. Nothing outside the brief changed.
* Form (a)'s ruling-out holds (read): the host setup writes `EVERY_SERIES=1` (`deploy/README.md`, `deploy/host-setup.sh`'s paragraph), so the
  deploy runs `--root` (`deploy/server-start.sh:28`); a paired session's `Link` takes `exact_from` (`server.rs:375`), and under
  it every ask's write leaves the loop and every fill drops by `EXACT_BAND` (`link.rs:143-170`), asks `< N` included. So the
  server pairing alone would change the release's sessions. Simpler than (b) within "release defaults unchanged": none found.
* The WebSocket now awaits `exact_for` (one blocking `tree.find` off the runtime) before its first frame, only when the URL
  names `exact=`, as WebTransport's session already does: no release path changes.

## Findings

* **M1 (test gap, not a blocker).** The first dial's WebSocket URL (`downloader.js:979`, `wsUrl: keepExact(cfg.wsUrl, m.url)`)
  has no test: its mutant `wsUrl: cfg.wsUrl` passes the whole downloader test, as the test world's first dial has no `wsUrl`.
  That line is the one that names the exact file on the first WebSocket session when the transport file names a `ws_url`
  (the host's published mode). The code is right by reading; the evidence's "its WebSocket URL with it" is true only of the
  re-dial. Action: EXACT-OWN-FILE-REDIAL-TEST, appended with its review.
* **m1 (theory).** `keepExact` appends a second `exact=` to a URL that already has one, and after a `#fragment`; no transport
  file writes either (`deploy/server-start.sh`, `scripts/series-root.sh`, read), so unreachable today. Nothing to do.
* **m2.** `docs/lines/transport.md` is 5 bytes under its 12 288 once merged: the next line written there trims first.

Ready to merge: `claude/exact-own-file-redial`, `7676b9ad2` (not merged, by the row).
