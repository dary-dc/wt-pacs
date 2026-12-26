# Client

Last verified 2026-12-26 (the longer text `7d564d6a4:docs/lines/client.md`); removed entries: each a line of `claude/work-ledger:docs/queue/` +
`LINE-DOCS-CLIENT/map.md`, `CLIENT-TRIM/map.md` or `CLIENT-TRIM-FIX/map.md`. The product:
[`ARCHITECTURE.md`](../ARCHITECTURE.md) §The product; [the design](../client/design.md) and its open questions; the findings: [`evidence/`](../client/evidence/).

## Plan

Not written: the owner's design session writes it.

## Goal

The browser client a 2D viewer will sit on: fast fills and low on-demand latency on a phone over lossy wireless, every
exact frame bit for bit, only checked claims on screen; no structural change to the modules without a strong reason,
the opening's overlap kept (the owner, 2026-12-09). Real devices measure what containers cannot (a phone's decode,
hardware paths, a radio link), one press from the owner, no hands after. The device kit (`lab/devices/` and what
it runs) is kept: no cleanup, removal or IMPROVE row touches it but to maintain it. Roles and run rules: [`devices.md`](../devices.md) §3, §5.
The native 10-bit hardware route is paused; the web's mobile options first (the owner, 2026-11-15, amendments 18, 19).

## One view

The view worker is the one view (PR 466, 2026-12-02); the page view's last commit `23367a270`, tag `view/page-last`.

## In flight

Outside `claude/release-v0`, waiting on the owner: the two
APIs' (§Waits), §PRs' open drafts, `claude/device-round-3`, `claude/phone-run`.
12-25, gather 7: #805 (the lab's stamps in `telemetry`),
#828 (Apple devices counted), #798 (schema 6, [`breaks-by-cause.md`](../client/evidence/breaks-by-cause.md)).
12-25: early controls, slice kept (#862, in #873); a test's timer leak (#893).
12-25, gather 9: #872 (its red was [its wait](../client/evidence/fill-stops-after-ask.md)),
#827 (`linkOwed`); #839 reverted, open.
12-25, gather 10: #894 (uncalled code out), #895 (the owner's removals, `--hold-sessions` kept), #887 (the notice off Chromium, none in an app's web view).
12-26, gather 11: #911 (decoder threads lab-only), #903 (page failures: 7 fixed), #902 (three pages corrected), #919 (schema 7's `where`, held in CI by `jumps.py`).
12-26, gather 12: #930 (page failures: 2 more, a refusal before the picture and a missing pair), #979 (what is owed never failed by the re-dials).

Apple floor: `CLIENTS.md` §Apple versions; 26.0–26.3 over `ws` (PR 746).
#684 (page messages trimmed, #751), gather 5.

**Known, not carried by a row:**

* `?series=0` lists, not opens: nginx's `if ($arg_series)` is false for `0` (PR 476 §Fix review).
* A mutant hiding the metrics panel survives: the check reads its text, shown or not (PR 470, m1).
* `again()`'s failed re-dial after a decoder loss: named, not changed (PR 438 §Re-review 2).
* `claude/device-round-3:lab/devices/release-page.js` `losslessTwice` waits for a lossless button gone since LOSSLESS-STAYS.
* The exactness failures' safety report (decided 2026-11-14) is not built.
* `prefer-software` has no recorded reason ([`hardware.md`](../decode/hardware.md) §18).
* The telemetry check renders `${ELEMENT}`, `${MEDIA_SRC}` empty since the element's shelving (minor).
* Minors open: PR 451 §Re-review's three; PR 435 §Re-review 2's three; WINDOW-REFETCH-DECODING-REVIEW's nits (its
  `findings.md` in the ledger); LIST-ONE-ROW's N1 (two views differing only in depth read alike).
