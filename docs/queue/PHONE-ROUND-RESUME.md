State: open (a start file for the next phone sitting's session; not a row)
written: 2026-12-08T21:45Z, by the session that ran sittings 1 and 2

## Start here

A fresh session that runs the next phone sitting reads, in order:

1. `docs/phone-rows/run-card-2026-12.md` at the ledger's HEAD (its §The sittings: what sittings 3 and 4 hold; a row may amend it).
2. `docs/queue/PHONE-ROUND-SITTING-1.md` and `-SITTING-2.md`: each one's last section (what the next sitting needs).
3. This file: the laptop, the tools, the owner's part, and what went wrong twice.

It generates and documents data only: no decision, no row's state. It records as it goes in a new
`docs/queue/PHONE-ROUND-SITTING-<n>.md`, the same table, pushed after each cell (`git pull --rebase` first), and copies each
cell's rows to `docs/phone-rows/raw/<date>/sitting-<n>/`.

## Tonight (the coordinator, 22:10)

* **Cell 5 on `uscine_crc2`, then `uscine_crc3`** may run tonight: no decision needed (the coordinator tells the owner). As
  `sitting2.sh 5` with `C5` and the clip changed (the card: one clip an invocation, each into `$ROWS/hwclip-copies-<clip>`; its
  forms by `hwclip.py forms` first), charger, DND, power saving off, a rest between the two clips.
* **Chrome's tabs**: `hwclip.py`'s `close()` (run by `hwclip.py`, `phone_play.py`, `phone_step.py`) still closes every tab until
  PHONE-KIT-FIX lands. On 12-08 21:30 Chrome held one tab; if the owner has restored theirs, ask before any of those cells.
  Close the round's own pages one by one over DevTools (`/json/close/<id>`) before and after.
* **PHONE-NEXT-VALUE** (queued 12-08, a cloud row and its review) ranks the remaining runs and the cellular sitting; the next
  card amendment follows it.

## What is left on the card (as of 21:45)

| sitting | cells | owner's part before it | ready on the laptop |
| --- | --- | --- | --- |
| 3 | 5 on `uscine_crc2`, then on `uscine_crc3` (30 min each); C1–C3 | **C1–C3 need `chrome://flags` "Enable command line on non-rooted devices" on** (Playwright's `_android`; sitting 2's C3 hung without it). The owner's word, then the owner's hand in Chrome (not Settings). Cell 5 needs nothing new | yes: forms are made by `sitting2.sh`-style prep (`hwclip.py forms` for the clip; C3's in `$R/range-forms`) |
| 4 | 7, 8, 9–10, 11, 12 | the UDP firewall rule (`sudo`, the owner runs it: the card's §Before the day `firewall-cmd ... --add-port=4433-4444/udp --timeout=12h`); for 10, the phone carried to the far room | yes: the four builds and dev certificates are done (certificates expire about 2026-12-18; `gen_dev_cert.sh` remakes them, see below) |
| outside | the energy cell (`hardware.md` §24, on battery throughout): its review closed with no blocker (PHONE-CARD-COMPLETE-REVIEW finding 4), not yet on the card | a card amendment by a row first | no |

## The laptop

* Round folder `~/phone-round-2026-12` (kept: data, coders, builds, certificates, rows). `. ~/phone-round-2026-12/env` sets
  `R BUILD DATA SERIES ROWS`.
* The laptop has no `node`, `npm`, `cmake`, `ninja`, `meson`, `nasm`, `ffmpeg`, `openssl`; nothing is installed. Every card command
  runs in the local `wt-demo-series` image: `$R/in.sh DIR 'commands'` (nice 19, ionice idle, `CPUS` default 2, the host's network,
  `adb` copied in; pass `R=$R` to scripts, the container's `$HOME` differs; stdin `/dev/null` for anything after an `adb shell`).
  `openssl` is the `rust` image's: `OPENSSL="podman run --rm -i -v $R:$R:z -w DIR localhost/rust openssl"` (the `-i` matters:
  without it the certificate hash is SHA-256 of nothing).
* `adb` is `/home/dardev/opt/platform-tools/adb`; the phone `RFCW60TTTJT` on USB; on Wi-Fi `192.168.1.2:5555` after
  `adb tcpip 5555` (for battery cells; `adb usb` and `adb disconnect` after).
* Worktrees at the card's pins: `wt-us-element` `fb73ee025`, `wt-hardware-table` `bff4f67a0`, `wt-window-size-trade` `72819d6cd`,
  `wt-cache-cold-read` `f0a48b5ff`, the others at their branch heads of 12-08 (the card's pins).
* Tools (committed in `docs/phone-rows/raw/2026-12-08/tools/`; live copies in `$R`): `in.sh`; `watch.sh` (link, screen, front
  app, USB power, battery °C; never silent); `wait-rows.py` (collector rows: stops on no first row, no new row, an error row, a short
  summary); `stall.sh`, `stall-dir.sh` (file growth); `sitting2.sh` (cells 5, P, F, M, GPU as their scripts' own lines, no prompts);
  `cell3.sh`; `cdp-cookie.mjs`, `cdp-clear-cache.mjs`, `cdp-eval.mjs` (DevTools on `adb forward tcp:9222`).

## The owner's part, and how to ask

The owner is around at night and wants to be needed as little as possible: a `notify-send -u critical` and one line in the
terminal, only for what a hand must do (unlock, plug, unplug, carry the phone). Give the times up front (from the plug-in).
The phone is dedicated: background apps may be ended, mobile data turned off, settings changed, **each put back at the end**
from a file written before (`$R/phone-settings-before-*.txt`): brightness, `stay_on_while_plugged_in`, `screen_off_timeout`,
`low_power`, zen (`cmd notification set_dnd on|off`), mobile data (`svc data enable|disable`).

## What went wrong, so it does not again

* **Silence**: every timed step gets a start confirmation (the page's 200 and a first row) and a watcher that stops loudly on no
  first row and no progress; scripts' own waits (`WAIT_S` 3600) are not watchers.
* **The screen**: set `screen_off_timeout` 2147483647 at the start; with the secure lock a sleep costs the owner's unlock.
* **The kit's cookie** (PHONE-KIT-FIX queued): `&t=TOKEN` on `am start` URLs; after a force-stop set it over DevTools.
* **The prompts**: `hwclip.sh`, `phone.sh`, `gpu_depth.sh` lose Enter to `adb shell`: run their lines (`sitting2.sh`).
* **Chrome's tabs**: `hwclip.py`'s `close()` closes every tab (the owner's 26 went on 12-08); a page left by a killed run comes
  back after a force-stop, not a DevTools target until loaded, and can hide the next page. Before a cell: close the round's tabs
  while loaded, restart Chrome on `about:blank`, check one tab (a screenshot: `adb exec-out screencap -p`).
* **Heat**: on the charger, a fresh-Chrome-per-open cell went 33 → 38.6 °C in 5 min (F); start each cell ≤ 33 °C, stop a cell
  before its count above 38.
* **`pkill -f`** with a pattern that is in your own command line kills your own shell: stop containers by ID.
* **The term scanner** can flag compressed bytes: recompress (`xz -5`), never bypass.
