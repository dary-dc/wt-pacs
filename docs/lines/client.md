# Client

Last verified 2026-12-16 against `claude/release-v0` `600b96832` (LINE-DOCS-CLIENT: the file in
`claude/worker-usage:docs/design/worker-usage.md` N4's order, finished entries left to git; each removed entry is a line
of `claude/work-ledger:docs/queue/LINE-DOCS-CLIENT/map.md`, and the whole file as it was is `git show
600b96832:docs/lines/client.md`; reviewed 2026-12-16 by LINE-DOCS-CLIENT-REVIEW, its findings in
`claude/work-ledger:docs/queue/LINE-DOCS-CLIENT-REVIEW.md`). The product: [`../ARCHITECTURE.md`](../ARCHITECTURE.md) §The product. The design,
its rules, decisions and open questions: [`../client/design.md`](../client/design.md); the findings:
[`../client/evidence/`](../client/evidence/).

## Plan

Not written. A line's plan comes from the owner's design session, in five items: the question, what is already
decided, options simplest first, what rules each out, how it is checked (worker-usage.md N2). Its input is this file's
open items below.

## Goal

The browser client a 2D viewer will sit on: fast fills and low on-demand latency on a phone over lossy wireless, every
exact frame bit for bit, and only checked claims on screen.

The owner (2026-12-09): no structural change to the modules without a strong reason, and the opening's overlap kept.

On real devices, measure what containers cannot (a phone's decode, its hardware paths, a radio link), with one press
from the owner and no hands after. The device kit (`lab/devices/` and what it runs) is kept and maintained: no cleanup,
removal or IMPROVE row touches it but to maintain it. Who does what and the rules for a device run:
[`../devices.md`](../devices.md) §3 and §5. A native client as the 10-bit hardware route is paused; the web's mobile
options come first (the owner, 2026-11-15, amendments 18 and 19).

## One view

Since 2026-12-02 (SIMPLIFY-BUILD-VIEW, `claude/simplify-build-view`, PR 466, merged into `claude/eval-release`) the view
worker is the one view, on phones and desktops, as round 2 picked it (row VIEW-DECISION). Removed: `?view=page` (refused
by name), the page view's path in `viewer.js`, the controller's ask-by-ask path, the four start settings (now the code:
the page dials, the worker boots before the metadata, WebGL after the dial, a short want rides the dial) and the
page's cine timer (`play` runs on the view worker's own). **The page view's last commit is `23367a270`**
(`claude/eval-release` just before PR 466's merge, with the cache and PR 462's clock helper), tagged `view/page-last`.
Its review, fix and re-review: PR 466 §Review, §Fix, §Re-review.

## In flight

Nothing of the client's is being built at `600b96832`. The branches the earlier entries named that are not in
`claude/release-v0` wait for the owner: the two APIs' candidates and probes (§Waits for the owner), the open drafts of
§PRs whose branch is outside the release, and `claude/device-round-3`, `claude/phone-run` (the device round).

* **Telemetry, one thing in one step** (2026-12-16, TELEMETRY-V0-3, `claude/telemetry-v0-3` from `claude/release-v0` `71550b59b`):
  the reviewed `claude/telemetry-one-step-v0-2` (`51bfb03ff`, TELEMETRY-ONE-STEP-REBASE-REVIEW, no blocker) merged in.
  `?telemetry=1` shows the panel and sends the report with no question; without it a person's *Send* sends, kept. One poll a
  second feeds both; one more send as the fill ends. The report is schema 3 and carries the release's `series.preset` beside
  `series.fillFrames`, null under `on-demand`. The check renders `${ELEMENT}` and `${MEDIA_SRC}` empty, which the template lost
  with the element's shelving (unused since; minor). Checked: the client's unit tests, the telemetry
  check 48 of 48, `mut.sh` 11 of 11 and `mut-page.sh` 6 of 6 killed (`lab/visit-report/rows/*-1216-v0-3.txt`; one cloud
  container, headless Chromium, nginx on loopback, 24 grey frames: no phone, no real link), the full gate green but the
  decoders' rebuild (no docker daemon). Each conflict's resolution: the merge commit's message and
  `claude/work-ledger:docs/queue/TELEMETRY-V0-3.md`.
  Open for the owner: whether a kept *Don't send* wins over `?telemetry=1` (M2, left as built). Reviewed (TELEMETRY-V0-3-REVIEW, no blocker) and merged into `claude/release-v0` at `4fd57d4a0`.

