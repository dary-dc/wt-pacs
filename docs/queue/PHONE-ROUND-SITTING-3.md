State: started
started: 2026-12-08T22:15Z
heartbeat: 2026-12-08T22:40Z
outputs: claude/work-ledger:docs/phone-rows/raw/2026-12-08/sitting-3/ (none yet); tools in docs/phone-rows/raw/2026-12-08/tools/
## Resume
Sitting 3 of `docs/phone-rows/run-card-2026-12.md` §The sittings, started from `docs/queue/PHONE-ROUND-RESUME.md` (its §Tonight:
cell 5 on `uscine_crc2`, then `uscine_crc3`, the coordinator's yes). Data only: no decision, no row's state changed here.
PHONE-KIT-FIX has not landed: the kit's defects are worked around as in sittings 1 and 2.

**Where it stands** (22:40): the laptop's part done (below); no cell has run. The owner needs the phone for a break from about
22:48; neither cell 5 (30 min, sitting 2's measured length) nor C3 (~10 min, *derived*, never timed on this phone, and the Chrome
flag first) fits whole before it, so nothing started (the card: a cell is never cut inside). The phone's settings are put back
for the break. Cell 5 on `uscine_crc2`, then `uscine_crc3`, runs when the owner says.

## Setup

* **The tabs**: the owner was asked first (22:20; `hwclip.py`'s `close()` still closes every tab): no tabs to keep.
* **`tools/sitting2.sh`** takes `CLIP=` (default `uscine_crc1`, so sitting 2's run reads the same): cell 5 on another clip into
  `$ROWS/hwclip-copies-$CLIP`, its forms by `CLIP=... sitting2.sh prep`.
* **The forms** (22:16, the container): `uscine_crc2` 25 frames 552 × 421, L 1614562 B every one exact (`f0564d90e149`), V Q 8
  G 8 345381 B every one decoded (`6d6b46848867`); `uscine_crc3` 28 frames 552 × 421, L 1787132 B exact (`0d094a351e74`), V
  406349 B decoded (`376c12b696ba`).
* **The phone** (22:23, the owner unlocked it): on the laptop's USB, 100 %, 30.9 °C, Chrome 158.0.8127.107 (not running).
  Before: brightness auto, `stay_on` 0, timeout 30000, `low_power` 1, zen 0, mobile data 1 (`$R/phone-settings-before-s3.txt`).
  Set at 22:24 (timeout maximum, `stay_on` 7, `low_power` 0, DND on, brightness 1), put back at 22:38 for the owner's break.

## Cells

| cell | start UTC | end UTC | commit | rows | battery °C start/end | machine before | repeat? |
| --- | --- | --- | --- | --- | --- | --- | --- |
