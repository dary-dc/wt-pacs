state: done
started: 2026-12-08 22:51 UTC
heartbeat: 2026-12-08 22:54 UTC
by: KuTCcymQ
outputs: claude/work-ledger: this file. Nothing pushed to claude/host-exact-4434 or claude/net-check; nothing merged; no PR.
## Resume
Done. Read claude/host-exact-4434 at `d983baa8f` (`a710fb882`, `1f9e242fa`), claude/net-check `18126aae7`, the release image's
deploy at `4c07d34da`, and HOST-EXACT-4434's rows. Nothing left to do here.

## What was checked (every item by this session; nothing taken from the reviewed status file)

* **The rows, re-read blind from the run.** Net-check run 48166131865 (push of `claude/net-check` `18126aae7`, success), job
  147831404671, its log fetched through the REST API and its row lines (`Region`, `tcp_connect_ms`, `round=`, `net-check:`)
  extracted: **byte-identical** to `docs/queue/HOST-EXACT-4434/net-check-48166131865.txt`. The host's address is masked in the log
  (`LAB_HOST_URL: ***`) and appears nowhere in the rows, the two job files or the status file.
* **The table recomputed from those lines** (*measured*, the reviewed run's): every cell matches. ts `l`→label 1 292, 1 400,
  1 691 ms; wasm 1 375, 1 437, 1 530; ws 1 197, 1 278, 1 848; wrong digest ts 1 388, 1 413, 1 423, wasm 1 411, 1 438, 7 876, ws
  1 241, 1 273, 1 280; fill ts 3 614, 3 829, 3 898, wasm 3 949, 4 138, 4 363, ws 3 606, 3 623, 8 342; the HTJ2K decode 81.5–89.1 ms.
  Nine of nine untampered opens end on "✓ Lossless" with an `htj2k · 2063.7 KB` paint after it; nine of nine tampered opens end on
  "Lossless check failed · AV1 view shown" with no Lossless label and an `av1-webcodecs` paint after it. The arms rotate per round
  (ts wasm ws / ws wasm ts / wasm ws ts). The ask (`ask.json` at `18126aae7`) is `dbts_b1-q8-g8`, 3 rounds, `"check": "exact"`; the
  `exact.mjs` that ran is `1f9e242fa`'s (no diff in `lab/net-client/` but `ask.json`).
* **The host's two jobs** (`job-20261208-2130-exact-pair`, `-2135-exact-back-h`): both exit 0 at `a710fb882`'s `deploy.sh` with the
  images of `4c07d34da`; the first creates `exact` and reports it healthy beside `server` (not recreated) and `web` (recreated);
  the second stops and removes `exact` and recreates `web`. "The host back as found" holds for the containers.
* **The 4434 derivation, re-read at `4c07d34da`** (*derived*, as the reviewed row labels it): `deploy/nginx/wt-pacs.conf.template`
  :89-92 answers `location = /wt/${EXACT_SERIES}/dev-transport.json` from the exact server's volume, an exact match nginx takes
  before the regex at :98; the exact server's transport file carries `WT_URL=$EXACT_WT_URL`, which `deploy.sh` sets to the host's
  name on 4434; `compose.host.yml` binds the exact server to `--port 4434`. For **ws**: the exact server has no `WS_URL`, so its file
  has no `ws_url`, and `client/transport/ts/ws-session.ts`:27 then dials the QUIC URL's host and port as `wss:` — TCP 4434, as the
  row says. The chain holds; it remains derived, not observed (S1).
* **`deploy.sh`'s test**: `lab/host/runner_test.py` 19 pass at `d983baa8f`. Mutants run here: no `--profile pair` on `up`, no removal,
  4433 for 4434 (the row's three), pair without `compose.host.yml`, the exact series read from `$3`, the removal after `up`: **each
  killed**. One survives: the removal's `--profile pair` dropped (N1).
* `node --check lab/net-client/exact.mjs` ok; `scripts/comment_budget.sh` ok on the branch.

## Findings

No blocker.

* **S1 (should-fix, for a later touch; not this row's).** That the exact frame came over 4434 is derived from the configuration, not
  observed by the check: `exact.mjs` logs neither the dialled URL nor the exact series' transport file. One line would close it
  (log the body of `/wt/<exact id>/dev-transport.json` as the page fetches it, or the URL each `WebTransport`/`WebSocket` is built
  with, from an init script), so a later run reads the port from its own rows.
* **S2 (should-fix, small).** The tampered pass's verdict does not check what is painted: "kept the view painted" in the result is
  true of every row (each prints `av1-webcodecs` after the failed label), but `exact.mjs` would pass a tampered open that painted
  the exact frame anyway, or nothing, so long as the label reads failed. Add `check(bad.paintedWith?.startsWith("av1") ...)`, or
  whatever the view's overlay prefix is for the series' codec.
* **N1 (nit).** `deploy.sh`'s removal `"${compose[@]}" --profile pair rm -sf exact` with `--profile pair` dropped still passes the
  test (`" rm -sf exact" in c`). The code is right (the second job removed the container); the test does not pin the flag.
* **N2 (nit).** The protocol lists "first picture" among the readings; the result's table leaves it out (the rows carry it). Two
  different measures are in each row: `first picture N ms` of the check (the overlay's first text on the page's clock) and the
  status line's own `first picture`; they differ by about 1.3–6 s and should not be quoted as one.

## Fixtures and limits

Of the reviewed run, unchanged: one lab host (about 50 Mbit/s), one GitHub-hosted runner in one region (northcentralus, TCP
connect about 129 ms), headless Chromium on SwiftShader, one optimal-quality series (`dbts_b1-q8-g8`) and frame 1 of its exact
series, the image of `claude/release-v0` `4c07d34da`, 3 rounds. This review ran nothing against the host and nothing in a
browser: it re-read the run's log, recomputed the table, re-read the configuration at `4c07d34da`, and ran `deploy.sh`'s test with
stubs and its mutants in this container.

## Result

* **No blocker.** The rows are the run's own (byte-identical to the job log), every number in the reviewed table is recomputed
  equal, the 4434 derivation holds at `4c07d34da` for WebTransport (UDP 4434) and for ws (TCP 4434), the host's two jobs show the
  exact server started then removed, and `deploy.sh`'s test passes and kills six of seven mutants.
* **S1**: the port is still derived, not logged by the check; **S2**: the tampered pass's paint is not checked by the script, only
  seen in its rows. **N1**, **N2** nits. None changes the verdict: the pair's exact series on 4434 is reached from outside, and its
  exact frame painted and checked, for this host, region and series.
* Fixtures: as above. No owner decision.

**For the owner, in plain words.** The row tested the second server, the one that hands out the lossless original when you press
the button. I re-fetched the GitHub machine's own log of that test and compared it line by line with what the row saved: identical,
and every number in its table comes out the same when recomputed. Nine times the lossless slice arrived and was labelled Lossless
only after its fingerprint matched; nine times, with the fingerprint deliberately spoiled, the page refused the label and kept the
preview. I also checked from the configuration that the page really talks to that server's own port, 4434, by both of its routes
(the fast one and the WebSocket fallback). Two small gaps for later: the test does not yet write down which port it dialled (it is
inferred from the configuration, correctly), and it would not notice if a refused slice were still painted. Nothing to decide.
