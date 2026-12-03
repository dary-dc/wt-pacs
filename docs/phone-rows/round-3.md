# Round 3, the rest: what only a device answers, after the release's cells

*Planned 2026-12-03 (row DEVICE-ROUND-3-PLAN), before any of it runs; nothing here is measured but what is quoted
as measured.* The release's own cells (the cache's reopen, groups of 1 against 8, the WebSocket against WebTransport,
the view beside its exact series) are round 3's first part, `claude/device-round-3:docs/phone-rows/round-3-release.md`,
run by DEVICE-ROUND-RELEASE (phone done 2026-12-02, 60 of 60 pairs; desktop not yet run). This page plans the rest
and repeats none of them. One phone and one desktop are both first-class targets: every cell names the desktop's arms
and prediction, not a copy of the phone's.

## 1 · What the first part already settled (*measured*, the phone, `dbts_b1`, 12 pairs a cell)

* **The cache works on the phone**: a reopen takes its window's 16 frames from the store, none from the wire; a second
  *Lossless* 80 ms against 212.
* **The exact series alone fills the window faster than the view** (1 127 against 1 601 ms, ×0.68) and scrolls back at
  25 a second with nothing skipped, against 21 of 49 for the view: on home Wi-Fi the phone's decoder binds.
* **Groups of 1 jump earlier** (189 against 512 ms to frame 45) **but scroll worse at 25 a second**, so not the
  candidate by the rule; the cause read in the code is the decode queue (row SCROLL-BACKLOG).
* **The WebSocket ties WebTransport** on first picture and scroll waits on home Wi-Fi; its fill is not decided.

