# WEBSOCKET-FALLBACK-FIX-REVIEW: findings on PR 650 (`claude/websocket-fallback-build` 52cdc7db3)

Blind review (this session wrote none of the work), 2026-12-22. Brief: §Reviews; B1, m1 and m2 of
`docs/queue/WEBSOCKET-FALLBACK-REVIEW/findings.md` closed, the blip rows rerun, the mutants redone, nothing else changed.

## Nothing else changed

`git diff --numstat 3c3a66c82 52cdc7db3` outside `docs/`: `client/transport/downloader.js` +14 −4 (the probe and the
`let next` it needs), `downloader.test.mjs` +35 −9, `client/viewer/fallback-check.mjs` +25 −10 (TCP held while down, the
blip-at-open cases, the probe's way back, a 6 s wait before UDP passes), two row files under `lab/websocket-fallback/rows/`.
The docs touched are the transport ones the change moves (`ARCHITECTURE.md`, `CLIENTS.md`, `transport/design.md`'s
decided line, the evidence page, the line doc). Every hunk traces to B1, m1 or m2. The fix's reported line counts match.

## B1: closed (measured)

Read: `dialEither` still remembers the host at the fallback; then, on a page's first dial that ends over the WebSocket
(a fallback or a remembered host), `probe` dials WebTransport once with the session's `dialMs`, closes what it gets, and
forgets the host if it reached the server. `TransportSession.connect` is static with no module state, so the probe
touches nothing the page's session uses. Re-dials (not `first`) neither remember nor probe.

Rerun on 52cdc7db3 (fixture for both: headless Chromium, Playwright's; loopback; relays adding no delay; a held
connection accepting at once; 40 × 38 KB HTJ2K frames; one run a case; behaviour, not a reader's time; no phone):

* The review's `blip-check.mjs`, unchanged (copied into `client/viewer/` for the run, not committed): both paths down
  0 to 8 000 ms from navigation, two ascending rounds. Next page on **WebTransport in 20 of 20** rows (was the WebSocket
  in 14 of 20 at 3c3a66c82); the page itself on the WebSocket for *D* ≥ 3 000 ms as before. Rows:
  `blip-at-open-52cdc7db3.txt`. Same as the fix's rows.
* `fallback-check.mjs`: **18 of 18 ok**, exit 0. UDP swallowed still remembered (the reopen dials the WebSocket first,
  147 ms to the first picture); once UDP passes, that page opens over the WebSocket and its probe forgets the host, the
  next on WebTransport; blips of 1/3/5 s at open not remembered. Rows: `rerun-fallback-check-52cdc7db3.txt`.

The way back (the previous review's second question): a remembered page's probe now forgets the host the first page
after UDP passes, rather than a day later. A truly blocked reader's memory keeps its first timestamp (unit-tested), so
the day still ends 24 h after the first failure, as built.

## m1: closed

The idle network-change test asserts no `carrier` message with `overWebSocket`. Mutant `!idle` dropped: caught
("an idle change keeps the page off the WebSocket").

## m2: closed

§Built's outage paragraph is corrected in place (*Corrected 2026-12-22*: the refused-TCP relay was a server down, not
a network down) and the new held-TCP outage row shows it ending on the WebSocket, unremembered. Matches the rerun.

## Tests and mutants (redone)

* `node client/transport/downloader.test.mjs`: ok at 52cdc7db3. With 3c3a66c82's `downloader.js` under the new tests:
  **5 checks fail** (the fix's count).
* 11 mutants by hand (`mutants.py`, `mutants-52cdc7db3.txt`), **11 caught**: `!idle` dropped; the probe never run; run on
  every WebSocket dial (re-dials too); run on every first dial (WebTransport too); never forgetting; forgetting always;
  its session not closed; dialled over the WebSocket carrier; the fallback not remembered; remembered on re-dials; the
  probe only after a fallback (not on a remembered page).
* `client/transport/ts` tests: all passed. `comment_budget.sh`: ok.

## Not run

The gate (`--quick`) stops at its prerequisites: `client/transport/wasm/pkg/` is missing and no wasm-pack is in this
container (`gate.log`), as for the PR, its review and the fix. No CI workflow runs on this branch; §Merges' CI gate runs
only on a `claude/release-*` push, which the merge will give.

## Nits (no fix row)

* n1: the viewer check no longer shows a server down (TCP refused): its "both down" now holds TCP, so it is a network
  down for good. The server-down rule stays covered by the unit test `bothDownRemembersNothing` (mutant caught at
  3c3a66c82 by the previous review), and the fix brief asked for the held relay, so nothing is to be done.
* n2 (**theory**): the fallback's `remember(host, true)` and the probe's `remember(host, false)` are two unawaited
  IndexedDB writes. They land in order because the probe's write opens the database only after a network handshake,
  and IndexedDB serves opens and same-store read-write transactions in the order made; not measured, nothing to do.

## Simpler form

Looked for: the probe is one function of four lines and one call; folding it into `dialEither` saves a line and costs
a name. The brief's simpler order (remember only after the probe is also unreached) is measured by the fix to lose the
memory on a page closed within ~4 s behind a UDP block; the order built is the simplest that keeps it.

## Verdict

ready to merge: claude/websocket-fallback-build, 52cdc7db3

## In plain words

The fix does what the review asked. When the network drops for a few seconds as a study opens, the viewer still uses
the backup connection for that page, but it now tries the fast connection once in the background; if that gets
through, it forgets the switch and the next page is back on the fast connection. I reran the reviewer's test: 20 of 20
next pages went back to the fast connection, where before 14 of 20 stayed on the backup for a day. A network that
really blocks the fast connection is still remembered, so those readers do not wait four seconds on every page. The
tests were broken on purpose eleven ways and caught every one. Not checked here: the full gate, which needs a build
tool this machine lacks; CI runs it when the branch is merged into the release.
