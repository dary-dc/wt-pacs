# The next phone round: one run card

Written 2026-12-07 by the round's preparation, from every phone cell written so far. **The phone**: the owner's Galaxy S23
(SM-S911B, Android 16; Chrome last recorded as 158 on 2026-12-03, `claude/view-feel:docs/phone-rows/view-feel.md`; record the
version at the start). **The host**: the owner's laptop, on the same home Wi-Fi, the phone on USB. **The link**: that Wi-Fi;
nothing impaired. Nothing here is claimed past this phone, this laptop and this link. Every time below is *stated* by the
cell's own document unless marked *derived* (by this card, from rounds × a run's time) or *not stated*.

*Corrected 2026-12-07, before any phone row*, from the card's review: the day-before block now builds into one folder with
absolute paths every cell uses (it did not meet the cells' commands); cell 11 reads its renderer by process id, PSS and RSS, after
the scroll and after `about:blank`, and runs W 63; cells 9–10's start reading is the session's dial, which crosses the Wi-Fi (the
metadata fetch crosses USB); the colour cells have commands and a place; the lessons say which cells read `adb` during a run. The
replaced text is quoted as *Was* where it carried a claim.

*Corrected again 2026-12-07, before any phone row*, from the correction's review: cell 11 names its renderer by each renderer's CPU
read through `adb` and refuses a tie (Android likely hides that CPU from Chrome); cells 4–5 run with the lab's venv first on `PATH`
(their first script needs `numpy` and `pydicom`); the day-before block checks its tools and stops at its first failure; cell 3's
round counter no longer overwrites `R`; cell 9's path samples and cell 11's time corrected.

## What runs, in order

The order keeps the setups together and the heat apart: the two cells that want the phone **on battery after five minutes
idle** first, while it is cool; then the phone on its charger, the cells that drive Chrome by `am start` and force-stop it;
then the colour cells, which start Chrome themselves through Playwright's `_android` (so they sit with the force-stop cells,
never beside a DevTools cell); then the cells that drive Chrome over DevTools (`adb forward tcp:9222`), on the charger. Between
blocks, and wherever *rest* is written: ten minutes, screen off, until the battery reads ≤ 33 °C (`view-feel.md` §5's cool rule).

| # | cell | branch at | phone state | ports | phone time |
| --- | --- | --- | --- | --- | --- |
| 1 | hardware cost split (`docs/decode/hardware.md` §22.3) | `claude/hardware-table` `85e4ea1d8` | battery, 5 min idle | 8765 reverse | 5–10 min |
| | rest | | | | 10 min |
| 2 | DBT view on the hardware decoder (§23.2) | `claude/hardware-table` `85e4ea1d8` | battery, 5 min idle | 8765 reverse | 15–30 min |
| 3 | cold read (`docs/client/evidence/cache-options.md` §7.5) | `claude/cache-cold-read` `f0a48b5ff` | battery | 8443 reverse | ~10 min (*derived*: 6 rounds of a 48-frame write, a read in a new process, two `dd`) |
| | charger on; rest | | | | 10 min |
| 4 | protocol A, the clip through WebCodecs `prefer-hardware` (`docs/design/us-element.md` §5) | `claude/us-element` `bbcc5f7c5` | charger, DND, power saving off | 8791 reverse, 9223 forward | ≥ 7.4 min paced playback (*derived*: 8 rounds × 2 forms × 4 runs × 222 frames ÷ 32 fps) plus starts; ~15 min |
| 5 | cell C, copies, CPU and memory (§5.1) | same | same | same | 54 min (18 a clip) |
| | rest | | | | 10 min |
| 6 | cell S, the element's steps and seeks (§6) | same | same | same | *not stated*: 21 opens of ~380 moves; ~30 min (*derived* from the dry run's 2 min for 3 opens, at a phone's slower start: an assumption) |
| | rest | | | | 10 min |
| C1 | colour against our painted frame (`element-colour-match.md` §1) | `claude/us-element` `bbcc5f7c5` | charger, DND | 8723 reverse; `_android` | *not stated*; ~10 min (*derived*: the cloud run's 19 loads a round × 2 rounds, at an assumed 10–15 s a load on the phone) |
| C2 | the grey range, element and WebCodecs under each hint (§5.5) | same | same | same | *not stated*; ~15 min (*derived*: 42 loads a round × 2 rounds, assumed 10 s each) |
| C3 | what the 10-bit limited form costs (§6.1) | same | same | same | *not stated*; ~10 min (*derived*: 8 cost loads and the ramp's a round × 4 rounds, assumed 15 s each) |
| | rest | | | | 10 min |
| 7 | revisit cost (`docs/client/evidence/revisit-cost.md` §3) | `claude/revisit-cost` `621130bb0` | charger, screen on | 9222 forward; 8770–8771 reverse; UDP 4433, 4434, 4443, 4444 | ~40 min |
| 8 | held writes (`held-writes.md` §3) | `claude/held-writes` `6dfa74729` | same | 9222; 8774–8775 reverse; UDP 4433, 4434 | 30–60 min |
| | rest | | | | 10 min |
| 9 | the first picture by link, Wi-Fi near (`preview-vs-preview.md` §13.6) | `claude/preview-vs-preview` `59bcc0998` | same, the phone by the router | 9222; 8765 reverse; UDP 4433–4435 | ~10 min (*derived*: 36 loads of ~15 s) |
| 10 | the same, Wi-Fi far | same | the phone in the far room | same | ~10 min (*derived*) |
| 11 | window size (`window-size.md` §4: W 8, 15, 30, 50, 63 and the A/A, G 1 and 8) | `claude/window-size-trade` `cdff6490a` | same | 9222; 8770–8771 reverse; UDP 4433, 4434, 4443, 4444 | ~35–50 min (*derived*: 4 rounds × 2 G × 6 arms = 48 visits at the headless dry run's 39–42 s, *measured* with the 15 s exit wait and the 5 s blank, plus the phone's slower decode, not known; *was* "48 visits of ~60 s", unsourced, and before it "~40 min (4 rounds)", W 63 left out) |

**Total**: about 6 h 30 min of the phone with the rests (*derived*), so **two sittings**: cells 1–6 (about 2 h 45 min), cells
C1–C3 and 7–11 (about 3 h 45 min; *was* "cells 7–11 (about 2 h 30 min)", before the colour cells and W 63). Cells 7, 8 and 11 bind
the same UDP ports: one at a time, never at once.

## Not in this round, and why

* **Connection migration** (`claude/migration-official` `265ba3a7b`, `docs/transport/evidence/connection-migration.md` §5,
  8 rounds, ~12 min): its session must reach the server over mobile data once Wi-Fi goes off, so the server needs a public
  UDP port: **a host**, the owner's question. Its dry run is green (rebind then cut reads `moved` then `died`).
* **The survival cells** (`claude/device-round-mobile`, `docs/phone-rows/survival-device.md`): a host, a SIM with data.
* **Protocol B's cells P, F and M** (the video element's open, frames and memory): the element probe they name
  (`lab/element/phone.sh play|first`) is **not built**; `phone.sh` takes only `step` and `step-dry`.
* **The decoded store** (`cache-options.md` §8.6): its arms (D, D3, DW, the M lever, decodes-in-flight telemetry) are not
  built, and its cloud run comes first by its own protocol.
* **The window's sliding arm** (S-transfer, S-shared, `window-size.md` §4) and its frames-decoded and frame-buffer
  counters: not built. Cell 11 runs the latency arms and W 63's whole-series memory reading.

(*Was*, a fifth item: "The colour cells [...] runnable, times not stated; as built they log no decoder name, which their text
asks. Optional at the end of sitting 2." They are cells C1–C3 now: the element's grey form (d) waits on C3.)

## Before the day (the laptop, nothing on the phone)

Everything lands in one folder, `R`, and every command below names its inputs and outputs by absolute path; open a shell
for the round and set these first (*was*: coders, sets and `demo-series` built in the starting checkout, then read from
each worktree by relative paths that held none, and rows written to a `docs/phone-rows/raw/` no worktree has):

```bash
R=$HOME/phone-round-2026-12                      # the round's folder
export BUILD=$R/main/ingest/.build DATA=$R/main/lab/av1/data SERIES=$R/series ROWS=$R/rows
miss=; for t in git cargo node npm python3 cmake ninja meson nasm adb; do command -v $t >/dev/null || miss="$miss $t"; done
[ -z "$miss" ] && echo "tools: ok" || echo "install first:$miss"
( set -euo pipefail; [ -z "$miss" ]               # stops at the first failure; safe to run again
[ -d "$R/main" ] || git clone https://github.com/dary-dc/wt-pacs.git "$R/main"
cd "$R/main"
for b in hardware-table cache-cold-read us-element revisit-cost held-writes preview-vs-preview window-size-trade; do
  [ -d "$R/wt-$b" ] || { git fetch origin claude/$b && git worktree add "$R/wt-$b" origin/claude/$b; }; done
mkdir -p "$ROWS"
ingest/tools.sh                                   # into $BUILD: aom, dav1d, OpenJPH (cmake, ninja, meson, nasm; ~2 min here)
[ -f "$SERIES/dbts_b1-q8-g8.sbnd" ] || scripts/demo-series.sh "$SERIES" dbts_b1   # fetches into $DATA; dbts_b1, -level, -q8-g1, -q8-g8
for b in revisit-cost held-writes window-size-trade; do (cd "$R/wt-$b" &&
  cargo build --release -p series-server -p pack-series && bash client/transport/ts/build.sh && server/scripts/gen_dev_cert.sh); done
(cd "$R/wt-preview-vs-preview" && cargo build --release -p series-server --features telemetry && bash client/transport/ts/build.sh)
P=$R/main/lab/av1/.venv/bin/python                # numpy, pydicom and xxhash: the venv demo-series.sh's fetch made
$P -c 'import numpy, pydicom, xxhash'
(cd "$R/wt-hardware-table" && $P lab/devices/make_cost_units.py "$BUILD" && $P lab/devices/make_dbt_units.py "$BUILD" "$DATA/dbts_b1")
)
```

(*Was*, until 2026-12-07's second correction: the same lines with no tool check, no `set -e`, and a clone and worktrees that
fail on a second run; a missing `meson` ran on into two failed steps, *measured* in the review's dry run.)

`--features telemetry` only where the cell reads the servers' path samples (9–10): revisit cost's, held writes' and the
window's own §3 and §4 build without, as their cloud runs did (*was*: every worktree built with it). On each sitting's day, the shell
that runs the cells (the `R=` and `export` lines above and the `IF=` and `HOST=` lines below go in `$R/env`; `. $R/env` in
each new shell):

```bash
IF=$(nmcli -t -f DEVICE,TYPE,STATE device | awk -F: '$2=="wifi" && $3=="connected" {print $1; exit}')
HOST=$(ip -4 -o addr show "$IF" | awk '{sub("/.*", "", $4); print $4; exit}')   # the laptop's Wi-Fi address
if sudo firewall-cmd --state >/dev/null 2>&1; then              # README.md §2's zone, the ports for 12 hours
  ZONE=$(sudo firewall-cmd --get-zone-of-interface="$IF" 2>/dev/null | grep -vx 'no zone') || ZONE=$(sudo firewall-cmd --get-default-zone)
  sudo firewall-cmd --zone="$ZONE" --add-port=4433-4444/udp --timeout=12h
fi
```

(*Was*: `sudo firewall-cmd --add-port=4433-4444/udp`, the default zone, with no timeout.) With two devices on adb,
`export ANDROID_SERIAL=<the phone's serial>` (`adb devices`); every `adb` and Playwright's `_android` then reach the phone.

## Each cell's command

From the cell's document, with the paths of §Before the day put in; each block starts in that cell's worktree.

**1. Hardware cost split** (§22.3), in `$R/wt-hardware-table`:
```bash
export DEVICES_TOKEN=$(head -c 24 /dev/urandom | base64 | tr -d '/+=')
mkdir -p /tmp/hwcost && python3 lab/devices/collector.py --studies /tmp/hwcost --wt /tmp/hwcost --out /tmp/hwcost/rows --host 127.0.0.1 --port 8765 &
adb reverse tcp:8765 tcp:8765 && adb logcat -c && adb shell dumpsys battery | grep temperature
adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/?t=$DEVICES_TOKEN" com.android.chrome
adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/lab/devices/hwcost.html?rounds=8" com.android.chrome
# wait for "done", then:
adb logcat -d | grep -c c2.qti.av1.decoder; adb shell dumpsys battery | grep temperature; adb reverse --remove tcp:8765
kill %1; cp -r /tmp/hwcost/rows "$ROWS/hwcost"
```
Read a `draw` above §22.2's band as possibly Chrome's second copy path (its review's N1).

**2. DBT view on the hardware decoder** (§23.2): as cell 1 with `/tmp/hwdbt` and `hwdbt.html?rounds=8`; `adb logcat -G 16M`
before `adb logcat -c`; then
```bash
adb logcat -v epoch -d > /tmp/hwdbt/logcat.txt && python3 lab/devices/hwdbt_log.py /tmp/hwdbt/rows/*.jsonl /tmp/hwdbt/logcat.txt
kill %1; cp -r /tmp/hwdbt "$ROWS/hwdbt"
```
Keep `logcat.txt`; read it by hand for any run named against its arm (its review's r2: the name is the majority decoder's).

**3. Cold read** (`lab/devices/README.md` §The cold read), in `$R/wt-cache-cold-read`, per round R of 6; the write is 48
frames (a smaller write breaks `summary.py`):
```bash
C=$ROWS/cold-read; mkdir -p "$C/studies" "$C/wt"; TOKEN=$(head -c 24 /dev/urandom | base64 | tr -d '/+=')
DEVICES_TOKEN=$TOKEN python3 lab/devices/collector.py --studies "$C/studies" --wt "$C/wt" --out "$C" --host 127.0.0.1 --port 8443 &
adb reverse tcp:8443 tcp:8443                               # then http://localhost:8443/?t=$TOKEN once, on the phone
page() { adb shell am start -a android.intent.action.VIEW -d "http://localhost:8443/lab/devices/coldread.html?$1" com.android.chrome; }
K=1                                                         # then 2 to 6: the four lines below again, by hand
page "phase=write&key=c$K&frames=48"                        # wait for "write done"
adb shell am force-stop com.android.chrome
page "phase=read&key=c$K&round=$K"                          # wait for "read done"; even rounds before the flash, odd after
for f in a b; do adb shell "cd /data/local/tmp && dd if=/dev/urandom of=cold-$f bs=1048576 count=17 oflag=direct && dd if=cold-$f of=/dev/null bs=1048576 iflag=direct; rm cold-$f"; done
python3 lab/opfs-cache/cold-read/summary.py "$C"/rows-*.jsonl
```
(*Was*: the round counter named `R`, which overwrote the round's folder that C1–C3 read as `$R/range-forms`.)

**4–5. Protocol A and cell C** (`lab/devices/hwclip.sh`, in `$R/wt-us-element`; it waits for Enter before its rounds). Its first
line runs `python3 lab/av1/fetch_data.py`, which imports `numpy` and `pydicom` (`us-element.md`'s prerequisites): the lab's venv
goes first on `PATH`, so every `python3` of the script is the venv's:
```bash
export PATH=$R/main/lab/av1/.venv/bin:$PATH && python3 -c 'import numpy, pydicom'
BUILD=$BUILD DATA=$DATA OUT=$ROWS/hwclip-phone lab/devices/hwclip.sh phone uscine_crc1 uscine_crc2 uscine_crc3
BUILD=$BUILD DATA=$DATA OUT=$ROWS/hwclip-copies lab/devices/hwclip.sh copies uscine_crc1 uscine_crc2 uscine_crc3
```
(*Was*: the system `python3`; without the two libraries the cell stops at its first line, *measured* in a fresh container.)

**6. Cell S**, in `$R/wt-us-element`: `OUT=$ROWS/element-step lab/element/phone.sh step` (Enter starts the rounds after the
planted one).

**C1–C3. The colour cells**, in `$R/wt-us-element`, Chrome closed (`_android` starts it); as built they log no decoder name,
which §5.5 and §6.3 ask, so the device log is kept around each and read by hand for its `c2.` component lines:
```bash
export NODE_PATH=$(npm root -g); P=lab/av1/.venv/bin/python   # the venv C1's fetch makes
adb logcat -c; DATA=$DATA RUN=$ROWS/colour-phone lab/element/colour.sh phone; adb logcat -v epoch -d > "$ROWS/colour-phone/logcat.txt"
$P lab/element/range.py "$DATA" "$R/range-forms" && $P lab/element/ramp.py "$R/range-forms"
adb reverse tcp:8723 tcp:8723; adb logcat -c
PORT=8723 ACCEL=prefer-hardware,prefer-software node lab/element/range.mjs "$R/range-forms/uscine_crc1" "$ROWS/colour-range" 2 android
adb logcat -v epoch -d > "$ROWS/colour-range/logcat.txt"; adb logcat -c
PORT=8723 ACCEL=prefer-hardware,prefer-software node lab/element/range_cost.mjs "$R/range-forms" "$ROWS/colour-range-cost" 4 android
adb logcat -v epoch -d > "$ROWS/colour-range-cost/logcat.txt"; python3 lab/element/range_cost_summary.py "$ROWS/colour-range-cost"
adb reverse --remove tcp:8723
```
C3 decides nothing alone: it is what the element's grey form (d), 10-bit limited, waits on (§6.4).

**7. Revisit cost** (§3), in `$R/wt-revisit-cost`:
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8770 8771; do adb reverse tcp:$p tcp:$p; done
CDP=http://127.0.0.1:9222 HOST=$HOST TREE=. DIR=$SERIES GS=1,8 CELLS=K,M,S RUNS=6 \
  OUT=$ROWS/revisit-cost-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/revisit-cost/run.mjs
for p in 8770 8771; do adb reverse --remove tcp:$p; done
```

**8. Held writes** (§3), in `$R/wt-held-writes`:
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8774 8775; do adb reverse tcp:$p tcp:$p; done
CDP=http://127.0.0.1:9222 HOST=$HOST LINKS=phone TREE=. DIR=$SERIES CELLS=F,C25,C50,C75 RUNS=6 \
  OUT=$ROWS/held-writes-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/held-writes/run.mjs
node lab/held-writes/summary.mjs $ROWS/held-writes-*.jsonl $ROWS/held-writes-*.jsonl
for p in 8774 8775; do adb reverse --remove tcp:$p; done
```
(*Was*: without held writes' `summary.mjs` line, which its §3 gives.)

**9–10. The first picture by link** (§13.6; `time.mjs`'s phone mode), in `$R/wt-preview-vs-preview`:
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote && adb reverse tcp:8765 tcp:8765
CDP=http://127.0.0.1:9222 DIAL=$HOST NODE_PATH=$(npm root -g) node lab/resolution-preview/time.mjs "$SERIES" \
  "$ROWS/preview-by-link.jsonl" --cells dbts_b1:phone:wifi-near --arms "V,V',R" --rounds 12
# then the phone in the far room: the same with --cells dbts_b1:phone:wifi-far
python3 lab/resolution-preview/summary.py "$ROWS/preview-by-link.jsonl"
adb reverse --remove tcp:8765
```
A row a load: first, viewable, exact; **the dial to the session's open** (`dialMs`, the downloader's own stamps: the one start
reading, and the one that crosses the Wi-Fi); `getStats()`, the first non-null one the view worker's metrics poll returns, with its time (the row's
`getStats` field, from Chrome 160; *was*: "at the session's open (`link`, ...)"); the metadata fetch's time and `navigator.connection` (description only: the page and its metadata come over USB through
`adb reverse`); whether the page was ever hidden (a hidden load is void, and `summary.py` lists it); the decode mean at the first
picture; the battery's °C; the servers' path samples a file a link, series and round, `t_ms` from each session's start, joined to a load by
`session_id` (each server's sessions counted from 0 in the round's load order; *was*: "a file a series and round, their clock
from `serverStartedAt`", which it is not, and near and far in one file). The dial's own spread on loopback, 9–29 ms
(*measured*), is the floor: near and far separate only by more than it (§13.6). (*Was*: "the
metadata fetch's time (the one start reading)" and "`getStats()` is **not recorded**: the session lives in the downloader's
worker, where the page's script does not reach"; the worker's `metrics` reply carries it.)

**11. Window size** (§4), in `$R/wt-window-size-trade`:
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8770 8771; do adb reverse tcp:$p tcp:$p; done
CDP=http://127.0.0.1:9222 HOST=$HOST TREE=. DIR=$SERIES SET=dbts_b1 GS=1,8 WS=8,15,30,50,63 RUNS=4 \
  OUT=$ROWS/window-size-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/window-size/run.mjs
node lab/window-size/summary.mjs $ROWS/window-size-*.jsonl
adb shell dumpsys activity exit-info com.android.chrome > "$ROWS/window-size-exit-info.txt"
```
A row a visit adds its renderer (the one whose CPU grew most over the visit: DevTools lists the renderers, `adb shell cat
/proc/<pid>/stat` reads each one's CPU, since Android's `/proc` likely hides it from Chrome itself; the row is an `error` when
none grew or the winner's growth is under twice the runner-up's, which is recorded as the margin; *was*: CPU from DevTools'
process list, a tie won silently by the first), that renderer's PSS and RSS (`dumpsys meminfo`'s by-process lines for its pid; RSS only where Android
prints it) after the scroll and 5 s after `about:blank`, how long that renderer took to exit after its tab closed
(`rendererExitMs`, null if it stayed: the next visit then shares it, and its reading includes what it kept), the battery's °C and
`deviceMemory`; a failed `adb` call is the row's `error`. (*Was*: "the largest renderer's PSS (`dumpsys meminfo`, at the visit's end)", which could be another tab's or app's
renderer, or an RSS; W 63 was not run.)

**At the end**: `adb forward --remove-all; adb reverse --remove-all`, USB debugging off; the firewall rule lapses at its 12 h.

## The lessons these cells must not break

* **`adb` reads during a run only where the cell measures it so.** The rule "no adb in a timed load" came from adb riding
  the USB tether that carried that arm's network (`claude/view-feel:docs/phone-rows/next-round.md`); here no cell's
  measured link is USB (the series cross the Wi-Fi; the pages come over `adb reverse`, the same for every arm). Cells 4–5
  read the phone during their runs by design: cell C's sampler takes `dumpsys meminfo` each second and the device log is
  streamed (`us-element.md` §5.1), costs it measures beside, alike on both arms. Cells 1–3, 6, C1–C3 and 7–10 read only
  between loads; cell 11 reads after the scroll, when the timing is done, and after `about:blank`. (*Was*: "adb never
  reads during a load, only between".) A Settings visit has dropped adb, and toggling USB debugging re-enumerated USB
  (`docs/phone-rows/README.md`, the 11-11 round). Do not open Settings during a cell.
* **The screen must not sleep**: the page's timers stop (`README.md`); stay-on-while-plugged at 7 for the charger cells.
* **A hidden page loses its decoder**: a load during which the page was ever hidden is void (`next-round.md`).
* **Same-origin loads pile renderer memory** (1.0 to 7.6 GB over six loads in an earlier round): the DevTools cells open a tab a load and
  clear the origin first; close every other tab before sitting 2 (53 were open on 11-11, a restored tab broke two starts).
* **Chrome's HTTP cache can serve old lab code**: `time.mjs` clears it a load; for the others, clear Chrome's cache once per
  worktree change.
* **Heat**: a warm phone (battery ≥ 38 °C) freezes and decodes slower (`view-feel.md` §5); each cell records the battery's
  temperature, and a cell started above 33 °C says so.
* **`am force-stop com.android.chrome`** (cells 3–6) and Playwright's `_android` (C1–C3, which starts Chrome itself) end any
  DevTools session: never with a DevTools cell running.

## Checked here, and what only the phone can check

Dry-run headless on 2026-12-07 (one cloud container, 4 cores, Chromium 158 headless, software decode, loopback; no phone, no adb;
`dbts_b1` from `scripts/demo-series.sh`; no number is a phone's), rows in `raw/prep-dry-2026-12-07/` and on each branch:
cells 1 and 2's tests (15 of 15 each, mutants included); cell 3's cloud driver and its collector path; cell 6's
`step-dry` (191 moves a G, none wrong); cells 7, 8, 9 and 11 over DevTools against a local Chromium on port 9222 (a
round each, no failed load); the migration cell's dry run. Cells 4 and 5's `hwclip.sh dry` was not re-run here (its
fetch and build pass five minutes; its rows of 12-06 stand).

*Again after the corrections, 2026-12-07*: §Before the day run whole from a fresh clone into seven worktrees under one `R`
(coders 1.5 min, `dbts_b1`'s four series 3 min, four server builds, the hardware units 2 min 15 s); it stopped once, at
`make_cost_units.py` under the system `python3` (no `xxhash`), so the block now runs both unit makers with the lab's venv.
Then from those worktrees, with `$SERIES` and `$ROWS` as written, over DevTools on port 9222: cell 7 (G 1, K, one run), cell 8
(F, one run, and its `summary.mjs`), cell 9 (two rounds of V, V′ and R: V's and V′'s loads carry `dialMs`, R's none, as
§13.6 now says; `summary.py` reads the `wifi-near` cell) and cell 11 (every W and the A/A at G 1 and 8, one round, `adb`
stood in by `lab/window-size/adb-dry.py`): no failed load. Cell 11's dry rows show one renderer serving every visit of a G and
staying after its tab closed; the phone's rows say whether its Chrome does the same. `meminfo.mjs`'s test (5 of 5) killed
all seven of its mutants. The colour cells' `android` arm and `colour.sh phone` need the phone; their headless arms ran
on 12-06 and 12-07 (`element-colour-match.md` §2, §5.2, §6.2).

*After the second correction, 2026-12-07* (`raw/prep-dry-2026-12-07/fix-2/`): cell 11's renderer pick alone, against a headless
Chromium over DevTools with `adb` stood in: the tab that burned 3 s of CPU was named, and with every renderer's CPU read as 0 the
pick was an error; `renderer.mjs`'s test 7 of 7, six mutants killed; the block stopped at its tool check in a container without
`meson`. Cell 11 whole and cells 4–5's first lines were not re-run here.

Only the phone can check: the hardware decoder's name in the device log, the phone's copies, PSS, RSS and temperature, the
DevTools path on Android's Chrome (`page.route`, `Storage.clearDataForOrigin`, `SystemInfo.getProcessInfo` there), the format
`dumpsys meminfo` prints on Android 16, the real Wi-Fi's times, Playwright's `_android` on this phone, and `hwclip.sh`'s and
`handover.py`'s adb halves, never yet run on a phone.
