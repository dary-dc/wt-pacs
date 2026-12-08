State: done
started: 2026-12-08T14:18Z
heartbeat: 2026-12-08T18:45Z
outputs: claude/work-ledger:docs/phone-rows/raw/2026-12-08/ (cell-1-hwcost, cell-2-hwdbt, cell-3-cold-read, cell-4-hwclip, cell-6-element-step, tools/); the round folder ~/phone-round-2026-12 on the laptop
## Resume
Sitting 1 of Amendment 27: `docs/phone-rows/run-card-2026-12.md` at its reviewed state (as of `7e360d04c`, before PHONE-CARD-COMPLETE's in-place edits from `e1f0ceb86`, which sitting 1 does not follow), cells 1, 2 (G 1 only), 3, 4 and 6, in
the card's order and rests, after its "Before the day" block. Data only: no decision, no row's state changed here.

**Where it stands**: **done**, 18:38. Cells 1, 2 (G 1), 3, 4 and 6 ran whole, each with its controls passing; the rows are pushed. The phone's settings are put back (brightness auto, screen timeout 30 s, stay-on 0, power saving on, DND off, mobile data on) and adb is on USB only (`adb usb`; the Wi-Fi link closed). Nothing decided here: the data only.

## Setup (how this sitting differs from the card's text, and why)

* **Commits**: each cell runs at the commit the card names, not the branch's tip (both moved after the card's review):
  `claude/hardware-table` at `85e4ea1d8` (tip `10c6ac087`), `claude/cache-cold-read` at `f0a48b5ff` (tip `59da683ad`),
  `claude/us-element` at `bbcc5f7c5` (tip `fb73ee025`). Worktrees detached at those commits under `~/phone-round-2026-12`.
* **Tools in a container**: the laptop has no `node`, `npm`, `cmake`, `ninja`, `meson`, `nasm` or `ffmpeg`, and nothing is
  installed on it. Every command of the card runs in the local `wt-demo-series` image (Debian 12, Python 3.11, Node 22,
  cargo 1.97, ffmpeg) through `~/phone-round-2026-12/in.sh`: the round's folder mounted at its own path, the host's network
  (the host's adb server on 5037, the collectors' ports reached by `adb reverse`), the host's platform-tools `adb` 1.0.41
  copied in, `nice 19`, `ionice` idle, capped at 2 CPUs. The card's paths are unchanged.