* The documentation round's next fold, round 1's leftovers: `600b96832:docs/lines/client.md` 531–537 (#384).

## PRs

| PR | what |
| --- | --- |
| #979 | what is owed never failed by the re-dials | in gather 12 |
| #822 | a dial's run issued once; review owed |
| #808 | cine's paints kept only for a lab; review owed |
| #774 | the next run once a run's frames land; rerun 12-23, review owed |
| #367 | demo tip into `claude/core` |
| #502 | modules revalidated on every open: out of V0 (the owner, 12-15), open |
| #382 | unified branch's review record |
| #401 | merge queue stage A: 62 branches (`claude/merge-a-client`), no blocker (11-15) |
| #370 | the load report, superseded by the visit's |
| #368 | the label's integrity and coding-error check ([`codecs.md`](codecs.md#optimal-quality)) |
| #369 | a proposal kept out of the unified branch |
| #303 | the one-pass AV1 merge, not in `core` |
| #496 | the native protocol off by default ([`api-v0.md`](../design/api-v0.md)), into `claude/release-2026-12-04` |
| #359 | the next phone round's protocol, `claude/phone-protocol` |
| #385 | the plan to choose the cache's store empirically |
| #414 | the device model ([`device-model.md`](../decode/mobile/device-model.md)) |
| #481, #483, #438, #393, #384, #387, #392 | each in the release by another merge |
| #389, #394, #395, #397, #400 | `claude/depth8`, `cache-arms`, `report-arms`, `mobile-decode`, `phone-round`: the owner's 11-14 to 16 decisions ([design](../client/design.md) §Open); none in the release |

## Owed runs

* **One downloader** (PR 861, gather 8 #873, 12-25): fine (every reading tied or better), [`exact-frames-as-further-indexes.md`](../client/evidence/exact-frames-as-further-indexes.md) §The step alone; the old way's pieces gone; its blind reviews.
* **On a phone, pre-registered, `lab/phone/viewer_cells.py`'s cells**: M, shared against transferred frames (C9,
  [`exact-decode-and-frame-memory-on-a-phone.md`](../client/evidence/exact-decode-and-frame-memory-on-a-phone.md) §1 Q2,
  #606, #624); O, frames owed at a loss ([`frames-owed-at-a-network-loss.md`](../client/evidence/frames-owed-at-a-network-loss.md), #827, waits for a build holding it and #869); the phone sitting runs them.
* **The next phone round** ([`devices.md`](../devices.md) §7): the decoder route and per-frame arrivals by decoder
  count; cells: [`device-model.md`](../decode/mobile/device-model.md)'s prediction, G-scroll (cache-plan.md §11.16),
  memory churn's M2 and the phone's ~1.5 GiB growth ([`navigation-memory.md`](../client/evidence/navigation-memory.md) §7).
* **A hand on a device**: the screen on an iPhone, a tablet, Firefox on a phone; full screen on a phone and an iPad ([`full-screen.md`](../client/evidence/full-screen.md)); a finger's scroll
  ([`finger-scroll.md`](../client/evidence/finger-scroll.md); cell §6); the window strip; the three deliveries on a phone and a
  real link; the visit report on a phone; the texture refusal on a GPU and a phone.
* **Cloud cells**: the opening's timed open ([`opening-order.md`](../client/evidence/opening-order.md)); the
  lossless-back-together probe on `dbts_b1`; a lossless slice in a browser with the exact server stopped; in a browser, a lost exact ask
  re-asked and a group probed once; memory churn's Firefox cell; the cache's cells on the three
  DBT volumes at CLEAN and LTE, its gain cells, Firefox and a phone (cache-plan.md §11.15) and §10.4's run; a phone's
  cold read and sustained write of a 17 MB frame ([`cache-options.md`](../client/evidence/cache-options.md) §5); the web
  image's several series and a level series in the deploy image; the reports' D5 retimed and cells L, C, Y, R, D6,
  Firefox and WebKitGTK ([`report-plan.md`](../client/evidence/report-plan.md)); the visit report's delivery by how a
  page ends on each engine ([`telemetry-in-production.md`](../adr/telemetry-in-production.md) §5).
* **The delivery comparison** ([the design](../client/design.md) §Open; no protocol). Theory
  ([`link-profiles.md`](../transport/link-profiles.md), 2026-11-14): the view decode-bound above ~83 Mbit/s, HTJ2K
  wire-bound below ~470–660 if its unmeasured phone decode keeps the cloud's ratio; that decode is the first phone cell.
* A wake before `l` asks (its phone row); the WebGL painter on a GPU (the owner's); Firefox and WebKit.
* **Local**: PHONE-PROBE-RUN (the phone's AV1 codec list, whether `logcat` names the component and `adb` reads
  Chrome's `/proc`; needs the phone on the laptop) and PHONE-DRY-RUN, no status file; `dev-server.py --revalidate`,
  carried by no device round before `claude/phone-run`
  ([`stale-client-code.md`](../client/evidence/stale-client-code.md)).
* **The ask model** ([`ask-model.md`](../client/evidence/ask-model.md), nothing built): §13, one window for the fill
  and on demand (MODES-ONE-WINDOW: no, by the measured rows) owes the owner's word on data used, then O1 (the window
  on ranked streams), O2 (memory), O3, O4; §14, D and K as presets (VIEW-DK-DESIGN, fixed, no blocker) owes O1 on
  today's wire and ranked streams under `bbr`, O2, O4, O5, O6 (O3 retired).
* The view worker's open questions ([the design](../client/design.md) §Open): each deciding run in its evidence
  file; none queued.

## Waits for the owner

* Any merge, close or removal (the frame clock's lab arms, PR 411: in the release 12-01, the clock kept); which
  view is the target (12-02, §One view); the fold's open contradictions ([the design](../client/design.md) §Open: the stride ADR
  against never skipping, the cache file's questions 3 and 4) and its settings awaiting a default; the coded-bytes
  digest; turning the cache or telemetry on, and telemetry's rate, sink and retention; a series without digests;
  whether one re-ask of a lost ask is enough (#378); whether an
  8-bit view at 1.14–1.86× the bytes is worth a checked hardware path (#389); anything structural.
* **The two APIs**: `claude/api-v0-candidates` `3cd50677e` (its second review's B2, the name `first`); the probes
  `claude/api-v0-d2` `deb80c254` (D2's lab door) and `claude/single-series-probe` `30acb17c0` (the one-series host);
  [`api-v0.md`](../design/api-v0.md)'s owner decisions not yet taken.
* **The evidence pages' calls** (answers not re-checked): [`integrity-model.md`](../client/evidence/integrity-model.md)
  §9; [`non-cine-series.md`](../client/evidence/non-cine-series.md) §8; [`exact-unasked.md`](../client/evidence/exact-unasked.md)
  (the exact frame on a dwell, recommended yes; r-m1: the owner's line to carry *T*d > 0.54 s);
  [`ask-model.md`](../client/evidence/ask-model.md) §7 (a protocol row only on the owner's yes).
* **Telemetry**: does a kept *Don't send* win over `?telemetry=1`? (left as built)
* **MODES-ONE-WINDOW**: blocked for the owner after two fix rounds (O1 timed from frame 0 shown with
  the old offsets never reaches the keep part; `MODES-ONE-WINDOW-FIX-REVIEW.md` in the ledger).
* **The device round** (to 2026-12-11: [`devices.md`](../devices.md), the ledger's PHONE-ROUND-* files, not
  re-read): PHONE-LEVERS after RUNNER-AUTO-FIX-REVIEW's open blocker (amendment 17 of
  `claude/work-ledger:docs/queue-client-2026-11-14.md`). Cell 3's guard, before the
  round: the worker view worse only past a stated first-picture cost, or the first picture alone may reject it. The run
  commit's merges: PRs 376 and 378 (the 11-11 phone failures; without them their failure modes are excluded by name,
  `next-round.md` §1) and `claude/phone-round` into the unified client. `lab/phone/`: merge `claude/phone-rows` into the
  runner's branch, or carry its pieces by hand (the default). The 220-level checked hardware view (16 to 235) may be
  explored (the owner, 2026-11-16; its cells in `next-round.md`). The 11-11 six-octet reading is of record (the
  owner, 2026-11-14); whether its two `bbr` failures withdraw it, a cellular arm: [`transport.md`](transport.md) §Waits.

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
