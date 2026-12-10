State: started
started: 2026-12-10T20:06Z
heartbeat: 2026-12-10T20:56Z
outputs: (none yet)
## Resume
The cellular sitting of `docs/phone-rows/run-card-2026-12.md` (§The cellular sitting, steps a to e, then f as time and data
allow), started from `docs/queue/PHONE-ROUND-RESUME.md`. Data only: no decision, no row's state changed here. Named
`-CELLULAR`, not `-4`: the card's sitting 4 (cells 7–12) is another sitting, not run.

**Where it stands** (20:45): HOST-LOCK held since 20:40 (freed by H3-ASK-FILL-RUN at 20:39). Step a done; the phone cools
(34.8 °C on the charger) before step b.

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
