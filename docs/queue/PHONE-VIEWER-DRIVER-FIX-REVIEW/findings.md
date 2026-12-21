# PHONE-VIEWER-DRIVER-FIX-REVIEW: findings on PR 591 (`claude/phone-viewer-driver`, `bd9fcda2c..a684cfa5a`)

Blind review, 2026-12-21, by a session that wrote none of PR 591 nor its first review. Read whole: the diff
`bd9fcda2c..a684cfa5a` (`lab/phone/viewer_cells.py`, `viewer_cells_test.py`, `viewer_cells_dry.sh`, `lab/phone/README.md`,
`docs/lines/transport.md`) and the files it touches, against `docs/queue/PHONE-VIEWER-DRIVER-REVIEW/findings.md` and the
fix's plan (`docs/queue-network-change-2026-12-20.md` §PHONE-VIEWER-DRIVER-FIX); `client/viewer/{viewer,telemetry}.js`,
`client/view/controller.js`, `deploy/nginx/wt-pacs.conf.template`, `server/dev-server.py` for what the driver reads.
Not merged (the brief).

**Verdict: no blocker. Every finding of the first review is closed; three minor and two nits, new.** The driver still
needs no server change (`git diff --stat bd9fcda2c a684cfa5a -- server deploy client` is empty) and sends no report
(measured below, with a control that sends).

## What was run (fixtures and limits)

