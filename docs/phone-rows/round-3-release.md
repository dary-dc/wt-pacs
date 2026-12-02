# Round 3: the release's view on a phone and a laptop, pre-registered

*Written 2026-12-02, before any row.* The evaluation release measured on one Android phone and one laptop's Chrome: its
cache, its view's groups, its two transports, and the view beside its exact series. The kit is
[`../../lab/devices/README.md`](../../lab/devices/README.md) §The release round; the run is one command (§Run it).

```text
release_round.sh ─▶ series-server ×3 (UDP + TCP 4433–4435)        dbts_b1-q8-g8 · dbts_b1 · dbts_b1-q8-g1
                └─▶ release_round.py ─▶ a page host for each (TCP 8765–8767, loopback)
                        │  each open: a fresh browser process ─▶ /?opts={}&round=TOKEN&steps=…
                        │                 release-page.js steps the product's page, release-view.js times each paint
                        ◀── POST the result, then the site's storage emptied ── rows.jsonl, one line an open
```

## What runs

Series `dbts_b1`: 50 frames of 2560 × 3328, the largest here. The view is AV1 at Q 8 in groups of 8 (23.2 MB) or of 1
(23.5 MB), the exact series HTJ2K (107.4 MB). The page holds 256 MiB decoded, so 15 frames of 50 (16 in groups of 8);
**the fill is that window**, and a scroll past it fetches more.

| cell | arms, one pair | after the fill, on the same page |
| --- | --- | --- |
| **K**, the cache | the first open on an empty store; then the reopen, a new process, the store kept | first open: wait until every frame received is a whole file in OPFS. Reopen: `f200,b200,f40,b40,l5` |
| **G-jump**, groups | groups of 8; groups of 1 | `j45,j20,j49` |
| **G-scroll** | the same | `f200,b40,f40` |
| **T**, transport | WebTransport; WebSocket (`?client=ws`) | `f40,b40` |
| **E**, exact beside | the view, its exact series beside it (the default); the exact series alone | `f200,b40` |

`fMS` and `bMS` scroll one frame every MS ms to the last frame, to the first; `jI` jumps to frame I; `l5` presses Lossless on
frame 5, leaves it, and presses again. Paces: 200 ms is the 5 frames a second readers estimate, 40 ms the 25 measured
and asked of displays ([sources](../client/evidence/how-viewers-and-readers-ask.md)). From frame 0, frame 45 is the
sixth of its group and frame 20 the fifth, neither held nor kept; frame 49 is by then kept, not decoded.

* **Order.** Cells in the table's order, 10 pairs each on the phone, 12 on the laptop. Pairs alternate ABBA, so each
  arm goes first as often, memory-heavy cell E too. K's order is fixed: a reopen needs its first open's store.
* **Each open** is a new browser process; the site's storage is emptied after every open but K's first. Four warm-up
  opens, not counted, come first.
* **A failed open** (an error, no result in 240 s, the page hidden) takes its whole pair again, once; every attempt
  stays in the rows. Four failures in a row stop the round. After 50 minutes no pair starts; the last cells lose theirs.

## What is measured

* **First picture** and **fill**: from the page's own navigation start (`performance.timeOrigin`) to frame 0's first
  paint, and to the window's last frame held. The browser opens the page's URL itself: no redirect and no wait of the
  runner's is inside, the fault the round before had.
* **A step's wait**: from the step to the first paint of its frame, or of a frame stepped to after it, drawn by the
  GPU (a fence). A frame passed by unpainted is counted too. **Over 100 ms** is late, and cell K names those steps.
* **Where a frame came from**: each painted frame says `cache` or `wire`; the window's counts are the downloader's.

## The rule that reads each cell

Per measure, the interval of the median paired difference (second arm − first) from order statistics, 95 % or more (at 10
pairs the 2nd and 9th of the sorted ten, 97.9 %; at 12 the 3rd and 10th, 96.1 %). **Higher** or **lower** when the
interval lies past the smallest difference that matters, **tie** when it lies inside, else **not decided**. That
difference is a tenth of the first arm's median for first picture, fill and Lossless (*assumption*), 16.7 ms for a
wait (one refresh, *theory*), 1 for a count. The ratio and its interval print beside it.

