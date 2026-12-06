# PHONE-ROUND-2: the plan

Written 2026-11-24 by PHONE-ROUND-2-PREP (`claude/work-ledger:docs/queue-2026-11-24.md`), in the cloud, no phone. Run
by the owner's local phone session once PHONE-ROUND-2-PREP-REVIEW is done with no blocker open. Its rules are
[`next-round.md`](next-round.md)'s unless this file says otherwise; its read is [`next-round-results.md`](next-round-results.md)'s
§Cell 3 *Reductions*. Times are UTC.

## Round 2 on 2026-12-01 (PHONE-ROUND-2-READY; read this first)

Written 2026-11-30 by PHONE-ROUND-2-READY (`claude/work-ledger:docs/queue-2026-11-30.md`), in the cloud, no phone.
It decides the view (row VIEW-DECISION, the owner's, 2026-12-01). Where it differs from §0–§4 below, this section
holds; §Review to §Re-review 2 are the preparation's history. §Review 3 (2026-11-30) opened one blocker, B1 (the
laptop suspends after 15 idle minutes by GNOME's default), now fixed in §The owner's commands with m1 and m2, and
the owner answered what a tie picks (§The decision rule); §Fix 3 says what changed. §Re-review 3 (2026-12-01): the round runs as written; one
paragraph of the tie rule disagrees with `round_read.py` in one corner (its B1), to settle before step 6's read.

### What runs

| cell | where | loads | what it answers |
| --- | --- | --- | --- |
| **3** | the phone | 32 ABBA pairs, 64 loads, a fresh Chrome before each | the views on the phone: next-round.md §4 cell 3's sequence (fill; 20 frame changes idle, 20 busy; 10 s cine idle, 10 s busy; one exact frame idle, one busy) |
| **W** | the phone | 16 ABBA pairs, 32 loads, a fresh Chrome before each | window and level dragged during the fill: a move every 50 ms from frame 0's paint to the fill's end (20 moves at least), each move's time to the first paint after it; the read takes the moves made while the fill ran |
| **M** | the phone | 8 loads on one renderer, last | the phone's memory after worker loads (`view-target` item 3's check) and the window at *w* and 2*w*, as §2 |
| **S** | the phone | 6 rounds of 3 arms, 18 loads, a fresh Chrome before each, after M | the phone's OPFS writes during a fill, coded against decoded frames (§Cell S; the queue's item 6, added by PHONE-ROUND-2-READY-REVIEW) |
| **D** | the serving laptop's own Chrome, its GPU | 32 ABBA pairs, 64 loads, a fresh Chrome before each | cell 3, the same plan and series, on a desktop |

Every load of these cells holds the whole series (cell M: its window) on `dbts_b1-q8-g8`, `cubic-restart`; the
worker loads of cells 3, D and W carry the start's fix (§2). **Every load also times the view's own thread**
(`lab/devices/round-view.js`, `?thread=1`), on the thread that holds the controller (the page's in the page view, the
view worker's in the worker view), per phase (the fill; steps idle, busy; cine idle, busy), one `thread` record each:

* `paints`: each paint as `[drawn, ms, uploaded]`, `ms` the paint call on the thread that paints (the paint worker
  in the page view, the view worker in the worker view), the texture upload's issue included when `uploaded`;
* `gaps`: each stretch of 50 ms or more between two ticks of a 16 ms timer on the view's thread (the Long Tasks API's
  50 ms), as `[from, ms]`, and the phase's `spanMs`; in the page view the busy lever's 100 ms tasks are among them, by
  design (that thread is the view's).

The ticker is a cost round 1's loads did not carry (one 16 ms timer on the view's thread, alike in both views); not
measured, and the reason round 2's numbers are read on their own, not pooled with round 1's.

The GPU's own time is not on the view's thread. A GPU timer needs `EXT_disjoint_timer_query_webgl2`, which headless
Chromium does not offer (*measured*); each load records `timerQuery` (offered or not) and `renderer` (`gpu` or
`software`, not the name) beside `maxTextureSize`, so cell D shows it painted on the GPU. Nothing reads a GPU timer
this round.

### Cell S: the phone's OPFS writes during a fill

Added 2026-11-30 by PHONE-ROUND-2-READY-REVIEW for item 6 of the queue's §What tomorrow's phone round must answer
(`claude/work-ledger:docs/queue-2026-11-30.md`); its reviewer wrote it, so its review is the owner's read. It decides
nothing about the view. It checks the cache's premise (`claude/cache-design-1130` `docs/client/evidence/cache-plan.md`
§11, R8): a fill writes ~10 MB/s of coded frames against ~358 MB/s of decoded ones (*derived*), and a phone's flash
promises 5 to 150 MB/s of sequential writes (*source*, as R8 quotes it).

18 loads, after cell M, a fresh Chrome before each: 6 rounds of the arms `none`, `coded` and `decoded` in Williams order
(each arm twice in each position). Each load is a page-view fill of `dbts_b1-q8-g8`, whole. In `coded` and `decoded`,
`lab/devices/store-writes.js`, a worker of its own (the design keeps the cache in the downloader, a worker), writes
each frame as the page sees it arrive, as a file of its own by `createWritable` (the design's store, §11.5), one write
at a time: a coded frame as the series file's bytes over its frames (23.2 MB / 50 = 464 kB on this series), a decoded
frame as its samples (2560 × 3328 × 2 B = 17.0 MB, 852 MB a fill). The bytes are random, so no layer below can store
them smaller. After the fill the load waits at most 30 s for the writes behind it, then removes the files; a frame
not written by then is recorded unwritten. **The phone needs about 1 GB free.**

Each load records `store`: per write `[i, arrived, start, ms]`. `round_read.py --phone` prints per arm the fill (ms)
and its median difference from `none`'s in the same round, the write rate (MB/s, first start to last end), the frames
behind at the fill's end, the drain past it (ms) and the frames never written. **The prediction** (*derived*, written
before the run): `coded` keeps up (nothing behind at the fill's end); `decoded` needs ~387 MB/s to keep up with a
2.2 s fill (852 MB), so it falls behind unless the phone's OPFS writes faster than the flash's promised class-V floor.
If `decoded` ends with nothing behind and its fill within 220 ms of `none`'s (the fill's guard, §Sizes), the
premise's "decoded writes cannot keep up on a phone" is false on this phone.

Limits: the bytes are a frame's size, not its samples (the store's cost taken to depend on size alone, *assumption*);
frames are handed over at the page's progress, not by the downloader; one store (not the store worker's sync handle,
which CACHE-WRITE-CELLS times beside it in the cloud); one phone; six rounds are not sized from a spread (none
exists): a first number, not a verdict. Untried on a phone: `createWritable` in Chrome for Android, and the time a
decoded load's 852 MB takes to remove.

### What the merge changed (item 1)

`claude/eval-release` `1fdb51eb` merged `--no-ff` (`66abb939`). Since the round's last base (`b059388b6`) it brings
into both views: PR 446, the window in whole groups (the store's budget max(*W*, 2*G*), the want whole groups);
PR 447, the next AV1 unit decoded while the last is read back (so one decoder holds two AV1 frames at once: the kit's
headless claims for cell 1 and `decoders=1` assumed one, and now allow two; cell 1 is not in this round); PR 448, the session dialled while the pair is
fetched and checked, and **nothing painted before the pair's check** (`paintAfter`); PRs 418, 419, 439 (on demand
and a cut frame's name; no path of this round's). Conflicts in `controller.js`, its test, `view.js`, `view-worker.js`
and `viewer.js`, each kept both sides. **What the round runs that the release does not**: PR 378's one re-ask of a
lost exact ask (`controller.js`, `consumer.js`, `downloader.js`; next-round.md §1's rule, the same in both views) and
the lab's seams (`?budget`, the beacon's dev-server route, `head.js`'s lab parameters, `watchWrites?.()` in
`view-worker.js`). The line doc `docs/lines/devices.md`, removed by the release's fold, is `docs/lines/client.md` §Devices here too.

### R-B1 closed (item 2)

PR 446 is merged, so §1's merged case holds. `round.mjs` `heldFrames(meta, budget)` is what a fill from frame 0
holds (`wantFrom(0, n, true, true, budget, g).length`: whole groups for a window under the series, else the window),
and both the plan's cell M steps (`memoryCell`, min(20, ⌊(held − 1)/2⌋)) and the page's expected fill come from it.
On `dbts_b1-q8-g8` (*derived*, the test's numbers): *w* = 15 holds 16 and takes 7 steps; 2*w* = 30 holds 24 and takes
11 (it took 14, needing 29). The 2*w* arms stay. `round.test.mjs` "cell M on a grouped series" fails with the steps
from the budget, and with the group dropped from `heldFrames` (two mutants, killed).

### Sizes: the smallest difference that matters (item 6)

Each measure is read as the interval of the median paired difference, worker − page, from order statistics *k* and
*n* + 1 − *k* (*k* the largest with coverage ≥ 95 %: *k* = 10 at 32 pairs, 98.0 %; *k* = 4 at 16, 97.9 %). The smallest difference that
matters (**SDM**):

| measure | role | SDM | why |
| --- | --- | --- | --- |
| frame change, busy; drag (cell W) | decides | 16.7 ms | one refresh at 60 Hz: a smaller difference changes no frame on the screen (*theory*) |
| cine drops, busy | decides | 1 frame of 100 due | a drop at 10 fps holds a frame 200 ms (*theory*) |
| frame change and cine, idle; exact frame | recorded | 16.7 ms; 1 frame | as above |
| fill; first picture | guards | 220 ms; 41 ms | a tenth of round 1's page median (2206 ms; 413 ms): *assumption*, a wait's difference under a tenth taken as not felt; the owner may change it before the run |
| memory (cell M), the thread records | recorded | — | decide nothing |

Round 1's 24 pairs, resampled (*derived*, `lab/devices/round_size.py` over `raw/2026-11-22-cell3d/round3d`, 20 000
draws; the resample cannot show a tail round 1 did not have): at 24 pairs the deciding measures settle in 100 % of
draws (busy cine *worker*, busy frame change *tie*), the guards and the exact frame in 89–91 %; at **32 pairs**, 96–97 %.
So cells 3 and D take 32 pairs. Cell W has no round 1; its drag is a repaint without upload, nearest round 1's idle
frame change (100 % at 12 pairs), so 16 pairs, the old rule's minimum. Cell D's spread is assumed no wider than the
phone's (*assumption*).

### The decision rule, written before the run (item 4; **for the owner's yes**)

Per measure, from its interval [*L*, *U*] of worker − page: **worker better** if *U* < −SDM; **page better** if
*L* > SDM; **tie** if −SDM < *L* and *U* < SDM; otherwise **not decided**. A difference inside ±SDM is a tie however
sure: it does not matter. This replaces next-round.md §4's sign rule for this round; round 1 read under it gives
busy cine *worker better*, everything else *tie*.

Per device (the phone: cell 3, and cell W's drag alone, its own fill and first picture recorded but not guards, since
the drags run through them; the desktop: cell D):

* **worker** if busy cine, busy frame change or (phone) the drag is *worker better*, none is *page better*, and
  neither guard is *page better*;
* **page** if any deciding measure is *page better*, or a guard is (the worker slower to the first picture or the
  fill by more than its SDM; with a worker win elsewhere this is a trade-off: the rule picks the page view and the
  owner sees both numbers);
* **tie** if every deciding measure and both guards are *tie*;
* **not decided** otherwise.

| phone | desktop | the view |
| --- | --- | --- |
| worker | worker or tie | the view worker, for both |
| worker | page | the view worker (the phone is the target); the desktop's loss goes to the owner, with whether a desktop keeps the page view |
| tie | worker | the view worker (better on one, worse on none) |
| tie | tie | the view worker, by round 1's busy page (below) |
| tie | page | the page view |
| page | any | the page view, for both |
| not decided | any | no decision: the numbers to the owner, nothing removed; round 1's busy-cine result stands as the only one decided |

It cannot be read both ways: each measure lands in exactly one class (the four conditions on [*L*, *U*] are
disjoint), each device in exactly one row's class (worker and page exclude each other by "none is page better"), and
the table covers every pair. A desktop *not decided* reads as *tie*, its numbers reported and its costs below
counted. A tie reads one way too: as page with a cost shown, else it stays a tie in the table.