* **The presets' names** (2026-12-16, PRESET-NAMES, `claude/preset-names` from `claude/release-v0` `a20cafc55`): *on demand*,
  *nearby* (was window, the default), *wider* (was read-ahead) and *whole series*, in the setting's labels, the saved
  value, `?preset=`, the telemetry report's `series.preset`, the page checks, `lab/read-ahead/run.mjs` and the docs that
  name a preset; `lab/view-dk/trace-presets.txt` regenerated, names alone changed. No aliases: a saved or linked old
  name opens the default or is refused, `presets.test.mjs` holds both (two mutants killed: an old name kept, the old
  default). `?fill=0` and `?window=v0` stay the lab's links. Left as history: the evidence docs, measured rows,
  `lab/view-dk/mutants.txt`'s recorded output, `trace-release.txt`. Checked: gate `--brief` OK (one cloud container,
  headless Chromium, the grey smoke frames; skips by name in `claude/work-ledger:docs/queue/PRESET-NAMES/gate.log`).

* **The device round** (this section's state of 2026-11-15 was stale and is in the map): RUNNER-AUTO-FIX-REVIEW left
  one blocker on its second review, so by amendment 17 of `claude/work-ledger:docs/queue-client-2026-11-14.md`
  PHONE-LEVERS waits on the owner; PHONE-PROBE-RUN and PHONE-DRY-RUN are local and have no status file. The rounds run
  since (PHONE-ROUND-* status files, to 2026-12-11) and their readings: [`../devices.md`](../devices.md) and the ledger.
  Not re-read by LINE-DOCS-CLIENT.

**Known, not carried by a row** (each where its record is):

* `?series=0` lists instead of opening: nginx's `if ($arg_series)` is false for `0` (PR 476 §Fix review).
* A browser mutant that leaves the metrics panel hidden survives: the check reads its text shown or not (PR 470, m1).
* `again()`'s failed re-dial after a decoder loss is named, not changed (PR 438 §Re-review 2).
* `claude/device-round-3:lab/devices/release-page.js`'s `losslessTwice` waits for the lossless button's second press,
  which no longer shows since LOSSLESS-STAYS.
* The safety report for exactness failures (the 2026-11-14 decision) is not built.
* `prefer-software` has no recorded reason ([`../decode/hardware.md`](../decode/hardware.md) §18).
* The minors left open by their reviews: SYSTEM-FLOW-FIX-REVIEW's three (PR 451 §Re-review); VIEW-MEMORY-BOUND's three
  (PR 435 §Re-review 2); WINDOW-REFETCH-DECODING-REVIEW's nits
  (`claude/work-ledger:docs/queue/WINDOW-REFETCH-DECODING-REVIEW/findings.md`); LIST-ONE-ROW's N1 (two views alike but
  for their depth read alike).
