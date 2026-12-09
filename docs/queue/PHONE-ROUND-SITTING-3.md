State: done
started: 2026-12-08T22:15Z
heartbeat: 2026-12-09T01:40Z
outputs: claude/work-ledger:docs/phone-rows/raw/2026-12-08/sitting-3/ (cell-5-copies-uscine_crc2, cell-5-copies-uscine_crc3); tools in docs/phone-rows/raw/2026-12-08/tools/
## Resume
Sitting 3 of `docs/phone-rows/run-card-2026-12.md` §The sittings, started from `docs/queue/PHONE-ROUND-RESUME.md` (its §Tonight:
cell 5 on `uscine_crc2`, then `uscine_crc3`, the coordinator's yes). Data only: no decision, no row's state changed here.
PHONE-KIT-FIX has not landed: the kit's defects are worked around as in sittings 1 and 2.

**Where it stands**: **done**, 01:35. Cell 5 ran whole on `uscine_crc2` (00:21–00:51) and `uscine_crc3` (01:01–01:31), each
planted fault caught. The phone's settings are put back (as before the sitting), adb on USB only, the harness's port maps removed.
Nothing decided here: the data only. Before the
owner's break (22:38–00:20) nothing ran: neither cell 5 (30 min) nor C3 fitted whole in what was left. **C1–C3 are out of this
sitting**: the owner's answer to the coordinator on 12-08, the Chrome command-line flag stays off.

## Setup

* **The tabs**: the owner was asked first (22:20; `hwclip.py`'s `close()` still closes every tab): no tabs to keep.
* **`tools/sitting2.sh`** takes `CLIP=` (default `uscine_crc1`, so sitting 2's run reads the same): cell 5 on another clip into
  `$ROWS/hwclip-copies-$CLIP`, its forms by `CLIP=... sitting2.sh prep`.
* **The forms** (22:16, the container): `uscine_crc2` 25 frames 552 × 421, L 1614562 B every one exact (`f0564d90e149`), V Q 8
  G 8 345381 B every one decoded (`6d6b46848867`); `uscine_crc3` 28 frames 552 × 421, L 1787132 B exact (`0d094a351e74`), V
  406349 B decoded (`376c12b696ba`).
* **The phone** (22:23, the owner unlocked it): on the laptop's USB, 100 %, 30.9 °C, Chrome 158.0.8127.107 (not running).
  Before: brightness auto, `stay_on` 0, timeout 30000, `low_power` 1, zen 0, mobile data 1 (`$R/phone-settings-before-s3.txt`).
  Set at 22:24 (timeout maximum, `stay_on` 7, `low_power` 0, DND on, brightness 1), put back at 22:38 for the owner's break;
  set again at 00:20 (the same, and mobile data off, background processes ended).
* **Chrome before cell 5** (00:20): restarted on `about:blank`; two targets, `about:blank` and a `chrome://flags` page the owner
  had open, closed over DevTools (`/json/close`); one tab left (screenshot `$R/logs/s3-before-crc2.png`). Chrome not driven
  over 9222 during the cell (the forward removed).

## Cells

| cell | start UTC | end UTC | commit | rows | battery °C start/end | machine before | repeat? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5: cell C on `uscine_crc2` with the software arm | 00:21:12 | 00:51:12 | `fb73ee025` | `docs/phone-rows/raw/2026-12-08/sitting-3/cell-5-copies-uscine_crc2/` (`copies-mutate/`, `copies/` with rows, `copies.json`, device log; `run.log`, session, `watch.log`) | 31.1 / 32.7 | load 0.70; charger (laptop USB), DND, power saving off, mobile data off | no: `?mutate=draw` PASS (every L frame of every arm not exact, no page error); then 3 rounds, 130 rows, PASS every draw ran, PASS every arm recorded; opens at 32.2–33.0 °C; the watchers silent of faults (link, screen awake, Chrome in front) |
| rest | 00:51:12 | 01:01:17 | | | 32.7 / 31.3 | | Chrome restarted on `about:blank`, one tab (screenshot `$R/logs/s3-before-crc3.png`) |
| 5: cell C on `uscine_crc3` with the software arm | 01:01:35 | 01:31:35 | `fb73ee025` | `docs/phone-rows/raw/2026-12-08/sitting-3/cell-5-copies-uscine_crc3/` (as `uscine_crc2`'s) | 31.3 / 32.9 | **load 3.79** (the laptop busy with other work; `uscine_crc2`'s 0.70); charger, DND, power saving off, mobile data off | no: `?mutate=draw` PASS; then 3 rounds, 130 rows, PASS every draw ran, PASS every arm recorded; opens at 32.4–33.2 °C; the watchers silent of faults. The laptop's load is the host's (it serves the forms over `adb reverse`); no cell here times the host |

## For the next sitting (what this one learned; the data's reading is not here)

* **Counted phone time**: 30 min a clip, as sitting 2's `uscine_crc1` (30:00 each, to the second).
* **Cell 5 is now on all three clips** (`uscine_crc1` in sitting 2, `uscine_crc2` and `uscine_crc3` here), each in its own folder,
  each clip's verdict alone (the card's §5).
* **Sitting 3's C1–C3 are out**: the Chrome flag stays off (the owner, 12-08). What is left on the card is sitting 4 (7–12) and
  the energy cell, as PHONE-NEXT-VALUE ranks them.
* **The tabs held**: Chrome restarted on `about:blank` and checked before each cell.
* **Fixtures and limits**: one phone (S23, Android 16, Chrome 158.0.8127.107), this laptop, the phone on the laptop's USB charge,
  brightness 1; `uscine_crc2` (552 × 421, 25 frames) and `uscine_crc3` (552 × 421, 28 frames), 8-bit, one form pair each (L exact,
  V Q 8 G 8); 3 rounds a clip.