| cell | reads as |
| --- | --- |
| K | the cache works on this device if every reopen's window is 16 from the cache and 0 on the wire, and the second Lossless comes from the cache; whether it is *felt* is the rule on first picture and fill |
| G | groups of 1 are the candidate if a jump is *lower* and no other measure *higher*; their cost in bytes is +1.2 % (*measured*, the files) |
| T | the WebSocket is a fallback on this link at no felt cost if first picture, fill and waits are each a *tie* or *lower* |
| E | the view earns its place on this device if first picture or fill is *higher* for the exact series alone, or its waits are |

A cell moves no default by itself: the decision is the owner's, with these limits.

## Predictions

| cell | prediction | why |
| --- | --- | --- |
| K | reopen window 16 / 0; first picture and fill a tie, or lower by under a quarter | *derived*: the window's 7.4 MB took about 0.16 s at the 46 MB/s round 1 drew on this Wi-Fi, and [a phone's fill is bound by its decode](README.md#what-bounds-a-fill-fill-split-2026-11-12-reported-decides-nothing) (*measured*) |
| K | at 5 frames a second no step over 100 ms; at 25, steps past the window late, frames passed by | *derived*: the phone decodes about 21 frames a second with three decoders (*measured*), under 25 |
| K | the second Lossless about 50 ms faster of 214 on the phone | *derived*: the exact frame's 2.1 MB at 46 MB/s; 214 ms *measured* 2026-12-01 |
| G | a jump to frame 45 lower by 225 to 675 ms in groups of 1 on the phone, to 20 by 180 to 540; the rest ties | *derived*: 5 and 4 frames fewer to decode before it, at 45 ms (the rate) to 135 ms (a frame's decode with three at once, *measured*) |
| T | ties; the WebSocket's first picture later by at most 20 ms | *theory*: TCP, TLS and the upgrade take up to two round trips more than QUIC, of 2 to 10 ms here; the fill is the decode's |
| E | phone: fill from a tie to 1.6 times for the exact series. Laptop: the exact series alone fills faster | *derived*: 32 MB against 7.4 MB on the wire, 0.7 against 0.16 s; HTJ2K decodes a frame in about a third of the time (*measured*, headless, software). Loopback has no link to lose on |

## What the round can detect

Half the interval's width, from the last round's 32 loads of the same view resampled as pairs with no difference between
them (*derived*, 4 000 draws; whole-series fills, timed from the dial):

| | phone, 10 pairs | laptop, 12 pairs |
| --- | --- | --- |
| first picture | ±73 ms of 564 (13 %) | ±4 ms of 182 (2 %) |
| fill | ±346 ms of 2426 (14 %) | ±54 ms of 1299 (4 %) |
| Lossless | ±17 ms of 214 (8 %) | ±3 ms of 75 (4 %) |
| a step to a held frame, an open's median | ±0.6 ms of 10.5 | ±0.6 ms of 10.5 |

So on the phone a difference in first picture or fill under about a quarter will mostly read *not decided*, and a tie
within a tenth cannot be shown; a jump's predicted difference can. The laptop shows a tenth. No A/A arm runs (time):
[the floor](../client/evidence/measurement-noise-floor.md) is taken from that round, not from this one.

## Limits

One phone, one laptop, one home Wi-Fi link, one evening; DBT only, one series of one dataset, no ultrasound and no
cine. The phone's pages come over USB, its sessions over Wi-Fi. The laptop serves itself over loopback, so its rows
say nothing of a link. The phone's WebSocket and WebTransport share the radio but not the kernel's and quinn's
congestion control, so T compares the two stacks, not two protocols. K's two arms are always in one order, so a drift
within a pair (a warmer phone) reads as the reopen's. The browser's HTTP and code caches stay warm in every
arm: this is not a first visit. A battery's heat, signal and free memory are in each row and correct nothing.

## Run it

From the checkout, on mains power, the laptop left alone. Each can be stopped (Ctrl-C) and run again: it goes on with
the pairs not yet whole. It finds the laptop's address itself and prints the one command that needs root.

```bash
lab/devices/release_round.sh phone      # on USB and the same Wi-Fi, unlocked; Enter starts it
lab/devices/release_round.sh desktop
lab/devices/release_round.sh read       # prints both, and copies the stripped rows to docs/phone-rows/raw/round-3-release/
```