What is left is what those cells could not reach: the third delivery, the view's own cost on a phone, a reader's
pace, a link that binds, and the costs the release added (the panel, the store's writes, a full store).

## 2 · The cells, ranked by the decision each settles

| # | cell | the decision it settles | arms | needs a build | phone min | desktop min |
| --- | --- | --- | --- | --- | ---: | ---: |
| 1 | **D**, deliveries | which delivery is the default, per device and link (Amendment 3) | `?delivery=view`, `exact`, `level` | harness: per-arm URL settings and a second series | 20 | 17 |
| 2 | **W**, a reader's pace | WINDOW-V1-DESIGN's goals and its `T` on a real device | `view`, `exact` | harness: a scroll from the first picture, bursts | 13 | 11 |
| 3 | **F**, the view's fill levers | whether the view can stop losing to the exact series on a phone (§1) | today's view; one copy buffer reused; the view in 4 tiles | a product change and an ingest option | 24 | 21 |
| 4 | **G2**, groups again | DBT views at G 1 (WINDOW-V1-GROUPS) once the backlog is fixed | groups of 8, of 1 | SCROLL-BACKLOG merged | 14 | 12 |
| 5 | **P**, the live panel | whether `?metrics=1` may stay on during the demo | off, on | harness: per-arm URL settings | 8 | 7 |
| 6 | **C1**, the store's writes | whether the cache costs the first open anything | `?opts={"cache":false}`, the default | harness: per-arm URL settings | 8 | 7 |
| 7 | **C2**, a full store | that a full store degrades as CACHE-INV-QUOTA measured in the cloud | one arm, the quota forced | harness: DevTools' quota override | 3 | 3 |
| — | **X**, the exact frame's stages | where the 212 ms of a first *Lossless* goes | rides on cell D's view arm | harness: stage stamps in the hook | 0 | 0 |
| — | **M**, memory | round 2's open memory questions, without arm order bias | rides on every open | harness: the renderer's memory recorded | 0 | 0 |
| — | **T2**, WebSocket on a mobile network | next week's transport question | WS-WT-REAL-PROTOCOL's cells | that row's protocol | — | — |
| — | **B**, bench builds | M17's lossy HTJ2K arm, an M5 unit at a volume's size, the middle-band phone | the bench page's | PHONE-BUILD-M17, -M5, MIDDLE-PHONE-BENCH | — | — |

*Minutes* are *derived*: the first part's phone took 41 min for 124 opens, about 20 s an open with its steps; the
desktop's 17 s is the release round's estimate (*assumption*, its desktop has not run). Cells whose steps run longer
add their steps' time. T2 and B are sized by their own rows.

### D · Deliveries (rank 1)

**Why first.** The view is Friday's default because it was the cheaper picture to send; on home Wi-Fi the phone showed
the opposite binding (§1). Amendment 3 makes the delivery a function of the link and of the size; this cell gives the
phone's and the desktop's side of that function on two volumes.

* **D-b1**, `dbts_b1` (50 × 2560 × 3328): `view`, `exact`, `level`, 12 rounds of the three in Williams order (each arm
  first, second and third equally often), steps `f200,b40,l5`. The level applies on the phone held upright (shrink 2.37)
  and on a 1080-line desktop window (*derived*, `client/README.md` §Deliveries).
* **D-c1**, `dbts_c1` (976 × 2513), where `level` does not apply on the phone (shrink 1.20) and falls back to the exact
  series: `view`, `level`, 12 pairs ABBA, steps `f200`. It checks that the fallback costs one metadata round trip and
  nothing else.
* **Measures**: first picture, *viewable* (the window's frames all painted at least once at any level), the window's
  exact frames held, waits per step. **Rule**: the first part's (median paired difference, order-statistics interval;
  a tenth of the first arm's median, 16.7 ms for a wait).

| prediction | label | from |
| --- | --- | --- |
| phone: `exact` ÷ `view` fill ×0.6–0.8 | retrodiction | §1, ×0.68 *measured* |
| phone and desktop: `level` ÷ `view` first ≤ 0.85, viewable 0.50–0.63 | *derived* | `preview-vs-preview.md` T1 and T4 on CLEAN: home Wi-Fi's ≥ 600 Mbit/s is far above *G*_R = 45 Mbit/s |
| `level` ÷ `exact` first < 0.9 on the phone | *theory* | a prefix is 27 % of the bytes and decodes in about a quarter of the time; the phone's decode binds |
| `level` ÷ `exact` all exact held 1.00–1.10 | *derived* | T5: the same bytes plus one level decode a frame |
| D-c1: `level` ÷ `view` = `exact` ÷ `view` within 2 ms | *theory* | one metadata round trip of ~2 ms (*measured* RTT, `link-profiles.md` §Home Wi-Fi) |
| desktop: `exact` alone fills faster than `view` | *derived* | the first part's own prediction for its cell E; read it from its desktop rows when they land |

**What it decides**: if `level` or `exact` is *lower* on first picture or viewable with nothing *higher*, the phone's
default on a fast link is not the view; the owner chooses, with the mobile-network sitting's rows (§4) before any
change for a link that binds.

### W · A reader's pace, first pass from the wire (rank 2)

WINDOW-V1-READER found that readers move through a DBT volume at about 9.4 slices a second in bursts of 25 to 30, at
least twice, and that our window was only ever timed at 3.3. Its goals R1 to R5 are this cell's steps, on a fresh
open, starting at the first picture rather than after the fill:

* steps `w106` (a first pass at 9.4 a second from frame 0, the fill still running), `b106` (the second pass, back),
  `r25` (bursts of 4 slices at 25 a second with 405 ms dwells, to the end); arms `view`, `exact`, 12 pairs ABBA.
* **Measures**: waits over 100 ms, frames passed unpainted, the longest wait, time from the last step to its picture,
  each pass separately.

| prediction | label | from |
| --- | --- | --- |
| home Wi-Fi, phone: no wait over 100 ms in `w106` for either arm | *derived* | the view decodes ~21 frames a second with three decoders (*measured*), above 9.4; the link is not the bound |
| home Wi-Fi, phone: `r25` passes frames for `view`, none for `exact` | retrodiction of §1's 25-a-second scroll | |
| mobile network: the view waits 0.4–1.0 s in its first pass; the exact series dries above ~1.3 slices a second | *derived* | READER's fluid model at LTE 22 Mbit/s and LOSS 20 |
| every link: `b106` waits on the decode alone, none on the wire | *theory* | the cache keeps every coded frame |
| desktop (loopback): no wait in any pass for either arm | *derived* | the laptop filled the 50-frame view in ~1.3 s (round 2, *measured*), ~38 frames a second, four times 9.4 |

**What it decides**: the window's goals and *T* (READER's 10 → ~30 s) on a device; on home Wi-Fi it is a guard that the
release keeps a reader's pace, on the mobile network it is the cell the window's next version is judged by.

### F · The view's fill levers (rank 3)

VIEW-FILL-PHONE-DIAGNOSIS found the phone's view fill decode-bound (three decoders busy 83 % of it) and named three
levers, each needing one timed phone cell. Groups are G2's; the other two are here, each against today's view:

* **F-copy**: one read-back buffer reused instead of a fresh one a frame. 24 pairs ABBA (a smaller effect: at 12 pairs
  the phone resolves ±11 % of a fill, §What the round can detect of the first part), steps `f200`.
* **F-tiles**: the view coded in 4 tiles against 1, 12 pairs, steps `j0,f200`.

| prediction | label | from |
| --- | --- | --- |
| F-copy fill lower by 0–8 % on the phone, likely *not decided* | *theory* | the cloud read-back 34.9 → 20.7 ms a frame (*measured*, x86, synthetic); the phone's share of 173 ms is unknown, scaled as the cloud's (*assumption*) |
| F-tiles: first picture lower on the phone, fill a tie | *theory* | a lone frame can use several cores; during the fill three decoders already keep the cores busy |
| desktop: both ties | *theory* | the desktop's fill is not the decode's alone (loopback, GPU paint) |

**What it decides**: a lever that is *lower* with nothing *higher* becomes the default (adopt when no regression);
if neither moves the fill, the view's phone cost is its decode, and D's answer stands.

### G2 · Groups again, after the backlog's fix (rank 4)

Not a repeat: the first part's G-scroll measured a queue fault, which SCROLL-BACKLOG fixes. The same two arms
(`dbts_b1-q8-g8`, `-q8-g1`), 12 pairs, steps `j45,j20,f200,b40,f40,f106`, on the build with the fix.

* **Prediction** (*theory*, SCROLL-BACKLOG's mechanism): the jumps keep their gain (×0.4–0.7, retrodiction of 189 against
  512 ms); at 25 a second G 1 paints the current frame within about one decode (the longest wait under 0.5 s, against
  1.5 s); at 9.4 a second neither arm waits over 100 ms. Refuted if G 1's 25-a-second waits stay over 0.5 s.
* **Decides**: WINDOW-V1-GROUPS' recommendation (DBT views at G 1, clips kept in groups) by the first part's G rule.

### P, C1, C2 · The release's own costs (ranks 5–7)

* **P**: `?metrics=1` off and on, `view`, steps `f40,b40`, 12 pairs. *Prediction*: a tie on every measure (*derived*: the
  cloud's 48 interleaved rounds read a tie, DEMO-METRICS-FIX-2; the panel polls once a second). *Decides*: whether the
  demo may keep the panel on; *higher* on a phone means it is shown on the desktop only.
* **C1**: the store off (`?opts={"cache":false}`) and on, a first open each, steps `store`, 12 pairs. *Prediction*: a
  tie (*measured* in round 2's cell S: coded writes 9.9 MB/s, one frame behind at the fill's end, the writer idle
  60–70 %). *Decides*: nothing changes if a tie; a cost on the first open is the cache's price, reported to the owner.
* **C2**: the origin's quota forced to 40 MB through DevTools (`Storage.overrideQuotaForOrigin`, the port the round
  already uses), two opens then a reopen, twice. *Pass*: every frame exact, no failed open, the reopen reads what
  reached disk and asks the rest (36 of 50 kept, 14 asked, retrodiction of CACHE-INV-QUOTA's cloud rows).
  *Decides*: nothing for Friday; it carries the cloud's finding to a phone.

### X and M · Recorded on every open, no cell of their own

* **X**: the view arm of D-b1 ends with `l5`; the hook stamps the ask, its first and last byte, the decode's start and
  end and the GPU fence. *Prediction* (*derived*): of the first *Lossless*'s ~212 ms, ~130 ms before the bytes are in
  (212 − 80, the reopen's read from the store), ~40 ms decode (HTJ2K on one decoder, *measured*), the rest the paint;
  the bytes alone predict 46 ms at 46 MB/s, so the gap is the round trip, the stream's start and the sender's window
  (*theory*). EXACT-FRAME-STAGES owns the cloud half.
* **M**: every open records the renderer's resident memory and the swap used at the fill's end and at its own end
  (`adb shell dumpsys meminfo` on the phone, `/proc` on the desktop). Each cell's arms alternate, so a memory
  difference between arms is not their order's. Each open is a fresh browser process, so round 2's growth over many
  loads in one renderer cannot appear here: ROUND2-MEMORY-READ writes the cell that separates its causes, and this
  plan takes it as it is written.

## 3 · What runs where, and what `lab/devices` already does

* **The kit is the release round's** (`claude/device-round-3:lab/devices/release_round.py`, `release-page.js`,
  `release-view.js`, `release_read.py`): a fresh browser process an open, timed from the page's own navigation start,
  the browser opening the URL itself, ABBA pairs, retries, the rule's read. That timing is the one ROUND2-HARNESS-FIX
  asks for, so the precondition holds for every cell here; that row still owes round 2's re-read with it.
* **What the kit lacks** (one harness row, proposed as **DEVICE-KIT-NEXT**, not yet in the queue): URL settings per arm
  (`delivery`, `metrics`, `opts`), a series per cell (`dbts_c1` and the level series, which `scripts/demo-series.sh`
  makes, row SEVERAL-SERIES-SETS), three-arm rounds in Williams order, the steps `wMS` and `rMS` and a scroll that starts
  at the first picture, the stage stamps of X, the memory of M, the quota of C2, and a **remote mode** in which the
  page and the series come from a host given as a variable, for the mobile network. Each tested in the dry run
  (`release_round.sh dry phone`), mutated, as the release kit was.
* **Product and ingest builds**: F-copy (one buffer in the decoders' read-back; a product change, its own timed row,
  none yet), F-tiles (a tiled view from ingest, none yet), G2 (SCROLL-BACKLOG, in the queue). The bench arms of B
  (PHONE-BUILD-M17, PHONE-BUILD-M5, MIDDLE-PHONE-BENCH, in the queue) run on round 2's bench page
  (`claude/phone-run-2:lab/devices/bench.js`), not on the release kit.

## 4 · Two sittings

**Evening one, home Wi-Fi** (the link the first part used): the phone D-b1, D-c1, W, G2 if SCROLL-BACKLOG has merged,
P, about 57 min with four warm-up opens; the desktop D-b1, D-c1, W, P, about 37 min. F joins whichever sitting
follows its builds.

**Sitting two, a mobile network**: the phone reaches the release on the internet-reachable host over 5G (next week's
demos run mostly on it, Amendment 3), the desktop over home Wi-Fi to the same host: the first desktop rows over a real
link. D-b1, W, T2 by WS-WT-REAL-PROTOCOL, then F, C1, C2 if time is left, about 60 min each. A calibration open first
records the link's goodput *G*, from which `predict.mjs` (`claude/preview-vs-preview`) writes D's and W's predictions
before the first pair: per `preview-vs-preview.md` T4, below 36 Mbit/s the view is predicted faster to viewable
(`level` ÷ `view` 1.17–1.19), above 45 the level.

## 5 · The links, and what each can conclude

| link | what it is | can conclude | cannot |
| --- | --- | --- | --- |
| home Wi-Fi, server on the same router | ~2 ms RTT, ≥ ~600 Mbit/s, tail-drop, no random loss (*measured* once, `link-profiles.md`) | what binds a device when the link does not: its decode, copy and paint | anything about a link that binds; a cloud server is never one hop away |
| a mobile network to the internet-reachable host | the target's class; one place, one operator, one time | the side of each prediction at the sitting's measured *G* and loss | another place or time; *G* moves within a sitting, so each open records it |
| the desktop on loopback | no link | the desktop's decode and paint | any link |

## 6 · Commands (after DEVICE-KIT-NEXT; the host and names are variables, never in the repository)

```bash
# Evening one, from the checkout of the release with the kit, the phone on USB and the same Wi-Fi, unlocked:
lab/devices/release_round.sh phone   --cells D-b1,D-c1,W,G2,P    # about 57 min; G2 only on a build with SCROLL-BACKLOG
lab/devices/release_round.sh desktop --cells D-b1,D-c1,W,P       # about 37 min, the machine otherwise idle
lab/devices/release_round.sh read

# Sitting two: the release served on the host, the phone on its mobile network (Wi-Fi off):
REMOTE_HOST=<the host's name> lab/devices/release_round.sh phone   --remote --cells D-b1,W,T2,F,C1,C2
REMOTE_HOST=<the host's name> lab/devices/release_round.sh desktop --remote --cells D-b1,W,F
lab/devices/release_round.sh read
```

Each can be stopped and run again; it goes on with the pairs not yet whole, as the first part's does.

## 7 · Fixtures and limits

One phone (premium band) and one laptop; DBT only (`dbts_b1`, `dbts_c1`; `dbts_b1` is the largest fixture, 107 MB
exact, so nothing here speaks for a multi-gigabyte series); no ultrasound clip, so groups stay for clips whatever G2
reads (Amendment 6); Chrome only, no Firefox or Safari; one home Wi-Fi link and one mobile network, one sitting each.
At 12 pairs a phone's first picture or fill differs readably only past about a fifth (the first part's
§What the round can detect). Every prediction above is written before the run and is read against it, misses included.
