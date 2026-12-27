# A larger first flight under `cubic-restart`: what the reader gets (2026-12-27)

**Measured**, by the protocol pushed first (`claude/work-ledger` `24033bbdf`); rows `lab/release-whole/rows/first-flight-{cellular,wifi}.jsonl`
on `claude/first-picture-under-cubic-restart` (`704fd286c` cellular, `12cfec2f0` Wi-Fi); harness `lab/release-whole/run.mjs` with one change (an arm's server flags).
One server build, `claude/release-next` `edf816bd5`; four arms, read off every row's banner: `iw12k` `transport=congestion=cubic-restart` (the shipped default, 12 000 B);
`iw38k` `initial_window=38400,congestion=cubic-restart`; `iw240k` `initial_window=240000,congestion=cubic-restart`; `bbr` `congestion=bbr` (its own 240 000 B).
5 rounds a link, the 12 visits a round in a seeded order. Cellular: 60 visits, 0 void. Wi-Fi: 60, 2 void (relay late p99 3.8 and 1.65 ms: the host near its edge).

## Cellular (103/19 Mbit/s, 46 ms RTT, 100 ms queue): medians, ms; paired difference against `iw12k` (pairs better)

| read | `iw12k` | `iw38k` | `iw240k` | `bbr` |
|---|---|---|---|---|
| first picture, open | 621 | 541 (−78, 5/5) | **419** (−202, 5/5) | 474 (−132, 4/5) |
| first picture, jump visit | 623 | 536 (−85, 5/5) | **422** (−203, 5/5) | 489 (−130, 5/5) |
| first picture, scroll visit | 627 | 539 (−88, 5/5) | **421** (−208, 5/5) | 482 (−138, 5/5) |
| jump to frame 64 | 316 | 314 (−7) | 305 (−11) | 739 (+423, worse 4/5: **loss**) |
| scroll steps shown in time, of 63 | 63 | 63 | 63 | 42 (−21, worse 4/5: **loss**) |
| wait at the scroll's stop | 3 | 3 | 4 | 3 |
| fill, open | 5317 | 5234 | 5113 (−204, 3.8 %: under the rule's 10 %) | 5251 |

`iw240k` against `bbr`: first picture −58 ms in the open cell (5 of 5 pairs), −67 and −61 in the other two; jump −427; `bbr`'s first pictures
spread to 655 ms, `iw240k`'s stay within 406–464.

## Wi-Fi (218 Mbit/s, 10 ms RTT)

First picture, open: 327 / 301 / 282 / 277 ms (`iw12k` / `iw38k` / `iw240k` / `bbr`). Every arm's gap to `iw12k` is under 50 ms, as predicted: no gain or loss by the rule.
Jump 199 / 201 / 192 / 156 ms; scroll 63 of 63 in every arm.

**Every arm**: every frame exact in every counted visit; one dial a visit; bytes sent per byte needed 1.06 (open, scroll) and 1.13 (jump) on cellular, 1.09 and 1.20 on Wi-Fi, in all
three `cubic-restart` arms; `bbr`'s scroll on cellular 1.70, its jump 1.49 (*corrected 2026-12-27, RELAY-BYTES-BALANCE*: 1.02, 1.09–1.13 and 1.18 were bytes delivered past the relay's queue; sent adds what it dropped, derived, `docs/queue/RELAY-BYTES-BALANCE/page.md`).

**Predictions** (*derived*, pre-registered): `iw38k` −50 to −100 ms: −78, held. `iw240k` −100 to −190: −202, 12 ms past the band. `iw240k` within 50 ms
of `bbr`: it is 58 ms *faster*. Not refuted: `iw240k` gains the first picture and loses neither jump nor scroll.

**Not measured here**, and where a 240 000 B flight could cost: the pause and restart cells (`cubic-restart` restarts from the initial window
after a silence, so a 15 s idle would also send 240 000 B at once); a link whose queue is shallower than 240 000 B (this relay's holds 1.29 MB), where
the first flight could lose packets; a phone. *Corrected 2026-12-27 by FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE (its `page.md`), read from the source:*
`cubic-restart` restarts only on a loss that closes a silence, never on an idle spell (`server/src/transport/restart.rs` `on_sent`); ~~and this
relay's queue was 50 packets, not 1.29 MB~~ (*retracted 2026-12-27, FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE-FIX*: `link_impair.py` then dropped
`--queue-pkts` beside `--queue-ms`, so this page's 1.29 MB was right). Both cells were then run behind 1.29 MB, and queues of 10 and 32 packets
behind 10 and 32 indeed (that page's §Behind 10 and 32 packets): `iw240k` loses in none; behind 10 packets no `cubic-restart` arm fills in 60 s. **Limits**: one 4-core cloud container, headless Chromium, software WebGL, a userspace relay on loopback;
one synthetic series of 0.97 MB a frame; times compared only between these interleaved arms, never given as a phone's.

## For the owner, in plain words

Under PR 959, a fresh visit's first picture on a phone-like cellular link is late because the server starts by sending 12 000 bytes and waits
for replies before sending more; a frame is about 1 MB, so that costs several round trips. Letting it start with 240 000 bytes, still on
PR 959's controller, brings the first picture from 621 to 419 ms, a fifth of a second sooner, and even 58 ms sooner than `bbr`. It kept
PR 959's fast jump and smooth scroll, and every frame stayed exact. 38 400 gets about 40 % of that gain. On Wi-Fi the difference is too small to notice.
The word asked: **the initial window under `cubic-restart`: 240 000, 38 400, or keep 12 000** (today `--initial-window-bytes 240000` gives it
without a build). Before 240 000 becomes the default, its cost after an idle pause and on a shallow-queue link is still to be measured.
