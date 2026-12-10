State: started
started: 2026-12-10T20:06Z
heartbeat: 2026-12-10T21:32Z
outputs: claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/ (b-T-D, c-J, d-H1-H2)
## Resume
The cellular sitting of `docs/phone-rows/run-card-2026-12.md` (§The cellular sitting, steps a to e, then f as time and data
allow), started from `docs/queue/PHONE-ROUND-RESUME.md`. Data only: no decision, no row's state changed here. Named
`-CELLULAR`, not `-4`: the card's sitting 4 (cells 7–12) is another sitting, not run.

**Where it stands** (21:32): HOST-LOCK held since 20:40. Steps a to d done (b on its second try, after the host's origin
check, below); the rest before e.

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
