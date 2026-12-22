# Client

Last verified 2026-12-22 (FILL-STOPS-SHORT); removed entries: each a line of `claude/work-ledger:docs/queue/` +
`LINE-DOCS-CLIENT/map.md`, `CLIENT-TRIM/map.md` or `CLIENT-TRIM-FIX/map.md`. The product:
[`ARCHITECTURE.md`](../ARCHITECTURE.md) §The product; [the design](../client/design.md) and its open questions; the findings: [`evidence/`](../client/evidence/).

## Plan

Not written: the owner's design session writes it (worker-usage.md N2) from the open items below.

## Goal

The browser client a 2D viewer will sit on: fast fills and low on-demand latency on a phone over lossy wireless, every
exact frame bit for bit, only checked claims on screen; no structural change to the modules without a strong reason,
the opening's overlap kept (the owner, 2026-12-09). Real devices measure what containers cannot (a phone's decode,
its hardware paths, a radio link), one press from the owner, no hands after. The device kit (`lab/devices/` and what
it runs) is kept: no cleanup, removal or IMPROVE row touches it but to maintain it. Roles and run rules: [`devices.md`](../devices.md) §3, §5.
The native 10-bit hardware route is paused; the web's mobile options first (the owner, 2026-11-15, amendments 18, 19).

## One view

The view worker is the one view on phones and desktops (PR 466, 2026-12-02); the page view and its paths are gone,
its last commit `23367a270`, tag `view/page-last`.

## In flight

