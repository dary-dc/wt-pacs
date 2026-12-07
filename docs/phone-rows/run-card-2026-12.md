# The next phone round: one run card

Written 2026-12-07 by the round's preparation, from every phone cell written so far. **The phone**: the owner's Galaxy S23
(SM-S911B, Android 16; Chrome last recorded as 158 on 2026-12-03, `claude/view-feel:docs/phone-rows/view-feel.md`; record the
version at the start). **The host**: the owner's laptop, on the same home Wi-Fi, the phone on USB. **The link**: that Wi-Fi;
nothing impaired. Nothing here is claimed past this phone, this laptop and this link. Every time below is *stated* by the
cell's own document unless marked *derived* (by this card, from rounds × a run's time) or *not stated*.

## What runs, in order

The order keeps the setups together and the heat apart: the two cells that want the phone **on battery after five minutes
idle** first, while it is cool; then the phone on its charger, the cells that drive Chrome by `am start` and force-stop it;
then the cells that drive Chrome over DevTools (`adb forward tcp:9222`), on the charger. Between blocks, and wherever *rest*
is written: ten minutes, screen off, until the battery reads ≤ 33 °C (`view-feel.md` §5's cool rule).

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
| 7 | revisit cost (`docs/client/evidence/revisit-cost.md` §3) | `claude/revisit-cost` `621130bb0` | charger, screen on | 9222 forward; 8770–8771 reverse; UDP 4433, 4434, 4443, 4444 | ~40 min |
| 8 | held writes (`held-writes.md` §3) | `claude/held-writes` `6dfa74729` | same | 9222; 8774–8775 reverse; UDP 4433, 4434 | 30–60 min |
| | rest | | | | 10 min |
| 9 | the first picture by link, Wi-Fi near (`preview-vs-preview.md` §13.6) | `claude/preview-vs-preview` `adc5a28c2` | same, the phone by the router | 9222; 8765 reverse; UDP 4433–4435 | ~10 min (*derived*: 36 loads of ~15 s) |
| 10 | the same, Wi-Fi far | same | the phone in the far room | same | ~10 min (*derived*) |
| 11 | window size (`window-size.md` §4: W 8, 15, 30, 50 and the A/A, G 1 and 8) | `claude/window-size-trade` `be75c3c01` | same | 9222; 8770–8771 reverse; UDP 4433, 4434, 4443, 4444 | ~40 min (4 rounds) |

**Total**: about 5 h 30 min of the phone with the rests (*derived*), so **two sittings**: cells 1–6 (about 2 h 45 min), cells
7–11 (about 2 h 30 min). Cells 7, 8 and 11 bind the same UDP ports: one at a time, never at once.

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
  counters: not built. Cell 11 runs the latency arms only.
* **The colour cells** (`element-colour-match.md` §1, §5.5, §6.1; port 8723, Playwright's `_android`): runnable, times not
  stated; as built they log no decoder name, which their text asks. Optional at the end of sitting 2.

## Before the day (the laptop, nothing on the phone)

```bash
for b in hardware-table cache-cold-read us-element revisit-cost held-writes preview-vs-preview window-size-trade; do
  git fetch origin claude/$b && git worktree add ../wt-$b origin/claude/$b; done
ingest/tools.sh                                   # aom, dav1d, OpenJPH: cmake, ninja, meson, nasm (~3 min here)
scripts/demo-series.sh demo-series dbts_b1        # dbts_b1, -level, -q8-g1, -q8-g8 (~5 min here)
# in each worktree that serves series: cargo build --release -p series-server --features telemetry -p pack-series
#   && bash client/transport/ts/build.sh && server/scripts/gen_dev_cert.sh
(cd ../wt-hardware-table && python3 lab/devices/make_cost_units.py "$BUILD" && python3 lab/devices/make_dbt_units.py ingest/.build lab/av1/data/dbts_b1)
sudo firewall-cmd --add-port=4433-4444/udp        # this session only; the phone reaches the series over Wi-Fi
```

## Each cell's command

Verbatim from the cell's document; run from that cell's worktree.

**1. Hardware cost split** (§22.3):
```bash
export DEVICES_TOKEN=$(head -c 24 /dev/urandom | base64 | tr -d '/+=')
mkdir -p /tmp/hwcost && python3 lab/devices/collector.py --studies /tmp/hwcost --wt /tmp/hwcost --out /tmp/hwcost/rows --host 127.0.0.1 --port 8765 &
adb reverse tcp:8765 tcp:8765 && adb logcat -c && adb shell dumpsys battery | grep temperature
adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/?t=$DEVICES_TOKEN" com.android.chrome
adb shell am start -a android.intent.action.VIEW -d "http://localhost:8765/lab/devices/hwcost.html?rounds=8" com.android.chrome
# wait for "done", then:
adb logcat -d | grep -c c2.qti.av1.decoder; adb shell dumpsys battery | grep temperature; adb reverse --remove tcp:8765
```
Read a `draw` above §22.2's band as possibly Chrome's second copy path (its review's N1).

**2. DBT view on the hardware decoder** (§23.2): as cell 1 with `/tmp/hwdbt` and `hwdbt.html?rounds=8`; `adb logcat -G 16M`
before `adb logcat -c`; then
```bash
adb logcat -v epoch -d > /tmp/hwdbt/logcat.txt && python3 lab/devices/hwdbt_log.py /tmp/hwdbt/rows/*.jsonl /tmp/hwdbt/logcat.txt
```
Keep `logcat.txt`; read it by hand for any run named against its arm (its review's r2: the name is the majority decoder's).

**3. Cold read** (`lab/devices/README.md` §The cold read), per round R of 6; the write is 48 frames (a smaller write breaks
`summary.py`):
```bash
DEVICES_TOKEN=TOKEN python3 lab/devices/collector.py --studies S --wt W --out OUT --host 127.0.0.1 --port 8443 &
adb reverse tcp:8443 tcp:8443                               # then http://localhost:8443/?t=TOKEN once, on the phone
page() { adb shell am start -a android.intent.action.VIEW -d "http://localhost:8443/lab/devices/coldread.html?$1" com.android.chrome; }
page "phase=write&key=c$R&frames=48"                        # wait for "write done"
adb shell am force-stop com.android.chrome
page "phase=read&key=c$R&round=$R"                          # wait for "read done"; even rounds before the flash, odd after
for f in a b; do adb shell "cd /data/local/tmp && dd if=/dev/urandom of=cold-$f bs=1048576 count=17 oflag=direct && dd if=cold-$f of=/dev/null bs=1048576 iflag=direct; rm cold-$f"; done
python3 lab/opfs-cache/cold-read/summary.py OUT/rows-DATE.jsonl
```

**4–5. Protocol A and cell C** (`lab/devices/hwclip.sh`; it waits for Enter before its rounds):
```bash
BUILD=ingest/.build DATA=target/data lab/devices/hwclip.sh phone uscine_crc1 uscine_crc2 uscine_crc3
lab/devices/hwclip.sh copies uscine_crc1 uscine_crc2 uscine_crc3
```

**6. Cell S**: `lab/element/phone.sh step` (Enter starts the rounds after the planted one).

**7. Revisit cost** (§3):
```bash
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8770 8771; do adb reverse tcp:$p tcp:$p; done
HOST=$(ip -4 route get 1.1.1.1 | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}')
CDP=http://127.0.0.1:9222 HOST=$HOST TREE=. DIR=demo-series GS=1,8 CELLS=K,M,S RUNS=6 \
  OUT=docs/phone-rows/raw/revisit-cost-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/revisit-cost/run.mjs
```

**8. Held writes** (§3): `for p in 8774 8775; do adb reverse tcp:$p tcp:$p; done`, then
```bash
CDP=http://127.0.0.1:9222 HOST=$HOST LINKS=phone TREE=. DIR=demo-series CELLS=F,C25,C50,C75 RUNS=6 \
  OUT=docs/phone-rows/raw/held-writes-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/held-writes/run.mjs
```

**9–10. The first picture by link** (§13.6; `time.mjs`'s phone mode, built for this round):
```bash
adb reverse tcp:8765 tcp:8765
CDP=http://127.0.0.1:9222 DIAL=$HOST NODE_PATH=$(npm root -g) node lab/resolution-preview/time.mjs demo-series \
  docs/phone-rows/raw/preview-by-link/rows.jsonl --cells dbts_b1:phone:wifi-near --arms "V,V',R" --rounds 12
# then the phone in the far room: the same with --cells dbts_b1:phone:wifi-far
```
A row a load: first, viewable, exact, the metadata fetch's time (the one start reading), `navigator.connection`
(description only), the first decode's mean, the battery's °C; the servers' path samples beside the rows file.
`getStats()` is **not recorded**: the session lives in the downloader's worker, where the page's script does not reach.

**11. Window size** (§4; the phone path built for this round):
```bash
for p in 8770 8771; do adb reverse tcp:$p tcp:$p; done
CDP=http://127.0.0.1:9222 HOST=$HOST TREE=. DIR=demo-series SET=dbts_b1 GS=1,8 WS=8,15,30,50 RUNS=4 \
  OUT=docs/phone-rows/raw/window-size-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/window-size/run.mjs
```
A row a visit adds the largest renderer's PSS (`dumpsys meminfo`, at the visit's end), the battery's °C and `deviceMemory`.
After the cell: `adb shell dumpsys activity exit-info com.android.chrome > exit-info.txt`.

**At the end**: `adb forward --remove-all; adb reverse --remove-all`, the firewall closed, USB debugging off.

## The lessons these cells must not break

* **adb never reads during a load**, only between (`claude/view-feel:docs/phone-rows/next-round.md`); a Settings visit has
  dropped adb, and toggling USB debugging re-enumerated USB (`docs/phone-rows/README.md`, the 11-11 round). Do not open
  Settings during a cell.
* **The screen must not sleep**: the page's timers stop (`README.md`); stay-on-while-plugged at 7 for the charger cells.
* **A hidden page loses its decoder**: a load during which the page was ever hidden is void (`next-round.md`).
* **Same-origin loads pile renderer memory** (1.0 to 7.6 GB over six loads in an earlier round): the DevTools cells open a tab a load and
  clear the origin first; close every other tab before sitting 2 (53 were open on 11-11, a restored tab broke two starts).
* **Chrome's HTTP cache can serve old lab code**: `time.mjs` clears it a load; for the others, clear Chrome's cache once per
  worktree change.
* **Heat**: a warm phone (battery ≥ 38 °C) freezes and decodes slower (`view-feel.md` §5); each cell records the battery's
  temperature, and a cell started above 33 °C says so.
* **`am force-stop com.android.chrome`** (cells 3–6) ends any DevTools session: never with a DevTools cell running.

## Checked here, and what only the phone can check

Dry-run headless on 2026-12-07 (one cloud container, Chromium 158 headless, software decode, loopback; no phone, no adb;
`dbts_b1` from `scripts/demo-series.sh`; no number is a phone's), rows in `raw/prep-dry-2026-12-07/` and on each branch:
cells 1 and 2's tests (15 of 15 each, mutants included); cell 3's cloud driver and its collector path; cell 6's
`step-dry` (191 moves a G, none wrong); cells 7, 8, 9 and 11 over DevTools against a local Chromium on port 9222 (a
round each, no failed load); the migration cell's dry run. Cells 4 and 5's `hwclip.sh dry` was not re-run here (its
fetch and build pass five minutes; its rows of 12-06 stand).

Only the phone can check: the hardware decoder's name in the device log, the phone's copies, PSS and temperature, the
DevTools path on Android's Chrome (`page.route`, `Storage.clearDataForOrigin` there), the real Wi-Fi's times, and
`hwclip.sh`'s and `handover.py`'s adb halves, never yet run on a phone.