* **The dry run re-run with reports offered**, `viewer_cells_dry.sh` as committed (both hosts start with `--visit-reports`),
  `--seed review2 --pairs 2`: headless Chromium (Playwright's) on this 4-core cloud container, every server on loopback, the
  script's 20-frame 90×70 synthetic pair. One series: **14 opens, 0 failed**; several series without `--series`: **refused
  on the first open**, naming the list page (`"wt-pacs series" at /?run=…`); with `--series view`: **14 opens, 0 failed**;
  **no visit report arrived** (the file never created). Rows and reads: `dry/`. Times nothing: loopback, a series whose
  whole length is the window, so the bytes at the fill equal the end's and B1's difference cannot show here.
* **Control, a page set to send** (the wipe's choice mutated `keep` → `send`, `--cells J --pairs 1`): **16 reports arrived
  and the dry run failed** "a visit report was sent" (`dry/control-send.txt`). So M2's check sees a send.
* **Controls, two of my mutants the tests miss** (below), each through the dry run (`--cells J --pairs 1`): the page wait
  without its nonce clause: all opens ok, the run passes (`dry/control-nonce.txt`); no wait for the fill's report: 1 of 2
  J opens failed "Uncaught" on the first host, 0 on the second, **and the dry run exited 0** (`dry/control-no-fill-wait.txt`; m2).
* **Mutants**: the fix's 30 (`docs/queue/PHONE-VIEWER-DRIVER-FIX/mutate.py`) re-run: 30 killed. Mine, 17 on the fix's new
  code (`mutate.py`, `mutants.txt`): **9 killed, 8 survived** (m3).
* **The gate**: stops at its prerequisites on `client/transport/wasm/pkg/transport_wasm_bg.wasm` (no `wasm-pack` in this
  container; a worker installs nothing), `gate.log`; as in the fix and the first review. The step the PR adds,
  `viewer_cells_test.py`, passes (23 tests); `scripts/comment_budget.sh` passes on the changed files. No CI check run on
  `a684cfa5a`. To run the dry run here OpenJPH was built from its pinned commit (`c68064d0`, `ingest/tools.sh`'s step; the
  script's `meson` step for dav1d is missing here) and `client/transport/ts/build.sh --product`.

## Closure of the first review's findings

| finding | closed? | how checked |
|---|---|---|
| B1 goodput | **yes** (see m1) | `fillView` from the report the fill asks (`SEEN`), kept beside the end's; `goodput()` = `fillView.bytes`×8 ÷ `report.fillMs`; in `--read`; test `test_the_view_bytes_at_the_fill_are_kept_beside_the_ends`; dry rows carry it |
| M1 `--series` | **yes** | open fails "not the viewer: <title> at <path>", run refused naming `--series`; measured on the several-series host; deploy's `location = /` sends `/?run=…` without `series` to `list.html` where `wt/index.json` exists (theory, from the template) |
| M2 no report checked | **yes** | dry run offers reports and fails when one arrives; control above |
| m1 surviving mutants | **yes** | the review's 10 survivors each killed (re-run) |
| m2 budget undercount | **yes** | README §The data budget undercounts |
| m3 order | **yes**, as the finding asked (see n1) | `plan()` rotates per pair, each arm first once a block, origins alternating; tested and mutated |
| m4 limits | **yes** | README: the presses landed after the fill on loopback (my run too: every `filled: true`); `--read` is a first look |
| n1 memory | **yes** | `memAvailableMiB` in `Phone.state` |
| n2 garbled answer | **yes** | `ValueError`, `KeyError` fail the open; tested (KeyError only, m3) |
| n3 Wi-Fi | **yes** | refused at the start unless `--wifi`; tested |

## Minor

**m1. The goodput's bytes are read a moment after the fill, and `fillView.at` cannot say how long after.** The report the
fill asks is built after an `await view.telemetry()` round trip to the view worker (`viewer.js` `#report.onclick`), so
`fillView.bytes` includes what arrived in that lag; D's and T's pass keep fetching past the window then, so the derived
goodput is biased up by about lag × link rate ÷ bytes at the fill (*theory*; a 50 ms lag at a 20 Mbit/s link adds about
125 kB). The README says "`fillView.at` says when", but `view.at` counts from the page's start (`telemetry.js`,
`t.at - openedAt`) and `report.fillMs` from the view session's issue (`controller.js` `now() - this.issuedAt`), so the two
are on different clocks and their difference (3 to 76 ms in this dry run) mixes the lag with the page's boot. Simplest fix:
`SEEN` stamps `performance.now()` when the fill's report arrives, so the row holds the lag on the navigation's clock beside
`fillMs`; or the README says the bias and drops the claim. Not a blocker: the band is a coarse sort and the bias is small
against a cellular fill of seconds (theory, not measured on a phone).

**m2. The dry run passes with failed opens.** It fails only on a report sent or a several-series start not refused; a
driver that fails opens passes (the no-fill-wait control: 1 of 2 failed, exit 0). The fix's own evidence ("0 failed") is
read from its log, not enforced. Fail the script when `--read` reports any failed open.

**m3. Eight of my mutants survive the tests** (`mutants.txt`): `FILL_VIEW_JS` dropping `at`; `goodput()` without its null
check on `bytes` (a row with no fill report then breaks `--read`); no wait for the fill's report (the dry run catches it only
by chance, above); `--read` without the goodput line; the page wait without its nonce clause (neither the tests nor the dry
run catch it: *theory*, on a slow phone the origin's error page, `readyState` complete, can answer before the viewer commits,
and the whole run is refused as "not the viewer"); `memAvailableMiB` left in kB; a `ValueError` ending the run; `figure()`
rounding small values to integers. The fake page answers any unknown expression `True` and returns `FILL_VIEW_JS`'s value by
its text, so no test runs the page-side code it names. Each wants a test that fails on it.

## Nits

* **n1.** The rotation is cyclic, so with D's three arms an arm that is not first always follows the same one (exact after
  view, level after exact, view after level, never the reverse). Each arm leads once a block as the round asks, but
  "no arm may always follow another" (`round-3-mobile.md` §The cells, Order) holds by position, not by predecessor. Six
  pairs is two blocks of three: the second block reversed (a Williams order) balances the predecessors at no cost (*theory*).
* **n2.** The no-report check runs as soon as the last open's tab is closed; a beacon a page sent on being hidden could land
  after it. The send control shows sends arrive during the opens, so this is theory only.
