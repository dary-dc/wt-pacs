# RELEASE-EMULATOR-CHECK-REVIEW, 2026-12-23

Blind review (§Reviews, `queue-measure-2026-12-22.md`) of `claude/release-emulator-check` at `cf31bcd8d`, draft PR 749:
`docs/client/evidence/release-on-an-android-emulator.md`, its raw rows, `lab/release-on-android/`,
`.github/workflows/release-on-android.yml`, and one line each in `docs/transport/design.md` and `docs/lines/release.md`.
This reviewer wrote none of it.

## Checks, each against its source

| check | how | finding |
| --- | --- | --- |
| page pushed before the first counted run | `git log` against `gh api actions/runs/51349515684` | protocol `c96b0b9e6` 13:05:53Z; its correction `5b49720cf` 13:56:16Z; the run's head `e2c9d6f07` (which holds both), created 13:56:23Z. **Holds.** The code change between page and run (`ROUNDS` 1 to 3; the WebSocket count read after the tab closes, `settled()`) is the one the correction names |
| rows are what the page says | script over `counted-51349515684/plan.jsonl` and `rows.jsonl` | 66 units, 22 per round (8 *before*, 8 *release*, 6 *release-desktop*), every arm × scenario 3 times; 84 visits; no void. **Holds** |
| numbers recompute | the same script | the fails are exactly: *before* fallback visit 1, six checks, rounds 0, 1, 2; *release* wifi:on-demand `no_error`, round 1. No `not exact` or `no digest` anywhere; received 160 / 42 / 150 or 151 as the page says. **Holds** |
| arms at their best, separate | the workflow | both commits' images built from source by `deploy/compose.yml`, the same Chrome, `compose down -v` per unit. **Holds** (but see m3) |
| the driver's tests | `python3 lab/release-on-android/visits_test.py` in the branch's tree | 5 pass; mutated `exact_all` (dropped the `unchecked == 0` term) and the status line's `error:` read: each fails a test. **Holds** (m4) |
| comment budget, gate | `scripts/comment_budget.sh`; `gh api` run 51364889699 | budget ok; gate `success` at `cf31bcd8d` |
| merged onto `claude/release-v0` (987a442d2) | scratch merge, the gate's line-doc size step | clean merge; `docs/lines/release.md` is **12 571 bytes, over 12 288** (m1) |

## Findings

No blocker: the verdict (one fault, new in the release, on Wi-Fi's loss; everything else passes with every frame exact)
follows from the rows inside the fixtures the page names. The minors are claims stated past what was measured, and for
the gathering row; the first two are also input to WIFI-LOSS-WEBSOCKET-FIX, which is already rewriting those lines.

* **m1.** `docs/lines/release.md` goes over the line-doc size once merged onto `claude/release-v0`'s tip (12 571 bytes; 12 239
  on the tip, 12 277 on the branch). Trim one older entry on merge.
* **m2. "For the rest of the visit" is contradicted by the code, and the move is not measured.** The page (§Results, *the
  fault*), the owner's paragraph ("moves to the WebSocket for the rest of the visit. Usually that goes unnoticed") and
  `docs/transport/design.md`'s new line ("put the page on the WebSocket for the visit … (*measured*)") say the page stays
  on the WebSocket. At `19b9465fa`, `client/transport/downloader.js` `dialEither` (lines 936–945) dials the WebSocket first
  once `overWebSocket` is set, and when that dial throws, a module import that fails included, it dials WebTransport and on
  success sets `overWebSocket = !overWebSocket`, back to `false` (*derived*, from the code). The rows don't record which carrier any
  Wi-Fi visit used: `websocket_sessions` is read only in *fallback*; nginx logged no `GET /id/… 101` in any of the 6 counted
  release Wi-Fi units' logs, but those logs are read without the settle the page added for *fallback*, and the server
  logged no session after the first in any Wi-Fi unit (`session reads` once each, though 128 or more frames followed), so the logs don't
  cover the visit's end. What is measured is narrower: once (unit 26) the WebSocket's module was imported after the
  switch and failed. The owner's paragraph and the design line should say that, and label the rest *derived*. The
  design line's *measured* label is wrong for the move itself.
* **m3. The counted logs hold no module, WASM or `/series/metadata` request in any of the 66 units**, the runner's Chrome
  on its first visit included, where the setup run's `compose-10-release-wifi-nearby.log` holds all of them (35
  `/client/…` lines). The HTML and `dev-transport.json` are logged as `200` at each unit's first visit, so the cache
  clearing is not what the logs contradict. The absence isn't explained. It weakens no check, since every check reads
  the page itself, but these logs can't confirm the *cold* open or that each arm ran its own modules. The workflow's
  construction is the only evidence of that, so name it as a limit.
* **m4.** `visits_test.py` is run by neither `scripts/gate.sh` nor the cell's workflow, so a change to `visits.py` isn't
  checked by CI. Add it to the workflow's visits step or say why not.
* **m5.** The verdict says "1 of 6 Wi-Fi visits". It is 1 of the 6 at *release*, of 12 counted, and the page should say so.

ready to merge: claude/release-emulator-check, cf31bcd8d
