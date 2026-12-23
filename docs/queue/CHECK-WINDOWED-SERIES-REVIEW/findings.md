# CHECK-WINDOWED-SERIES-REVIEW: findings (2026-12-23, blind)

Read: `claude/check-windowed-series` at `b60715f14` (PR 773) against its base `claude/release-v0` at `f893d7743` (still the
release's tip), the brief and the row's plan. This session wrote none of it.

Fixture (the row's own stand-in, rebuilt from `run_check.sh`): 40 copies of `client/contract/frames/grey-16.j2c` (160×160,
16-bit grey) packed with metadata saying 2048×2048 at 16 bits, so `memoryWindow` gives 32 of 40; the gate's 3-frame grey
series. What it lacks: the frame's real size, a real link (loopback), a GPU (SwiftShader), the hosts' 50-slice DBT series.
Chromium headless, client ts only: `client/transport/wasm/build.sh` needs `wasm-pack`, not in this container, so the WASM
client's arms were not run (not installed: the worker's procedure step 6). Behaviour only; no time is quoted.

## The claims rerun (measured, `arms.txt`)

* Wide series, served by the check: nearby, whole series, wider, on demand (each `--strip`), nearby `--telemetry`: all green.
* Wide series hosted (`series-server` and `server/dev-server.py` as `host()` starts them) under `--url`: nearby,
  `?preset=whole-series` in the address, and `--preset whole-series`: all green.
* 3-frame grey series: `--cine`, on demand, `--strip` under nearby, wider, on demand, whole series: all green.
* The parent's check on the wide series: red, "the fill did not complete: 32 of 40" (`mutants.txt`), as step (1) found.

## The mutants (measured, `mutants.txt`)

| mutant | arm | check |
| --- | --- | --- |
| M1 the controller's want one frame short (`order`, `decode` − 1) | `--series`, nearby | red (3 failures, the open's count among them) |
| M1 | `--url`, nearby | red ("32 of 31") |
| M2 the page ignores the address's preset (`presetOf(new URLSearchParams())` in `viewer.js`) | `--url …?preset=whole-series --strip` | red (32 of 40 on the device; the strip) |
| M2 | `--series --preset whole-series` | red |
| M3 whole series `keepMs: 0` (`presets.js`) | `--series --preset whole-series` | red |
| M4 `memoryWindow` halved (`VIEW_MEMORY / 2`) | `--series` and `--url`, nearby | **green** (16 of 40); red in `client/view/controller.test.mjs` |

## Read

* Nothing outside the brief changed: `check.mjs`, `run_check.sh`, `lab/viewer/{check-page,check-view,hooks}.js`,
  `client/README.md`, `docs/lines/client.md`. No flag lowers what counts as complete (ruled out by the brief): the
  expected count is the page's fill, and where the check serves the series, the window computed from its metadata.
* Gate's static steps on a scratch merge onto `claude/release-v0` (`567d67cd8`, no conflict): comment budget ok; line docs
  within 12 288 bytes (`docs/lines/client.md` 12 284); `client/view/*.test.mjs` 11 pass; `run_check.sh` parses.
  `check_links.py` 3 unresolved, in `docs/av1/queue.md` and `docs/cloud-queue.md`, neither touched by the branch.

## Findings

No blocker.

* **m1** The expected window is computed by the code under check (`check.mjs` imports `memoryWindow` and `openingWant`
  from `client/view/controller.js`), so a wrong window passes the check (M4) and is caught by the unit test only. README
  §The viewer's "that count must match the window its metadata gives" reads as an independent check; a clause saying the
  window's size is `controller.test.mjs`'s to check would keep it true. A doc's wording.
* **m2** Under `--url` (the hosts' case) the check has no metadata, so the open's count is the page's own `progress().total`,
  compared with nothing; the README says "where it serves the series", which is accurate. Theory: a controller fault that
  shrinks the fill and its count together passes under `--url`; M1 did not (the frame was still delivered).
* **m3** Theory: `allOnDevice` gives the keep part 30 s; on a host's link a 50-slice DBT series' frames past the window may
  take longer, failing a sound page. Not measured (loopback only).

Simpler form looked for: dropping the `opening` comparison would leave the fill self-referential under `--series` too;
it is one line and kills M1 a second way. Nothing simpler found.

ready to merge: `claude/check-windowed-series`, `b60715f14`
