# Codecs and lab

Last verified 2026-12-21 for the migration entries (migration by platform: the review's corrections; migration mechanics, data in flight, read on the release's server; the network-change study, its fix and its §7), 2026-12-16 against `claude/release-v0` `71550b59b`, its element entry `e77ad7165` (LINE-DOCS-RELEASE: the file in
`claude/worker-usage:docs/design/worker-usage.md` N4's order, finished entries left to git; each removed entry is a line
of `claude/work-ledger:docs/queue/LINE-DOCS-RELEASE/map.md`, and the whole file as it was is `git show
71550b59b:docs/lines/codecs.md`; PR states by `gh api` 2026-12-16 about 03:05 UTC). The optimal-quality view, the study
branches, the harvest and the owner's decisions: [`../av1/README.md`](../av1/README.md); HTJ2K at screen resolution:
[`../htj2k-tiles.md`](../htj2k-tiles.md); the transport: [`transport.md`](transport.md).

## Plan

Not written: it comes from the owner's design session (worker-usage.md N2); its input is the open items below.

## Goal

HTJ2K and AV1, the server and the disk, investigated and measured to `CLAUDE.md` §Measurement. The PCS
encodes, so a codec finding is a recommendation to the PCS team and an input to the PACS line. Structural theory (what
follows from a format's definition or arithmetic) discards cheaply and names candidates; sizes and times are always
measured, and every result names its fixtures.

## In flight

* **Migration by platform** (2026-12-20, `claude/migration-by-platform` from `claude/migration-official`, draft PR into
  it): which browsers and native stacks keep a connection across a network change, documents only;
  [`../transport/evidence/connection-migration.md`](../transport/evidence/connection-migration.md) §6. Reviewed 2026-12-20, no
  blocker; its corrections made 2026-12-21 (Cronet's default off, the scope Chromium 159 and 160, Safari's WebTransport).
  Owed: the corrections' blind review.
* **Migration mechanics** (2026-12-21, `claude/migration-mechanics` from `claude/migration-official`, draft PR into it):
  what a migrated connection keeps, by mechanism, per stack and per platform, documents only;
  [`../transport/evidence/migration-mechanics.md`](../transport/evidence/migration-mechanics.md); its §5 (2026-12-21) the data in
  flight on a move and the order frames complete, theory only; reviewed 2026-12-21 (one blocker: it read a server shape
  the release removed) and rewritten the same day on `claude/release-v0`'s ranked streams (MIGRATION-IN-FLIGHT-FIX).
  Owed: the fix's blind review (MIGRATION-IN-FLIGHT-FIX-REVIEW).
* **What a network change costs** (NETWORK-CHANGE-THEORY, 2026-12-20, `claude/network-change-theory` from
  `claude/migration-official`): theory and the phone's 2026-12-10 rows re-read, nothing run:
  [`../transport/evidence/network-change.md`](../transport/evidence/network-change.md). Blind review 2026-12-20: two
  blockers (a noticing delay assumed equal across stacks; formulas and bands for one switch only), fixed 2026-12-20,
  PR 576; owed: the fix's review; the five measurements of its §6 wait on the owner's choice. 2026-12-21: §7 fixes how
  measurements 1 to 4 run (SPLIT-RUN-PROTOCOL; setup checks, two cells, voids, verdict rules); blind review 2026-12-21: three blockers (the transport file over USB, a fixed switch phase, `change` on
  estimates), fixed the same day (SPLIT-RUN-PROTOCOL-FIX); owed: the fix's review, a switch offset per round in PR 590's
  driver, an advocate per option, and the lab host serving the page for measurement 2.
* **The handover cell** (MIGRATION-PHONE-CELL, 2026-12-07, `claude/migration-official`, PR 507's branch): does a
  WebTransport session move or die when the phone leaves Wi-Fi; the protocol, `lab/session-survival/handover.py` and
  its dry run in [`../transport/evidence/connection-migration.md`](../transport/evidence/connection-migration.md) §5.
  Owed: the phone run (local: the phone and a host), on PHONE-ROUND-PREP's card. Found on the way: at a
  reading pace the downloader's 3 s stall never fires (§5, *A finding on the way*), not queued. Reviewed
  (MIGRATION-PHONE-CELL-REVIEW: two blockers); fixed 2026-12-07 (MIGRATION-PHONE-CELL-FIX: an outcome a switch, one
  arm, the clocks named, the dry run rerun `moved` then `died`); re-reviewed (-FIX-REVIEW: B3, a fast move lost to
  clock skew); fixed 2026-12-07 (-FIX-2: a move's span 2 s earlier, unclaimed moves printed, four test cases); re-reviewed
  (-FIX-2-REVIEW: B3 closed, no blocker; owed, no blocker: the re-dial-over-move test's move at 4 000 now falls in the
  return's span, so nothing tests that a re-dial beats a move at one switch; 3 800 restores it).
* **Element playback, shelved** (the owner, 2026-12-15): its code reverted from the release (`fda592905`, `040f763a1`;
  PR 536 merged at `3dc0bc3c3`); under `?play=element-url` it still booted the view worker and dialled a WebTransport session
  it asked nothing of, beside the MP4's HTTP/3 fetch, so no comparison with the other arms was fair by construction. The
  design as it was: [`../design/us-element-play.md`](../design/us-element-play.md). PR 526 (US-ELEMENT-BENCH) is still an
  open draft into `claude/release-v0`. Next: a theory analysis of the element and the next approaches, not queued.
* **HTJ2K A1**, the attribution run of D+T3's Lossless gain: run and reviewed 2026-11-21
  ([`../htj2k-tiles.md`](../htj2k-tiles.md) §A1), its decision page `claude/reviews-2026-11-28:docs/decisions/exact-frame-layout.md`
  (PR 405, "do not merge"); `claude/htj2k-a1` is outside the release (PR 408).
* **An 8-bit depth cut for hardware** ([`../av1/depth-cut-8.md`](../av1/depth-cut-8.md), measured 2026-11-15 on all
  19 volumes): the 8-bit view meets the noise rule at Q 3–11 at 1.14–1.86 times today's bytes and buys a checked
  hardware path on desktop Chromium only (4:2:0 grey, `NV12`). Open: its exactness and speed on a desktop GPU (§Owed
  runs), whether it is acceptable (§Waits).
* **One place for the coded sets** ([`../reviews/dataset-hub.md`](../reviews/dataset-hub.md), findings 2026-11-11): a
  recipe key and a pin file; release assets on this repository lead. Who uploads waits for the owner.
* The review nits of NOISE-AND-QUALITY: the glossary's *speckle* to quote its dependence on the scanner's settings;
  the raw rows copied into `lab/av1/`.

## PRs

| PR | what | state |
| --- | --- | --- |
| #490 | hardware decode on one screen ([`../decode/hardware.md`](../decode/hardware.md) §On one screen, §19), reviewed, its fix reviewed, no blocker | draft into `main`; the owner's word |
| #398 | stage A1: this line's 34 branches into `claude/unified-codecs` (five by `-s ours`, call M1: [`../av1/README.md`](../av1/README.md) §Paths kept in history only); blind review in its body, no blocker | draft; its branch in the release; `av1-paint-depth` (#309, open, outside the release) stays out (call M6) |
| #408 | HTJ2K A1 | draft into `claude/unified`; branch outside the release |
| #332 | the noise ratio (`claude/av1-noise-ratio`) | draft; branch in the release |
| #405 | the decision pages, "do not merge" (`claude/reviews-2026-11-28`, outside the release) | draft |
| #526, #536 | the element bench; the element shelved | drafts into `claude/release-v0` |

## Owed runs

* **G at equal quality** (`claude/av1-groups`): shard 2 (`dbts_a1`, `dbts_c1`, TRUS; about 4.3 h on one 4-core host)
  and the collect without `--partial`; the settings shard S2 (A, C cut); a structure-only source with no coding error
  of its own; a finer ladder at Q 8–12. Decode time in order matters more than jumps. No G is decided for DBT.
* **The decode audit's three checks** (`claude/av1-audit-decode`): D1 at 4× with a core cap; one block with `back()`
  off the clock; the product's HTJ2K path beside each study's unit on one Chromium. Until then the view's decode is
  quoted at Q 8 only, with its stream, host and throttle.
* **The noise-ratio protocol** (κ measured, a model observer on calcifications), before any reader study.
* **Noise detection at ingest**: σ_min waits for phase 2's window (σ over all samples would move the rule's Q 8 → 2 and
  4 → 2 on two of three volumes, [`../av1/noise-point.md`](../av1/noise-point.md) §Measured); then handed to the PCS team.
* **The three liver clips' row** for [`../av1/visually-lossless.md`](../av1/visually-lossless.md) §4 (not measured).
* **`scripts/demo-series.sh` on the three DBT volumes** after SIMPLIFY-BUILD-ONE (one optimal-quality rule above 10
  bits): not re-run; its bytes for the cut series should not move (the same encoder call, *theory*).
* **The session cost's leftovers** ([`../server/session-cost.md`](../server/session-cost.md) §Verdict re-review 2): r2-m1
  and two nits, given to PAGES-AFTER-RUNS; every CLEAN verdict stands, CR `dbts_a1` A against the frame retrieve "not shown".
* **To a GPU machine or a phone**: hardware decoders' exactness, reduced-depth paint timing, group arms, the view's
  decode speed on a real slow device; HTJ2K's phone runs P1–P3 after A1 (the network mode's §6 check:
  [`transport.md`](transport.md)). The phone's half of the hardware probe ran 2026-11-22 (one S23, 256 × 256 units:
  [`../decode/hardware.md`](../decode/hardware.md) §19); owed: the desktop half (Windows, Linux, a Mac), a hardware
  frame at a view's size, Safari on AV1 hardware, Firefox 160.
* **The coded sets**: the same bundle digests on two hosts.

## Waits for the owner

The harvest's ten questions ([`../av1/README.md`](../av1/README.md) §The owner's questions of the harvest): one bar of
1.03; Q 8 hard-coded for the demo; quoting bytes at the rule's Q; a temporally denoised view; groups shard 2; the
zero-encode re-reads first; holding WebCodecs speed claims; the noise-ratio protocol first; "also for diagnosis"; the
study branches' corrections. Also: the anchor quoted as [Q_lo, Q_hi] with ν beside, and "keep at least half" (Q_ν) as
an option; a note to the PCS team on G for AV1 cine, and keeping or removing the client's G > 1 path; the held server
defaults in `line-server`'s index (#254, closed unmerged); whether an 8-bit view is acceptable; who uploads the coded
sets; any merge, close or removal (the PRs above).

