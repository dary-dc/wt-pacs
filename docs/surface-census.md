# What the product's surface uses: a census

*2026-12-22, read and run at `claude/release-v0` `524e57ed0` (branch `claude/surface-census`). Nothing is removed here:
each candidate below has its own row. Labels: **read** (from the code, `git grep` over the whole repository, `lab/`
included), **measured** (coverage of a run, [`surface-census/run.md`](surface-census/run.md)), **derived**.*

The owner's question: go through the messages, then every interface, and see what is truly used; a simpler set
without losing a capability.

## How

Two lists that check each other.

* **By reading**, four lists, each written without the others: the wire ([`wire.md`](surface-census/wire.md)), the
  messages inside the page ([`page.md`](surface-census/page.md)), the server's and ingest's flags, environment,
  features and exports ([`server.md`](surface-census/server.md)), the client's URL parameters, start options and
  exports ([`client.md`](surface-census/client.md)). Each item: who sends, who reads, and whether the product, only the
  lab, only a test, or no one uses it.
* **By running** ([`run.md`](surface-census/run.md)): the gate's viewer checks (16 runs: fill, cine, on demand, a
  jump, window and level by drag and touch, the strip, phones, tabs and the cache, the level preview, several series,
  the WebSocket client, the crafted-link and stale-port refusals) under V8 coverage of the page and every worker and an
  `llvm-cov` build of the server.

An item unused by both is a candidate. Read but never run is looked at, not removed (a guard runs rarely). Where two
reading lists found the same item on their own, it is marked ×2.

## Already in flight (not repeated)

* Moving the lab's code out of the product (PR 637), removing unused code (PR 639), moving lossless AV1 to the lab, the
  *one downloader* question.
* **`View`'s lab calls**: `tick`, `valueAt`, `ledger`, `cine`, `repaint` (×2, never run: `run.md`). [`design/api-v0.md`](design/api-v0.md)
  D2 recommends `tick` out and, by a probe, `valueAt` out and one lab door for the rest; the probe is built and reviewed
  (`claude/api-v0-d2`) and waits for the owner's V1 or V2. The census adds that a run of every gesture never calls them.
* `--opening-ask` (S5), `--raw-quic` (S4) and the switches of [`paths-inventory.md`](paths-inventory.md);
  the complexity summary's items (the race, tile slots, `cubic-restart` and `bbr-bound`, never run here either).

## Candidates

