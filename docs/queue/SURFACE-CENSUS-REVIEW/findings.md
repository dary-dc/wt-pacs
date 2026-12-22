# SURFACE-CENSUS-REVIEW: findings

*2026-12-22, blind (this session wrote none of the census). PR 677, `claude/surface-census` `f84f707bb`, read against
its base `claude/release-v0` `524e57ed0`. Everything below is **read** (`git grep`, the files at that commit) unless
labelled. The harness was not rerun; its rows were read against the page's claims.*

The brief: try to find a use for each candidate, another application that embeds the page included. "The app" below
is that embedding application: `docs/design/client.md:18-25` defines its surface ("the app calls `View` and hears
events"; "Nothing else of the client is the app's").

## Blocker

**B1. P4's "nothing: the page reads `seen`" is false; a use found.** `docs/surface-census/page.md` C5 says
"check-view.js:97 reads `controller.seen`"; it reads `controller.client.stats().exact` (`lab/viewer/check-view.js:97`).
The two tallies are not one: `Controller.seen` holds the marginals, `{exact, inexact, unchecked}` and a count per
route (`client/view/controller.js:88,208-209`); the consumer's `#exact` holds exactness **per route**
(`client/transport/consumer.js:62-63,146-149`), a split `seen` cannot give back. Its readers, all lab or test:
`lab/viewer/levers.js:66` (`checked: stats.exact`) → `lab/av1/delivery/top-first/run.mjs:382` (`paths: r.checked`,
printed at `:483`); `lab/av1/delivery/top-first/page.js:61`; `lab/av1/delivery/total-time/page.js:53`;
`client/contract/dispatch-rig.ts:730`. A reader loses nothing; the lab loses its per-route exactness reading.
So P4 **stays** in PAGE-MESSAGES-TRIM unless that row moves the split into the lab (each lab page counts it from the
`route` and `exact` of the frames it already receives) and says so; and the census page is corrected in place
(SURFACE-CENSUS-FIX).

## Uses found, no blocker (each for the row named)

**M1. U1 (URL-ALIASES-OUT): an outside link.** `?fill=0` is taught to readers in `README.md:186,367,396`; a link an
application builds, or a reader bookmarked, carries it. Removed and *ignored*, such a link silently fills the whole
series: the data a reader on a metered link chose not to spend (derived from `client/view/presets.js:16-24`: no
alias, no `?preset=`, the device's choice or the default). The brief leaves "refused by name or ignored" open: this
finding decides **refused by name** for `?fill=` and `?window=`. `?view=` ignored is harmless (one view).

**M2. P2 (PAGE-MESSAGES-TRIM item 2): the app's `connect`.** `View.connect(url, certHash, opts, issuedAt)` is the
app's documented start (`docs/design/client.md:21`) and the product's own path when no link dialled early
(`client/viewer/viewer.js:350`). The census scopes P2 to the early-dial path, but `docs/surface-census/client.md` C7
and the trim's plan ("`View.connect` takes what it uses"; `View.connect(dialled, issuedAt)`) drop the one-call form.
No capability is lost (the app can `View.dial` then `connect`), but the app's interface changes: keep the one-call
form, or change `client/design.md` and `viewer.js:350` with it and name it an app change.
`View.dial`/`connectExact`'s `worker` option: no live caller. Its one passer, `lab/av1/delivery/top-first/run.mjs:120`
(variants from `lab/av1/delivery/total-time/downloader_variant.sh`), goes to `DownloaderClient.connect`, whose
`configOf` refuses `worker` as an unknown option (`consumer.js:235-236`), and the script archives `client/downloader`,
which no longer exists: a stale lab tool, not a use. *Theory, unsourced, not checked:* a bundler packing the client
into an app might need the option if it does not follow `worker ?? new URL(…, import.meta.url)`; no such app exists.

**m1. P1: `progress.at` is on the app's event.** `progress` is emitted to the app (`controller.js:192`,
`client.md:23` names the event, not its fields). Nothing is lost (the app stamps its own arrival on the same epoch
clock, `client/view/clock.js:4`), but it is an app-visible field: name it in `client.md` when it goes.

**m2. P6's "measured: never run" has the viewer checks' scope.** The gate's paint check runs that handler
(`scripts/gate.sh:213` → `client/paint/check.mjs` → `check.html:8` → `painter.js:15`). The trim's plan (a worker
beside `check.html`) is unaffected.

**m3. S1 (SERVER-FLAGS-TRIM): more lab callers than `run_wire.sh`.** `--send-window-bytes`:
`lab/asks-first/run.mjs:67`, `lab/scripts/telemetry_e2e_baseline.sh:26` (`lossy_link_levers.sh:25` already builds with
`lab-levers`). `--initial-rtt-ms`: `lab/scripts/controller_cells.sh:25` builds without the feature; the open transport
question T2 uses it (`docs/lines/transport.md:57`). Each build gets the feature in the same commit.

## No use found

* **P3, P5, W4, S2 (C3–C5).** P5: both stamps are epoch times (`clock.js:4`, `downloader.js:13`), so moving them into
  the downloader's `telemetry` reply keeps `lab/session-survival/run.mjs:86,103` and `lab/fill-cut/run.mjs:60` right.
* **W1–W3.** The native client sends `stream_frames` with both ends and neither `end_session` nor `?ask=frame:N`
  (`client/native/src/transport.rs:83-89`); the device kit (`lab/devices/`) sends none. `docs/WIRE.md:51,53,246`
  publishes all three as the protocol, so an outside client written to it could send them: WIRE-ASKS-TRIM's refusal by
  name covers it, and WIRE.md says each is gone.
* **Defects.** D1 confirmed by reading (`deploy/compose.yml:37-57`: `exact` has no `command`, publishes `4434/tcp`;
  `compose.host.yml` passes `--websocket`). D2 confirmed by reading (no `pagehide`/`unload` in `client/`).

## The work against the brief and the plan

* **Rows.** `run.md`'s table: 9 + 2 + 4 + 1 = 16 runs, as the page says; `rows/js-never-run.txt` and
  `rows/server-lines-never-run.txt` hold every never-run claim the page makes (`paint-worker.js:251`, `valueAt`,
  `tick`, `ledger`, `cine`, `choosePreset`, `server.rs:531-532`). Failed attempts' coverage is in the sums: it can
  only make code look run, so a "never run" stays true.
* **m4. Scope of the run.** The brief's gestures include *exact* and *a drop*; neither ran (`run.md` §Limits;
  `view.js` `exact@126`, `view-worker.js` `exact@121` never run). The page's Limits say so; its plain-words paragraph
  ("ran every gesture they know") should too.
* **m5. Names and docs.** `docs/surface-census.md:29` and `surface-census/client.md:78,101,120,158,166,178-185` use
  row names (`lab-out-of-product`, `unused-code-out`, `av1-lossless-to-lab`) and the page's §Held an arm name (`R3`),
  against CLAUDE.md §Names. `docs/lines/client.md`'s "the one view everywhere" widens the decision's "for phones and
  desktops" (`docs/design/client.md` §2).
* **Nothing in the product changed**: the diff is `docs/` and `lab/surface-census/` only; comment budget ok. The gate
  was not run here (the census's own log: it stops at its prerequisites in a cloud container).

**Verdict:** one blocker (B1), fixed by SURFACE-CENSUS-FIX (the page corrected in place: B1, M2's scope, m2, m4, m5);
the trim rows read M1, M2, m1, m3 here. Not merged (the brief).