12-22: the reviewed client fixes (#645, #640, #642, #666, #670, #638, #649, #659, #634, #662, #660, #652, #650) gathered on `claude/release-gather-fixes` (`../lines/release.md` §In flight). Branches named here and outside `claude/release-v0` wait for the owner: the two
APIs' (§Waits), §PRs' open drafts, `claude/device-round-3`, `claude/phone-run`.

2026-12-22: `claude/mended-frame-test`, draft PR 660 into `claude/release-v0`: a test in `client/decode/decoder.test.mjs` holds
`checked`'s second-route decode of a frame that misses its digest; no product change; its review is MENDED-FRAME-TEST-REVIEW.

**Known, not carried by a row:**

* `?series=0` lists, not opens: nginx's `if ($arg_series)` is false for `0` (PR 476 §Fix review).
* A browser mutant leaving the metrics panel hidden survives: the check reads its text shown or not (PR 470, m1).
* `again()`'s failed re-dial after a decoder loss is named, not changed (PR 438 §Re-review 2).
* `claude/device-round-3:lab/devices/release-page.js` `losslessTwice` waits for a lossless button gone since LOSSLESS-STAYS.
* The safety report for exactness failures (the 2026-11-14 decision) is not built.
* `prefer-software` has no recorded reason ([`hardware.md`](../decode/hardware.md) §18).
* The telemetry check renders `${ELEMENT}` and `${MEDIA_SRC}` empty since the element's shelving (minor).
* Minors open: SYSTEM-FLOW-FIX-REVIEW's three (PR 451 §Re-review); VIEW-MEMORY-BOUND's three (PR 435 §Re-review
  2); WINDOW-REFETCH-DECODING-REVIEW's nits (its `findings.md` in the ledger); LIST-ONE-ROW's N1 (two views alike but
  for their depth read alike).
* The documentation round's next fold and round 1's leftovers: `600b96832:docs/lines/client.md` lines 531–537 (#384).

## PRs

| PR | what |
| --- | --- |
| #642, #666, #670 | kept pass, cache-plan.md §11.17-19 |
| #367 | the demo tip into `claude/core` |
| #665 | into `claude/release-v0`: a page not cross-origin isolated starts; the lab's `pixels: "shared"` refused without isolation ([`isolation-need.md`](../client/evidence/isolation-need.md), 2026-12-22); review owed; whether the deploy keeps the headers waits for the owner |
| #382 | the unified branch's review record |
| #401 | merge queue stage A: the client line's 62 branches (`claude/merge-a-client`), reviewed 11-15, no blocker |
| #370 | the client load report, superseded by the visit report |
| #368 | the integrity and coding-error check on the label ([`codecs.md`](codecs.md#optimal-quality) §Optimal quality) |
| #369 | a separate proposal, kept out of the unified branch |
| #303 | the one-pass AV1 merge, not in `core` |
| #496 | the native protocol off by default ([`api-v0.md`](../design/api-v0.md)), into `claude/release-2026-12-04` |
| #359 | the next phone round's protocol, `claude/phone-protocol` |
| #385 | the plan to choose the cache's store empirically |
| #414 | the device model ([`device-model.md`](../decode/mobile/device-model.md)) |
| #481, #483, #438, #393, #384, #387, #392 | window strip, visit report, refused frame withheld, hardware-decode probe, documentation round, hardware decode re-read, 10-bit hardware routes: each branch in `claude/release-v0` by another merge |
| #389, #394, #395, #397, #400 | `claude/depth8`, `claude/cache-arms`, `claude/report-arms`, `claude/mobile-decode`, `claude/phone-round`: the rows carrying the owner's decisions of 2026-11-14 to 16 ([the design](../client/design.md) §Open); none in `claude/release-v0` |

## Owed runs

* **Shared against transferred frames on a phone** (C9): pre-registered, cell M of `lab/phone/viewer_cells.py`
  ([`exact-decode-and-frame-memory-on-a-phone.md`](../client/evidence/exact-decode-and-frame-memory-on-a-phone.md) §1 Q2;
  #606, gathered into #624); the phone sitting runs it.
* **The next phone round** (amendment by a session that will not run it, [`devices.md`](../devices.md) §7): records
  the decoder route and per-frame arrivals, varies the decoder count; decides the target view and what bounds a fill.
  Its cells: the device model's prediction ([`device-model.md`](../decode/mobile/device-model.md)), G-scroll
  ([`cache-plan.md`](../client/evidence/cache-plan.md) §11.16), memory churn's M2 and why the phone's loads after its two
  worker-view loads grew ~1.5 GiB each where the cloud's did not ([`navigation-memory.md`](../client/evidence/navigation-memory.md) §7).
* **A hand on a device**: the phone's screen on an iPhone, a tablet, Firefox on a phone; full screen on a phone, an iPad ([`full-screen.md`](../client/evidence/full-screen.md)); a finger's scroll
  ([`finger-scroll.md`](../client/evidence/finger-scroll.md)); the window strip; the three deliveries on a phone and a
  real link; the visit report on a phone; `recycleAtBytes` (until an Apple device is checked,
  [`api-v0.md`](../design/api-v0.md)); the texture refusal on a GPU and a phone.
* **Cloud cells**: the opening's timed open ([`opening-order.md`](../client/evidence/opening-order.md)); the
  lossless-back-together probe on `dbts_b1`; a lossless slice in a browser with the exact server stopped; in a browser, the re-ask
  of a lost exact ask and a group probed once; memory churn's Firefox cell; the cache's cells on the three
  DBT volumes at CLEAN and LTE, its gain cells, Firefox and a phone (cache-plan.md §11.15) and §10.4's run; a phone's
  cold read and sustained write of a 17 MB frame ([`cache-options.md`](../client/evidence/cache-options.md) §5); the web
  image's several series and a level series in the deploy image; the reports' D5 retimed and cells L, C, Y, R, D6,
  Firefox and WebKitGTK ([`report-plan.md`](../client/evidence/report-plan.md)); the visit report's delivery by how a
  page ends on each engine ([`telemetry-in-production.md`](../adr/telemetry-in-production.md) §5).
* **The delivery comparison** ([the design](../client/design.md) §Open; no protocol yet). Theory only
  ([`link-profiles.md`](../transport/link-profiles.md), 2026-11-14): the view decode-bound above ~83 Mbit/s, HTJ2K
  wire-bound below ~470–660 if its unmeasured phone decode keeps the cloud's ratio; that decode is the first phone cell.
* dav1d on need: run 12-22, rules met; review fix 12-22 (the list warms dav1d again) and its second (the list test holds each dav1d file), its review next; draft PR (`claude/dav1d-on-need`, 12-22); a wake before `l` asks (its
  phone row); the WebGL painter on a real GPU (the owner's machine); Firefox and WebKit.
* **Local**: PHONE-PROBE-RUN (the phone's AV1 codec list, whether `logcat` names the component and `adb` reads
  Chrome's `/proc`; needs the phone on the laptop) and PHONE-DRY-RUN, no status file; `dev-server.py --revalidate`,
  which no device round carries until `claude/phone-run` does
  ([`stale-client-code.md`](../client/evidence/stale-client-code.md)).
* **The ask model** ([`ask-model.md`](../client/evidence/ask-model.md), nothing built): §13, one window for the fill
  and on demand (MODES-ONE-WINDOW: no, by the measured rows) owes the owner's word on data used, then O1 (the window
  on ranked streams), O2 (memory), O3, O4; §14, D and K as presets (VIEW-DK-DESIGN, fixed, no blocker) owes O1 on
  today's wire and ranked streams under `bbr`, O2, O4, O5, O6 (O3 retired).
* The view worker's open questions ([the design](../client/design.md) §Open): each one's deciding run is in its
  evidence file; none queued.

## Waits for the owner

* ~~The product's modules revalidated on every open (`no-cache`, one line) or served under a build key~~ *corrected
  2026-12-22: the owner dropped it from V0 on 2026-12-15 (CODE-FRESH, PR 502 left open); no longer waiting.* A browser can
  run client code older than the server's for a tenth of the build's age (2026-11-23,
  [`stale-client-code.md`](../client/evidence/stale-client-code.md)).
* Any merge, close or removal (the frame clock's: `git revert 24b80bcd`, [`release.md`](release.md) §Open 7); which
  view is the target; the fold's open contradictions ([the design](../client/design.md) §Open: the stride ADR
  against never skipping, the cache file's questions 3 and 4) and its settings awaiting a default; the coded-bytes
  digest; turning the cache or telemetry on, and telemetry's rate, sink and retention; a series without digests;
  whether one re-ask of a lost ask is enough (#378); cell 3's guard form before the next phone round (#359); whether an
  8-bit view at 1.14–1.86× the bytes is worth a checked hardware path (#389); anything structural.
* **The two APIs**: `claude/api-v0-candidates` `3cd50677e` (its second review's B2, the name `first`); the probes
  `claude/api-v0-d2` `deb80c254` (D2's lab door) and `claude/single-series-probe` `30acb17c0` (the one-series host);
  [`api-v0.md`](../design/api-v0.md)'s owner decisions not yet taken.
* **The evidence pages' calls** (answers not re-checked): [`integrity-model.md`](../client/evidence/integrity-model.md)
  §9; [`non-cine-series.md`](../client/evidence/non-cine-series.md) §8; [`exact-unasked.md`](../client/evidence/exact-unasked.md)
  (the exact frame on a dwell, recommended yes; r-m1: the owner's line to carry *T*d > 0.54 s);
  [`ask-model.md`](../client/evidence/ask-model.md) §7 (a protocol row only on the owner's yes).
* **Telemetry**: does a kept *Don't send* win over `?telemetry=1`? (TELEMETRY-V0-3's M2, left as built)
* **MODES-ONE-WINDOW**: blocked for the owner after its fix loop's second round (O1 timed from frame 0 shown with
  the old offsets never reaches the keep part; `MODES-ONE-WINDOW-FIX-REVIEW.md` in the ledger).
* **The device round** (rounds to 2026-12-11: [`devices.md`](../devices.md), the ledger's PHONE-ROUND-* files; not
  re-read here): PHONE-LEVERS after RUNNER-AUTO-FIX-REVIEW's open blocker (amendment 17 of
  `claude/work-ledger:docs/queue-client-2026-11-14.md`). Cell 3's guard, before the
  round: the worker view worse only past a stated first-picture cost, or the first picture alone may reject it. The run
  commit's merges: PRs 376 and 378 (the 11-11 phone failures; without them their failure modes are excluded by name,
  `next-round.md` §1) and `claude/phone-round` into the unified client. `lab/phone/`: merge `claude/phone-rows` into the
  runner's branch, or carry its pieces by hand (the default). The 220-level checked hardware view (16 to 235) may be
  explored further (the owner, 2026-11-16; its cells in `next-round.md`). The 11-11 six-octet reading is of record (the
  owner, 2026-11-14); whether its two `bbr` failures withdraw it, and a cellular arm: [`transport.md`](transport.md) §Waits.

## Pointers

`client/README.md`, `docs/CLIENTS.md`, `docs/WIRE.md`; decode: [`browser.md`](../decode/browser.md),
[`engines.md`](../decode/engines.md), [`hardware.md`](../decode/hardware.md), [`hardware-10bit.md`](../decode/hardware-10bit.md),
[`webcodecs-profiles.md`](../av1/webcodecs-profiles.md) (#339); [`exactness-in-production.md`](../adr/exactness-in-production.md),
[`telemetry-in-production.md`](../adr/telemetry-in-production.md); `docs/reviews/`: `view-worker-check.md`,
`freeze-e2e.md`, `experiments-off.md`. On other branches: `claude/phone-rows:docs/phone-rows/README.md` and
`docs/reviews/phone-blind-read.md`, `claude/proposals:docs/lines/proposals.md`, `claude/lines-ready:docs/reviews/lines-ready.md`,
`claude/fill-split:docs/phone-rows/README.md` (*What bounds a fill*), the next round's
`claude/phone-protocol:docs/phone-rows/next-round.md`, the last run's `claude/work-ledger:docs/queue/PHONE-RUN.md`.
Links: [`transport-conclusions.md`](../transport/transport-conclusions.md) §1 (measured),
[`which-links-a-phone-meets.md`](../client/evidence/which-links-a-phone-meets.md), [`link-profiles.md`](../transport/link-profiles.md).
