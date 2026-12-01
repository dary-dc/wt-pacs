# Client

Last verified 2026-11-14 against `claude/unified-client` `e5b20cba` and `claude/direction`'s line doc of 2026-11-12;
the cache rig's entry 2026-12-01.
The product: [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product. The design, its rules, decisions and open
questions: [`../client/design.md`](../client/design.md); the findings: [`../client/evidence/`](../client/evidence/).

## Goal

The browser client a 2D viewer will sit on: fast fills and low on-demand latency on a phone over lossy wireless, every
exact frame bit for bit, and only checked claims on screen.

## In flight

* **The unified branch** `claude/unified-client` (the client, optimal-quality and native lines): the demo tip with the
  cleaning and the renames merged; one `info.path` left in `lab/faultbench/index.html` (now `info.route`), a finding in
  #382. Reaches `main` through #367 then #250, on the owner's word ([`coordination.md`](coordination.md)).
* **The documentation round** of 2026-11-14 on `claude/docs-client` (#384, a draft into `claude/unified-client`): one home
  for the client's design, evidence and work state. The off-branch inventory was folded 2026-11-14 (40 new evidence
  files, the corrections in place, what was left in #384's body); the page
  ([`../client/design.html`](../client/design.html)) 2026-11-14, with the link check reading `docs/` pages; next a
  review and its fixes.
* **The cache survey**, theory only, 2026-11-14
  ([`../client/evidence/cache-options.md`](../client/evidence/cache-options.md)): leaning OPFS as built; owed, a
  phone's cold read and check and sustained write of a 17 MB frame (its §5). The plan to choose the store empirically,
  by the method now in `CLAUDE.md` §Measurement: #385. Its rig, 2026-11-15 (`lab/cache-arms/`, `claude/cache-arms`):
  the ring, the seam and the rules above it, the floor probe and the eleven cells, with `none` and a stand-in arm only,
  smoked on Chromium 153; O's fresh fill not built, and Chromium's quota override not shown by `estimate()` (its
  README). OPFS-SYNC's arm built 2026-11-15 (`arms/opfs-sync.js`, smoked on Chromium 153 and Firefox 159); under
  Chromium's override its `truncate` at open is refused in Q, as the README foresaw. OPFS-ASYNC's arm built
  2026-11-15 (`arms/opfs-async.js`, smoked on Chromium 153 only); its *written* means handed to the arm, a frame on
  disk at its group's close (the README's *OPFS-ASYNC as built*). IDB's arm built 2026-11-15 (`arms/idb.js`, smoked
  on Chromium 153 only); its Blobs grew the browser's memory past L's bar in smoke, an `ArrayBuffer` value much less
  (the README's *IDB as built*). CACHESTORAGE's arm built 2026-11-15 (`arms/cachestorage.js`, smoked on Chromium 153
  only); the late space after `caches.delete` it found was its own `Cache` handle, not the engine's (*corrected
  2026-11-15*, the README's *CACHESTORAGE as built*). Reviewed 2026-11-15 ([`../reviews/cache-arms.md`](../reviews/cache-arms.md)):
  not ready for CACHE-RUN, seven blockers (OPFS-SYNC's reads first never runs; OPFS-ASYNC's late refusal lost;
  CACHESTORAGE's own handle holding the evicted space, so E's late space is its build's; four in the harness: L's +5 s
  sample, K's `kept` bar, L's bars against `none`, the floor inside L's memory window). All seven fixed 2026-11-15,
  each with a test failing first and mutated (the review's §Fixes); E's five sets hold on Chromium 153 in smoke.
  Re-reviewed 2026-11-15 (§Re-review): the seven closed; one new blocker, L's bars drop an arm's errored rounds. The
  second review with a blocker open (amendment 17): CACHE-RUN waits on the owner's word for a third fix round.
  The owner's yes (amendment 23): N1 fixed 2026-11-17, an errored arm round counted as a round with no bar met, a round
  whose `none` errored named unjudged (test failing first, five mutants killed; §Fixes, third round). Re-reviewed
  2026-11-17 (§Re-review, third round): N1 closed, no new blocker; CACHE-RUN may start, reporting L's `unjudged`
  rounds beside each verdict.
  **Decoded against coded writes, 2026-12-01** (CACHE-WRITE-CELLS, the rig's README §Fills): each timed DBT volume's
  fill at its loopback rate, decoded (134–189 MB/s) or coded (2.7–5.0 MB/s), into OPFS-ASYNC and OPFS-SYNC on
  Chromium 158, one cloud host: every fill kept up (time within 1.003× of no cache, no stall, nothing unwritten,
  all exact); decoded frames cost 32–93 MiB more PSS than no cache; OPFS-ASYNC's ceiling there 380–402 MB/s.
  Nothing measured on a phone.
* **Two failures from the phone run**, each owed theory, a simulated reproduction, a failing test and its fix as a
  draft PR, then a review: a failed Lossless not retried after a lossy fill; a hidden page losing its AV1 decoder
  mid-group.
* **The load report** (#370, `claude/telemetry-client`): owed a review by a session that did not write it, then its
  cost and delivery runs. The safety report for exactness failures (the 2026-11-14 decision) is not built.

## PRs

| PR | what | state |
| --- | --- | --- |
| #367, #250 | the demo tip into `claude/core`, then `claude/core` into `main` | open; the owner's word |
| #382 | the unified branch's review record | open |
| #370 | the client load report | draft; review owed |
| #368 | the integrity and coding-error check on the label ([`optimal-quality.md`](optimal-quality.md)) | draft; the owner's |
| #369 | a separate proposal, kept out of the unified branch | draft |
| #298 | the asking patterns ([`../client/evidence/what-a-view-asks-for.md`](../client/evidence/what-a-view-asks-for.md); the ADR is on `claude/core-asking-plan` only) | proposed |
| #285 | the cache's writer arms, run: no arm passes on either engine | open |
| #289, #299, #302, #303 | a second fold; a frame decoded twice; a repaint before the frame is held; the one-pass AV1 merge | open, not in `core` |

## Owed runs

* **The next phone round**: its amendment written by a session that will not run it ([`../devices.md`](../devices.md)
  §7), recording the decoder route and per-frame arrivals and varying the decoder count; it decides which view is the
  target and what bounds a fill.
* **The delivery comparison**: recorded in [`../client/design.md`](../client/design.md) §Open with its theory; its
  protocol is not written.
* dav1d fetched only where WebCodecs refuses (a protocol with an A/A arm, not started); a wake before `l` asks (its
  phone row); the WebGL painter on a real GPU (the owner's machine); Firefox and WebKit.
* Each of the view worker's open questions ([`../client/design.md`](../client/design.md) §Open) has its deciding run
  in its evidence file; none is queued.

## Waits for the owner

Any merge, close or removal (the frame clock's: `git revert 24b80bcd`, [`coordination.md`](coordination.md) §Open 7);
which view is the target; the contradictions the fold left open ([`../client/design.md`](../client/design.md) §Open: the
stride ADR against never skipping, the cache file's questions 3 and 4); the coded-bytes digest; turning the cache or telemetry on, and telemetry's rate, sink and retention; a series
without digests; the settings awaiting a default ([`../client/design.md`](../client/design.md) §Open); anything
structural.

## Pointers

`client/README.md` (§Optimal quality, exact on request; §The viewer), `docs/CLIENTS.md`, `docs/WIRE.md`, `docs/decode/`,
[`../adr/exactness-in-production.md`](../adr/exactness-in-production.md), `claude/telemetry-client:docs/adr/telemetry-in-production.md`;
`docs/reviews/view-worker-check.md`, `docs/reviews/freeze-e2e.md`, `docs/reviews/experiments-off.md`;
`claude/phone-rows:docs/phone-rows/README.md`, `claude/phone-rows:docs/reviews/phone-blind-read.md`,
`claude/proposals:docs/lines/proposals.md`, `claude/lines-ready:docs/reviews/lines-ready.md`; the work ledger,
`claude/work-ledger:docs/queue/`.