## Pointers

`docs/av1/` (`README.md`, `payload-format.md`, `encoder-settings.md`, `audit-protocols.md`, `corrections.md`,
`MAINBASE.md`, `queue.md`), `docs/htj2k-tiles.md`, `docs/decode/README.md`, `docs/FIXTURES.md`, `docs/transport/`,
`docs/adr/disk-access.md`, `lab/`; the study branches, each in `claude/unified`: `claude/av1-unified-mainbase`,
`claude/av1-quality-metrics:lab/av1/metrics/README.md`, `claude/av1-quality-profiles:lab/av1/profiles/README.md`,
`claude/av1-noise-point:docs/av1/noise-point.md`, `claude/av1-window-q:docs/av1/window-q.md`,
`claude/av1-vl-metrics:docs/av1/vl-metrics.md`, `claude/av1-noise-ratio:docs/av1/noise-ratio.md`,
`claude/av1-encoder-settings:docs/av1/encoder-settings.md`, `claude/av1-audit-quality:docs/av1/audit-quality.md`,
`claude/av1-audit-decode:docs/av1/audit-decode.md`, `claude/av1-groups:docs/av1/groups.md`, `claude/av1-svc-preview`,
`claude/line-server`. The unified codecs branch: `claude/unified-codecs`, from `claude/av1-unified-mainbase`. The session
cost's rows and rig: `claude/session-cost-rig` (outside the release).

