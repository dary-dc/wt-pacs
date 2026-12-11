State: done
started: 2026-12-10T20:06Z
heartbeat: 2026-12-11T03:32Z
outputs: claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/ (b-T-D, c-J, d-H1-H2, e-migration, f-survival); the sitting's tools in docs/phone-rows/raw/2026-12-10/tools/
## Resume
The cellular sitting of `docs/phone-rows/run-card-2026-12.md` (§The cellular sitting, steps a to e, then f as time and data
allow), started from `docs/queue/PHONE-ROUND-RESUME.md`. Data only: no decision, no row's state changed here. Named
`-CELLULAR`, not `-4`: the card's sitting 4 (cells 7–12) is another sitting, not run.

**Where it stands**: **done**, 12-11 03:32 (the owner closed the day). Steps a to e whole (b and e each on a second
try, named below); f: O, O-press, I and H3 whole (I and H3 in a second part, 12-11 02:20–02:52); L in a third part
(03:12–03:30): five rows, only runs 2 and 3 to its procedure, run 6 none (below).
First part ended 23:40 (the phone stayed locked to 23:30, the owner busy). The host's server put back as its deploy has it, the sitting's `/tmp` files removed, `lab-host/jobs` the same head
at the end as at the start (`50a8d428d`, no runner job during the sitting); HOST-LOCK freed. The phone's settings put back
from the before file, `adb` port maps removed. Nothing decided here: the data only.

## Setup

* **The kit**: `$R/wt-phone-host-cells` at `5c98c4978` (the card's pin; the branch's head `27a6aaf03` differs by
  `docs/lines/client.md` only); `$R/wt-migration-official` at `265ba3a7b`.
* **The migration server**: built in the card's pinned `rust:1.97-bookworm` image; the first build failed (the worktree's
  `.git` points into `$R/main`, which the card's mount `-v $R/wt-migration-official:/src` hides from the patch script):
  rebuilt with `$R` mounted at its own path.
* **Step 0 of survival** (20:10, the phone only): every command answered; `KEYCODE_SLEEP` gives `mWakefulness=Dozing` (the
  always-on display), not Asleep; `keyevent 82` does not pass the secure lock (the keyguard stayed): L needs the owner's unlock
  at each `unlock`, or no lock for the step.
* **The host** (20:40–20:44, after the hold): `lab-host/jobs` at `50a8d428d` (the head the end compares); x86_64; `dbts_b1` and
  `dbts_b1-q8-g8` the same SHA-256 on host and laptop; `dbts_b1-level` copied (hash checked) and installed, server and web
  restarted (the compose run as `labrun` inside its own shell: the card's `cd` as the SSH user is refused), server healthy;
  `level: served` (metadata and transport file 200 for all three). The migration server in `/tmp` on the host, runs; UDP 4434
  free. Host mode, no stats, as H3-ASK-FILL-RUN left it.
* **Chrome before step b** (20:44): one round tab left from an earlier round (`127.0.0.1:8765`) closed over DevTools; restarted
  on `about:blank`, one tab (screenshot `$R/logs/cell/before-b.png`).
* **Step b's first try** (20:47:22–20:47:39): the warm-up's open failed, "the downloader failed to start: Opening handshake
  failed"; the host's server logged `session refused: origin not allowed`, origin `http://127.0.0.1:8765` (the kit's page, over
  `adb reverse`). The deploy at `621caeaa5` admits only a page on the host it dials (`docs/WIRE.md` §Which pages may dial); the
  kit predates the check reaching the host, and the card's dry run never met it. No pair ran; the row is kept (`rows.jsonl`'s
  first open, `ok: false`).
* **The workaround, for the sitting only** (20:53): the host's server recreated from the same image (`sha256:10ad32a96…`)
  with a compose override in the host's `/tmp` adding `--allow-origin` for the host's own `https://` name and
  `http://127.0.0.1:8765`, `:8766`, `:8767`; healthy. Nothing else in its command changed. Put back at the end (the override
  removed, the server recreated as the deploy has it).
* **The phone** (20:09): on the laptop's USB, 72 %, 30.8 °C, Chrome 158.0.8127.107, Android 16. Before: brightness auto
  (152), `stay_on` 0, timeout 30000, `low_power` 1, zen 0, mobile data 1, Wi-Fi 1 (`$R/phone-settings-before-cellular.txt`).
  Set at 20:10: timeout maximum, `stay_on` 7, `low_power` 0, DND on, brightness 1 (manual).

