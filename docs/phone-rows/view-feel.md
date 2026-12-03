# Which view of `dbts_b1` feels fastest (VIEW-FEEL)

*2026-12-03, VIEW-FEEL (`claude/work-ledger:docs/queue/VIEW-FEEL.md`), the owner's Amendment 10: the view opened first is chosen
for how fast it feels; a coarser quantizer with longer groups is shown beside it. On `claude/eval-release` `c5b811b9b`, with
`claude/device-round-mobile`'s kit brought to it. No default moves.*

## 1 · The arms and the reader

Three AV1 views of `dbts_b1` (50 slices of 2560 × 3328, 10-bit; its exact series 107 MB), each opened in a fresh browser:

| arm | series | bytes of the exact series |
| --- | --- | --- |
| `g1` | Q 8, every frame alone (`dbts_b1-q8-g1`) | 1/4.6 (*measured*, the bundles; §4 prints them) |
| `g8` | Q 8 in groups of 8 (`dbts_b1-q8-g8`), the release's view | 1/4.7 |
| `q24` | Q 24 in groups of 16 (`dbts_b1-q24-g16`) | 1/66 |

The reader, from the first picture on, while the series may still arrive (`during` in `lab/devices/release-page.js`): a jump to
slice 45, a jump to 20, a scroll to the last slice at 9.4 slices a second (106 ms a step), a scroll back to the first at 25 a second
(40 ms a step); then the window's fill, and every frame of the series arrived (90 s at most). Measures per open, as
`lab/devices/release_read.py` reads them: the first picture; each jump's time to its picture; per scroll the median and longest
wait of a step for its picture (or a later one), the steps over 100 ms, the slices passed unpainted, and the last step's wait;
the window's fill; every frame arrived.

## 2 · The phone's command (the owner's machine, Wi-Fi)

```bash
lab/devices/feel/series.sh                 # once: demo-series/ with the four dbts_b1 series (about 7 minutes on 4 cores)
lab/devices/release_round.sh feel          # the phone on the same Wi-Fi, by USB: 12 rounds of the three views, 25 minutes at most
lab/devices/release_round.sh read          # the read, and the stripped rows into docs/phone-rows/raw/round-3-feel/
```

The phone: on the laptop's Wi-Fi, USB debugging allowed, charging, unlocked, power saving off; the command prints the one firewall
line to run first (UDP and TCP 4433–4436). Each round opens the three views once, each first in turn; the same command again goes
on where it stopped. Its dry run is `lab/devices/release_round.sh dry feel` (§4).

## 3 · Predictions, before any counted row

*Theory*, from figures already measured: the phone decodes a `dbts_b1` view frame in 133–135 ms on each of 3 decoders, ~21 a second
(`docs/client/evidence/fill-bound-on-phone.md`); on one cloud container on loopback, one run each, first picture 610 / 548 / 474 ms,
every slice 4.6 / 4.6 / 3.7 s, a jump 201 / 463 / 234 ms for `g1` / `g8` / `q24` (`client/README.md`, the 23 series' table).
A ratio is against `g8`; a difference *matters* past a tenth of `g8`'s median, or a refresh (17 ms) for a wait, or one step.

| | unshaped (decode-bound) | LTE by the relay (50 Mbit/s, 38 ms, 0.1 % loss) |
| --- | --- | --- |
| first picture | all three tie | `q24` first; `g1` and `g8` tie |
| jump to 45, to 20 | `g1` fastest (one decode), `q24` between, `g8` slowest (up to 8 decodes) | during the fill: `q24` fastest (its group arrives soonest) |
| scroll 9.4 a second | `g1` and `g8` keep up (median wait under 2 refreshes); `q24` ties | `q24` keeps up; `g1` and `g8` wait on the wire past the held part |
| scroll back 25 a second | groups lose: every step back decodes from its keyframe; `g1` passes the fewest unpainted | the same, `q24` worst on slices passed (groups of 16) |
| the window's fill, every frame | `q24` ×0.8, `g1` ties `g8` | `q24` ×0.3–0.6 (the wire, 1.6 MB against 23); `g1` ties `g8` |
| the decoder slowed to the phone's 135 ms | every measure of `g8` and `g1` slower by up to ×1.3; `q24` the least | wire-bound arms move least |
| `?window=v0` | ties on first picture; no measure better by a tenth (WINDOW-V0-TIMED refused it on a far jump) | the same |

Refuted where a decided ratio falls on the other side of 1 from the table.

## 4 · Runs

*Filled in as the rows land.*

## Fixtures and limits

`dbts_b1` alone (one DBT volume, CC BY 4.0): one size of frame, 50 slices; no ultrasound, no colour. The cloud's rows: one
4-core container, headless Chromium, SwiftShader, software AV1 decode; links by a userspace relay, none a radio. The phone's
pace is imitated by a floor on each decode, not by a phone's decoder or memory.
