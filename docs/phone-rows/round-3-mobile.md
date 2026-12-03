# Round 3 on a mobile network: the three deliveries, the carrier, a press during the fill, pre-registered

*Written 2026-12-03, before any row.* The release on one Android phone whose sessions cross its own mobile network (4G or 5G)
to a server on the internet. It asks which delivery comes first there and whether the transport's choice matters. Nothing
here has been measured on a mobile network yet; every number below is **derived** or **theory**, labelled.

```text
laptop ── USB (adb reverse 8765) ──▶ phone's Chrome ──── mobile network ────▶ HOST  UDP 4433 WebTransport
  release_round.py                     /?series=dbts_b1-q8-g8&delivery=…         TCP 4433 WebSocket
  page host on 127.0.0.1:8765          &round=TOKEN&steps=…                      TCP 443  the page's files
    each series' metadata and transport file fetched once from https://HOST/      (deploy/README.md)
  ◀── POST each open's result; rows.jsonl, one line an open, HOST and its addresses stripped
```

## What the host serves

The release as `deploy/README.md` runs it (§From an empty host to the internet), with a certificate the phone's Chrome
trusts: a WebSocket cannot pin a hash, and Chromium refuses an unknown root on QUIC. In its `STUDIES`, the three series of
`dbts_b1` that `scripts/demo-series.sh … dbts_b1` writes: `dbts_b1-q8-g8` (the view, 23.2 MB), `dbts_b1` (exact, 107.4 MB)
and `dbts_b1-level` (107.4 MB), each `<id>.sbnd` with its `<id>.metadata.json`. Open: UDP 4433, TCP 4433, TCP 443. The
laptop reads `https://HOST/series/<id>/metadata` and `https://HOST/wt/<id>/dev-transport.json` once at the start; the
phone dials `HOST:4433` only. HOST is an argument, never written in a file of this repository.

## Run it

```bash
lab/devices/release_round.sh mobile HOST            # refuses: no phone, the phone's Wi-Fi on, HOST not answering
lab/devices/release_round.sh mobile HOST --gb 3     # the data the round may spend, default 2 GB
lab/devices/release_round.sh read                   # each round's rows stripped and read, mobile.jsonl among them
```

The same command again goes on from the last whole pair. Before the first open it prints each cell's pairs and the data
they spend; the warm-up (one view open on each carrier, about 46 MB) runs each time the round starts.

## The cells, in priority order

| cell | arms, one pair | after the window fills |
| --- | --- | --- |
| **D**, the delivery | `?delivery=view`; `exact`; `level` | `f106`: one pass to the last frame at a reader's 9.4 slices a second |
| **T**, the carrier | WebTransport; the WebSocket (`?client=ws`), both on the view | `f106` |
| **J**, a press during the fill | Lossless on frame 0 after the fill (`p0`); the same press at the first picture, while the fill runs (`during=p0`) | — |

9.4 slices a second is the readers' pace WINDOW-V1-READER found for DBT. The window is the page's 256 MiB of decoded frames,
15 of `dbts_b1`'s 50 (`round-3-release.md` §What runs); a pass beyond it fetches the rest.

* **Order.** Each block of as many pairs as a cell has arms puts every arm first once, the blocks' orders shuffled from a
  seed the round writes to `OUT/seed` (a moving network is not repeatable, so no arm may always follow another). Pairs are
  short: one open is about a minute at most.
* **Data.** Per pair, from the measured sizes of the series above, a full fill an open (an upper bound: an open fills its
  window and its pass, then closes): D 238 MB, T 46, J 51 (derived). The default 2 GB gives D 6 pairs, T 6, J 4: fewer
  pairs, never smaller cells, each cell a whole number of blocks. During the round each open's own bytes are counted and
  no pair starts past the limit.
* **The network.** Before and after each open, the phone's own report (`dumpsys telephony.registry`, the data SIM): its
  radio technology, the NR state (5G beside LTE), LTE RSRP and NR SS-RSRP in dBm. No operator, cell, band or place is read.
  The round refuses to start, and stops, with the phone's Wi-Fi on.
* **The goodput** of each open: its own bytes over its own session until its fill (`goodputMbps`). A pair's band is its
  fastest open's goodput, the one the link, not the decoder, bound.

## Predictions, before any row

From `claude/link-profiles-map:docs/transport/link-profiles.md` §5 and §6, scaled to the round's window of 15 frames. The
inputs: the view 0.46 MB a frame, the level prefix 0.58, the exact frame 2.15 (measured sizes ÷ 50); the phone's decode a
frame *d*_V 48 ms, *d*_E ≤ 34.8 ms (measured, round 2 on home Wi-Fi), *d*_L ≈ 9 ms (theory, a quarter of *d*_E). *G* is the
band's goodput. The bands are the phone's crossovers on `dbts_b1` (§5): 77 Mbit/s (the view turns decode-bound), 97 (the
level series' bytes pass the view's time), 357 (the exact series passes the view).