| # | what goes | evidence | lines, kinds | a reader loses | row |
| --- | --- | --- | --- | --- | --- |
| P1 | four fields no one reads: `progress.at`, decoder `done.byteCount`, coded `frame.decoded`, `closed.reason` | read ×1 (`page.md` C7) | 4 fields | nothing | *page messages trim* |
| P2 | `connect`'s `url`, `certHash`, `opts` on the early-dial path, and `View.dial`'s `worker` option | read ×2 (`page.md` C3, `client.md` C6–C7) | 3 fields, ~6 lines | nothing: the page already dialled. `View.connect(url, certHash, opts, issuedAt)`'s one-call form is the app's documented start (`docs/design/client.md:21`) and the viewer's when no link dialled early (`viewer.js:350`): it stays; only the dialled path's message sheds the fields (*Corrected 2026-12-23 (review)*) | *page messages trim* |
| P3 | `perDecoder`, `askDepth` listed as product keys | read ×2 (`page.md` C9, `client.md` C9) | 0 lines | nothing: only tests set them | *page messages trim* |
| P4 | the consumer's per-route exact tally, a split the controller's `seen` does not hold | read (`page.md` C5, M2) | ~6 lines | nothing; the lab loses its per-route exactness reading. *Corrected 2026-12-23 (review)*: this row said "nothing: the page reads `seen`"; `seen` holds the marginals and a count per route, not exactness per route, and `lab/viewer/check-view.js:97` reads `stats().exact`. **Stays unless the lab counts the split itself** from each frame's `route` and `exact` | *page messages trim* |
| P5 | `resumed`, `recycled` kinds: stamps for the lab, kept in the downloader's `telemetry` reply instead | read (`page.md` C6) | 2 kinds | nothing: readers are lab and tests | *page messages trim* |
| P6 | the paint worker's own `onmessage`, overwritten by the view worker on every visit | read ×2 (`page.md` C8, `client.md` C10); measured: never run by the viewer checks (*Corrected 2026-12-23 (review)*: the gate's paint check runs it, `scripts/gate.sh:213` → `client/paint/check.mjs` → `check.html`) | ~16 lines, its `start`/`paint`/`ready`/`lost`/`painted` | nothing: only the paint check's page uses it | *page messages trim* |
| W1 | `end_session` | read ×1 (`wire.md` C1); measured: 0 at `server.rs:532` | 1 message | nothing: no product client sends it | *wire asks trim* |
| W2 | `?ask=frame:N` | read (`wire.md` C3); measured: 0 at `server.rs:458` | 1 URL form | nothing: no client builds it | *wire asks trim* |
| W3 | `stream_frames` with an end omitted | read (`wire.md` C5) | 1 form | nothing: every product client sends both | *wire asks trim* |
| W4 | TS `decodeFodMsg` (to the contract's fake), `stats().inFlight`, dev-server's `/harness` alias | read ×2 for `decodeFodMsg` (`wire.md` C7–C9, `client.md` C11) | ~12 lines, 1 route | nothing | *wire asks trim* |
| U1 | `?view=` refused by name; the `?fill=0` and `?window=v0` aliases of `?preset=` | read (`client.md` C3–C4); measured: `choosePreset` never run | 3 URL parameters | nothing: `?preset=` keeps each preset. *Corrected 2026-12-23 (review)*: a link still carrying `?fill=` or `?window=` (README.md:186,367,396 teaches `?fill=0`) is refused by name, not ignored: ignored, `?fill=0` would fill the whole series a reader on a metered link chose not to spend; `?view=` ignored is harmless (one view) | *url aliases out* |
| S1 | `--initial-rtt-ms`, `--send-window-bytes` into `lab-levers` | read (`server.md` C1–C2); measured: neither set in 21 configs | 2 flags, ~19 lines | nothing; the gate's `run_wire.sh` passes the second | *server flags trim* |
| S2 | `series-probe --timeout-ms` a constant; carrier's `--cert`/`--key` named `--cert-pem`/`--key-pem` as the server's; `pub` only what another crate uses | read (`server.md` C3–C5) | 1 flag, 2 names | nothing | *server flags trim* |

**Merges** (two names for one thing): the word *transport* names the transport file, its URL key and the session
module, and the transport file's URL is spelt in four places (`client.md` C8); `levels` rides the decoder's start
apart from `groupLength` (`client.md` C12); *decode* is a frame count in the view's start and a yes-or-no in the
downloader's (`page.md` M7). A rename is structural, so it is proposed before it is built: *transport names proposal*.

**Held, not a row**: `end_stream` and `endStream()` (×2, never run: 0 at `server.rs:531`) have no product caller,
but the radio wake before *Lossless* (`lab/proposals/r3_arm.sh`, `docs/client/evidence/wake-before-lossless.md`) sends it; it goes when
that wake is run or dropped.

## Defects found on the way

* **D1.** `deploy/compose.yml` gives the `exact` service no `--websocket` yet publishes its TCP 4434, so in that mode
  `?client=ws` on an optimal-quality pair has no WebSocket for its exact frames (read; `compose.host.yml` passes it;
  not run). `deploy/README.md` says `check-fastpath` ships in the server image, which copies only `series-server` and
  `series-probe` (read). Row *deploy exact websocket*.
* **D2.** The page never closes its sessions when the reader leaves (no `pagehide`, read); under Chromium 141 the
  server then holds each to the idle timeout ([`transport/evidence/admission.md`](transport/evidence/admission.md)
  §2026-12-16), so sixteen pages from one address in 30 s refuse the next. Row *session close on leave*.
* `docs/CLIENTS.md` still says the downloader calls `endStream()`; it does not (read). In *wire asks trim*.

## Limits

Read at one commit; not run: an exact series, a drop or restart of the server, a full cache, Firefox, a phone, the WASM
client (`run.md` §Limits). Every candidate rests on a reading that found no product caller; the run only confirms it
for the paths its fixtures reach.

## For the owner, in plain words

Four readers went through every message the viewer and the server exchange and every switch they offer, each on their
own, and the viewer's checks ran every gesture they know while counting what code ran, except two the question named:
an exact frame and a dropped server were not run. Most of the surface is used.
What is not falls into small groups: a few message fields nobody reads, two wire messages and a URL form only old lab
tools send, three URL spellings that duplicate `?preset=`, two server flags only the lab sets, and a handful of names that
mean two things. None of it changes what a reader sees; each group is a row with its own review. The biggest unused piece,
`View`'s lab calls, already has a built probe waiting for your V1 or V2 in `api-v0.md`. Two real defects turned up:
the exact series has no WebSocket under the plain compose file, and the page does not tell the server when a tab closes.
Corrected after review (2026-12-23): the per-route exactness count was wrongly called a duplicate; the lab reads it, so it
stays unless the lab counts it itself, and the app's one-call `View.connect` stays.
