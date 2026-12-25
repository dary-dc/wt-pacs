# Memory a navigation leaves behind

**Question:** why did one Chrome renderer on the phone keep about one series of memory per same-origin load (PHONE-ROUND,
2026-11-22: RSS+swap after loads 23–28 1 040, 1 783, 3 360, 4 600, 6 052, 7 580 MiB, the growth starting at load 24,
cell 2's first viewer load; loads 22 and 23 did not grow), and what of ours keeps it?

*Row MEMORY-LEAK-TRACE of `claude/work-ledger:docs/queue-2026-11-14.md`, 2026-11-23. Findings, no fix: the fixes in
reach are either a structural change or a default an unrun experiment decides (§4).*

## 1. Answer

**Measured, in the cloud only**: the page view (`?view=page`, the default) holds every decoded frame on the page's thread as a
`SharedArrayBuffer`. After the page navigates away, those buffers stay resident in the renderer until something else
makes the page's thread collect, which a new load of the viewer does not do: one renderer grew 0.8–0.9 GiB a load,
1.6 → 4.1 GiB over four loads, in both rounds, before a collection fired. The view worker (`?view=worker`) holds the
frames in a worker that ends with the document, and stays flat in the cloud. **The phone's rows do not follow this
(§1.1)**: the cause is established for the page view in headless Chromium in the cloud, not for the phone's growth.

**Not the cause**: the back/forward cache. With it on (as on the phone) or off, the growth is the same, and every
viewer document's `pagehide` reported `persisted: false`.

**The engine's half** (*source*): V8, `src/objects/backing-store.h`, at
[`0b60d2b0`](https://github.com/v8/v8/blob/0b60d2b01800d7ba2c6eeb5e51ecd95f6dab44c7/src/objects/backing-store.h#L200-L208)
(the `v8_revision` of Chromium 153.0.8010.12's `DEPS`, the browser of §2), lines 200–208, and the same text at main
`4f01bdeb` (2026-11-23), lines 204–212:

> // Returns the size of the external memory owned by this backing store.
> // It is used for triggering GCs based on the external memory pressure.
> size_t PerIsolateAccountingLength() {
> ...
>     if (has_flag(kIsShared)) return 0;

The phone ran Chrome 157 (its user agent); that its V8 carries the line is *derived* (present at 153 and at main
after it), not fetched. The minimal page of §3 shows the same with none of the product.

### 1.1 The phone's rows (*measured*, PHONE-ROUND)

`claude/phone-run:docs/phone-rows/raw/2026-11-22/round/`: RSS + VmSwap of renderer `SandboxedProcessService0:85` in
each `after-k` snapshot of `resources.jsonl`; each load's view from `beacon.jsonl`; arm A's URL from `plan.json`
(`?overlay=1&view=page|worker&beacon=cubic-restart`, series `dbts_b1-q8-g8`).

| load | cell, arm | view (the URL's) | RSS + swap (MiB) | change |
| --- | --- | --- | --- | --- |
| 23 | 1, view-3 | page | 1 040 | |
| 24 | 2, A | page | 1 783 | +743 |
| 25 | 2, A | page | 3 360 | +1 577 |
| 26 | 2, A | worker | 4 600 | +1 240 |
| 27 | 2, A | worker | 6 052 | +1 452 |
| 28 | 2, A | page | 7 580 | +1 528 |

Under the cloud's cause a worker-view load leaves nothing behind once its document ends, so loads 27 and 28 would
add about 0 (§2.1 measures that order: +7 and −43 MiB; load 26 adds one series, its own frames beside the page
loads' uncollected ones). The phone grew +1 452 and +1 528 there, and every step from load 25 on is larger than one decoded
series (812.5 MiB, §2). Open explanations, none checked:

* the `view` field is the URL's request (`claude/phone-run:lab/devices/beacon.js` line 58, `q.get("view") ?? "page"`), not proof that the
  view worker ran; PHONE-READ-CODE-CHECK, which checks the code each load ran, is not done;
* the phone decoded the view in hardware (`c2.qti.av1.decoder` in its logcat), the cloud in software: buffers the
  hardware path holds are not the page's `SharedArrayBuffer`s;
  *corrected 2026-12-04:* it did not. The product asks `prefer-software` (S, `client/decode/av1-webcodecs.js:80` at the
  run's `3dbe295a3`), and Chromium's broker never offers a hardware decoder then (S, [`../../decode/hardware.md`](../../decode/hardware.md)
  §12). `c2.qti.av1.decoder` is in the hardware-decode probe's logcat (its `prefer-hardware` units) and in the dry
  run's first codec list, and in none of the round's per-load logcats (M, `grep` over
  `claude/phone-run-2:docs/phone-rows/raw/2026-11-22/round/out/adb/`). So this explanation is withdrawn; the other two stand;
* the measures differ: the phone's is one process's RSS + swap, the cloud's PSS (`smaps_rollup`), and the phone's
  worker loads began with loads 24 and 25's frames still held, which a collection during them would have freed.

§2.1 runs the phone's order on its fixture in the cloud: there loads 27 and 28 add about nothing, so the phone's
growth at those loads is not the cloud's cause.

## 2. The rows (*measured*)

Fixtures and limits: `dbts_b1-q8-g16` (AV1, Q 8, G 16) with its exact series `dbts_b1` (50 frames, 2560×3328,
10-bit; ~850 MB decoded at 2 bytes a sample), served by `scripts/demo-pair.sh` on loopback (the phone's arm A served `dbts_b1-q8-g8`, G 8, not G 16: §2.1 runs that one); headless Chromium 153
(Chrome for Testing 153.0.8010.12) under Playwright 1.63.0, software WebCodecs, no GPU; one 4-core cloud container with
15 GiB. Not a phone: the growth per load carries (the same buffers), the point where a collection fires does not.

The rig, `lab/viewer/navigation-memory.mjs`, leaves each load as the round's runner does: the viewer navigates to
`GET /next` on a same-site origin, which answers 302 back to the viewer. A row is taken 1 s after each load's fill: each
renderer's PSS from `/proc/<pid>/smaps_rollup`. The arms ran in blocks of six loads, one browser per arm, in the order page, worker,
transfer, and the second round repeated that order (ABCABC); not interleaved load by load
(`lab/viewer/rows/navigation-memory.jsonl`):

| arm | load 0 | 1 | 2 | 3 | 4 | 5 (MiB) |
| --- | --- | --- | --- | --- | --- | --- |
| page, round 1 | 1 597 | 2 495 | 3 218 | 4 136 | 1 608 | 2 426 |
| page, round 2 | 1 574 | 2 425 | 3 195 | 4 113 | 1 664 | 2 410 |
| worker, round 1 | 1 573 | 1 608 | 1 588 | 1 574 | 1 634 | 1 660 |
| worker, round 2 | 1 598 | 1 534 | 1 738 | 1 617 | 1 677 | 1 656 |
| page with `pixels: "transfer"`, round 1 | 1 555 | 1 563 | 1 564 | 1 567 | 1 568 | 1 571 |
| page with `pixels: "transfer"`, round 2 | 1 554 | 1 559 | 1 562 | 1 561 | 1 566 | 1 566 |

The third arm is not a product setting: `lab/viewer/levers.js` refuses `pixels` under the page view, and the rows were
taken with that refusal lifted in the working tree only, then restored (§4). Before the counted rows, one run each with
the back/forward cache off (Playwright's default) matched the page arm (1 596, 2 470, 3 290, 4 085 MiB), and a forced
collection after each row (`HeapProfiler.collectGarbage` over CDP) brought the page arm back to one load
(1 673, 1 570, 1 577, 1 726 MiB). *Corrected 2026-11-23 (PR 434's review, m3):* those two runs' rows were not kept;
the numbers are as noted at the time. §2.1 repeats both, kept.

### 2.1 The phone's order on the phone's fixture, in the cloud (*measured*, MEMORY-LEAK-TRACE-FIX)

Fixtures and limits: `dbts_b1-q8-g8` (AV1, Q 8, G 8: the phone's arm A, `plan.json`) with `dbts_b1`, built in this
container by `scripts/demo-series.sh`'s two lines for them; the rest as §2 (headless Chromium 153, software decode,
one 4-core/15 GiB container, loopback; not a phone, no hardware decode). Each arm six loads in one browser, two
rounds, the arm order reversed in the second (ABCD DCBA), not interleaved load by load
(`lab/viewer/rows/navigation-memory-g8.jsonl`; its rows do not record the series served, which is known from this
paragraph only). The rig's URL is `?view=…&load=k` (every row `opts: null`): not arm A's, which adds `overlay=1` and
`beacon=cubic-restart`; neither the overlay's text nor the lab beacon is expected to hold a series (*theory*, not
measured). PSS of the one renderer, MiB:

| arm | load 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| the phone's order (page, page, worker, worker, page, page), round 1 | 1 549 | 2 395 | 3 240 | 3 247 | 3 204 | 1 564 |
| the same, round 2 | 1 621 | 2 397 | 3 242 | 3 177 | 3 180 | 1 610 |
| worker, round 1 | 1 597 | 1 682 | 1 544 | 1 598 | 1 627 | 1 587 |
| worker, round 2 | 1 551 | 1 558 | 1 592 | 1 598 | 1 600 | 1 632 |
| page, back/forward cache off, round 1 | 1 574 | 2 448 | 3 165 | 3 986 | 4 830 | 1 611 |
| page, back/forward cache off, round 2 | 1 474 | 2 397 | 3 240 | 4 036 | 4 852 | 5 648 |
| page, after a forced collection, round 1 | 1 525 | 1 601 | 1 603 | 1 558 | 1 580 | 1 605 |
| page, after a forced collection, round 2 | 1 598 | 1 651 | 1 604 | 1 579 | 1 629 | 1 606 |

(The forced-collection rows are each load's `afterGc`; before it they read 2 377–2 470 MiB from load 1 on: the
current load plus the one before, which the collection frees.) Every `pagehide` reported `persisted: false`.

Read against the phone's steps of §1.1 (24–28: +743, +1 577, +1 240, +1 452, +1 528):

* **The cloud's order steps** +846, +845, +7, −43 MiB (round 1; round 2 +776, +845, −65, +3). The first worker load
  grows by one series because the snapshot holds that load's own frames, in its live worker, beside the page loads'
  shared frames not yet collected; the second worker load and the page load after it add about nothing. (PR 434's
  review expected about 0 at 26 too; the cause predicts one series there.)
* **The phone grew +1 452 and +1 528 at 27 and 28**, where the cause predicts about 0. That growth is not explained by
  the cloud's cause, which leaves §1.1's open explanations; the next phone round's snapshots, with a fresh renderer
  per load (amendment 28 item 8) or the same order kept, tell them apart.
* The back/forward cache off grows as §2's page arm, past 5.6 GiB over six loads in round 2 before any collection.

## 3. The minimal page (*measured*)

`lab/viewer/navigation-memory-minimal.mjs`: a cross-origin isolated page whose worker makes 50 buffers of 17 MB, held
by the page (`main`) or kept by the worker (`worker`); the page then navigates to itself through a 302. The renderer's
PSS after each of five loads, two rounds alike to the MiB (`lab/viewer/rows/navigation-memory-minimal.txt`):

| buffers | held by | MiB after loads 1–5 |
| --- | --- | --- |
| `SharedArrayBuffer` | the page | 863, 1 677, 2 490, 3 303, 4 116 |
| `ArrayBuffer`, transferred | the page | 868, 870, 1 682, 873, 1 684 |
| `SharedArrayBuffer` | the worker | 863, 866, 868, 870, 872 |
| `ArrayBuffer` | the worker | 865, 868, 870, 872, 874 |

A transferred `ArrayBuffer` is counted where it lands and collected: at most one earlier load's worth stays (every
other load holds two, 1 682 and 1 684 MiB). *Corrected 2026-11-23 (PR 434's review, m2):* this read "collected
within a load", which the rows do not show. A shared one held by the page's thread is not collected; anything a
worker holds goes with the worker.

## 4. What would release it, and why none is built here

* **The view worker by default.** Measured flat in the cloud (§2); the phone's two worker-view loads were not (§1.1),
  so on the phone it is not shown to release anything. Which view is the product's is the view-target page's question
  (`claude/reviews-2026-11-28:docs/decisions/view-target.md`, row VIEW-PAGE), not this row's.
* **Transferred buffers on the page view.** Measured flat in the cloud (§2), but the page's painter posts each frame to its paint
  worker with no transfer list (`lab/painter/painter.js` since 2026-12-25), so an `ArrayBuffer` there is copied on every paint
  (`lab/viewer/levers.js`: "Settings the page view would ignore, or under `pixels` copy each paint"); and
  `transfer` as a default is what [`transferred-buffer-per-frame.md`](transferred-buffer-per-frame.md)'s pre-registered
  cells T and W decide, not yet run.
* **Dropping the page's references at `pagehide`.** *Derived*, not measured: it should release nothing by itself,
  since the references die with the document anyway and unreferenced shared buffers are exactly what stays (§3).

**For VIEW-MEMORY-BOUND**: a `FrameStore` budget on the page view lets frames go from the store, but a shared frame let
go is still resident until a collection, within a load as across loads (`cache-in-opfs.md` M2: the window bounded
nothing on Chromium). The bound's effect on the phone's memory needs transferred buffers, or a collection, behind it.

**For any later phone round**: amendment 28 item 8's fresh renderer per load removes the confound whatever the view.

## 5. Sources

* The back/forward cache, web.dev, "Back/forward cache", last updated 2026-10-16 (https://web.dev/articles/bfcache):
  "bfcache is a snapshot of the entire page in memory, including the JavaScript heap"; "The `pagehide` event fires
  either when a page unloads or when the browser tries to put it in the bfcache."
* Playwright 1.63.0 launches Chromium with the cache off: `playwright-core/lib/coreBundle.js`, `chromiumSwitches`,
  `"--disable-back-forward-cache", // Avoids surprises like main request not being intercepted during page.goBack().`
  The rig's `--bfcache on` (its default) drops that switch with `ignoreDefaultArgs`.
* Chromium enables the cache by default: `content/public/common/content_features.cc`,
  `BASE_FEATURE(kBackForwardCache, base::FEATURE_ENABLED_BY_DEFAULT);` (main as fetched 2026-11-23 from the GitHub
  mirror; the revision is not pinned). Why no viewer document entered it is not established here.

## 6. Reproduce

```bash
scripts/demo-pair.sh demo-series dbts_b1-q8-g16      # after scripts/demo-series.sh, or its dbts_b1 lines alone
NODE_PATH=$(npm root -g) node lab/viewer/navigation-memory.mjs 6 [--view worker] [--gc] [--bfcache off] [--json]
NODE_PATH=$(npm root -g) node lab/viewer/navigation-memory.mjs 6 --view page,page,worker,worker,page,page --json   # §2.1, on dbts_b1-q8-g8
NODE_PATH=$(npm root -g) node lab/viewer/navigation-memory-minimal.mjs sab main
scripts/demo-series.sh /tmp/series dbts_b1 dbts_a1                                    # §7's fixtures
NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs /tmp/series 3 >> rows.jsonl   # §7.1; §7.2 names its arms, e.g.
NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs /tmp/series 8 s=dbts_b1-q8-g1:10:shared t=dbts_b1-q8-g1:10   # the branch: transferred is the default
```

## 7. Within one load: a cine past the window (MEMORY-CHURN-CLOUD, 2026-12-03)

**Question** (ROUND2-MEMORY-READ's hypothesis, `claude/work-ledger:docs/queue/ROUND2-MEMORY-READ.md` item 3): when the memory window
holds less than the series, does a cine on the release's view worker pile up the frames it decodes again, and are the shared
buffers the cause? §1–§3 are about memory left *across* loads; this is memory *within* one.

**Rig** (`lab/viewer/memory-churn.mjs`): `claude/eval-release` `c5b811b9b`, a fresh headless Chromium a load, the series served by
`scripts/demo-pair.sh`; the fill, then the cine (the page's own button) for the arm's seconds, then paused, 5 s, then a collection
forced in the page and in every worker (`--js-flags=--expose-gc`). Every 2 s: the PSS of every renderer and the frames decoded so
far (the status line's exact, not-exact and no-digest counts). Arms, each once a round, the order rotated and reversed by round:
`dbts_b1-q8-g1` (window 15 of 50 frames, 17 MB a frame) with cine off (30 s idle), 10, 30 and 90 s; the same 90 s with
`pixels: "transfer"`; `dbts_b1-q8-g8` 90 s; and the control, `dbts_a1-q8-g1-cut` 90 s (56 frames of 4 MB, 228 MB: the window holds it whole).

**Predictions** (*theory*, written before any row):

1. Cine off, and the control: flat after the fill, and no frame decoded after it in the control.
2. Cine on `dbts_b1`: about one decode a step once the window slides (35 of 50 frames lie outside it), so up to 10 decodes a second
   at the 10 frames a second the page plays a series without a frame time; PSS grows by about 17 MB a decode until a collection
   fires, which nothing large on the V8 heap triggers: 10 s, +1 to 2 GB; 30 s and 90 s, more, until the 10 GiB stop.
3. `pixels: "transfer"`: an `ArrayBuffer` counts as external memory, so collections fire and PSS stays near cine off.
   **If it grows like the shared arm, the shared buffers' accounting is not the cause.**
4. The forced collection brings every `dbts_b1` arm back near cine off: what piled up is unreferenced, not held.
5. G 8 as G 1, per frame decoded.

### 7.1 The rows (*measured*)

`lab/viewer/rows/memory-churn.jsonl`, 3 rounds × 7 arms, at `c5b811b9b`; renderer PSS in MiB, the range over the 3 rounds; decodes
counted after the fill, to the pause:

| arm | decodes | peak | 5 s after the pause | after the forced collection |
| --- | --- | --- | --- | --- |
| cine off, 30 s idle | 0 | 566–590 | 521–570 | 445–448 |
| cine 10 s | 93–100 | 2 124–2 268 | 2 124–2 268 | 450–453 |
| cine 30 s | 254–300 | 4 670–5 497 | 893–5 497 | 448–454 |
| cine 90 s | 703–908 | 5 036–9 141 | 948–7 969 | 441–444 |
| cine 90 s, `pixels: "transfer"` | 884–901 | 848–1 002 | 630–682 | 444–445 |
| cine 90 s, G 8 | 821–867 | 7 812–9 650 | 3 214–9 650 | 803–808 |
| control, `dbts_a1` held whole, cine 90 s | 0 | 563–564 | 373–394 | 357–361 |

* **The cause is shown, on this host.** With shared frames every decode past the window adds 16.5–16.8 MiB of PSS (G 1, the 30 s
  and 90 s loads up to their first collection; a frame is 16.25 MiB; the 10 s loads give 17.0–19.6, their few decodes carrying the
  cine's start), and it stays until a collection. In every shared load still in its cine 30 s after the navigation (cine 30 s
  round 2, every 90 s load, G 1 and G 8) the first collection came between the samples at 30.3–34.5 s and 32.4–36.5 s, from
  4 368–5 538 MiB; later ones from 1.5 to 8.7 GiB; round 1's 9 141 MiB was collected only after the pause; none within 10 s.
  The common ~31 s points to a timer rather than a size (*theory*, not established); a phone decoding 8–10 frames a second would
  pile about 31 × 8–10 × 17 MiB = 4.2–5.3 GiB before it (*derived*). (*Corrected 2026-12-03*, MEMORY-CHURN-CLOUD-FIX m1, m2: this
  said "16.8 MiB a decode (cine 10 s, all three rounds)" and a collection "1 to 3 times in each 90 s load, at 2.4 to 9.1 GB".) Transferred frames decode as many (884–901) and stay at 0.85–1.0 GB; the forced collection brings every
  arm back to the fill's level, so what piled up was garbage, not held. Predictions 1, 3, 4 and 5 held; 2 held but for "nothing
  triggers": something does, late (which, not established).
* G 8 holds about 250 MiB more than G 1 after the collection (803–808 against 441–454; its store keeps two whole groups); per decode it
  grows as G 1.
* **Where the host saturates**: the cine asks 10 frames a second and the decoders gave 7.8–9.9 (the timing rows: 8.2–8.4, the host
  77 % busy over 4 cores). Every claim here is per decode; how smooth the cine is, is not claimed.

### 7.2 The fix, timed (*measured*)

The smallest fix, **transferred frames by default** (`client/decode/frame-buffer.js`, `decoder.js`: four lines; `pixels: "shared"` the
lab's arm for the old frames), on `claude/memory-churn`, not merged. Timed on the branch's own tree, default against `pixels: "shared"`
(the parent's frames), by `memory-churn.mjs` at the branch's tip after MEMORY-CHURN-CLOUD-FIX: `lab/viewer/rows/memory-churn-fix-timing.jsonl`,
8 rounds, a fresh browser a load, 10 s of cine after the fill, a series' two arms together and each first in 4 of 8 rounds (rounds 1, 3, 5
and 7 transferred first), the series' order alternating every second round. **First picture**: the view worker's first `shown` event
reaching the page, on the page's clock from the navigation (the controller's `firstShownMs` counts an exact frame only, so it is never
set for a view); a load without one stops the rig (mutant: the match broken, the rig stopped, "no first picture").

| series | cell | shared (median, ms) | transferred | transferred ÷ shared: range, mean, 95 % (t, 8) | transferred faster |
| --- | --- | --- | --- | --- | --- |
| `dbts_b1-q8-g1` (15 frames filled) | fill | 1 610 | 1 494 | 0.74–1.10, 0.92, 0.80–1.03 | 6 of 8 |
| | first picture | 524 | 516 | 0.80–1.14, 0.99, 0.90–1.07 | 5 of 8 |
| | decodes a second in the cine | 8.4 | 8.4 | 1.00–1.01 | — |
| `dbts_a1-q8-g1-cut` (56 filled) | fill | 1 256 | 1 263 | 0.91–1.13, 1.01, 0.96–1.07 | 3 of 8 |
| | first picture | 291 | 270 | 0.81–1.12, 0.96, 0.86–1.05 | 4 of 8 |

**No slowdown resolved, and no gain either**: every interval holds 1. A fill up to 7 % slower on `dbts_a1`, a series the window holds
whole, and a first picture up to 7 % slower on `dbts_b1` are not excluded at n = 8. The arm run second was faster on average in every
cell (by 3 to 13 %), which the balanced order cancels. Memory in the same loads, renderer PSS: `dbts_b1` 10 s of cine, 85 decodes in
every load, peaks 2 266–2 367 MiB shared against 717–779 transferred; `dbts_a1` 548–551 against 566–570, no decode. The host 76 %
busy during `dbts_b1`'s cine.

*Corrected 2026-12-03 (MEMORY-CHURN-CLOUD-FIX B1, m3)*: this section said fill ×0.84 (0.79–0.91, faster in 8 of 8) on `dbts_b1` and a tie
×1.03 on `dbts_a1`, from `memory-churn-timing.jsonl` (the parent `c5b811b9b`, its `pixels: "transfer"` lever, 8 rounds), whose order ran
the shared arm first in 6 of 8 rounds on each series and whose first picture is null in every row (the status line shows none for a
view). Those rows are kept as they are. On the fix's own tree (`memory-churn-fix.jsonl`, 2 rounds, 30 s of cine): its default peaked at
868 and 968 MiB, its `pixels: "shared"` arm at 4 274 and 4 939. The viewer check passes on it (ts client: cine, on demand, the cache
across tabs, and the shared arm; the wasm client, run by MEMORY-CHURN-CLOUD-REVIEW: 3 HTJ2K frames, no AV1 view).

Not built, with its cost (*theory*): **reusing the dropped frames' buffers**, each decoder taking back a buffer the store let go, would
bound the shared arm too, but it needs the store to hand buffers back across workers, a pool per frame size and the rule that a buffer
is reused only once nothing paints from it: tens of lines and an invariant the types do not enforce, where the transfer is four lines.

**Fixtures and limits**: `dbts_b1` (50 frames, 2560×3328, 10-bit; its AV1 views Q 8 at G 1 and G 8) and `dbts_a1` (56 frames,
1142×1785, its cut view Q 8 G 1), built here by `scripts/demo-series.sh` (§7.2's again on another 4-core host, 256 s); one 4-core, 15 GiB container a run; headless Chromium of
Playwright's build, software decode, SwiftShader; loopback; PSS, not RSS + swap. **What a cloud host cannot say of a phone**: when a
phone's V8 collects (its heap limits differ, and Chrome 157 was not run), whether Android kills before it does, what the phone's
hardware decoder's buffers do, and whether a transfer costs anything there; Firefox and WebKit not run. Experiment 3's rule
([`transferred-buffer-per-frame.md`](transferred-buffer-per-frame.md)) still decides the default: its cell T on Firefox and at 4×,
and round 2's proposed cell M2 on the phone, are not run.