**What a tie picks** (the owner, 2026-11-30 21:00 UTC: "not what I want, but what evidence points at"). The evidence
is round 1's busy page: the view worker dropped no cine frame where the page view dropped a median of 7 in 100, in 24
of 24 pairs (*measured*, [`next-round-results.md`](next-round-results.md) §Cell 3), as the cloud found it (20–21.5 %
of the page view's cine frames late against 0 %, *measured*,
[`view-worker-under-a-busy-page.md`](../client/evidence/view-worker-under-a-busy-page.md)). So a tie on both devices
picks **the view worker** (the table's tie-tie row), phone and desktop alike, unless round 2 shows the worker costing
more than a measure's SDM on a device; that device's tie then reads as **page**, and the table above is read with it.
A tie with no cost stays a tie, so a phone tie beside a desktop *page* (a page win, or a tie or *not decided* with a
cost) picks the page view: *the coordinator's reading of the owner's rule, for the owner's confirmation*, a desktop
result favouring the page view beyond its SDM is round 2 showing the worker costing more than its margin. The other
reading (the phone's tie as worker, the desktop's loss to the owner) is still the owner's to pick (§Fix 4). The costs:

* the first picture and the busy frame change: inside a tie already (both *tie*, so within 41 ms and 16.7 ms);
* the idle frame change *page better* (a recorded measure; *not decided* is not a cost shown);
* (the phone) memory after loads: in cell M, Chrome's RSS and swap after each worker load above the page load of the
  same budget and repetition by more than **256 MiB** in every pair (one default memory window, `VIEW_MEMORY`:
  *assumption*, a difference the store's own budget spends is not taken as a cost; the owner may change it before the
  run). Cell M runs worker before page in each repetition on one renderer, so a renderer that grows loads the page's
  loads more: this clause can miss a worker cost, not invent one (*theory*); its four pairs carry no interval.

`round_read.py` prints each device's costs and the view by this rule (`costs`, `resolved`, `chosen`, `memory`; its
tests killed twelve mutants).

**The busy page is synthetic**: a 100 ms long task every 250 ms on the page's thread (`lab/devices/round-page.js`
`BUSY_MS`, `BUSY_EVERY_MS`; next-round.md §4), 40 % of that thread. It stands for (*theory*, not measured): the
viewer's own UI on that thread (layout, overlays, lists, tools), a host application around the viewer (its framework's
renders, its network callbacks, its collections), and a slower phone running the same work in longer tasks. Where a
page is that busy, the page view drops cine frames and the view worker does not; how busy a real page is, nobody here
has measured.

**The third shape** (a view worker with a separate paint worker), not built, is called for if on either device the
worker view loses ground on its own thread, with the page's thread idle: its idle cine drops frames (median above 0)
or its idle frame change is *page better*, **and** its `thread` records show the view worker's gaps of 50 ms or more
in those idle phases, or its uploaded paints' median `ms` over one cine period (100 ms). That is paint and control
contending on one thread, which a paint worker would split. `round_read.py` prints it per cell.

### The dry run (item 5)

In one 4-core cloud container, headless Chromium (software paint: `renderer` `software`, `timerQuery` false), no GPU,
no phone, no radio; fixtures: the synthetic 10-bit pair (64 × 48, 20 frames, Q 8 G 8) and unit tests on synthetic
metadata and round 1's raw rows. Logs: `claude/work-ledger:docs/queue/PHONE-ROUND-2-READY/`.

