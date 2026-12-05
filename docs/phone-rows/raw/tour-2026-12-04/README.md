# The phone tour on a phone, 2026-12-04: two takes and a dry run

*Measured*, one phone, one run each; nothing here is a comparison. One Galaxy S23 (SM-S911B; Chrome's version not recorded), on the home
Wi-Fi (866 Mbit/s link, RSSI −21 dBm at the morning's check), charging, Do Not Disturb on; the laptop on its wired interface, serving
the tour (`lab/devices/tour.sh phone`, [`../../../../lab/devices/README.md`](../../../../lab/devices/README.md) §The tour). Series from
`scripts/demo-series.sh` at `c5b811b9b` (aomenc 3.15.1, OpenJPH 0.31.0, dav1d 1.5.4): `dbts_b1-q24-g16`, `dbts_b1-q8-g1` (plain, level,
exact) and `uscine_crc1-q8-g8`. The screen is the one before `claude/list-phone`: the old buttons. The phone's screen recorder filmed both
takes; the battery's temperature is `dumpsys battery`'s.

| file | what |
| --- | --- |
| `take1-terminal.txt` | take 1, 13:01 UTC, `claude/phone-tour` at `e54cb7bc8`: the lines `tour.py` printed. Its `results.json` was overwritten by take 2 and is lost; the printed times are rounded to the ms |
| `take2-results.json` | take 2, 13:47 UTC, at `28a61fe87` (full screen asked again until the DevTools port is up): `results.json` as written |
| `dry-run-results.json` | the dry run, 16:35 UTC, at `03a86502b` (`claude/list-phone` merged: the new screen), headless Chromium at 412 × 915 CSS px on the laptop, not a phone; its Chromium has a fine pointer, so it draws the desktop's bar |

| part | take 1: first picture | take 2: first picture | whole series (take 1 / take 2) | brought |
| --- | --- | --- | --- | --- |
| light view | 593 ms | 760 ms | 4.1 s / 4.2 s | 1.6 MB |
| fine view | 492 ms | 430 ms | 5.0 s / 5.0 s | 23.5 MB |
| preview first | 323 ms | 336 ms | — | 60.5 of 107.4 MB by the part's end |
| lossless only | 429 ms | 469 ms | — | 60.5 of 107.4 MB by the part's end |
| ultrasound clip | 286 ms | 290 ms | 0.29 s / 0.29 s | 0.3 MB |

Battery: take 1 30.2 → 31.6 °C (start to the walk's end), take 2 33.0 → 33.8 °C. Take 1: full screen refused (the DevTools port was not
up when the page said hello), so Chrome's bar is in the film; take 2 full screen on the second ask. No part failed in either. Take 2's film
is the one kept, outside the repository (91 s, 1080 × 2340, H.264).

**The strip and the cache on the phone** (14:32 UTC, `lab/devices/strip_cache_check.sh` in its first form; `claude/list-phone`
`b1e7072bc`, `dbts_b1-q8-g1?strip=1&metrics=1`; 30.4 → 31.0 °C; read by eye from its screenshots, which are not kept here): at slice 1 the
line was 15 green and the rest grey; at slice 31, 15 green around the slice, 23 blue behind it, 12 grey. Chrome closed and the page opened
again (not a reload): within about 2 s the first 15 green and the next 23 blue, and, as the session read the panel, "cached 0" and no download
time for that visit. `?metrics=1`'s lines then ran off the right edge on the phone (fixed after, `445a01d5e`).