* The documentation round's next fold (codecs, transport, the server and disk, metadata, the other client ADRs) and
  what round 1 left, as listed in this file at `600b96832` lines 531–537 (#384).

* **One window for the fill and on demand** (MODES-ONE-WINDOW, 2026-12-10, a decision page, nothing built):
  [`../client/evidence/ask-model.md`](../client/evidence/ask-model.md) §13. No from the measured rows; the switches could
  become two numbers; owed: the owner's word on data used, then the window on ranked streams (O1), memory (O2), O3, O4.
  Reviewed 2026-12-10: every number reproduced, the answer stands; two blockers: §13.1 says V runs P's path on `dbts_c1-q8-g8-cut`,
  where §12.14 timed its keep part (J1 ×1.57-2.14, J2 ×1.89 LTE), and O1 and O3 cannot decide what they say (X without the pause, F on
  another clock; O3 four of F's wins); the deletion list misses about a dozen places (`claude/work-ledger:docs/queue/MODES-ONE-WINDOW-REVIEW.md`).
  Fixed 2026-12-10 in place, the old text kept (MODES-ONE-WINDOW-FIX): §13.1, §13.2, §13.4 and §13.8 say V costs a jump on
  the held series too (×1.08-2.14 on `dbts_c1`); O1 times every arm's jump from frame 0 shown, adds `dbts_c1` and leaves X
  out until the keep part's pause is built; O3 runs every cell F won; the deletion list and four readings completed.
  Fix reviewed 2026-12-10: B1, O3, X, m1, m2 closed; one blocker opened by the fix: O1 times every jump from frame 0 shown
  with the old offsets, so J1 lands before the decode part's fill on every form and the keep part is never reached;
  the loop's second round, so blocked for the owner (`claude/work-ledger:docs/queue/MODES-ONE-WINDOW-FIX-REVIEW.md`).

* **D and K: the modes as presets** (VIEW-DK-DESIGN, 2026-12-10, a design page, nothing built):
  [`../client/evidence/ask-model.md`](../client/evidence/ask-model.md) §14. The view worker knows one order and two numbers
  (D decoded, K kept coded, K capped by 10 s of the link as today); presets in one table (`default`, `on-demand`, `low-data`,
  `window`, the lab's `fill`); no message changes, `keepAhead` → `keep`. Derived from the code (`lab/view-dk/order-compare.mjs`):
  the default's and the window's decode sets differ on 37 of 168 inputs, so exactness needs one branch on K = 0 until O5
  decides the shape; D = 1 with K > 0 keeps nothing at g = 1 (goodput timed on runs only). Owed: O1 on today's wire and
  ranked streams under `bbr`, O2, O4, O5, O6 (only for K > 0 under low data); O3 retired. Review: VIEW-DK-DESIGN-REVIEW.
  *Reviewed 2026-12-10 (VIEW-DK-DESIGN-REVIEW, blind): one blocker, the `window` preset is not today's where the series fits
  the memory window (`#keepAhead` needs `budget < n`; every ultrasound fixture), closed by K clamped to n − D; D = 1 returns [c]
  whatever K, so §14.3's D = 1, K > 0 keeps nothing; the fix is VIEW-DK-DESIGN-FIX.*
  *Fixed 2026-12-10 (VIEW-DK-DESIGN-FIX, in place): K clamped to n − D, so the window preset is the default where the
  series fits its window; at D = 1 the keep part follows `[c]`; `lab/view-dk/dk-exact.mjs`: 0 of 5 472 inputs differ from
  today at a window of two frames or more, 215 at one frame (no fixture); `hooks.js` in the move list. Review: VIEW-DK-DESIGN-FIX-REVIEW.*
  *Re-reviewed 2026-12-10 (VIEW-DK-DESIGN-FIX-REVIEW, a session that wrote none of it): B1, M1, m1, m2 and n1 closed; both
  scripts reproduced byte for byte on `62a084283`; the M1 branch's mutant keeps 0 frames at D = 1 and is caught; no blocker.*

* **Read-ahead against window and on demand, timed on ranked streams** (2026-12-11, READ-AHEAD-O1, `lab/read-ahead/` on
  `claude/read-ahead-o1` from `claude/release-v0` `54d92c0b6`; rule, rows and verdict in
  `claude/work-ledger:docs/queue/READ-AHEAD-O1.md`): every preset's clock at frame 0 shown (§13.6's clock blocker); read-ahead is
  **not** made the default. A far jump while its keep part runs (K1) ×1.14–1.27 against window on CLEAN, LTE and DEEP18 (with the
  ask at a fill's rank, ×1.85 on LTE: the ranking holds the cost down, does not remove it), the lossless press ×2.0–2.6 on CLEAN and
  LTE (the keep part has no pause there); the scroll and reading a tie but CLEAN's reading ×1.06; `dbts_b1-q8-g8` only, the
  container's relay, headless Chromium, *measured*.

The three entries above reach `claude/release-v0` through PRESET-DOCS-GATHER (2026-12-16, `claude/preset-docs-gather`,
draft PR 543); what each still owes is unchanged.

## PRs

| PR | what | state |
| --- | --- | --- |
| #494 | the release of 2026-12-07 into `main` (RELEASE-1207; its fix reviewed) | draft; the owner's word |
| #367 | the demo tip into `claude/core` (#250, `claude/core` into `main`, is closed unmerged) | open; the owner's word |
| #382 | the unified branch's review record | open |
| #401 | stage A of the merge queue: the client line's 62 branches into `claude/merge-a-client`, reviewed 2026-11-15, no blocker | draft |
| #370 | the client load report, superseded by the visit report (in `claude/release-v0`) | draft; closing is the owner's |
| #368 | the integrity and coding-error check on the label ([`codecs.md`](codecs.md#optimal-quality) §Optimal quality) | draft; the owner's |
| #369 | a separate proposal, kept out of the unified branch | draft |
| #303 | the one-pass AV1 merge (#289, #299, #302 beside it are closed unmerged) | open, not in `core` |
| #496 | the native protocol off by default ([`../design/api-v0.md`](../design/api-v0.md)) | draft into `claude/release-2026-12-04` |
| #359 | the next phone round's protocol, `claude/phone-protocol` | draft |
| #385 | the plan to choose the cache's store empirically | draft |
| #414 | the device model ([`../decode/mobile/device-model.md`](../decode/mobile/device-model.md)) | draft |
| #481, #483, #438, #393, #384, #387, #392 | the window strip, the visit report, a refused frame withheld, the hardware-decode probe, the documentation round, hardware decode re-read, the 10-bit hardware routes: each branch is in `claude/release-v0` by another merge | open drafts; closing is the owner's |
| #389, #394, #395, #397, #400 | the depth cut to 8 bits (`claude/depth8`), the cache arms' rig (`claude/cache-arms`), the reports' arms (`claude/report-arms`), the web's mobile decode options (`claude/mobile-decode`), the one-press runner (`claude/phone-round`): the rows that carry the owner's decisions of 2026-11-14 to 16 ([`../client/design.md`](../client/design.md) §Open); no branch is in `claude/release-v0` | open drafts; the owner's |

## Owed runs

* **The next phone round**: its amendment written by a session that will not run it ([`../devices.md`](../devices.md)
  §7), recording the decoder route and per-frame arrivals and varying the decoder count; it decides which view is the
  target and what bounds a fill. Its cells read the device model's prediction
  ([`../decode/mobile/device-model.md`](../decode/mobile/device-model.md)), the scroll backlog's G-scroll cell
  ([`../client/evidence/cache-plan.md`](../client/evidence/cache-plan.md) §11.16), memory churn's cell M2
  ([`../client/evidence/navigation-memory.md`](../client/evidence/navigation-memory.md) §7), and why the phone's loads
  after its two worker-view loads grew about 1.5 GiB each where the cloud's did not (the same file).
* **A hand on a phone and a tablet**: the phone's screen on an iPhone, a tablet and Firefox on a phone; full screen on a
  phone and an iPad ([`../client/evidence/full-screen.md`](../client/evidence/full-screen.md)); a finger's scroll
  ([`../client/evidence/finger-scroll.md`](../client/evidence/finger-scroll.md)); the window strip; the three
  deliveries on a phone and a real link; the visit report on a phone; `recycleAtBytes` until an Apple device is checked
  ([`../design/api-v0.md`](../design/api-v0.md)); the texture refusal on a GPU and a phone.
* **Cloud cells owed**: the opening's timed open ([`../client/evidence/opening-order.md`](../client/evidence/opening-order.md));
  the lossless-back together probe on `dbts_b1`; a lossless slice in a browser with the exact server stopped; the
  re-ask of a lost exact ask and a group probed once, in a browser; memory churn's Firefox cell; the cache's cells on
  the three DBT volumes at CLEAN and LTE, its gain cells, Firefox and a phone (cache-plan.md §11.15); cache-plan.md
  §10.4's run; a phone's cold read and sustained write of a 17 MB frame
  ([`../client/evidence/cache-options.md`](../client/evidence/cache-options.md) §5); the web image's several series and
  a level series in the deploy image; the reports' D5 retimed and cells L, C, Y, R, D6, Firefox and WebKitGTK
  ([`../client/evidence/report-plan.md`](../client/evidence/report-plan.md)); the visit report's delivery by how a page
  ends on each engine ([`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md) §5).
* **The delivery comparison**: recorded in [`../client/design.md`](../client/design.md) §Open with its theory; its
  protocol is not written. The link profiles and each arm's regime, theory only, 2026-11-14:
  [`../transport/link-profiles.md`](../transport/link-profiles.md) — the view decode-bound above ~83 Mbit/s, HTJ2K
  wire-bound below ~470–660 if its unmeasured phone decode keeps the cloud's ratio; that decode is the first phone cell.
* dav1d fetched only where WebCodecs refuses (a protocol with an A/A arm, not started); a wake before `l` asks (its
  phone row); the WebGL painter on a real GPU (the owner's machine); Firefox and WebKit.
* **Local**: PHONE-PROBE-RUN (the probe on the phone, its AV1 codec list, whether `logcat` names the component and
  `adb` reads Chrome's `/proc`; waits for the phone on the laptop) and PHONE-DRY-RUN; `dev-server.py --revalidate` for
  the device round, which no round carries until `claude/phone-run` does ([`../client/evidence/stale-client-code.md`](../client/evidence/stale-client-code.md)).
* Each of the view worker's open questions ([`../client/design.md`](../client/design.md) §Open) has its deciding run
  in its evidence file; none is queued.

## Waits for the owner

Whether the product's modules are revalidated on every open (`no-cache`, one line) or served under a build key, now
that a browser can run older client code than the server serves for a tenth of the build's age (2026-11-23,
[`../client/evidence/stale-client-code.md`](../client/evidence/stale-client-code.md)).
Any merge, close or removal (the frame clock's: `git revert 24b80bcd`, [`release.md`](release.md) §Open 7);
which view is the target; the contradictions the fold left open ([`../client/design.md`](../client/design.md) §Open: the
stride ADR against never skipping, the cache file's questions 3 and 4); the coded-bytes digest; turning the cache or telemetry on, and telemetry's rate, sink and retention; a series
without digests; whether one re-ask of a lost ask is enough (#378); cell 3's guard form before the next phone round (#359);
whether an 8-bit view at 1.14–1.86× the bytes is worth a checked hardware path (#389); the settings awaiting a default ([`../client/design.md`](../client/design.md) §Open); anything
structural.

* **The two APIs**: `claude/api-v0-candidates` `3cd50677e` (its second review's B2, the name `first`); the probes
  `claude/api-v0-d2` `deb80c254` (D2's lab door) and `claude/single-series-probe` `30acb17c0` (the one-series host),
  which the owner reads; any of [`../design/api-v0.md`](../design/api-v0.md)'s owner decisions not yet taken.
* **The calls the evidence pages put to the owner**, not re-checked here for an answer since:
  [`../client/evidence/integrity-model.md`](../client/evidence/integrity-model.md) §9;
  [`../client/evidence/non-cine-series.md`](../client/evidence/non-cine-series.md) §8;
  [`../client/evidence/exact-unasked.md`](../client/evidence/exact-unasked.md) (the exact frame on a dwell, recommended
  yes, with its re-review's r-m1: the owner's line to carry *T*d > 0.54 s);
  [`../client/evidence/ask-model.md`](../client/evidence/ask-model.md) §7 (a protocol row only on the owner's yes).
* **The device round**: PHONE-LEVERS after RUNNER-AUTO-FIX-REVIEW's open blocker (amendment 17). Cell 3's guard: whether
  the worker view is worse only past a stated first-picture cost, or whether the first picture alone may reject it,
  chosen before the round starts. The run commit's merges: PRs 376 and 378 (the two 11-11 phone failures) and
  `claude/phone-round` into the unified client; without 376 and 378 their failure modes are excluded by name
  (`next-round.md` §1). `lab/phone/`: merge `claude/phone-rows` into the runner's branch to keep its history, or carry
  its pieces by hand (the default until a word). The 220-level checked hardware view (studio range, 16 to 235) may be
  explored further (the owner, 2026-11-16): its cells are asks in `claude/phone-protocol:docs/phone-rows/next-round.md`.
  The 11-11 run's reading: the six-octet reading is of record (the owner, 2026-11-14); whether its two failures under
  `bbr` withdraw it, and a cellular arm: [`transport.md`](transport.md) §Waits for the owner.

## Pointers

`client/README.md` (§Optimal quality, exact on request; §The viewer), `docs/CLIENTS.md`, `docs/WIRE.md`, `docs/decode/`;
the browser decode reference, [`../decode/browser.md`](../decode/browser.md) and
[`../av1/webcodecs-profiles.md`](../av1/webcodecs-profiles.md) (#339, sources only, checked 2026-11-10);
[`../decode/engines.md`](../decode/engines.md) (which results hold in which engine);
[`../adr/exactness-in-production.md`](../adr/exactness-in-production.md), [`../adr/telemetry-in-production.md`](../adr/telemetry-in-production.md);
`docs/reviews/view-worker-check.md`, `docs/reviews/freeze-e2e.md`, `docs/reviews/experiments-off.md`;
`claude/phone-rows:docs/phone-rows/README.md`, `claude/phone-rows:docs/reviews/phone-blind-read.md`,
`claude/proposals:docs/lines/proposals.md`, `claude/lines-ready:docs/reviews/lines-ready.md`; the work ledger,
`claude/work-ledger:docs/queue/`.

Devices: the last run's state and lessons, `claude/work-ledger:docs/queue/PHONE-RUN.md`; the next round,
`claude/phone-protocol:docs/phone-rows/next-round.md`; the link it measured,
[`../transport/transport-conclusions.md`](../transport/transport-conclusions.md) §1; what bounds a phone's fill,
`claude/fill-split:docs/phone-rows/README.md` *What bounds a fill*; hardware decode,
[`../decode/hardware.md`](../decode/hardware.md), [`../decode/hardware-10bit.md`](../decode/hardware-10bit.md); target
links, [`../client/evidence/which-links-a-phone-meets.md`](../client/evidence/which-links-a-phone-meets.md),
[`../transport/link-profiles.md`](../transport/link-profiles.md).