* **The phone at the start** (15:16 UTC, over USB): SM-S911B, Android 16, Chrome 158.0.8127.107; battery 78 %, 29.6 °C;
  `stay_on_while_plugged_in` 0, `screen_off_timeout` 30000, `low_power` **1** (power saving on), `zen_mode` 0. Set for the sitting:
  `low_power` 0 (every cell in the phone's normal mode; the card asks it off for 4–6 and says nothing for 1–3),
  `screen_off_timeout` 1800000 (the screen stays on off the charger). Both put back at the end.
* **On battery (cells 1–3), by adb over Wi-Fi** (the coordinator's suggestion): `adb tcpip 5555` over USB, `adb connect
  192.168.1.2:5555`, then the cable out; `adb reverse` rides that link (checked: the kit's runner page loaded through it before
  the unplug). No Settings visit. The pages and rows cross the home Wi-Fi inside adb; cells 1–3 time nothing on the network.
* **Unplugged at 15:45** (the owner); the laptop's USB had fast-charged the phone to 35.6 °C, so cell 1 waited for ≤ 33 °C (the card's
  cool rule) with the screen on and dimmed (the lock is secure: a screen off would lock the page away). Also set for the sitting,
  each put back at the end (the owner allowed it, the phone being dedicated): screen brightness manual at 1 (was auto, 156),
  mobile data off (`svc data disable`; was on; the LTE radio stays for IMS only), background processes ended (`am kill-all`).
* **Brightness is a condition of every cell here**: manual at 1 for the whole sitting, cell 1 included (set to cool the phone, kept so
  every cell shares it). No cell of sitting 1 reads energy; a dim screen draws less, so the phone runs cooler than at the owner's
  brightness, which lowers the temperatures recorded and delays any throttling; both arms of each cell share it. A sitting that
  reads energy (§24) must fix and state brightness itself.
* **Each cell opens its own runner page first** (`/?t=TOKEN`): the kit's cookie is per host, not per port, so the phone holds the
  last cell's token, and a page's own fetches (units, `/collect`) send that one; checked by `curl` against each host before the phone.
* **The device log is streamed** (`adb logcat -v epoch` to a file for the whole cell), beside the card's `logcat -d`: this phone caps
  the buffer at 5 MiB (`logcat -G 16M` answers "MAX log buffer size is 5 MiB"), so a dump at the end can lose a long cell's start.
* **Sitting 2's builds are not done** (the four `cargo build`s of the block): left until after the last timed cell, the
  laptop being shared and no build allowed during a timed cell.

## Cells

**Cell 1's first start, 16:01, did not run** (no row; 12 min of the phone lost, nothing else): the kit's host answered 403 to
`hwcost.html`. Its token cookie is `SameSite=Strict`, and a page opened by `am start` is a cross-site navigation, so Chrome does not
send it (the runner page set it; requests from inside a page carry it). Fixed for this sitting by `&t=TOKEN` on each page's
URL (cells 1–3; the host accepts the token in the query). The card's commands and `lab/devices/README.md` carry the same
`am start` without it: **a kit defect for the card's owner**, not fixed on any branch here. The rows check then waited
silently; it now stops on no row 60 s after a start and on no new row for 180 s (`~/phone-round-2026-12/wait-rows.py`, and
`stall.sh` for cells 4 and 6, whose scripts wait up to `WAIT_S` 3600 s for a page's end).


| cell | start UTC | end UTC | commit | rows | battery °C start/end | machine before | repeat? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| before the day | 14:20 | 14:44 | (each cell's) | `~/phone-round-2026-12/`: coders 232 s, `dbts_b1` series 292 s, hardware units 259 s (at 2 CPUs); cells 4–5's clips fetched and their L and V forms made ahead (434 s, `hwclip.py forms` skips them in the cell); cell 6's clips made ahead | — | — | no |
| 1 hardware cost split | 16:13:40 | 16:15:18 | `85e4ea1d8` | `docs/phone-rows/raw/2026-12-08/cell-1-hwcost/` (rows, session, device log); local `rows/hwcost/` | 32.0 / 32.8 | load 0.23; phone 95 %, on battery, adb over Wi-Fi | no: 8 of 8 rounds, summary, no error row; 672 decodes an arm (hardware all `RGBA`, software all `I420P10`); 192 software `native` copies checked, 0 failed; `c2.qti.av1.decoder` 5433 lines in the device log |
| 2 DBT view, hardware decoder (G 1) | 16:25:41 | 16:26 | `85e4ea1d8` | none (set aside locally as `rows/hwdbt/void-1625/`) | 31.6 / — | load 0.57 | **yes**: the screen dozed at 16:25:47 and locked (secure keyguard); `screen_off_timeout` 1800000 counts from the last touch (15:45), not from when it was set. No row landed; Chrome stopped. Fixed: the timeout at its maximum (2147483647) for the sitting; the owner unlocks |
| 2 DBT view, hardware decoder (G 1), again | 16:56:29 | 17:06:58 | `85e4ea1d8` | `docs/phone-rows/raw/2026-12-08/cell-2-hwdbt/` (rows, session, device log streamed, `hwdbt_log.py`'s output) | 30.8 / 34.1 | load 0.76; phone 91 %, on battery, 5 min idle after the unlock (16:51:07) | no: 8 of 8 rounds, summary, no error row; 416 runs a round (200 latency an arm, 4 `fill1` and 4 `fill3` an arm), hardware frames `RGBA`, software `I420P10`. The device log by `hwdbt_log.py`: hardware `c2.qti.av1.decoder` in 96 of 96 runs; software none in 46 and `c2.qti.av1.decoder` in 50, read by hand (the card's r2): in each of the 50 the only AV1 lines are the previous hardware run's release (`Releasing: c2.qti.av1.decoder`, `state->set(RELEASING)`, buffers discarded), 0.002–0.183 s after the run's start; dav1d logs nothing |
| 3 cold read | 17:10:54 | 17:12:34 | `f0a48b5ff` | `docs/phone-rows/raw/2026-12-08/cell-3-cold-read/` (rows, `summary.py`'s output, `flash.txt` with every `dd` line, the device log, the run's log) | 33.6 / 36.4 (started above 33 °C: the card has no rest between 2 and 3) | load 0.59; the desktop indexer at nice 19 (~28 % of a core); phone on battery; 26 other Chrome tabs open (the owner's, not recorded) | no, but read with two notes. **The first start (17:08:31) is set aside** (`void-1708/`): after the force-stop, round 1's read page got 403 for its script: the kit's cookie is a session cookie, lost at force-stop, so every read page would have been refused. Fixed for this cell by setting the cookie over DevTools on a blank page before each read (`tools/cdp-cookie.mjs`; the runner page would have run its probes and IndexedDB in the read's process); a 403 now stops the cell. That read never ran. **Round 1's key `c1` already held the void attempt's 48 files** (written 17:08:40): its write took 2 s against 6 s in every other round. Then: 6 of 6 rounds, 288 of 288 reads whole and checked, `dd` took `direct` both ways in all 12 runs (none refused). |
| charger on | 17:53:20 | | | | | the owner plugged the phone into the laptop's USB (waited from 17:13); adb back on USB (`RFCW60TTTJT`); set: DND on (`cmd notification set_dnd on`, zen 2), `stay_on_while_plugged_in` 7; background processes ended again before cell 4; the owner used an authenticator on the phone 17:54–17:55 (no cell running) | |
| 4 protocol A (`hwclip.sh phone`, three `uscine_crc` clips) | 18:07:34 | 18:17:54 | `bbcc5f7c5` | `docs/phone-rows/raw/2026-12-08/cell-4-hwclip/` (`rgba/`, `mutate/`, `run/` each with rows, summary and device log; `run.log`, session) | 33.0 / 33.7 | load 0.64; charger (laptop USB), DND, power saving off | no, with one note: **`hwclip.sh` exited at its Enter prompt** after both controls passed (`?readback=rgba` and `?mutate=plane` PASS, 18:07:34–18:08:30): the Enter fed on stdin was read by `adb shell` in the controls, so `read -rp` met EOF under `set -e`. The counted step is the script's own line run by hand from 18:08:39, stdin `/dev/null`: `hwclip.py run phone run forms DATA uscine_crc1 uscine_crc2 uscine_crc3 --rounds 8 --query ''` then `hwclip.py read run --expect phone` (PASS every form ran, PASS the hardware arm on every run; exit 0). L and V: 24 of 24 rounds hardware; every judged frame exact on both arms (L 1184/1184 each; V hardware 1184/1184, software 592/592); 1 of 3504 late (L hardware), none fed late; hardware `RGBA`, software `I420`; the L software arm's device log names `c2.qti.av1.decoder` (not read by hand here; cell 2's 50 such runs were the previous hardware run's release) |
| 6 cell S (`phone.sh step`'s four lines) | 18:28:02 | 18:37:50 | `bbcc5f7c5` | `docs/phone-rows/raw/2026-12-08/cell-6-element-step/` (`plant/` and `run/` with rows, summary, device log; `run.log`, session) | 32.8 / 35.7 (opens 34.0–35.7) | load 0.61; charger, DND | no. Run as `phone.sh step`'s own four lines with stdin `/dev/null` (its Enter prompt would have met cell 4's EOF): the planted round passed (every wrong move asked 37 and read 38, the plant wrong at every G and rule; no open failed); then 6 rounds, 18 opens, 1146 moves a G and first rule, 0 unread; wrong: G 1 TM 1, G 8 TM 2, every other 0; no open failed, the cell not void |

## For sitting 2 (what this sitting learned, for PHONE-CARD-COMPLETE; the data's reading is not here)

* **Phone time used**: cells 1–4 and 6 took 37 min of counted time (16:13–16:15, 16:56–17:07, 17:10–17:12, 18:07–18:18,
  18:28–18:38), far under the card's derived times (cell 1 ~1.6 min against 5–10; cell 3 ~1.7 min against ~10; cell 6 ~10 min
  against ~30). The sitting's wall time, 14:18–18:38, went mostly to waits on the owner's hand (the phone plugged, unplugged,
  unlocked, put on the charger: about 1 h 50 min) and the phone's cooling (≤ 33 °C).
* **The kit's cookie**: `SameSite=Strict`, a session cookie, so (a) a page opened by `am start` is refused unless its URL
  carries `t=TOKEN`, and (b) a force-stop drops it. Cells that open pages by `am start` after a force-stop need the cookie set
  again (here over DevTools, `tools/cdp-cookie.mjs`). Cookies are per host, not per port: each cell's runner page first.
* **Prompts**: `hwclip.sh` and `phone.sh` wait on `read -rp` after steps that run `adb shell`, which reads stdin; Enter fed on
  stdin is eaten. Run their steps directly, stdin `/dev/null`.
* **The screen**: the screen timeout counts from the last touch; with a secure lock a sleep needs the owner. Set
  `screen_off_timeout` to its maximum at the start of the sitting; restore it at the end.
* **This laptop has no node, cmake, meson, nasm or ffmpeg**: `tools/in.sh` runs the card's commands in the local
  `wt-demo-series` image; sitting 2's four `cargo build`s are not done yet.
* **The phone's log buffer** is capped at 5 MiB: stream `adb logcat -v epoch` to a file for each cell.
* **Fixtures and limits**: one phone (S23, Android 16, Chrome 158.0.8127.107), this laptop, the home Wi-Fi (adb only; no cell
  of sitting 1 timed the network); `dbts_b1` (one DBT volume, 50 slices, G 1) for cells 1–2's units and cell 3's frame size
  (17 039 360 B synthetic frames, not the series); three ultrasound clips (`uscine_crc1`–`3`, 552 × 421, 25–28 frames) for cell 4;
  cell 6's synthetic clips (G 1, 8, 16). Brightness at 1 throughout; cells 1–3 on battery, 4 and 6 on the laptop's USB charge.