| measure | under 77 Mbit/s (LTE's middle, 27) | 77 to 357 (5G sub-6's middle, 218) | 357 and over |
| --- | --- | --- | --- |
| D, first picture | view ≈ level; exact later by (2.15 − 0.46)·8 ÷ *G*: +0.5 s at 27 | the same, +62 ms at 218: under a tenth, a tie | a tie |
| D, the window filled (15 frames) | view first; exact and level ×4.6 its time (bytes: 32.2 MB against 7.0) | view first; exact and level ×1.6 at 218 (1.18 s against the view's decode-bound 0.72) | exact ≈ level ≈ view, exact first above 357 |
| D, the pass at 9.4 a second | the view keeps up above ~35 Mbit/s, the level pictures above ~44; the exact series not under ~163 | view and level keep up; exact steps late under ~163 | all keep up |
| T, carrier | a tie on the fill and the pass; WebTransport's first picture earlier by about one round trip (3 against ~2.1), under a tenth | the same | the same (§6: the WebSocket ahead only where the browser's network thread is at a full core) |
| J, the press | during the fill about ×2 slower: the exact frame's session shares the link with the view's (fair share, theory); 0.64 s alone at 27 | the same ratio, both small | the same ratio |

Why the level series does not fill sooner here: the window's fill counts each frame whole and exact, and a level
series ends exact with the same bytes as the exact series (nothing sent twice). Its gain is the first picture and the
pass's level pictures, not the fill (*theory*; §5's *T*_R is every frame viewable, which the round does not time).

## The rule

`release_read.py`'s, unchanged: per measure, each pair's difference (arm − the view; for J, during − after); the median's
interval from order statistics, at least 95 % (none under six pairs); a difference matters from a tenth of the view's median
(a jump's from one 60 Hz refresh). *Lower* or *higher* past it alone, a *tie* inside it, else *not decided*. Read over every
pair, then again inside each goodput band; a band with under six pairs decides nothing.

**What it changes.** A delivery replaces the view as the default on a mobile network only if, over every pair, its window
fills *lower* and its first picture is not *higher*; otherwise the view stays (Amendment 2's default). T is read against
§6's tie; a WebSocket *lower* on the fill would be the first sign against it. J says whether an ask during the fill needs
its own lane on a mobile network (WINDOW-V1-COMMIT found it does in the cloud).

## The dry run

`lab/devices/release_round.sh dry mobile` runs one block of each cell end to end against a second server on this host:
the three series under one `series-server --root` (`scripts/series-root.sh`), its UDP and TCP through
`lab/scripts/link_impair.py` at 25 ms each way, 30 Mbit/s down and 10 up, its page's files from `server/dev-server.py
--series-dir`; the phone is `fake_adb.sh` with headless Chromium. It shows the kit's path, not a mobile network: one
4-vCPU container, no GPU, Chromium's software decode.

*Ran 2026-12-03 in the cloud, 6 minutes*, one block of each cell (D 3 pairs, T 2, J 2), 19 opens with the warm-up, none
failed; the rows and their read are [`raw/round-3-mobile/dry-stand-in.jsonl`](raw/round-3-mobile/) and
`dry-stand-in-read.txt`. Measured on the stand-in, medians, no interval under six pairs, so nothing is decided:

| measure | view | exact | level |
| --- | --- | --- | --- |
| first picture, ms | 883 | 1 271 | 798 |
| the window filled, ms | 2 697 | 9 246 | 9 359 |
| the pass at 9.4 a second, median wait a step, ms | 189 | 3 514 | 1 586 |
| goodput, Mbit/s | 22.5–23.5 | 27.8–28.1 | 27.7–27.9 |
| data an open, MB (its own count) | 23.2 | 81.3 | 75.9 |

* The kit's path holds end to end: the three deliveries opened from the host's view by `?delivery=`, the WebSocket through the
  relay's TCP, the network report read and kept as numbers, each open's goodput and bytes, the data counted: 693 MB spent against
  the 0.91 GB estimated, so the estimate is an upper bound as meant.
* Against the predictions at ~28 Mbit/s (a check of the arithmetic, not of a mobile network): the exact window took ×3.4 the view's
  (predicted ×4.6 on the wire alone: the fill is timed from the navigation, so the page's start, about 0.6 s in both arms here,
  narrows the ratio; without it, ~8.6 s against ~2.1, ×4.1, derived);
  the exact first picture +386 ms (predicted +0.5 s); the level's first picture before the view's (a quarter-size HTJ2K picture
  decodes faster than AV1 in software here).
* T: the WebSocket ahead on the first picture (−144 ms) and the fill (−322 ms) in both pairs, where §6 predicts a tie or
  WebTransport ahead. Two pairs on a relay in one container decide nothing; the phone's pairs read it.
* J: the press on frame 0 took ~1 s whether the fill ran or had ended (988 and 993 ms): the predicted ×2 did not show on the
  relay. Either the exact frame's session does not wait behind the view's on this relay, or the press landed after most of the
  window's 7 MB: the phone's rows read it.
  (*Corrected 2026-12-03, VIEW-FEEL*: until then the hook read the first picture as frame 0's latest paint, which J's press
  during the fill replaces with the exact frame, so `filling`'s first picture read late; `lab/devices/release-page.js` now keeps
  the first read. The press times above stand; no first picture of J's dry run is quoted.)
* Every step of every pass was over 100 ms in all three arms: this container decodes about one frame per step, so the pass
  measures its decoder, not the link.

## Fixtures and limits

One phone, one network at one place, `dbts_b1` alone (50 frames, 107 MB exact; no larger fixture, LARGE-SERIES-FIND),
Chrome only, one server on one host. A mobile network moves: pairs are read by band, not as a repeatable cell. The data
limit bounds the pairs (2 GB: 16 pairs). Nothing here names a host, an operator, a place or a person.
