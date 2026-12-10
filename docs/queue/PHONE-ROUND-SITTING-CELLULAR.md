State: started
started: 2026-12-10T20:06Z
heartbeat: 2026-12-10T20:12Z
outputs: (none yet)
## Resume
The cellular sitting of `docs/phone-rows/run-card-2026-12.md` (§The cellular sitting, steps a to e, then f as time and data
allow), started from `docs/queue/PHONE-ROUND-RESUME.md`. Data only: no decision, no row's state changed here. Named
`-CELLULAR`, not `-4`: the card's sitting 4 (cells 7–12) is another sitting, not run.

**Where it stands** (20:12): step a's laptop part under way; the host's hold is H3-ASK-FILL-RUN's (taken 19:42, before this
session began), so nothing against the host yet: the hold is taken the moment it is freed, before any other row.

## Setup

* **The kit**: `$R/wt-phone-host-cells` at `5c98c4978` (the card's pin; the branch's head `27a6aaf03` differs by
  `docs/lines/client.md` only); `$R/wt-migration-official` at `265ba3a7b`.
* **The migration server**: built in the card's pinned `rust:1.97-bookworm` image; the first build failed (the worktree's
  `.git` points into `$R/main`, which the card's mount `-v $R/wt-migration-official:/src` hides from the patch script):
  rebuilt with `$R` mounted at its own path.
* **The phone** (20:09): on the laptop's USB, 72 %, 30.8 °C, Chrome 158.0.8127.107, Android 16. Before: brightness auto
  (152), `stay_on` 0, timeout 30000, `low_power` 1, zen 0, mobile data 1, Wi-Fi 1 (`$R/phone-settings-before-cellular.txt`).
  Set at 20:10: timeout maximum, `stay_on` 7, `low_power` 0, DND on, brightness 1 (manual).

## Cells

| cell | start UTC | end UTC | commit | rows | battery °C start/end | machine before | repeat? |
| --- | --- | --- | --- | --- | --- | --- | --- |