* **`round_headless.sh --round2`** at `dd54a5a7`: **every claim holds**, 14 loads in 407 s: cell 3 at 2 pairs, cell W
  at 1 pair, cell M with its budgets set to 19 and 6 of the pair's 20 frames, so its groups bind (§Re-review's variant,
  now in the script). Each cell M load holds 16 and records `window` 16 and `received` 16, at 7 steps: **R-B1's
  failure ("received 16 of 19", "need 19") is gone** (*measured*). Each view load records its five `thread` phases,
  each cine phase its paints; each cell W load 20 moves, each painted; the read reaches a verdict on the rows ("not
  decided" at 2 pairs, as it must). On the way: at `a66a4d03` cell W failed one load, "no move before the fill
  ended" (the pair fills in about 160 ms), hence the 20 moves at least (`eeda342d`); at `46955b77` (the merge and
  R-B1's fix, before the new cells) every claim held, 12 loads.
* **`round_headless.sh --desktop`** at `dd54a5a7`: **every claim holds**, cell D's 4 loads in 116 s, a fresh headless
  Chromium before each through `desktop_adb.sh` (each relaunch finds the new process), every claim of cell 3's shape
  and the read's. As root the cloud adds `--no-sandbox`; the laptop runs as its user and needs none.
* **A mutant**, the paint log silenced in `round-view.js`: **killed by three claims** ("cell W: 0 of 2 loads ok; 4 page: drag: move 0 not painted in 2000 ms; 5 worker: …"; "each cine phase keeps each paint's time"; the read's), *measured* at `9be64c57`.
* **Unit tests** at the tip: `round.test.mjs` 11/11 (mutants killed: cell M's steps from the budget, the group
  dropped from `heldFrames`, cell D unlabelled, W not whole, `thread` on every plan, W not ABBA); `round_test.py` 24
  OK (`--from K` killed when ignored); `round_read_test.py` 6 OK (killed: a guard ignored, the tie too wide, a
  desktop not decided blocking, a restart's attempts mixed, the drag read after the fill, cell W's fill judged);
  `controller.test.mjs` 55/55; the downloader's, consumer's, view's, store's, levers', beacon's and plan's tests pass.
* **The gate** at the tip: `scripts/gate.sh`, full, at `82541be1`: **every step passes in 809 s but the decoders' rebuild, which Docker Hub
  refused** ("429 Too Many Requests" on the pinned Debian image; the committed builds checked against their manifests
  as the gate does first); the three absence checks after it, run by hand, OK. Skipped, as it names them: the viewer's
  cross-codec arm and Firefox, the stacks end to end, the native painter and window, the web host's nginx check. At
  `c4f0d84d` it had failed in `round_headless.sh`'s cell 1 claims, one AV1 frame a decoder at a time, which PR 447
  (with the merge) makes two by design; the claims allow two since `82541be1`, HTJ2K's one. Later commits are docs.
* **Not tried**: a phone, `adb` itself, the phone's Chrome taking a synthetic drag, a desktop Chrome with a GPU,
  GNOME's idle setting, Node in `podman`, a restart end to end (`--from` is tested in `round_test.py` alone), a GPU
  timer; and §Fix 3's holder against a running logind or a GNOME session (the cloud has neither), its GPU check
  against a GPU, its code check against a real step 4 pull.

### The owner's commands (item 7)

One sequence on the laptop (Fedora, no root needed but for the firewall line), from any state to pushed rows and the
read. Every block can be run again from its first line. Times are *derived* (below).

**0 · The checkout** (2 min; a fresh machine clones first).

```bash
[ -d ~/wt-pacs ] || git clone https://github.com/dary-dc/wt-pacs.git ~/wt-pacs
cd ~/wt-pacs
[ -z "$(git status --porcelain)" ] || git stash push -u -m "before round 2 on 2026-12-01"     # kept, not lost
git fetch origin claude/phone-run-2
git checkout claude/phone-run-2 2>/dev/null || git checkout -b claude/phone-run-2 origin/claude/phone-run-2
git pull --ff-only origin claude/phone-run-2       # refused: a local commit not on origin; push it or move it aside first
git log -1 --format='RUN_CODE %H' -- . ':!docs'    # the code the round runs; docs commits after it change nothing
command -v node >/dev/null && NODE() { node "$@"; } || NODE() {   # Node in a container where the laptop has none
  podman run --rm -i --network host --security-opt label=disable -v "$PWD:$PWD" \
    -v "$(readlink -f demo-series):$(readlink -f demo-series)" -w "$PWD" docker.io/library/node:22 node "$@"; }
```

**1 · Builds and servers down** (3 min; 20 min more if `demo-series` is missing).

```bash
cargo build --release -p series-server
./server/scripts/gen_dev_cert.sh --if-needed
ls demo-series/{dbts_b1-q8-g8,dbts_b1,dbts_a1-q8-g8-cut,dbts_a1}.sbnd || scripts/demo-series.sh   # builds ingest/tools.sh's coders if needed
pkill -f 'release/series-server'; pkill -f 'server/dev-server.py'; pkill -f 'lab/devices/round.py'; pkill -f 'lab/devices/devtools.mjs'; pkill -f -- '--who=wt-pacs-round2'; true
```

The decoders' WASM and the transport bundle are committed and served as they are; `client/decode/wasm/build/build.sh`
re-derives the WASM where a container runtime and its network are up (it refuses a differing hash) and blocks nothing
if it cannot run.

**2 · The phone and the link** (5 min). The phone on the home Wi-Fi, USB tethering off and never toggled, on its
charger and on USB, power saving off, every other app closed; the laptop wired to the same router, on mains, **its
lid open**. The lines down to the `sleep 2` check keep the laptop from sleeping until step 6 stops them (B1): GNOME suspends after
15 idle minutes and asks its own session, not logind, whether it may (§Fix 3), so the logind lock runs inside a GNOME
one where GNOME is there.

```bash
mkdir -p target/round2
GSI=(); command -v gnome-session-inhibit >/dev/null && GSI=(gnome-session-inhibit --inhibit suspend:idle --reason "phone round 2")
systemd-inhibit --list --no-pager | grep -q wt-pacs-round2 || setsid -f "${GSI[@]}" systemd-inhibit --what=sleep:idle:handle-lid-switch \
  --who=wt-pacs-round2 --why="phone round 2" sleep 5h < /dev/null > target/round2/awake.log 2>&1
sleep 2; systemd-inhibit --list --no-pager | grep wt-pacs-round2; gnome-session-inhibit --list 2>/dev/null | grep 'phone round 2'
read -r IF LAPTOP_IP < <(ip -4 route get 192.0.2.1 | awk '{for (i = 1; i < NF; i++) {if ($i == "dev") d = $(i + 1); if ($i == "src") s = $(i + 1)}} END {print d, s}')
test -n "$LAPTOP_IP" && echo "$LAPTOP_IP"
adb devices                     # "device"; "unauthorized": allow on the phone, run again; nothing listed: replug, `adb kill-server`
if sudo -n firewall-cmd --state >/dev/null 2>&1; then
  ZONE=$(sudo firewall-cmd --get-zone-of-interface="$IF" 2>/dev/null | grep -vx 'no zone') || ZONE=$(sudo firewall-cmd --get-default-zone)
  sudo firewall-cmd --zone="$ZONE" --add-port=4433-4436/udp --timeout=12h
fi
for p in 8765 8766 8767 8768 8780; do adb reverse tcp:$p tcp:$p; done      # pages over USB, the dial over Wi-Fi
adb shell dumpsys wifi | grep -m1 mWifiInfo > target/round2/wifi-before.txt
adb shell df -h /data | tail -1     # "Avail" 1 GB at least, for cell S's decoded writes; else free space first
```

The holder's check prints logind's lock (`wt-pacs-round2 … sleep:idle:handle-lid-switch … block`) and, on GNOME,
`…: phone round 2 (suspend, idle)`. No logind line: read `target/round2/awake.log`, and until it is fixed turn
**Settings → Power → Automatic Suspend** off by hand for the round; on GNOME, no `phone round 2` line: the same, by
hand (with systemd 256 or older, logind's lock alone does not keep GNOME up, §Fix 3). The lock lasts 5 h; §If it
stops takes it again when it is gone.

**3 · The phone's cells 3, W, M and S** (1 h 25 min, nothing touched).

```bash
NODE lab/devices/round_plan.mjs demo-series target/round2 --dial "$LAPTOP_IP" --cells 3,W,M,S    # "122 loads at <HEAD>"
adb forward tcp:9222 localabstract:chrome_devtools_remote
NODE lab/devices/devtools.mjs . --port 9222 > target/round2/devtools.jsonl &
python3 lab/devices/round.py target/round2/plan.json target/round2/out --bind 127.0.0.1 --host http://127.0.0.1:8780 \
  --fresh-chrome --beacon target/round2/beacon.jsonl > target/round2/round.log 2>&1 &
until curl -sf http://127.0.0.1:8780/ >/dev/null; do sleep 1; done
adb shell am force-stop com.android.chrome      # load 0 starts in a fresh renderer too
adb shell am start -a android.intent.action.VIEW -d http://127.0.0.1:8780/ \
  -e com.android.browser.application_id wtpacs.round com.android.chrome
```

The phone: **Start**, once. Then wait (progress: `grep -c '"load ended"' target/round2/out*/round.jsonl`, 122 at the end):

```bash
until grep -qs '"round ended"' target/round2/out*/round.jsonl; do sleep 30; done
adb shell dumpsys wifi | grep -m1 mWifiInfo > target/round2/wifi-after.txt
pkill -f 'lab/devices/round.py'; pkill -f 'lab/devices/devtools.mjs'; true
```

**If it stops** (`round.py` gone, `adb` dropped, the laptop slept, the phone's page stuck for 5 min): commit nothing
(a commit moves `HEAD`, and `round.py` refuses the plan), then restart at the first load not finished, the same plan
and beacon, as often as needed:

```bash
pkill -f 'lab/devices/round.py'; adb kill-server; adb start-server; adb devices     # "device" again
GSI=(); command -v gnome-session-inhibit >/dev/null && GSI=(gnome-session-inhibit --inhibit suspend:idle --reason "phone round 2")
systemd-inhibit --list --no-pager | grep -q wt-pacs-round2 || setsid -f "${GSI[@]}" systemd-inhibit --what=sleep:idle:handle-lid-switch \
  --who=wt-pacs-round2 --why="phone round 2" sleep 5h < /dev/null > target/round2/awake.log 2>&1      # the laptop kept up again
for p in 8765 8766 8767 8768 8780; do adb reverse tcp:$p tcp:$p; done
K=$(cat target/round2/out*/round.jsonl | python3 -c 'import json, sys; print(1 + max([-1] + [e["load"] for e in map(json.loads, sys.stdin) if e["event"] in ("load ended", "load failed", "not started")]))')
python3 lab/devices/round.py target/round2/plan.json target/round2/out-from-$K --from $K --bind 127.0.0.1 \
  --host http://127.0.0.1:8780 --fresh-chrome --beacon target/round2/beacon.jsonl > target/round2/round-from-$K.log 2>&1 &
until curl -sf http://127.0.0.1:8780/ >/dev/null; do sleep 1; done
adb shell am force-stop com.android.chrome
adb shell am start -a android.intent.action.VIEW -d http://127.0.0.1:8780/ \
  -e com.android.browser.application_id wtpacs.round com.android.chrome      # the phone: Start; then wait as above
```

A load that fails (its verdict not `ok`) is recorded and the round goes on; the read leaves its pair out (`grep '"kind":"verdict"' target/round2/beacon.jsonl | grep -v '"ok":true'` lists them with why). Cell W failing every load on "move 0 not painted" means the phone's Chrome refused the synthetic drag (its `setPointerCapture`; Chromium headless takes it, *measured*): the read then decides the phone on cell 3 alone, and says so. A cell
budget passed (cell 3 or D: 90 min of loads; W: 30 min) skips the loads not started, recorded `not started`.

**4 · The phone's rows** (2 min).

```bash
D=docs/phone-rows/raw/2026-12-01
python3 lab/devices/raw_rows.py $D target/round2 --strip "$PWD=WORKTREE" --strip "$LAPTOP_IP=LAPTOP" --strip "$(adb get-serialno)=PHONE"
git add $D && git commit -m "phone round 2026-12-01: cells 3, W, M and S, raw rows" && git pull --rebase origin claude/phone-run-2 && git push origin claude/phone-run-2
```

`raw_rows.py` refuses, copying nothing, if a MAC or an SSID is left; the whole files stay in `target/`. A refused
push (no network): commit stands, push later; nothing else waits on it.

**Until step 6 is pushed, nothing but the owner's rows goes to `claude/phone-run-2`** (m2): step 4's pull would
bring it, and cell D would run other code than the phone's cells. Step 5's first lines check it: where code (not
docs) came, cell D runs at the phone's commit, detached, and step 6 returns to the branch.

**5 · Cell D on the laptop's own Chrome** (55 min, keyboard and mouse untouched; the screen kept on).

```bash
PHONE_CODE=$(python3 -c 'import json; print(json.load(open("target/round2/plan.json"))["commit"])')
git diff --quiet "$PHONE_CODE" HEAD -- . ':!docs' || git checkout --detach "$PHONE_CODE"     # code came in step 4: the phone's code
git log -1 --format='RUN_CODE %H' -- . ':!docs'                                             # step 0's line, the same commit
CHROME=$(command -v google-chrome || command -v google-chrome-stable || command -v chromium-browser || command -v chromium); echo "$CHROME"
[ -s target/round2/idle-delay ] || gsettings get org.gnome.desktop.session idle-delay > target/round2/idle-delay 2>/dev/null
gsettings set org.gnome.desktop.session idle-delay 0 2>/dev/null
mkdir -p target/round2d
NODE lab/devices/round_plan.mjs demo-series target/round2d --dial 127.0.0.1 --cells D       # "64 loads at <HEAD>"
export ADB=$PWD/lab/devices/desktop_adb.sh CHROME
python3 lab/devices/round.py target/round2d/plan.json target/round2d/out --bind 127.0.0.1 --host http://127.0.0.1:8780 \
  --fresh-chrome --beacon target/round2d/beacon.jsonl --no-resources > target/round2d/round.log 2>&1 &
until curl -sf http://127.0.0.1:8780/ >/dev/null; do sleep 1; done
N=$(cat target/round2d/beacon.jsonl 2>/dev/null | wc -l)
$ADB shell am start -d http://127.0.0.1:8780/next             # opening /next is Start
until tail -n +$((N + 1)) target/round2d/beacon.jsonl 2>/dev/null | grep -q '"renderer"' || grep -qs '"round ended"' target/round2d/out*/round.jsonl; do sleep 5; done
tail -n +$((N + 1)) target/round2d/beacon.jsonl | grep -m1 -o '"renderer":"[a-z]*"'      # "gpu"; "software": Ctrl-C, then below
until grep -qs '"round ended"' target/round2d/out*/round.jsonl; do sleep 30; done
$ADB shell am force-stop chrome; pkill -f 'lab/devices/round.py'; unset ADB
[ -s target/round2/idle-delay ] && gsettings set org.gnome.desktop.session idle-delay "$(cat target/round2/idle-delay)" && rm target/round2/idle-delay
```

Chrome opens maximized with a fresh profile before every load (`desktop_adb.sh`; it runs no other `adb` call).
**`"renderer":"software"`** (m1): Chrome paints without the GPU, and cell D would measure a software desktop. Stop it
(Ctrl-C, then `$ADB shell am force-stop chrome; pkill -f 'lab/devices/round.py'`), then `export
CHROME_FLAGS=--ignore-gpu-blocklist` (`desktop_adb.sh` passes it to Chrome; a fresh profile never reads the owner's
*Use graphics acceleration* setting), `mv target/round2d target/round2d-software`, and run step 5 again from its first
line. `"software"` again: skip cell D, and step 6 reads the phone alone (without its `raw_rows.py` line, and its
`round_read.py` line without `--desktop`; the table reads a missing desktop as a tie). Nothing printed: no load reached its fill's end; read
`target/round2d/round.log`. A stop:
as in step 3, with `target/round2d`, `ADB` exported again, `--no-resources`, and `$ADB shell am start -d
http://127.0.0.1:8780/next` in place of the phone's two lines. Chrome not found: install it, or set `CHROME` to the
browser's path.

**6 · Its rows and the read** (2 min).

```bash
git checkout -q claude/phone-run-2                     # back from step 5's detached commit, if it was taken
D=docs/phone-rows/raw/2026-12-01
python3 lab/devices/raw_rows.py $D target/round2d --strip "$PWD=WORKTREE"
python3 lab/devices/round_read.py --phone $D/round2 --desktop $D/round2d | tee $D/read.txt
git add $D && git commit -m "phone round 2026-12-01: cell D raw rows, and the read by round-2.md's rule" && git pull --rebase origin claude/phone-run-2 && git push origin claude/phone-run-2
pkill -f -- '--who=wt-pacs-round2'; sleep 2; systemd-inhibit --list --no-pager | grep -c wt-pacs-round2      # 0: the laptop may sleep again
```

`read.txt` ends with the view by §The decision rule; VIEW-DECISION reads it with the rows. Then the line doc
`docs/lines/client.md` §Devices gets the round's date and outcome.

**The time** (*derived*): round 1's cell 3 load ran 33 s from open to end and 49 s open to open with the relaunch and
the 15 s gap (`raw/2026-11-22-cell3d/round3d/out-cell3-rest/round.jsonl`, median of 32), so cell 3's 64 loads are
**52 min**; a cell W load is its fill (2.2 s) with about 4 s around it and the 2 s wait for the last move's paint
plus the same 16 s between loads, **12 min** for 32; cell M 8 × 70 s, **9 min**; cell S 18 loads of a fill (2.2 s) with about 4 s around it, the same 16 s between loads and, in its six `decoded` loads, a drain of at most 30 s, **7 to 10 min**. The phone: **1 h 25 min**. Cell D:
cell 3's sequence on a laptop (its 20 s of cine and 40 steps fixed) and a desktop Chrome's start, about 50 s a load,
**55 min**. With the checkout, the builds, the link and the rows, **about 2 h 40 min**, 20 min more if `demo-series`
is built. The holder, the GPU check and the code check add under a minute; none has run on the laptop (§Fix 3).

## 0 · On one screen

* **What runs** (*superseded 2026-11-30 by §Round 2 on 2026-12-01*: cells 3, W, M on the phone, D on the laptop): cell 3 again, all 48 loads under one condition, then cell M (eight loads on one renderer). One press,
  then nothing until "round done". Length about **1 h 21 min** (*derived*: PHONE-ROUND-3D ran cell 3's 48 loads with a
  fresh Chrome before each in 72 min of wall clock, a restart included; cell M adds 8 loads of about 70 s, 9 min 20 s;
  corrected 2026-11-25 from "1 h 15 min", §Review m2).
* **The code:** `claude/phone-run-2` (§1), the run commit its tip when the round starts; `round.py` refuses any other.
* **What it answers:** `view-target` item 4 (cell 3 under one condition, the worker with the start's fix, a
  first-picture field); the memory bound's size at two values and the phone's memory after worker loads (cell M);
  `MAX_TEXTURE_SIZE` and `navigator.deviceMemory` (every load). What it does not: §5.

## 1 · The round's code

`claude/phone-run-2`, created from `origin/claude/phone-run` `8d77ba2b4` (nothing pushed to `claude/phone-run`; PR 436
stays open, unmerged):

| commit | what | conflicts, each resolved in its merge commit |
| --- | --- | --- |
| `c914c7a76` | `--no-ff` merge of `origin/claude/unified` `b059388b6` (after UNIFIED-SYNC-1124: PRs 434, 435, 437 as it merged them) | `client/view/controller.js`, `client/view/controller.test.mjs`, `server/dev-server.py`: both sides kept; unified's memory bound, `exactClient` and `now()`, with phone-run's one re-ask of a lost exact ask (PR 378 as the 11-22 run commit carried it) |
| `9180c0542` | `--no-ff` merge of `origin/claude/beacon-loss` `783674e01` (PR 436; BEACON-LOSS-REVIEW done, no blocker) | `lab/devices/README.md`: both sides kept |
| `313ad1b55` and after | the round's harness (§2), lab only but for one seam | — |

What landed, by the brief's four rows:

| row | landed | its commit on this branch |
| --- | --- | --- |
| MEMORY-LEAK-TRACE (PR 434) | yes: findings and its rigs, no product fix (its §Result: none in the row's bounds) | in `c914c7a76` |
| VIEW-MEMORY-BOUND (PR 435) | yes: the 256 MiB default window, the page view's fill cut to it with no cache | in `c914c7a76` |
| BEACON-LOSS (PR 436) | yes: the drain's post, its fallback in 16 KiB beacons newest first, `resources.sh` | `9180c0542` |
| STALE-CODE (PR 437) | yes: `dev-server.py --revalidate`, now passed to every dev server by `round_plan.mjs` (`313ad1b55`); `devtools.mjs`'s cache clear and first-page check (DEVICEKIT-TOOLS) | in `c914c7a76`, `313ad1b55` |
| WINDOW-WHOLE-GROUPS (PR 446, draft into `claude/unified`) | **no**: WINDOW-WHOLE-GROUPS-MEASURE and a sync row are still owed (PR 446 open, not merged, 2026-11-25 01:30) | — |

**PR 446 and cell M** (added 2026-11-25, §Review B1). On this branch the window is a count of frames centred on the one
in view; PR 446 found it defective where a series in groups is over its window (its product test on `b059388b6`, 50
frames, G = 8, W = 15: 268 frames on the wire for one forward pass, 280 for one back, a sawtooth refetching two groups
on every turn), which is cell M's *w* arms on `dbts_b1-q8-g8` (15 frames, G = 8, *theory*). What the round does:

* **If a sync row has merged PR 446 into `claude/unified` before the round**: merge `origin/claude/unified` into this
  branch again (`--no-ff`, each conflicted file named), and take the round page's `held` from what PR 446's want asks,
  not from the store's budget: `lab/devices/round-page.js`'s `held` becomes `wantFrom(0, meta.frameCount, true, true,
  asked, g).length` (`asked` the load's `?budget` or `memoryWindow(meta)`; `g` the controller's group, `meta.lossy?.g >
  1 ? meta.lossy.g : 1`; the fill starts at frame 0). That is whole groups, *G* · max(2, ⌊*W*/*G*⌋) frames, fewer
  within a group of the series' end. On `dbts_b1-q8-g8` the *w* arms fill **16** and the 2*w* arms (budget 30) **24**
  (*derived*: PR 446's `wantFrom` at `e8a52cfe4` run on `dbts_b1`'s metadata); the store's max(*W*, 2*G*) is 16 and 30,
  so with it every 2*w* load would fail "received 24 of 30" (§Re-review R-B1; corrected 2026-11-25 from "the same rule
  as the store"). Then re-run `round_headless.sh --round2` **and §Review's variant with cell M at budgets 6 and 19 of
  the pair's 20 frames** (19 is over 2*G* = 16 and not a multiple of *G*; `--round2` alone cannot show the rule, as its
  pair's 20 frames all fit), the variant comparing each load's `window` with its `received`, not with its budget
  (§Re-review r-n1): every load ok in both, each run named here. The variant's `held` is 16 at both budgets (*derived*,
  the same `wantFrom`), what the re-review's scratch tree received at both (*measured*, "received 16 of 19"). Then the
  gate, and the merge named here; the run commit is the new tip.
* **Else** the round runs as written, and the read labels cell M's *w* arms **before PR 446**: they measure the window
  and memory of the defective bound, and their steps may put refetched groups on the phone's link. They cannot answer
  the memory the shipped window holds (16 frames, 260 MiB, PR 446's body) nor a step's time at its edge; the 2*w* arms
  (30 frames, nearly four whole groups) are less exposed but not free of it, and are labelled the same.

A record of the code each load ran: landed 2026-12-04 (corrected in place from "not
landed"). With `--revalidate` every response carries `Cache-Control: no-cache`, so the browser asks the server before
reusing a cached module (RFC 9111 §5.2.2.4), and `round.py` refuses a served tree whose `HEAD` is not the plan's
commit. That left two gaps, now closed by `round_plan.mjs` passing `--served RUN/served.jsonl`, read by
`round_read.py` per load (`lab/devices/README.md` §The round): a **dirty tree** passes the `HEAD` check, and a load
that asked for no code would have gone unseen. *Measured*, `round_headless.sh --round2` in headless Chromium on the
synthetic pair, 17 loads in one browser: every load asked for all of its 44 (page view) or 46 (worker view) scripts
and WASM, load 0 sent whole and the rest revalidated (304), cell M's loads on one renderer included, and none was
answered outside a load; with one product module changed and not committed, every load names it and the run fails.
Not measured: a phone's Chrome, whose cache follows the same RFC (*theory*). The record is of what was answered, not
of what ran: a module used without asking would be missing from its load, not named.

**The seam.** `?budget=N` (lab, `lab/viewer/levers.js`) reaches the `Controller` through `client/viewer/viewer.js`,
`client/view/view.js` and `client/view/view-worker.js` as `lab.budget`; without the parameter it is `undefined` and
the controller's default holds, so the product is unchanged.

## 2 · What the harness adds (`313ad1b55` and after)

* `round_plan.mjs --cells 3,M`: the loads of the cells named. Every dev server runs with `--revalidate`.
* **Cell 3:** each load `budget=` its series' frames, so the store holds the whole series as on 2026-11-22: under the
  256 MiB default `dbts_b1-q8-g8` would hold a window (15 frames, `view-target.md` §6, *theory*), its fill would fail
  `fillFailure` and a step past the window would be a miss, not the held frame 11-22 measured. Its worker loads carry
  the start's fix, `opts={"pageDials":true,"viewWorkerFirst":true,"glAfterDial":true,"shortRuns":true}`.
* **Cell M:** eight loads of `dbts_b1-q8-g8` on one renderer: worker at the default window *w*, worker at 2*w*, page at
  2*w*, page at *w*, twice (worker first, as loads 26 and 27 of 2026-11-22). Each load fills to what it holds and
  steps within it (steps = min(20, ⌊(held − 1)/2⌋)). Its loads after the first carry `sameRenderer`, so `round.py`'s
  `--fresh-chrome` relaunches Chrome only before the first. `round.py`'s per-load resource snapshot reads the memory.
* **Every load** records `memory`: `budget`, `window` (the frames the load expects the store to hold: `?budget`, else
  `memoryWindow`), `received` (the frames the fill delivered), `deviceMemory`, `maxTextureSize`; and `firstPicture`,
  ~~`ms` from the navigation's start~~ at the first quality label, read from the load's first record (the reading
  11-22 had to derive). *Corrected 2026-12-03* (ROUND2-HARNESS-FIX): the navigation's start takes in `round.py`'s
  held `/next` after a relaunch (10.5 s on the phone); `ms` is gone and `round_read.py` times it as round 1 did. A fill that receives
  more than `window` fails (`round.mjs` `fillFailure`, as one short of it does), so a view that dropped its budget is
  not recorded as honoured (§Review m1; `c1a88f1dc`).

## 3 · Before the press (the laptop; any state)

[`SATURDAY.md`](SATURDAY.md) §0 (preflight: the servers built at the run commit, `demo-series`, the certificate, `adb
reverse`) holds, on this branch instead of `claude/phone-run`. Then:

```bash
git fetch origin && git checkout claude/phone-run-2 && git pull --ff-only && git status --short   # clean
LAPTOP_IP=$(ip -4 route get 192.0.2.1 | sed -n 's/.* src \([0-9.]*\).*/\1/p'); test -n "$LAPTOP_IP"
node lab/devices/round_plan.mjs demo-series target/round2 --dial "$LAPTOP_IP" --cells 3,M
adb forward tcp:9222 localabstract:chrome_devtools_remote
node lab/devices/devtools.mjs . --port 9222 > target/round2/devtools.jsonl &
python3 lab/devices/round.py target/round2/plan.json target/round2/out --bind 127.0.0.1 --host http://127.0.0.1:8780 \
  --fresh-chrome --beacon target/round2/beacon.jsonl &
until curl -sf http://127.0.0.1:8780/ >/dev/null; do sleep 1; done
adb shell am force-stop com.android.chrome      # load 0 starts in a fresh renderer too
adb shell am start -a android.intent.action.VIEW -d http://127.0.0.1:8780/ \
  -e com.android.browser.application_id wtpacs.round com.android.chrome
wait %2                                         # round.py, until "round done"
```

The phone: **Start**, once. A stop mid-round restarts as `SATURDAY.md` §3 says (the rest plan from `K`, its beacon
apart). Raw rows go under `docs/phone-rows/raw/<date>/` through `raw_rows.py`, as `SATURDAY.md` §Where rows go.

## 4 · The dry run in the cloud (`round_headless.sh --round2`)

The same plan shape on the synthetic 10-bit pair (64 × 48, 20 frames), two pairs of cell 3 and cell M, at the round's
10 s cine and the most steps 20 frames allow (9), with `--fresh-chrome` against a fake `adb`, headless Chromium. Its
claims: every load ok; a relaunch after each load but before a `sameRenderer` one; each load's `memory` record; its
steps and cine idle and busy; every last batch posted (BEACON-LOSS-REVIEW's open (3)); one `firstPicture`; the start's
fix on cell 3's worker loads only. Its result is in §6.

BEACON-LOSS-REVIEW's open items, read against this branch: (1) a timed-out post sent again by the fallback is a
duplicate field for field, so the read keeps one record per (`load`, `kind`, `at`); (2) the fallback sends the drain
record with its count first, then 16 KiB beacons newest first until one is refused, so a refused one is recorded by the
count; (3) `round_headless.mjs` and `--round2` assert every load's drain has path `post`.

**Read rule added:** before any number, drop duplicate records by (`load`, `kind`, `at`) (BEACON-LOSS-REVIEW m2).

**The adb lead (not established).** PHONE-ROUND-3D logged "timeout expired while flushing socket" once per relaunch and
lost `adb` once after step 15. Recorded here; the round's notes keep `adb`'s output per relaunch, and a drop restarts
from `K` as above.

## 5 · Cells a page asks for that this round does not carry

Each needs a build first; none is improvised on the evening.

| ask | page | why not here | what it needs |
| --- | --- | --- | --- |
| M17, lossy against lossless HTJ2K in memory | `phone-decode-route` item 7 | no lossy HTJ2K series in `demo-series`; cell 1's bench has no lossy arm | the 16 `dbts_b1` frames at Δ 16 (`ojph_compress`), a bench arm, interleaved |
| M5 at a volume's size, the 4:2:0 form | `phone-decode-route` item 7 | `hw-units.json` holds 16² and 256² units only; `make_hw_units.py` at 2048² stops in `ingest.decode` (`av1 decode failed (-2)`, *measured* here) | a unit at the frame's size from a real `dbts_b1` frame, or the decode's size limit raised |
| P1 and P2, D against D+T3 | `exact-frame-layout` item 3 | no Lossless-request arm with strips in the runner | the arms of `lab/htj2k-tiles/improve/stage3/` behind the round page |
| the cache's P2 and P1 | `cache` | no cache arms in the runner, and CACHE-DESIGN-1124 has chosen no store (no output on any branch at 13:20) | its choice, then its arms |
| a cause for the exact frame's 216.5 ms | `phone-decode-route` §8.1 ("no cell asks it") | no cell of this round times the exact frame's parts (fetch, decode, check, paint) | a split of the exact frame's time on the phone, a lab stamp per part (added 2026-11-25, §Review n1) |

## 6 · Results of the preparation

All in one 4-core cloud container, headless Chromium, no GPU, no phone; fixtures: the synthetic 10-bit pair (64 × 48,
20 frames) and unit tests on synthetic metadata.

* **The gate** at `f2de84d70`: `scripts/gate.sh`, full, **GATE OK in 1027 s**. Skipped, as it names them: the pair's
  invariants (no writer), the native painter and window (no lavapipe, Xvfb), the viewer's cross-codec arm and Firefox
  (no DICOM bundles, no GL display), the web host's check (no nginx). `round_headless.sh` (the default claims) ran
  inside it and passed.
* **The dry run**, `round_headless.sh --round2` at the tip: **every claim holds**, 12 loads (4 of cell 3, 8 of cell M)
  in about 7 min 40 s; relaunches after loads 0–3 and none inside cell M. Two mutants killed (round.py relaunching
  before a `sameRenderer` load; no `firstPicture` record).
* **Unit tests:** `round.test.mjs` 8/8 (round 2's shape; five mutants killed: no start's fix, no cell-3 budget, cell M's
  renderer flag shifted, its budgets swapped, `--cells` ignored); `round_test.py` 23 OK (the `sameRenderer` skip; its
  mutant killed); `levers.test.mjs` ok (`?budget`; two mutants killed); `beacon.test.mjs` 11/11; `controller.test.mjs`
  52/52 and `dev-server.test.py` 16 OK after the first merge.
* **Not tried:** a phone, `adb` itself, Chrome's VIEW intent, DevTools over `adb forward`; the window's size on
  `dbts_b1-q8-g8` (15 frames, *theory*) is not exercised by the synthetic pair, whose 20 frames all fit.

## Middle-band phone (cell 1, through a real-device cloud; the owner's account)

`phone-decode-route` item 8: cell 1 on one middle-band phone (two fast cores), so the class table's middle row stops
being only *derived*. The owner opens the account; nothing here signs up for anything.

* **What runs:** cell 1's bench as [`next-round.md`](next-round.md) §4 defines it (HTJ2K and the view, 1–4 decoders,
  50 frames held in memory, each timed in its decoder worker), and the arm `route-policy.md` §6 adds (the view at three
  decoders with HTJ2K at one and two decoding together). Order and repetitions as cell 1's: three repetitions, Williams
  order, the drift arms last.
* **How it reaches the phone:** a device cloud cannot dial the laptop, so the bench runs from static HTTPS: the page,
  its modules and WASM, and the coded frames of `dbts_b1` and `dbts_b1-q8-g8` fetched whole before the clock starts
  (public fixtures, no patient data). **Built** 2026-12-04 (`lab/devices/README.md` §Cell 1 from static HTTPS): the
  frames by `fetch`, as SBND, decoded as the round's bench decodes them; tested in headless Chromium only, its review
  owed before this runs.
* **What is recorded:** the device's model class (not its serial), Chrome's version, the OS version (it picks the
  platform's decoders), `hardwareConcurrency`, `deviceMemory`, each frame's decode time, the thermal state where the cloud offers it; nothing else leaves the device.
* **Read by** cell 1's rules against DEVICE-THEORY's middle-band prediction (`device-model.md` §4), held or missed.

## Review (PHONE-ROUND-2-PREP-REVIEW, 2026-11-25)

By a session that wrote none of this file or its harness (`by:` in its status file), 00:08–00:45 UTC. Read: this file at
`21c8102b0`; `git diff 9180c0542 21c8102b0` (the harness and the `?budget` seam); the merge `c914c7a76` against
`origin/claude/unified` `b059388b6`; `claude/reviews-2026-11-28`'s pages `view-target`, `phone-decode-route`,
`exact-frame-layout`, `cache`, `non-cine-series` and `README.md`; PR 446's status file (WINDOW-WHOLE-GROUPS). Run, in one
4-core cloud container, headless Chromium, no GPU, no phone, on the synthetic 10-bit pair (64 × 48, 20 frames, Q 8 G 8):
`round.test.mjs` 8/8, `round_test.py` OK, `levers.test.mjs` ok; `round_headless.sh --round2` (**every claim holds**, 12
loads, 6 min 14 s); a variant of it with cell M's window under the series and four mutants (below). The variant's two
scripts are on `claude/work-ledger:docs/queue/PHONE-ROUND-2-PREP-REVIEW/`. The gate not re-run (§6's run cited).

**What holds.** The round's code is `claude/unified`'s tip: unified has not moved since `b059388b6`, and the merge's
`client/view/controller.js` differs from it only by PR 378's one re-ask of a lost exact ask and the frame's `about(info)`
(r2-m1 of the queue's §Re-review 2: unified's side of PRs 434, 435 and 437 kept). PR 436 open, `claude/phone-run`
untouched. BEACON-LOSS-REVIEW's open (2) matches `beacon.js` `drain()` (the drain record with its count, then 16 KiB
chunks newest first until one is refused); (3) is asserted and held in the re-run. Each cell traced to the page that asks
it:

| what the round records | asked by | carried |
| --- | --- | --- |
| cell 3, one condition, the start's fix, `firstPicture` | `view-target` §2 item 4, §6 *The first picture on the phone* | yes |
| cell M, memory after worker loads | `view-target` §2 (P5's condition), §6 *The phone's memory* | yes |
| cell M, the window at *w* and 2*w*; `deviceMemory` | amendment 28's VIEW-MEMORY-BOUND ("the per-device-class size a measurement of phase 2"); no page item | yes |
| `maxTextureSize` | `non-cine-series` item 4 and §4 ("the phone's `MAX_TEXTURE_SIZE`"); `decisions/README.md` *the phone's cells* | yes |
| M17, M5 at a volume's size | `phone-decode-route` item 7 | no, §5 |
| P1, P2 | `exact-frame-layout` item 3 | no, §5 |
| the cache's P2, P1 | `cache` | no, §5 |
| cell 1 on a middle-band phone | `phone-decode-route` item 8 | §Middle-band phone; needs a static bench build |
| a cause for the exact frame's 216.5 ms | `phone-decode-route` §8.1 ("no cell asks it") | no, and not in §5 (n1) |

**The window under the series (measured, the variant).** Cell M's loads at budgets 6 and 12 of the pair's 20 frames
(window under 2*G* = 16, the regime PR 446 found defective): every load ok; each fills exactly its window, worker and page
(`worker 6:6, worker 12:12, page 12:12, page 6:6`, twice); steps, cine, drain and `firstPicture` as in the re-run.

**Mutants.** M1 `round.py` relaunching before a `sameRenderer` load: `round_test.py` fails. M2 cell 3's `budget`
dropped: `round.test.mjs` fails. M3 cell M's steps off by one: `round.test.mjs` fails. M4 the page view's
`budget: lab.budget` dropped in `client/viewer/viewer.js`: **every unit test passes, and the re-run's claims would**; the
variant fails it only through its own count (`page 12:20, page 6:20`), while the round's `memory` record still says 12 and
6 and every load is ok (m1).

**Blocker.**

* **B1. Cell M at *w* runs the window PR 446 found defective, and this file does not say so.** WINDOW-WHOLE-GROUPS
  (`claude/window-whole-groups` `e8a52cfe4`, draft PR 446 into `claude/unified`, its status file): "on the tip b059388b6,
  the real downloader behind a stand-in transport (…50 frames, G = 8, W = 15) put 268 frames on the wire for one forward
  pass and 280 for one back"; "a sawtooth 24|23 refetched groups 2 and 3 on every turn". That is cell M's worker and page
  at *w* on `dbts_b1-q8-g8` (15 frames, G = 8, §2). PR 446 changes the window to whole groups ("dbts_b1 16 frames, 260
  MiB against 256"), so cell M's *w* arms measure a window and a memory the product may not keep, and their steps put
  re-fetched groups on the phone's link. Fix: §1's *What landed* names PR 446 as not landed (WINDOW-WHOLE-GROUPS-MEASURE
  and a sync row still owed), and §1 or §2 says what the round does about it: re-merge `origin/claude/unified` (`--no-ff`)
  and re-run `--round2` if a sync row has merged PR 446 before the round, else run as written with cell M's *w* arms
  labelled "before PR 446" in the read and what they cannot answer (the shipped window's memory) said.

**Minor.**

* **m1. The `memory` record's `window` is the URL's, not the store's.** `round-page.js` computes `held` from `?budget`
  or `memoryWindow(meta)`, never from the `Controller`, and `fillFailure` fails only a fill *under* it; so a seam that
  drops the budget is recorded as honoured (M4 above, measured). On the phone a dropped seam shows only where the default
  is smaller (cell M's 2*w* page arm fails its fill), and a cell-3 page load would hold 15 frames while recording 50.
  Fix: record what the store holds (the `Controller`'s window, or the fill's `received` against it), or a check that
  `received` equals `window`, its mutant M4.
* **m2. §0's length.** 72 min for cell 3 (3D) plus 8 loads of about 70 s is about 1 h 21 min, not "about 1 h 15 min".

**Nit.** n1: §5 lists the asks not carried but not the exact frame's 216.5 ms, which `phone-decode-route` §8.1 says no
cell asks; one row there would keep the two in step.

**Verdict.** One blocker (B1): PHONE-ROUND-2-PREP-FIX and its review appended to the queue; PHONE-ROUND-2 waits on the
re-review. Fixtures and limits: the synthetic pair only (no DBT volume, no ultrasound clip opened); the window's size on
`dbts_b1-q8-g8` not exercised (15 frames, *theory*); a fake `adb`, headless Chromium in one container, no phone, no radio.

## Fix (PHONE-ROUND-2-PREP-FIX, 2026-11-25)

By a session that wrote none of this file, its harness or its review (`by:` in its status file), 01:06–01:40 UTC.

* **B1: fixed.** §1's *What landed* names PR 446 (WINDOW-WHOLE-GROUPS) as not landed, open and unmerged at 01:30, with
  WINDOW-WHOLE-GROUPS-MEASURE and a sync row owed; §1 *PR 446 and cell M* says what the round does: re-merge
  `origin/claude/unified` `--no-ff`, take `held` from the store's rule (PR 446's max(*W*, 2*G*)), re-run `--round2`
  and the gate if a sync row has merged it before the round; else run as written with cell M's *w* (and 2*w*) arms
  labelled "before PR 446" and what they cannot answer said.
* **m1: fixed** (`c1a88f1dc`, lab only): `round.mjs` `fillFailure` fails a fill that receives more than the window
  (`received N, past the window of W`), as it failed one short of it; the round page's `memory` record carries
  `received`. A test first: `round.test.mjs` "a fill past the window fails" failed on `5a4532dcf`'s
  `round.mjs` (8/9) and passes with the change (9/9). Mutant M4 (the page view's `budget: lab.budget` dropped in
  `client/viewer/viewer.js`), run through §Review's variant (cell M at budgets 6 and 12 of 20): **killed by the round's
  own verdicts**: "cell M: 4 of 8 loads ok; 6 page 12: received 20, past the window of 12; 7 page 6: received 20, past
  the window of 6; …" (*measured*). Without the mutant the variant holds every claim (worker and page 6:6, 12:12).
  The record still states the window the load expects, not one read from the `Controller`: reading it there would
  touch the product's view interface, and the check makes any disagreement fail the load instead.
* **m2: fixed.** §0: about 1 h 21 min (72 min + 8 × 70 s).
* **n1: fixed.** §5 has a row for the exact frame's 216.5 ms (`phone-decode-route` §8.1).
* **Runs**, one 4-core cloud container, headless Chromium, no GPU, fake `adb`, no phone, the synthetic 10-bit pair
  (64 × 48, 20 frames, Q 8 G 8): `round_headless.sh --round2` at `6b6d1dbe5`, **every claim holds**, 12 loads, 6 min
  12 s; the variant clean, every claim holds, 6 min 3 s; the variant with M4, 3 claims fail (above).
  `scripts/check_links.py` 0 unresolved; `scripts/comment_budget.sh` ok. The gate not re-run (lab only; §6's run cited).
  Logs: `claude/work-ledger:docs/queue/PHONE-ROUND-2-PREP-FIX/`.
* **Limits**: the window on `dbts_b1-q8-g8` still not exercised (15 frames, *theory*); no DBT volume or ultrasound clip
  opened; PR 446's effect on the round is argued from its body, not run here.

## Re-review (PHONE-ROUND-2-PREP-FIX-REVIEW, 2026-11-25)

By a session that wrote none of this file, its harness, its review or its fix (`by:` in its status file), 01:54–02:20
UTC. Read: the fix's commits `c1a88f1dc`, `6b6d1dbe5`, `77bfaf590`, `70b4fc7ab` (`git diff 5a4532dcf 70b4fc7ab`: this
file, `docs/lines/devices.md`, `lab/devices/round.mjs`, `round-page.js`, `round.test.mjs`, every hunk under B1, m1, m2 or
n1); PR 446's branch `claude/window-whole-groups` `e8a52cfe4` (`client/view/controller.js`, `store.js`). Run, in one
4-core cloud container, headless Chromium, no GPU, fake `adb`, no phone, on the synthetic 10-bit pair (64 × 48, 20
frames, Q 8 G 8): `round.test.mjs` 9/9 and with the fix's new line removed 8/9; PR 446's `wantFrom` imported for
`dbts_b1`'s metadata (50 × 2560×3328, 10 bits; no pixels read); §Review's variant on a scratch tree, this branch at
`70b4fc7ab` merged `--no-ff` with `e8a52cfe4` (no conflict; local, not pushed), with the round page's `held` taken by
§1's rule. Logs and the scratch diff: `claude/work-ledger:docs/queue/PHONE-ROUND-2-PREP-FIX-REVIEW/`. The gate not run
(lab and docs only; §6's run cited).

* **B1: open in part (R-B1, blocker).** §1 names PR 446 as not landed and says what the round does either way, as
  §Review asked. But the rule §1 gives for the merged case, "take the round page's `held` from the same rule as the
  store (PR 446 raises the store's budget to max(*W*, 2*G*) …)", is the store's **budget**, not what the fill asks.
  PR 446's `want()` asks `wantFrom(…, window, g)`, whole groups: *G* · max(2, ⌊*W*/*G*⌋) frames, fewer near the
  series' end (`nearestGroups`). On `dbts_b1-q8-g8` (*W* = 15, *G* = 8; *derived*, PR 446's code run on the metadata):
  the *w* arms fill 16, which max(15, 16) matches; the 2*w* arms (budget 30) fill **24**, against a `held` of 30. Every
  2*w* load, worker and page, would fail `fillFailure` "received 24 of 30": 4 of cell M's 8 loads. *Measured* on the
  scratch tree, the variant at budgets 6 and 19 of 20 frames (19: max(19, 16) = 19, whole groups 16): "cell M: 4 of 8
  loads ok; 5 worker 19: received 16 of 19; 6 page 19: received 16 of 19; 9 worker 19: …; 10 page 19: …", the
  budget-6 loads ok (16 of 16). And the check §1 names for that case, `round_headless.sh --round2`, cannot see it: its
  pair's 20 frames all fit the window (§6, "whose 20 frames all fit"), so no grouped window is exercised. Fix: in the
  merged case `held` is what the want asks (PR 446's `wantFrom(current, n, true, ascending, budget, g).length`, or its
  formula with the series' end), not max(*W*, 2*G*); and the merged case's dry run includes §Review's variant with a
  cell M budget at or over 2*G* that is not a multiple of *G* (19 of 20 does), every load ok, named in §1. Or argue
  the 2*w* arms out of the merged case.
* **m1: closed.** `received` is `ledger.frames.length`, and the ledger is the `Controller`'s store (`ledger()` walks
  `this.store.keys()`), so the record now carries what the store holds; a fill over the window fails. The test fails
  without the new line (8/9), mutated here. The variant's mutant M4 kill is the fix's, read from its log.
* **m2: closed.** §0: 72 min + 8 × 70 s ≈ 1 h 21 min. **n1: closed.** §5's row for the exact frame's 216.5 ms.
* **r-n1 (nit).** §Review's variant asserts "each load records its window … budget" as `window == budget`; under a
  grouped window that claim fails by construction (the scratch run's fourth FAIL), so a merged-case variant compares
  `window` with `received` instead.

**Verdict.** One blocker open (R-B1), round two: PHONE-ROUND-2-PREP-FIX-2 and -FIX-2-REVIEW appended to the queue;
PHONE-ROUND-2 waits on the second re-review. It binds only if a sync row merges PR 446 before the round, which the
queue makes likely (WINDOW-WHOLE-GROUPS-MEASURE from 11-25 06:00, UNIFIED-SYNC-1125 by 23:00). Fixtures and limits:
the synthetic pair only; `dbts_b1-q8-g8`'s fill sizes derived from PR 446's code, not loaded; PR 446 merged on a
scratch tree only; a fake `adb`, headless Chromium in one container, no phone, no radio.

## Fix 2 (PHONE-ROUND-2-PREP-FIX-2, 2026-11-25)

By a session that wrote none of this file, its harness, its review, its fix or its re-review (`by:` in its status
file), from 02:30 UTC. Docs only: the rule is not built into `round-page.js` now, since `wantFrom`'s grouped form exists
only on PR 446's branch and the merged case is the only one that needs it.

* **R-B1: fixed.** §1's merged case takes `held` from what PR 446's want asks, `wantFrom(0, n, true, true, asked,
  g).length`, whole groups (*G* · max(2, ⌊*W*/*G*⌋), fewer near the series' end), not the store's max(*W*, 2*G*);
  `dbts_b1-q8-g8`'s *w* and 2*w* fills stated, 16 and 24 (*derived*: `wantFrom` at `e8a52cfe4` on `dbts_b1`'s metadata;
  from frame 49 they would be 10 and 18, which no cell M load starts at). The merged case's dry run names §Review's
  variant at budgets 6 and 19 of 20 frames, every load ok; its `held` there is 16 at both (*derived*), which the
  re-review's scratch tree received at both (*measured*). The 2*w* arms are kept: they are the bound's second size
  that VIEW-MEMORY-BOUND asks for.
* **r-n1: fixed.** The merged case's variant compares `window` with `received`, not with the budget (§1).
* **Limits**: nothing run in a browser by this row; the rule's fills are PR 446's code run on metadata, and "every
  load ok" under it is owed by whoever runs the merged case. Fixtures: `dbts_b1`'s metadata (50 × 2560 × 3328, 10
  bits, G = 8; no pixels read) and the synthetic 10-bit pair's (20 frames, G = 8).

## Re-review 2 (PHONE-ROUND-2-PREP-FIX-2-REVIEW, 2026-11-25)

By a session that wrote none of this file, its harness, its review, its fix, its re-review or its fix 2 (`by:` in its
status file), 02:48–03:05 UTC; taken 18 minutes after the fix's last push (step 4 asks 20), nothing moved on this
branch since. Read: fix 2's commit `add845288` (`git diff 73a6105d8 add845288`: this file and `docs/lines/devices.md`
only, every hunk under R-B1 or r-n1); PR 446's `wantFrom` and `nearestGroups` at `e8a52cfe4`; `round_plan.mjs`'s
`memoryCell` and `round-page.js`'s `viewSequence` on this branch. Run, in one 4-core cloud container, headless
Chromium, no GPU, fake `adb`, no phone: a scratch tree, this branch at `add845288` merged `--no-ff` with `e8a52cfe4`
(no conflict; local, not pushed), `round-page.js`'s `held` set by §1's rule as written, and §Review's variant at cell M
budgets 6 and 19 of the synthetic pair's 20 frames, its checks comparing `window` with `received` (r-n1). Logs, the
scratch diff and the script: `claude/work-ledger:docs/queue/PHONE-ROUND-2-PREP-FIX-2-REVIEW/`. Gate not run (docs).

* **R-B1: open in part (blocker).** The fill half is closed: with `held` from PR 446's want, every cell M load records
  `window` = `received` and fills to it ("each cell M load fills to its window: worker 6:16, worker 19:16, page 19:16,
  page 6:16, …", *measured*), the re-review's "received 16 of 19" gone. But the same loads still fail, one check later:
  "cell M: 4 of 8 loads ok; 5 worker 19: 16 frames: cell 3's 9 steps idle and busy need 19; 6 page 19: …; 9 worker 19:
  …; 10 page 19: …" (*measured*). A load's steps come from `round_plan.mjs`'s `memoryCell`, `Math.floor((min(n, budget)
  - 1) / 2)`, the budget, while `viewSequence` needs 2·steps + 1 of the frames held. On `dbts_b1-q8-g8` (*derived*, the
  plan's own `memoryCell` and PR 446's `wantFrom` on its metadata): the *w* arms take 7 steps, need 15, hold 16, ok;
  the 2*w* arms take 14 steps, need 29, hold 24, so **every 2*w* load fails, 4 of cell M's 8**, the outcome R-B1 was
  to prevent. §1's "every load ok in both" cannot hold as §1 is written. Fix: in the merged case cell M's steps come
  from the same held frames, `Math.floor((held - 1) / 2)` with `held` as §1 now gives it (`memoryCell` given the group,
  or the round page clamping), 11 steps on the 2*w* arms; or the 2*w* arms argued out. The **else** case (PR 446 not
  merged) is unaffected: there `held` = 30 and 29 frames fit.
* **r-n1: closed.** §1's variant compares `window` with `received`; so does this run, and that check passes.
* **r2-n1 (nit).** §1's and §Fix 2's "whole groups, *G* · max(2, ⌊*W*/*G*⌋)" holds only for *W* < *n*: at *W* ≥ *n*
  `wantFrom` takes the whole series (the pair at budget 20: 20, not 16; fix 2's own `held.txt`). The rule §1 builds,
  `wantFrom(…).length`, is right; the formula beside it needs "for a window under the series".

**Verdict.** One blocker still open after two rounds (R-B1's step half): the row is `blocked` for the owner, and
PHONE-ROUND-2 with it in the merged case. It binds only if a sync row merges PR 446 before the round; a one-line change
(cell M's steps from the held frames) and the variant's re-run close it. Fixtures and limits: the synthetic 10-bit
pair only (64 × 48, 20 frames, Q 8 G 8), loaded; `dbts_b1-q8-g8`'s steps and fills derived from the plan's and PR 446's
code on its metadata, not loaded; PR 446 merged on a scratch tree only; the decoders' WASM not rebuilt (Docker Hub
answered 429), the committed builds served; a fake `adb`, headless Chromium in one container, no phone, no radio.

## Review 3 (PHONE-ROUND-2-READY-REVIEW, 2026-11-30)

By a session that wrote none of PHONE-ROUND-2-READY (`by:` `c6f30dc5`; that row's is `RymxwMDY`), from 20:05 UTC
(`date -u` in the container). It first wrote cell S (§Cell S, `57f59e27`), so cell S is not reviewed here: its review
is the owner's read. Read: this file's §Round 2 on 2026-12-01; `git diff 1fdb51eb 1718fdf9 -- client server scripts`
(the round's code beyond the release); `round_plan.mjs`, `round.mjs`, `round-page.js`, `round-view.js`,
`round_read.py`, `round_size.py`, `desktop_adb.sh`, `raw_rows.py`, `round.py`'s plan, relaunch and budget paths. Run in
one 4-core cloud container, headless Chromium, no GPU, a fake `adb`, no phone, no radio: the unit tests; round 1's
read and sizes again from `raw/2026-11-22-cell3d/round3d`; `round_headless.sh --round2` (with cell S) and
`--desktop`; the owner's step 0 on a fresh clone; step 1 and the plans of steps 3 and 5 on the real `demo-series` (§Review 3's
runs, below); the gate.

**Runs** (logs: `claude/work-ledger:docs/queue/PHONE-ROUND-2-READY-REVIEW/`).

* `round_headless.sh --round2` at `ab8f4964` (cell S at one round): **every claim holds**, 17 loads; cell M fills each
  load to its window (16 at budgets 6 and 19 of 20), the relaunches fall before each load not on the same renderer,
  each cell S load of `coded` and `decoded` writes all 20 frames, `none` none, and the read prints cell S's lines
  (*measured*; the pair's 64 × 48 frames make its rates meaningless).
* `round_headless.sh --desktop`: at `ab8f4964` one claim failed, cell S's own, which ran where no cell S does (this
  row's slip, fixed at `ed09c918`); then **every claim holds**, 4 loads, each relaunch finding the new Chrome.
* Unit tests at `ed09c918`: `round.test.mjs` 12/12 (cell S's test killed four mutants: decoded at one byte a sample,
  one arm order every round, cell S before M, a coded frame the whole file); `round_read_test.py` 7 OK (cell S's
  read killed four: a load not ok kept, the backlog without the fill's end, the rate from time zero, the fill against
  a constant); `round_test.py` 24 OK; `beacon.test.mjs`, `plan.test.mjs` pass. Cell S's tests were written with its
  code, then mutated, not before it.
* Every `bash` block of §The owner's commands passes `bash -n`.
* Steps 1 and 3/5's plans on the real series: `scripts/demo-series.sh` built `demo-series` here (the volumes fetched
  from their public bucket; dbts_b1-q8-g8 in 49 s, 23 208 296 B); `gen_dev_cert.sh --if-needed` and step 1's `ls` pass;
  `round_plan.mjs … --cells 3,W,M,S` prints **122 loads** (3: 64, W: 32, M: 8, S: 18; cell S's frames 464 166 B coded,
  17 039 360 B decoded; budgets S 900 s) and `--cells D` **64** (*measured*). Step 2's `ip` is absent in the
  container, so `--dial` was given by hand; `adb`, the firewall and everything after are the phone's.
* The gate, full, at `360b5d32`: **every step passes but the decoders' rebuild**, which needs a Docker daemon this
  container lacks ("failed to connect to the docker API"); the two absence checks after it not reached. Skipped, as
  it names them: the viewer's cross-codec arm and Firefox, the stacks end to end, the native painter and window, the
  web host's nginx check. Its device steps (`round_headless.sh`, `round.test.mjs` 12/12, `round_read_test.py`) pass.

**The queue's seven questions.** 1 (which view, phone and desktop, idle and busy): cells 3 and D, 32 pairs each.
2 (the view's own thread per frame): **in part**: every load times each paint and its upload's issue on the thread
that paints, and the view thread's long gaps, per phase; the GPU's own time is not measured (`timerQuery` recorded,
never read), so "texture upload on the GPU" is the call's cost on the thread, not the GPU's. Enough for item 7, which
reads only the thread. 3 (drags during a fill): cell W, 16 pairs. 4 (memory after worker loads): cell M. 5 (the first
picture with the start's fix): every load's `firstPicture`; the worker loads of 3, D and W carry the fix (a dry-run
claim). 6: cell S, added by this row. 7 (the third shape): §The decision rule's last paragraph, printed by
`round_read.py`.

**Verified, no finding.**

* *The merge.* `claude/eval-release` is still at `1fdb51eb`, an ancestor of the branch. Beyond it the round runs what
  §What the merge changed lists: PR 378's re-ask (`controller.js`, `consumer.js`, `downloader.js`), `budget` passed
  through `viewer.js`, `view.js` and `view-worker.js`, `head.js`'s lab names, `watchWrites?.()`; and, unlisted but lab
  only, the ledger's `about(info)` fields and `gate.sh`'s device-round steps.
* *R-B1.* `heldFrames` is the fill's own want (`wantFrom(0, n, true, true, budget, g)`), cell M's steps and the page's
  expected fill both come from it; on `dbts_b1-q8-g8` *w* = 15 holds 16 (7 steps) and 30 holds 24 (11 steps), and
  the dry run's cell M fills every load to its window (below).
* *The rule cannot be read two ways.* `round_read.py` is the text: the four classes of an interval are disjoint, the
  device clauses test page first, the table covers every pair (desktop *not decided* read as *tie*). Round 1 read
  under it again: busy cine *worker better* ([−11, −5] frames), every other measure *tie*, phone *worker*
  (*measured*, reproduced). The sizes again: at 32 pairs the deciding measures settle in 100 % of 20 000 draws, the
  guards and the exact frame in 96–97 % (*derived*, reproduced). Coverage at *k* = 10 of 32 is 98.0 %, at 4 of 16
  97.9 %.
* *Cell D.* `desktop_adb.sh` answers exactly the calls `round.py` makes (`am start`, `am force-stop`, `pidof`, the
  resource script); a fresh profile per load, killed by its own `--user-data-dir`, so a Chrome the owner has open is
  never touched.
* *Step 0* on a fresh clone: clone, checkout, `pull --ff-only`, `RUN_CODE` printed, `NODE` defined (*measured*).

**Findings.**

* **B1 (blocker). The laptop suspends during step 3.** GNOME's default is to suspend after 900 s without input on
  mains (`org.gnome.settings-daemon.plugins.power` `sleep-inactive-ac-type` `'suspend'`, `sleep-inactive-ac-timeout`
  900: *source*, the schema's defaults). Step 3 is 85 minutes "nothing touched", and nothing in steps 0–3 keeps the
  laptop up (step 5's `idle-delay` keeps the screen on, not the machine). Unless the owner changed that setting, the
  round stops about 15 minutes in and at each restart's 15 minutes, which §If it stops recovers but the owner, away
  from it, does not see. Fix: in step 2, `systemd-inhibit --what=sleep:idle:handle-lid-switch --who=round2
  --why="phone round 2" sleep 5h & INHIBIT=$!`, and `kill $INHIBIT` after step 6; the lid open. Not run here (no
  GNOME, no logind session in the cloud).
* **m1. Cell D's GPU is not checked before its 55 minutes.** If the laptop's Chrome paints in software (a GPU on
  Chrome's block list), cell D measures a software desktop and nothing says so until the read. Fix: after cell D's
  first load, `grep -m1 '"renderer"' target/round2d/beacon.jsonl` shows `"gpu"`; else stop and look at
  `chrome://gpu`.
* **m2. Pushes to the branch during the round.** Step 4's `git pull --rebase` brings whatever reached
  `claude/phone-run-2` since step 0, code included, so cell D could run other code than the phone's cells (the plan
  records its commit, so this is visible, not silent). Ask that nothing but the owner's rows is pushed to the branch
  until step 6, or compare `RUN_CODE` before step 5.
* **m3. The rule, edges the owner's yes should cover.** (i) Cine drops are integers, so with an SDM of 1 frame a cine
  measure is a *tie* only when its interval is [0, 0]; an interval touching ±1 is *not decided*, by the SDM's own
  definition. (ii) A guard *not decided* does not stop a worker win: the worker view can be picked with a fill interval
  reaching past 220 ms slower. Both follow from the text; neither is a contradiction.
* **m4. The third shape's trigger is one gap.** Given an idle cost, any single gap of 50 ms in any idle phase of any
  of the 32 worker loads calls for it (`any(t["gaps"] …)`); one collection pause would do. A share (gaps in at least
  half the worker loads' idle phases) would say "contending", which one gap does not. It only calls for a study.
* **m5. Smaller command gaps.** `sudo -n` skips the firewall line without a word when sudo asks a password (harmless
  on Fedora Workstation's default zone, which opens 1025–65535: *source*, recalled, not checked on the laptop); the
  `podman` fallback runs `-i` in a background job (`devtools.mjs … &`), which a terminal can stop on its first read
  (*theory*; only without Node).
* **n1. The previous row's heartbeat** reads 2026-12-01 00:45 UTC for a last commit at 2026-11-30 19:36 UTC; the
  procedure reads `heartbeat` to tell running from stalled, so a time not from `date -u` can hide a stall.

**Verdict.** One blocker, B1, with its fix written above; the fix loop starts (PHONE-ROUND-2-READY-FIX and its
-FIX-REVIEW, appended to the queue, latest 12-01 10:00 UTC), and m1 and m2 are cheap enough to take with it. Everything
else the brief asks holds: the merge, R-B1, cell D, a rule that reads one way, commands that run to the phone. The
owner can apply B1's two lines by hand and run before the loop closes. Fixtures and limits: the synthetic 10-bit pair
(64 × 48, 20 frames, Q 8 G 8) loaded in headless Chromium; `demo-series` built here, its plans made, not loaded;
round 1's raw rows; one 4-core container, no GPU, no phone, no radio, no GNOME.

## Fix 3 (PHONE-ROUND-2-READY-FIX, 2026-12-01)

By a session that wrote neither the round nor Review 3 (`by:` `B2wCLav5`), from 2026-11-30 23:05 UTC. Review 3's B1,
m1 and m2 in §The owner's commands; the owner's tie rule in §The decision rule and in `round_read.py`, which prints
the view (a rule the read contradicts would be read two ways). Nothing else changed: `git diff ff423b77 -- docs lab`.

* **B1.** Review 3's `systemd-inhibit` alone does not keep every GNOME laptop up. GNOME's power plugin arms its
  idle-suspend timer unless gnome-session reports suspend inhibited, then calls logind's `Suspend`
  (`gsd-power-manager.c` `idle_configure`, `is_action_inhibited`, `action_suspend`: *source*); logind up to v256 skips
  a block lock its caller's own user holds, from v257 only a `block-weak` one (`src/login/logind-inhibit.c`
  `manager_is_inhibited` at v256 and v257: *source*). The owner's lock and GNOME's call are one user, so on systemd
  256 or older the laptop would still sleep. Step 2 therefore runs logind's lock inside `gnome-session-inhibit
  --inhibit suspend:idle` where it exists (gnome-session's tool, held while its command runs:
  gnome-session's `gnome-session-inhibit.c`, *source*), detached by `setsid -f` so a closed terminal keeps it; step 1 stops a
  stale one, §If it stops takes it again when `systemd-inhibit --list` no longer shows it, step 6 stops it. Polkit
  allows an active session all three logind locks (`org.freedesktop.login1.policy` `inhibit-block-sleep`,
  `-block-idle`, `-handle-lid-switch`: `allow_active yes`, *source*, the cloud's copy). **The lid stays open**: GNOME
  holds logind's lid-switch lock and handles a closed lid itself unless an external monitor is on
  (`gsd-power-manager.c` `inhibit_lid_switch`, `suspend_on_lid_close`: *source*); with gnome-session's suspend
  inhibited it locks the screen there and does not suspend (corrected by §Re-review 3 n3, *source*), and cell D needs
  the screen.
* **m1.** Step 5 counts the beacon's lines before Start, waits for the first `"renderer"` after them (an earlier
  attempt's rows are not read) and prints it; `"software"` says how to stop, what `chrome://gpu` should show, and to
  run step 5 again with the old directory moved aside.
* **m2.** Step 4 asks that nothing but the rows reach the branch until step 6; step 5's first lines compare the code
  (`git diff … -- . ':!docs'`) of the phone's plan commit with `HEAD` and, where code came, check out the phone's
  commit detached (`round.py` then finds the plan's commit); step 6's first line returns to the branch.
* **The tie rule** (the queue's brief, the owner's answer of 21:00 UTC): §The decision rule's *What a tie picks* and
  *The busy page is synthetic*, and the table's tie-tie row. `round_read.py`: `costs`, `resolved`, `chosen`,
  `memory`; two tests added, one changed; twelve mutants killed (the tie-tie row back to the page, the costs ignored,
  the memory clause on any pair, at 0 MiB, an idle *not decided* taken as a cost, a restart's first snapshot read,
  swap dropped, a load not ok kept, the repetitions merged, the cost inverted, the desktop's *not decided* not read as
  a tie, its costs dropped at the call); two survived first (swap equal on both sides of the test; the call untested),
  so the test changed and the call moved into `chosen`. The memory clause's 256 MiB is this row's *assumption*, for the owner's yes with the
  rule.

**Runs**, in one 4-core cloud container (systemd 255, no system bus, no GNOME, no GPU, no phone; logs:
`claude/work-ledger:docs/queue/PHONE-ROUND-2-READY-FIX/`):

* Every `bash` block of §The owner's commands passes `bash -n`.
* The holder's lines against the container's `systemd-inhibit`: logind does not answer ("Failed to connect to bus"),
  so they start nothing, write that error to `awake.log`, and the check prints nothing (the doc's failure path).
  Against stand-ins for `systemd-inhibit` and `gnome-session-inhibit` (a script each; the shell's mechanics only):
  three runs start one holder, the stop leaves no process, a run after it starts one again.
* m2 in a scratch clone: a docs commit after the plan stays on the branch; a code commit detaches at the plan's
  commit, `RUN_CODE` unchanged; step 6's first line returns to the branch.
* m1 on a beacon holding an earlier attempt's `"software"` row and a `"gpu"` row after the count: prints
  `"renderer":"gpu"`; the dev server writes compact JSON (`separators=(",", ":")`), which the pattern matches.
* `round_read_test.py` 9 OK; round 1 read again: phone *worker*, the view worker for both (unchanged).
* `round_headless.sh --round2` at `a71f79e4` (the read's last change), `ingest/tools.sh`'s coders built here and
  `ingest/requirements.txt` in a scratch environment: **every claim holds**, 17 loads; `round_read.py` reads the rows
  to a verdict ("not decided" at 2 pairs, as it must) and prints cell S's lines.
* The gate, full, at `f5e94226`: **every step passes but the decoders' rebuild**, which needs a Docker daemon this
  container lacks (as at Review 3); the three absence checks after it, run by hand, OK. Skipped, as it names it: the
  nested workers under the Firefox driver (no `FIREFOX_PATH`). Before it here: the README's prerequisites (the WASM
  target, `wasm-pack` 0.15.0, the decoder fetches, the transport WASM built) and `ingest/tools.sh`'s coders.

**Not run**: any line on the laptop; the holder against a running logind or a GNOME session; the GPU check against a
GPU; the code check against a real step 4 pull.

## Re-review 3 (PHONE-ROUND-2-READY-FIX-REVIEW, 2026-12-01)

By a session that wrote none of the round, Review 3 or Fix 3 (`by:` `tRmdwb7B`), from 01:05 UTC. Read: this
file's §Review 3 and §Fix 3; `git diff ff423b77 40709d3a -- docs lab` (`docs/lines/client.md`, this file,
`round_read.py`, `round_read_test.py`: nothing outside the brief); systemd's `logind-inhibit.c` at v256 and v257 and
`logind-dbus.c` at v256, gnome-settings-daemon's `gsd-power-manager.c` and gnome-session's `gnome-session-inhibit.c`
on their main branches (*source*, fetched today). Run in one 4-core cloud container (no system bus, no GNOME, no GPU,
no phone): the steps below; logs `claude/work-ledger:docs/queue/PHONE-ROUND-2-READY-FIX-REVIEW/`.

**Verified, no finding.**

* *B1, closed as Review 3 states it, and more.* Fix 3's two sources hold: logind up to v256 skips a block lock of the
  caller's own user (`if (ignore_uid && i->uid == uid)`), v257 only a `block-weak` one; GNOME's idle-suspend timer is
  set to 0 while gnome-session reports suspend inhibited (`timeout_sleep = 0; if (!is_action_inhibited (…))`); and
  `gnome-session-inhibit` forks its command and holds while it runs. Step 1 stops a stale holder, step 2 takes it,
  §If it stops retakes it, step 6 stops it. Against this container's `systemd-inhibit` the lines start nothing and say
  why ("Failed to connect to bus"), the doc's failure path; against stand-ins, three runs hold one lock and step 6's
  stop leaves none (*measured*).
* *m1, as Review 3 states it*: step 5 prints the first load's `renderer` (the `memory` record, `round-page.js`
  `glFacts`) and says to stop on `"software"` and read `chrome://gpu`.
* *m2*: the ask, and step 5's check; in a scratch clone a docs commit keeps the branch, a code commit detaches at the
  plan's commit, step 6 returns (*measured*).
* *The tie rule's substance* is the owner's answer: a tie picks the view worker unless round 2 shows a worker cost;
  the busy page is named synthetic (100 ms every 250 ms, `BUSY_MS`, `BUSY_EVERY_MS`, checked) with what it stands
  for, *theory*; round 1's numbers match `next-round-results.md` and the evidence page; 256 MiB is `VIEW_MEMORY`.
* Every `bash` block passes `bash -n`; `round_read_test.py` 9 OK; the comment budget holds; every commit is the
  owner's identity, no trailer.

**Findings.**

* **B1 (blocker for the read, not the run). The tie rule's text and `round_read.py` pick different views.** The text
  says "a device's **tie reads as worker** … unless round 2 shows the worker costing more …; then it reads as
  **page**, and the table above is read with it", and "A tie reads one way too: as page with a cost shown, else as
  worker". Read so, a phone tie with no cost and a desktop *page* (a page win, or a tie or *not decided* with a worker
  cost) is the table's worker-page row: **the view worker**, the desktop's loss to the owner. The code keeps the
  phone's tie a tie and reads the tie-page row: **the page view** (`chosen({"verdict": "tie", "costs": []},
  {"verdict": "tie", "costs": ["frame change idle"]})`, *measured*; the fix's own test asserts it). "A desktop *not
  decided* reads as *tie* with the phone deciding" is then false too: the desktop decides. A desktop whose idle frame
  change is *page better* is enough, so the case is not remote. Which reading is the owner's is the owner's;
  recommended: **the code's** (the tie-page row mirrors tie-worker, better on one and worse on none, and a cost the
  desktop shows is "round 2 showing the worker costing more"), so the fix is the text: a device's tie stays a tie in
  the table, whose tie-tie row is now the view worker, and a tie with a worker cost reads as page. Docs only, one
  paragraph; the round's rows do not depend on it, so the round runs now and the fix lands before step 6's read is
  taken as VIEW-DECISION.
* **m1. Cell D's "software" path has no exit.** (a) The renderer wait has no way out if no load reaches its fill's
  end (the `renderer` comes with the `memory` record): it waits forever, silent (*measured*: a beacon without it,
  still waiting). `|| grep -qs '"round ended"' target/round2d/out*/round.jsonl` in the `until` ends it. (b) The remedy
  turns on *Use graphics acceleration* in the owner's Chrome, a setting kept in that profile's own data directory,
  which cell D's fresh `--user-data-dir` profiles never read (*source*, recalled; not checked on the laptop): a fresh
  profile in software is the GPU block list or the driver, and step 5 run again prints `"software"` again, with no
  next step written. The exit: `export CHROME_FLAGS=--ignore-gpu-blocklist` (`desktop_adb.sh` passes it) and step 5
  again; still software, skip cell D and read the phone alone (step 6 without `--desktop`; the table reads it as a
  tie). (c) "Stop it" needs Ctrl-C first: the block's next line waits for the round's end.
* **m2. The GNOME lock's absence is excused.** The check's text lets "no GNOME line" pass ("a gnome-session without
  `--list` prints nothing"); `gnome-session-inhibit` has `--list` (*source*, main; the laptop's version not checked),
  and on GNOME with systemd 256 or older a logind line alone does not keep the laptop up (Fix 3's own source). Say:
  on GNOME, no `phone round 2` line, turn Automatic Suspend off by hand.
* **n1.** Re-running step 5 from its first line after a stop records `idle-delay` as the 0 the first run set, and
  restores 0: the owner's screen-blank setting is lost. **n2.** Step 6's count right after `pkill` can print 1 while
  logind drops the lock (*theory*). **n3.** "GNOME … suspends on a closed lid itself": with gnome-session's suspend
  inhibited, gsd-power locks the screen on a closed lid and does not suspend ("Suspend is inhibited but lid is
  closed, locking the screen", *source*); the lid stays open for cell D's screen anyway. **n4.** A desktop *not
  decided* with a cost prints no "(the tie read as page)", though `chosen` reads it so.

**Verdict.** B1, m1 and m2 of Review 3 are closed as it states them, and nothing outside the brief changed. One
blocker, this review's B1: the tie rule's text and its code disagree in one corner of the table; the fix loop
starts (PHONE-ROUND-2-READY-FIX-2 and its -REVIEW, latest 12-01 12:00 UTC), and it is the owner's to pick the
reading. **The round is ready to run** from step 0: the rows do not depend on the sentence, only the read does.
Fixtures and limits: stand-ins for the holders, a scratch clone, synthetic records; no logind, GNOME, GPU, phone or
laptop here.

## Fix 4 (PHONE-ROUND-2-READY-FIX-2, 2026-12-01)

By a session that wrote none of the round, its reviews or Fix 3 (`by:` `venP4L8T`), from 03:05 UTC, on §Re-review 3.
Docs, and one printed line of `round_read.py`; nothing the round's loads run.

* **B1, the text made to read as the code.** No owner answer had come; the coordinator's reading, which is the code's
  and Re-review 3's recommendation: the owner's "unless round 2 shows the worker costing more than its margin" covers a
  desktop result favouring the page view beyond its SDM. §The decision rule now says: a device's tie with a worker
  cost reads as page; without one it stays a tie, whose tie-tie row is the view worker; a desktop *not decided* reads
  as a tie, its costs counted; so a phone tie beside a desktop *page* picks the page view. That sentence is marked
  *the coordinator's reading of the owner's rule, for the owner's confirmation*. **The owner may still pick the
  other reading** (the phone's tie as worker, the view worker for both and the desktop's loss to the owner): then
  `chosen` changes, tests first. `chosen` is unchanged; text, table and code agree on all 72 pairs (each device
  worker, page, tie or *not decided*, with and without a cost, the desktop also absent: a script, `chosen` against
  the text's reading, *measured*; log `claude/work-ledger:docs/queue/PHONE-ROUND-2-READY-FIX-2/pairs.txt`).
* **m1.** Step 5's renderer wait also ends on `"round ended"`, and "nothing printed" says to read `round.log`
  (*measured*, stand-in files: it ends on the round's end, still waits without it). On `"software"`: Ctrl-C first, then
  `CHROME_FLAGS=--ignore-gpu-blocklist` (`desktop_adb.sh` passes it) and step 5 again; `"software"` again, cell D is
  skipped and step 6 reads the phone alone (its cell D lines left out).
* **m2.** Step 2: on GNOME, no `phone round 2` line, Automatic Suspend off by hand.
* **n1.** Step 5 saves `idle-delay` once to `target/round2/idle-delay` and restores it from there, so a second run
  keeps the owner's value (*measured*, a stand-in `gsettings`: 900 kept through two runs, restored). **n2.** Step 6
  waits 2 s before counting the locks. **n3.** §Fix 3's lid sentence corrected in place. **n4.** `round_read.py`
  marks a desktop *not decided* with a cost as read as page, as `chosen` reads it (test first, three mutants killed).
* Checks: `bash -n` on every block of §The owner's commands; `round_read_test.py` 10 OK; the comment budget;
  `scripts/gate.sh --quick` OK at `37ac2af2` in 601 s, each skip named in its log
  (`claude/work-ledger:docs/queue/PHONE-ROUND-2-READY-FIX-2/gate.txt`: the ingest's build, lavapipe, nginx, Firefox,
  the decoders' rebuild and the absence checks). Not run here: anything on the laptop, a GNOME session, a GPU, a phone.

**Open for the owner**: the reading above (yes, or the other); and 256 MiB as cell M's memory cost (`VIEW_MEMORY`,
one default memory window), yes or another number.

## Re-review 4 (PHONE-ROUND-2-READY-FIX-2-REVIEW, 2026-12-01)

By a session that wrote none of the round, its reviews or fixes (`by:` `4us2Jgt5`), from 05:06 UTC. Read: §Re-review
3, §Fix 4, `git diff 4bcebec4 f9d911d6 -- docs lab` (this file, `round_read.py`, `round_read_test.py`,
`docs/lines/client.md`) and Fix 4's ledger commits (its status file and logs only). Run in one cloud container (no
laptop, GNOME, GPU or phone); logs `claude/work-ledger:docs/queue/PHONE-ROUND-2-READY-FIX-2-REVIEW/`.

**Verified, no finding.**

* *B1 closed: the rule reads one way.* The text encoded afresh, not with Fix 4's script: a tie with a cost reads as
  page, without one it stays a tie; a desktop *not decided* reads as a tie, its costs counted; a missing desktop reads
  as a tie (step 5); then the table. Against `chosen` on every phone-desktop pair, each device worker, page, tie or
  *not decided*, with and without a cost, the desktop also absent: **72 pairs, 0 disagree**; `device` against the
  per-device bullets on every class of the three deciding measures and two guards: 1024 sets, 0 disagree; the printed
  "(the tie read as page)" against `chosen`'s reading: 128 device reads, 0 disagree (*measured*: the script and
  its log are in the logs named above). A worker or page verdict keeps its class whatever its costs, in the text and the code alike.
* *The coordinator's reading is marked*: the sentence in §The decision rule is set apart as "*the coordinator's reading
  of the owner's rule, for the owner's confirmation*" and names the other reading as the owner's to pick; §Fix 4 says
  `chosen` changes then, tests first. No owner answer is on the ledger after 03:05 (`coordination.md` question 4
  still open), so taking the recommended reading followed the brief.
* *n4's test* kills five mutants of the printed line: the old call, `"tie"` for both devices, no mark, the devices
  swapped, `resolved` ignoring its `undecided`. `round_read_test.py` 10 OK.
* *m1, closed as Re-review 3 states it*: (a) the renderer wait ends on `"round ended"` (`round.py` `note`), and still
  waits without it (*measured*, stand-in files: a 12 s timeout without, at once with); (b) `CHROME_FLAGS` reaches
  Chrome (`desktop_adb.sh` `EXTRA`), and a second `"software"` skips cell D, step 6 reading the phone alone, which
  `chosen` reads as a tie desktop (in the 72); (c) Ctrl-C first. *m2*: step 2 says on GNOME, no `phone round 2` line,
  Automatic Suspend off by hand. *n1–n3* as §Fix 4 states, n3 in place in §Fix 3.
* *Nothing else changed*: the rule's paragraph, step 2's text, step 5's block and text, step 6's `sleep 2`, §Fix 3's
  lid sentence, §Fix 4, the printed line and its test, `client.md`. No line the round's loads run: `round_read.py`
  moves `RUN_CODE` (it is under `lab/`), and step 5's check runs cell D at the phone's commit if it came mid-round.
* Every `bash` block of §The owner's commands passes `bash -n` (9); every commit is the owner's identity, no trailer.

**Findings** (no blocker).

* **m1. A guard the worker wins makes the device *not decided*.** A device whose deciding measures all tie and whose
  first picture or fill is *worker better* (by more than 41 ms or 220 ms) is neither *worker* (no deciding win) nor
  *tie* (a guard not *tie*): *not decided*, so on the phone "no decision", though its one difference favours the
  worker. Text and code agree (`device`, the bullets); it predates Fix 4. Round 2 measures the first picture with the
  start's fix, so the case is possible (*theory*). Recommended: a guard only blocks, so its *worker better* counts as
  *tie*; with the owner's yes `device` changes, tests first. No row depends on it: the read can be taken again.
* **n1.** `"renderer":null` (no WebGL2 at the fill's end, `round-page.js` `glFacts`) ends the wait and prints nothing,
  which the text reads as "no load reached its fill's end". `grep -m1 -o '"renderer":[a-z"]*'` prints it; null takes
  the software path.
* **n2.** On the skip path (`"software"` twice), Ctrl-C stops step 5's block before its last line, so the owner's
  `idle-delay` stays 0 (`target/round2/idle-delay` holds it; that line, run by hand, restores it). A cell D run with
  `--ignore-gpu-blocklist` says so nowhere in its rows: step 6's commit message should.
* **n3.** The costs' first bullet ("inside a tie already") does not hold for a desktop *not decided* read as a tie: its
  first picture or busy frame change may be *not decided*, a possible worker cost the rule does not count. Text and
  code agree; it predates Fix 4.

**Verdict.** Re-review 3's B1, m1 and m2 are closed as it states them; text, table and `chosen` agree on every pair;
nothing outside the brief changed. No blocker: the fix loop ends here. **The round is ready to run from step 0** (a
round already started goes on where it is); the read is final once the owner confirms the reading (or picks the
other: `chosen` changes, tests first), says yes or no to m1, and to 256 MiB. Fixtures and limits: stand-in files,
synthetic verdicts; no laptop, GNOME, GPU or phone.