## Cells

| cell | start UTC | end UTC | commit | rows | battery °C start/end | machine before | repeat? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| b: the mobile round, cells T then D, 6 pairs each, the warm-up (`round-3-mobile.md`) | 20:49:59 | 21:01:26 | `5c98c4978` (rows' `code` `5c98c49789`) | `docs/phone-rows/raw/2026-12-10/sitting-cellular/b-T-D/` (`mobile.jsonl` stripped by the kit, `mobile-read.txt` the kit's read, `round.log` with the host as HOST, `seed`, `watch.log`) | 33.0 / 36.4 (peak 36.4) | laptop load 0.08; charger (laptop USB), DND, power saving off, Wi-Fi off, data on, LTE (NR none) on every open; the host's server with the sitting's `--allow-origin` | no: 33 opens, 32 ok; the failed one is the first try's warm-up (20:47, the origin refusal). Data counted by the opens: 533 MB on the wire. The watcher silent of faults (link held, screen awake; the launcher in front for a second between opens, Chrome's restarts) |
| c: the mobile round, cell J, 6 pairs (the same OUT, so its `mobile.jsonl` holds b's opens too) | 21:11:47 | 21:15:04 | `5c98c4978` | `docs/phone-rows/raw/2026-12-10/sitting-cellular/c-J/` (`mobile-b-and-c.jsonl`, `mobile-read.txt` with T, D and J, `round.log`, `watch.log`) | 32.7 / 34.7 (peak 34.7) | the rest 21:01–21:11 (10 min); as b | no: 14 opens (2 warm-ups, 12 J), all ok; the whole OUT 47 opens, 46 ok, 636 MB on the wire; the watcher silent of faults |
| rest, Wi-Fi back on | 21:15:04 | 21:25:19 | | | 34.7 / 30.9 | | Chrome on `about:blank` |
| d: survival H1 (5 runs) and H2 (5 runs) (`survival-device.md`) | 21:25:20 | 21:29:39 | `5c98c4978` | `docs/phone-rows/raw/2026-12-10/sitting-cellular/d-H1-H2/` (`rows.jsonl` stripped by the driver, `runs.txt` each run's own fields, `driver.log`, `watch.log`) | 30.9 / 34.2 (peak 34.2) | charger, DND, power saving off; the driver set the radios a run | no: 10 runs, every one ok and owed at t0, every fill completed, 0 withheld. The driver's `transport` sample is None on every sample (its parse of `dumpsys connectivity` finds no WIFI or CELLULAR on this phone): the radios' state is not in the rows, only the actions the driver took. Its 4 min against the card's ≤ 40 (each run ends at its fill) |
| rest | 21:29:39 | 21:39:47 | | | 34.2 / ≤ 33 | | Chrome restarted on `about:blank` |
| e, first try | 21:39:48 | 21:40:02 | `265ba3a7b` | `e-migration/driver-try1.log` | ≤ 33 | | yes, run again at once: two harness faults, no round ran. (1) `handover.py run` opens its tab by DevTools `/json/new`, which Chrome 158 on this phone answers 500 "Could not create new page" (also for `about:blank`, checked by hand); (2) `server/dev-server.py` died at its start: it runs `gen_dev_cert.sh --if-needed`, which needs `openssl`, absent on the laptop. Fixed for the step, the tool's logic untouched: `handover_am.py` (in `docs/phone-rows/raw/2026-12-10/tools/`) runs `handover.py` with its `open_tab` replaced by `am start` and a wait for the URL in `/json/list`; the dev certificate made with the `rust` image's `openssl` (`OPENSSL=` as the resume says), and `client/dev-transport.json`, which that script rewrote, put back to the host's `wt_url` on 4434 |
| e: migration (`claude/migration-official:docs/transport/evidence/connection-migration.md` §5), 8 rounds, `usb_cine` 64 frames at 937 ms, Wi-Fi off at 8 s, on at 20 s | 21:40:56 | 21:51:51 | `265ba3a7b` (series-server built from it with `--features telemetry`, on the host's UDP 4434 for the step only, the host's CA certificate) | `docs/phone-rows/raw/2026-12-10/sitting-cellular/e-migration/` (`handover.jsonl`, `path.jsonl` with every `remote` replaced by a label `remote-N` in order of first sight, 24 of them; `summary.txt`, `clocks.txt`, `driver.log`, `watch.log`; `handover_am.py` in `docs/phone-rows/raw/2026-12-10/tools/`) | 30.8 / 31.0 | charger, DND, Wi-Fi on, data on at the start of each round; clocks phone − host −721 ms (within the 2 s) | no: 8 rounds, each `done` on Wi-Fi at its start, none void; the summary's outcome at every switch of every round is `died` (one re-dial a switch, 0 moved sessions, 0 unclaimed moves), longest wait at the switch to mobile 1 625–2 668 ms, back to Wi-Fi 251–647 ms (the summary's own lines) |
| rest | 21:51:51 | 22:02:02 | | | 31.0 / ≤ 33 | | Chrome restarted on `about:blank` |
| f: survival O, 6 runs (outages 60, 10, 300, 300, 10, 60 s) | 22:02:03 | 22:18:15 (run 6's row) | `5c98c4978` | `docs/phone-rows/raw/2026-12-10/sitting-cellular/f-survival/` (`rows.jsonl` the whole OUT, H1 and H2 included; `runs.txt` each f run's own fields) | ≤ 33 / 31.5 (22:05, the last watcher line before) | charger, DND; the driver sets the radios a run | no: 6 runs, every one owed at t0, 0 withheld, every fill completed |
| f: survival O-press, 6 runs (the same outages, a press at 1 s) | 22:18:15 | 22:32:41 | `5c98c4978` | `f-survival/` (as O) | ≤ 33 / 32.2 | as O | no: 6 runs, every one owed at t0, 0 withheld, every fill completed (`fillMs` 1.6–1.7 s, before each outage began) |
| f: survival L, stopped after run 1 of 6 | 22:32:47 | 22:34:30 | `5c98c4978` | `f-survival/` (`rows.jsonl`: L run 1 only; `L-lock-states.log`, with `tools/l-prompt.sh`: the phone's wakefulness and keyguard each second, and the owner's prompts) | ≤ 33 | as O; the owner to unlock at each wake (the secure lock kept: setting it to none deletes the phone's fingerprints and face, Samsung's own warning) | **yes, whole, in a later sitting**: run 1 (10 s) wrote its row with the keyguard still up (woken 22:33:10, not unlocked before its fill completed); run 2 locked again at 22:33:40 with no unlock between, so it opened under the keyguard, not as the cell registers; the owner then had no time, and the driver was stopped (SIGINT, 22:34:30) before run 2 wrote a row. Cell L is not run here; run 1's row is kept and named, not counted. A later L wants the owner free for ~30 min, an unlock within seconds of each wake (the next run starts ~15 s after a run's row) |
| I and H3, first part | — | — | | | | | not run then: armed at 22:36 to start at one unlock; the phone stayed locked to 23:30 (the owner busy), so the first part ended; run in the second part, below |
| the end | 23:30 | 23:40 | | | 30.3 (23:05) | | the host: server recreated as the deploy (`--bind`, `--websocket`, no `--allow-origin`), healthy, the three series' metadata 200; `/tmp/series-server-telemetry`, `path.jsonl`, `dbts_b1-level.*`, `compose.sitting.yml` removed; `dbts_b1-level` stays installed in the studies (the kit's drivers need it). `lab-host/jobs` `50a8d428d` at start and end. The phone: brightness auto (152), `stay_on` 0, timeout 30000, `low_power` 1, DND off, data 1, Wi-Fi 1, checked after |
| I and H3, second part: the host held again 02:20 (freed by TCP-WAYS-RUN at 02:01), the same `--allow-origin` override (the server's image now `a8918316f…`, as TCP-WAYS-RUN left it; only the arguments changed), the phone unlocked by the owner on plugging in and kept awake | 02:20 | 02:21 | | | | | settings before in `$R/phone-settings-before-cellular-2.txt`; `lab-host/jobs` `0ede18b06` at start and end |
| f: survival I, 9 runs (idle 10, 60, 300 s × 3, then a press and a far jump) | 02:21:05 | 02:43:23 | `5c98c4978` | `f-survival/` (`rows.jsonl` the whole OUT; `runs.txt`; `driver-I-H3.log`, `watch-I-H3.log`) | 31.0 / ~33 | charger, DND, power saving off; start on cellular (the driver) | no: 9 runs, every one owed at t0, 0 withheld, every fill completed (`fillMs` 1.6–2.0 s, before each idle ended) |
| f: survival H3, 3 runs (four handovers at 0, 20, 40, 60 s) | 02:43:23 | 02:47:27 | `5c98c4978` | as I | ~33 / 34.1 (peak 34.2) | as I | no: 3 runs, every one owed at t0, noticed 2 095–2 296 ms, 0 withheld, every fill completed. The watcher saw the front app empty once (02:35:56) and `com.wssyncmldm` (the phone's device-management service) in front at 02:47:19, after run 3's fill |
| the end, second part | 02:47 | 02:52 | | | | | the host's server put back as its deploy (`--bind`, `--websocket`), healthy, the override file removed; the phone's settings put back and checked; HOST-LOCK freed |
| L, third part: the host held 03:12 (free since 02:48), the same `--allow-origin` override (image `a8918316f…`), the owner's first unlock 03:13:12 | 03:12 | 03:13 | | | 30.3 | | settings before in `$R/phone-settings-before-cellular-3.txt`; `lab-host/jobs` `0ede18b06` at start and end |
| f: survival L, runs 2–6 (the driver took run 1 of 12-10 22:33 as done) | 03:13:12 | 03:27:08 (stopped) | `5c98c4978` | `f-survival/` (`rows.jsonl`, `runs.txt`, `driver-L.log`, `L-lock-states-2.log` the phone's wakefulness and keyguard each second, `watch-L.log`) | 30.3 / — | charger, DND, power saving off; the owner unlocks at each wake | **in part**: by `L-lock-states-2.log`, run 2 (60 s) and run 3 (300 s) opened unlocked and were unlocked 6 s and 7 s after their wakes, before their rows: the cell's procedure. Run 4 (10 s) opened unlocked, its row written 12 s after its wake with the keyguard still up (as run 1 of 12-10, which also ran on the earlier server image `10ad32a96…`). Run 5 (60 s) opened under the keyguard (no unlock after run 4's wake) and wrote its row with it up. Run 6 (300 s) opened under the keyguard, the screen woken by hand at 03:25:59 and unlocked 03:26:01 (207 s into its lock), the driver stopped at 03:27:08 (the owner closed the day) before its row. Every row: owed at t0, 0 withheld, fill completed |
| the end, third part | 03:27 | 03:32 | | | | | the host's server put back as its deploy, healthy, the override file removed; the phone's settings put back and checked; HOST-LOCK freed |

## For the next sitting (what this one learned; the data's reading is not here)

* **Left on the cellular card**: L to its procedure: runs 2 and 3 are (third part); runs 1, 4, 5 and 6 are not, each
  named in its table row. A later L into a fresh OUT (`survival.py phone OUT --cells L`) runs all six again; L is 6 runs, about 15 min: 740 s of locks and six short opens, *corrected 2026-12-10 23:50, was "the owner free ~30 min"*; the owner unlocks within seconds of each of the six wakes; the secure lock
  is kept: Samsung deletes fingerprints and face with it). I and H3 ran in the second part. **What L needs that the third part lacked**: the owner unlocks within
  seconds of every wake, and again before the next run's lock (~15 s after a row); a run's row can land before the unlock.
* **The host's origin check** (`621caeaa5`): the kit's pages come from `http://127.0.0.1:8765`–`8767`, which the deploy
  refuses; a sitting against the host needs `--allow-origin` for them beside the host's own `https://` name, as here
  (a compose override in the host's `/tmp`, removed at the end), until the kit or the deploy carries it.
* **The migration tool on this phone**: DevTools `/json/new` answers 500 in Chrome 158 here (`tools/handover_am.py`
  opens by `am start` instead); `server/dev-server.py` needs `OPENSSL=` set (the laptop has no `openssl`).
* **The survival driver's `transport` sample is None on this phone** (its parse of `dumpsys connectivity`), so the rows
  hold the actions taken, not the radios' state.
* **Counted time**: b 11 min, c 3 min, d 4 min, e 11 min, O 16 min, O-press 14 min: far under the card's upper bounds.
  **Data**: b and c 636 MB on the wire by the opens' own count; d, e and f not counted by their drivers.
* **Fixtures and limits**: one phone (S23, Android 16, Chrome 158.0.8127.107) on the laptop's USB charge, brightness 1;
  one carrier at one place, LTE (NR none) on every open of b and c; one host (the lab host, host mode, no stats, its
  ceiling as HOST-CEILING states it; nothing here measures it); `dbts_b1`'s three series (view `q8-g8`, exact, level) and
  `usb_cine` (64 frames) only; 6 pairs a mobile cell, 5 runs a handover cell, 8 migration rounds, 6 outage runs a cell.
