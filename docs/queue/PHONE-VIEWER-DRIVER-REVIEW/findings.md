# PHONE-VIEWER-DRIVER-REVIEW: findings on PR 591 (`claude/phone-viewer-driver` at `bd9fcda2c`)

Blind review, 2026-12-21, by a session that wrote none of PR 591. Read whole: `lab/phone/viewer_cells.py`,
`viewer_cells_test.py`, `viewer_cells_dry.sh`, `lab/phone/README.md` §The viewer's cells, the `scripts/gate.sh` and
`docs/lines/transport.md` lines; against the brief (`docs/queue-network-change-2026-12-20.md` §PHONE-VIEWER-DRIVER), the cells
of `claude/phone-host-cells:docs/phone-rows/round-3-mobile.md` (`5c98c4978`), the 2026-12-10 rows
(`docs/phone-rows/raw/2026-12-10/sitting-cellular/b-T-D/mobile.jsonl`), `client/viewer/{viewer,telemetry}.js`,
`deploy/nginx/wt-pacs.conf.template` and `server/dev-server.py` at the PR's head. Not merged (the brief).

**Verdict: one blocker (B1), two major (M1, M2), four minor, three nits.** The two claims the brief asks checked hold:
the PR changes nothing under `server/`, `deploy/` or `client/` (diff stat empty there), and it sends no report (measured
below).

## What was run (fixtures and limits)

* **The dry run redone**, `viewer_cells_dry.sh` as written but for two flags on the dev server (`--visit-reports`, so the host
  *offers* reports as a deploy with them does, and `--log-requests`): `dry/dry_visit.sh`. Headless Chromium (Playwright's) on
  this 4-core cloud container, `--seed review1 --pairs 2`, the script's 20-frame 90×70 synthetic pair, every server on
  loopback. **14 opens, 0 failed**, each cell's rows seen (`dry/read-dev-server.txt`, `dry/rows-dev-server.jsonl`); level fell
  back to exact as the README says. **No report was sent: the reports file was never created (0 POSTs)**. Its control: the
  same run with the wipe's choice mutated to `send` POSTed **8 reports in 4 opens** (cells J, 1 pair), so the check sees a send.
  Times nothing: loopback, a 20-frame series.
* **A several-series host**, `dry/dry_sd.sh`: the same pair under `dev-server.py --series-dir` (the shape `deploy`'s nginx
  takes with `EVERY_SERIES`, `check_equivalence.sh` holds the two equal). Without `--series`: **4 of 4 opens failed "the page:
  not in 30 s", "stopped: 4 opens failed in a row"** (`dry/rows-several-series-no-series.jsonl`); with `--series view`: 7 of 7
  ok (`dry/read-several-series-with-series.txt`).
* **Not run**: a local `deploy` image (the brief's check). This container has no container daemon and a worker starts none;
  the author's run did not use one either (README says so). The deploy's routing was read instead (theory, from the template):
  `/viewer-cells-<nonce>` meets `location / { return 404; }`; `/` with `?series=` is the viewer; `/` without it, on a host with
  `wt/index.json`, is the list (M1). No phone, `adb`, `am start` or radio was run.
* **Mutants of my own**, 18, each against `viewer_cells_test.py` (`mutate.py`, `mutants.txt`): 8 killed, **10 survived** (m1).
* **The gate**: not runnable here: its prerequisites step stops on `client/transport/wasm/pkg/transport_wasm_bg.wasm`
  (no `wasm-pack` in this container; a worker installs nothing), `gate.log`. The step the PR adds,
  `viewer_cells_test.py`, passes (11 tests), and `scripts/comment_budget.sh` passes on the new files. CI shows no check run on
  `bd9fcda2c`.

## Blocker

**B1. The rows cannot give an open's goodput, so the round's band read and the link-or-decode question are lost.** The
round's rule reads every measure "again inside each goodput band", a pair's band being "its fastest open's goodput, the one the
link, not the decoder, bound" (`round-3-mobile.md` §The cells, §The rule), and the 2026-12-10 rows carry `goodputMbps`,
`wireBytes` at the fill and `endWireBytes`. Here the only bytes are the report's `view.bytes`, read once at the end of the open:
after D's and T's pass, which fetches past the window (50 frames against 15 or 16 on `dbts_b1`), so `bytes ÷ fillMs` overstates
it, and nothing else in the row recovers the bytes at the fill (in the redone dry run, `view.at` 2238 ms against `fillMs`
162 ms). The README's "not exposed by the product" list omits it and says no cell's read-out needs what is missing. No hook is
needed: the page's own report, read when the fill is seen (as the open already waits for it), holds `view.bytes` and `view.at`
then. A phone sitting's rows cannot be re-derived afterwards, so this is fixed before the phone runs it.

## Major

**M1. Without `--series`, every open fails on a host of several series.** `page_url` leaves `series` out, `--series`'s help says
"default the one each serves", and the README's command marks it optional; but `deploy`'s nginx sends `/` without `?series=` to
the list page wherever `wt/index.json` exists (`location = /`), so the watcher never finds `#status` and each open fails after
30 s with "the page: not in 30 s", which does not say why (measured above). Make `--series` required (or refuse at the start
when `/` is the list), and say in the failure which page loaded.

**M2. Nothing in the PR checks "no report is sent".** The wipe's `keep` (`WIPE_JS`) and the report button's capture (`SEEN`)
are what keep a report off the host; mutating either survives the tests, and the dry run's dev server does not offer reports, so
a page set to send would send nothing there either. Add `--visit-reports` to the dry run and fail it when the file appears (the
control above shows this catches the `send` mutant), or a unit check on the two strings.

## Minor

* **m1. Surviving mutants**: `evaluate` with no retry on "Cannot find default execution context" (one of the phone session's
  named faults; a fake page raising it once covers it); a rerun skipping failed opens; no stop after 4 failures in a row; no stop
  past `--most-mb`; a wipe that leaves files accepted; the cache left on; steps over 100 ms counted as `>=`. Each wants a test
  that fails on it, mutated.
* **m2. The data budget undercounts.** `wire_mb` sums the report's `view.bytes`: the view session's arrivals only, so a Lossless
  press's exact frame (the exact client, `controller.js` `telemetry()`), a failed open's bytes (no report), and an open whose
  session had closed (`arrivals: null`, `consumer.js` `#ended`) count 0. Say so in the README or count `pageBytes` and the
  failed opens' estimate.
* **m3. The order is not the round's.** Each pair is an independent shuffle of every origin-arm; the round puts "every arm first
  once" in each block so "no arm may always follow another". With 4 to 6 opens a pair and 6 pairs, a shuffle can leave an arm
  after another throughout. A rotation per pair (a Latin square over origin × arm) keeps both properties.
* **m4. The dry run never pressed during the fill**: on loopback all 4 `filling` presses landed after it (`filled: true`), so
  J's second arm was not exercised as itself; and `--read` gives each group's median and range only, not the round's paired
  differences with their interval and "matters from", nor host against host. Say both in the README's limits.

## Nits

* **n1.** The 2026-12-10 rows' `memAvailableMiB` is not read in `device`.
* **n2.** A `ValueError` or `KeyError` inside an open (a garbled DevTools frame, a report without `steps`) ends the run instead
  of failing the open; the rows so far are kept (each line flushed).
* **n3.** The phone's Wi-Fi is recorded but not refused for the cellular cells; the round refused to start with Wi-Fi on.
