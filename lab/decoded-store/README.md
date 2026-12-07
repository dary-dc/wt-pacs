# The decoded store's cells

The arms and the harness of [`docs/client/evidence/cache-options.md`](../../docs/client/evidence/cache-options.md)
§8.6: whether a store of the view's decoded frames on the device deserves a product row. Lab only: the arms are edits
the harness serves in place of four client files; nothing under `client/` changes, and the product never loads them.

| file | what |
| --- | --- |
| `arm.js` | D's store, in the view worker: one writer (the held frame the store would let go first, by `createWritable`), the reads before the coded cache (D1 one at a time, D3 three, DW three in `reader.js`), each read checked by its XXH3 |
| `reader.js` | DW's reader worker |
| `patch.mjs` | the edits each arm is served: every arm the shown event's stamps and each taken frame (`lab-frame`); D the store's want, its let-go and the worker's attach; M the window at 1 GiB; a reopen's first slice |
| `run.mjs` | the arms C, AA (C again), D1, D3, DW, M, interleaved by `lab/order.mjs`; movements 1–6 a visit, one fresh profile |
| `summary.mjs` | the medians a cell, the rounds the A/A keeps (0.10), rule (i)'s wait less its queue and its decode's excess over the visit's lone decode of its kind |
| `arm.test.mjs`, `mut.sh` | the arm on the tip's `FrameStore` with D's edits, on a stand-in for OPFS; seven mutants, each must fail it |

**A visit**: a fresh profile; open at slice 0 (movement 5, the fill from an empty store); walk to 49 at the reading
pace (a step once the last is painted plus 150 ms); movement 1, one step to 16 (a key frame) and, at G = 8, to 20
(group position 4), each from 49; movement 2, a pass back at the reading pace; a walk forward; movement 3, a pass back
at paint plus 100 ms; movement 6, the steady state, passes back and forth for `STEADY_S`, a fast one every second
minute; then the browser closed and opened again on the same profile at slice 25 (movement 4). The frames' stamps,
the renderers' and GPU process's CPU seconds and resident memory, and D's counts (written, let go unwritten, the
writer's busy share, reads) are in each row.

## The cloud

```bash
# The tip and its fixtures, once (about 10 minutes on 4 cores)
git worktree add /tmp/v0 origin/claude/release-v0 && cd /tmp/v0
cargo build --release -p series-server -p pack-series && bash client/transport/ts/build.sh && server/scripts/gen_dev_cert.sh
OUT=lab/av1/data lab/av1/fetch_data.sh dbts_b1 && pip install meson && ingest/tools.sh
scripts/demo-series.sh demo-series dbts_b1        # with PYTHON unset: it names the venv's python, which has numpy
# From this branch
TREE=/tmp/v0 node --test lab/decoded-store/arm.test.mjs && TREE=/tmp/v0 lab/decoded-store/mut.sh
TREE=/tmp/v0 DIR=/tmp/v0/demo-series GS=1,8 RUNS=12 STEADY_S=600 OUT=rows.jsonl NODE_PATH=$(npm root -g) \
  taskset -c 0-2 node lab/decoded-store/run.mjs
node lab/decoded-store/summary.mjs rows.jsonl
```

The relay (`lab/scripts/link_impair.py`, the `LTE` profile REVISIT-COST used) runs on core 3; the browser on 0–2.

## The phone (local: the owner's Galaxy S23, Chrome for Android)

```bash
# On the laptop, in /tmp/v0 built as above; the phone on battery, the cable out, adb over Wi-Fi
# (Android 11+, developer.android.com/tools/adb), Chrome open on it, USB debugging on.
adb pair <phone>:<pair port> && adb connect <phone>:<port>
adb forward tcp:9222 localabstract:chrome_devtools_remote
for p in 8770 8771; do adb reverse tcp:$p tcp:$p; done          # whether reverse works over wireless adb: not checked
HOST=$(ip -4 route get 1.1.1.1 | awk '{for(i=1;i<=NF;i++) if($i=="src") print $(i+1)}')
CDP=http://127.0.0.1:9222 HOST=$HOST TREE=/tmp/v0 DIR=/tmp/v0/demo-series GS=1,8 RUNS=12 STEADY_S=600 \
  OUT=docs/phone-rows/raw/decoded-store-$(date -u +%F).jsonl NODE_PATH=$(npm root -g) node lab/decoded-store/run.mjs
adb forward --remove-all; adb reverse --remove-all              # and USB debugging off
```

The laptop's firewall lets UDP 4433, 4434, 4443 and 4444 in from the phone. A reopen force-stops Chrome and starts it
again (a new browser process). Each visit waits idle until the battery is within 1 °C of the run's first visit, at
most 15 minutes, and records the wait. The charge, voltage, temperature and thermal status are read before a visit,
before the reopen and after it; a row whose reading says *powered* gives no charge column.

**Its time** (*derived* from the cloud's pace, a phone may be slower): a visit is about 1.5 minutes plus `STEADY_S`
plus the cooling wait. As registered (6 arms, 2 G, 12 rounds, 10 minutes of movement 6) that is 144 visits, about
28 hours of the phone before any cooling: not a sitting. Movements 1–5 alone (`STEADY_S=0`) are about 3.6 hours. Which
part a sitting carries, and in how many rounds, is the run card's choice, made as a dated amendment to §8.6 before any
phone row.

**Not run on a phone**: the adb paths (`procs`, `battery`, the force-stop and reconnect, the OPFS clear) have run
nowhere; their first sitting is their dry run.