## Optimal quality

Folded here from `optimal-quality.md` on 2026-11-24 (LINES-FOLD). The product:
[`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product. The client's side of the design:
[`../client/design.md`](../client/design.md); the contract: [`../av1/payload-format.md`](../av1/payload-format.md)
§Optimal quality, §Depth cut, §Source fingerprint; the page: `client/README.md` §Optimal quality, exact on request.

**Goal.** Every reader sees a series' optimal-quality AV1 view, and a Lossless request brings that frame whole from its
exact HTJ2K series; no residual, no server or wire change.

**In flight.**

* **The integrity and coding-error check** (#368, behind one switch, off by default, `claude/oq-integrity-build` outside
  the release): its review's findings unfixed — a refused frame leaves the previous green mark; three `decoder.js`
  mutants survive the gate; no `demo-check.mjs` check per label state; the coding-error test compares the wrong σ; the
  first picture's +7.8 % at 1× not weighed (`claude/oq-integrity-build:docs/reviews/oq-integrity.md`; the evidence:
  [`../client/evidence/optimal-quality-reconstruction-digest.md`](../client/evidence/optimal-quality-reconstruction-digest.md)).
  Until it ships, the green mark claims a check nobody ran. A fault model asks whether a ✓ on a lossy picture says
  anything once every frame is checked ([`../client/evidence/integrity-model.md`](../client/evidence/integrity-model.md)
  §5; theory, not run).
* **The product ingest codes optimal quality, experimental** (#390, its branch in the release): `ingest/from-parser
  --optimal-quality [Q] [--group G]`, off by default. Owed: the owner's S1/S2 for signed sources over 10 bits (S2
  built), G per modality once measured, phase 2's display keys and several instances a series, a reconstruction digest
  if #368 is adopted; the DICOM ingest (`from_dicom.py`) does not code it. Untested: the aomenc pin, aomenc not needed
  with the flag off, exit 1 on a refusal. `pairOf` admits neither `~` nor `<Study>/<Series>` (a named known gap in
  `client/viewer/pair.test.mjs`).
* **The two failures the phone found** under `bbr` ([`client.md`](client.md) §Waits for the owner); the first breaks
  this line's promise on a lossy link.
* **Is Q 8 visually lossless at the readers' windows**: readers decide, no agent ([`../av1/README.md`](../av1/README.md)
  §The harvest of 2026-11-10: at the rule's Q the view is 0.10–0.28 of HTJ2K's bytes, *derived*; nothing shows
  WebCodecs under one HTJ2K frame on a slow device; the depth cut's in-window cost unmeasured; `claude/oq-ingest` owes a
  refusal or label of Q 0).
* **Narrow windows show the coding error most**: an automatic exact request at a narrow window is an option to compare,
  its threshold set by readers.
* **Tiles**: AV1 tiles wait (2×2 not ready by their rule).
* Two `demo-check.mjs` mutants that ask a group ahead survive, cause not traced.

**PRs.** #368 (draft, the owner's); #359, the phone protocol's second amendment, not on the tip (draft, reaches `main`
only if carried); #356, #360–#365, stale drafts whose branches the release carries (open; closes are the owner's).

**Owed runs.** #368 on a phone; the coding error converted to display levels at the current window, against the
quality study's rows; the next phone round ([`client.md`](client.md) §Owed runs, pre-registered in
[`../phone-rows/next-round.md`](../phone-rows/next-round.md)).

**Waits for the owner.** Taking #368 and its open choices (the unchecked label, block or paint, the mask); which ingest
writes the pair, the signed gap, where Q and G come from, whether the PCS may code optimal quality; the phone run's
reading (which stands, and whether `bbr`'s two failures withdraw it); any merge, close or removal.

**Pointers.** `client/viewer/{pair.js,screen.js,demo-check.mjs}`, `ingest/coded-frames/ingest.py`,
`scripts/demo-series.sh`, `server/dev-server.py`, `deploy/README.md` §Run it, README §Demo;
[`../devices.md`](../devices.md) §7 and §8; [`../glossary.md`](../glossary.md); `docs/reviews/` (freeze-e2e, e2e-3,
demo-e2e-2, demo-tests-mobile, demo-redteam, demo-blind); `claude/phone-rows:docs/phone-rows/`;
`claude/merge-plan:docs/reviews/merge-plan.md`.
