# Which view of `dbts_b1` feels fastest (VIEW-FEEL)

*2026-12-03, VIEW-FEEL (`claude/work-ledger:docs/queue/VIEW-FEEL.md`), the owner's Amendment 10: the view opened first is chosen
for how fast it feels; a coarser quantizer with longer groups is shown beside it. On `claude/eval-release` `c5b811b9b`, with
`claude/device-round-mobile`'s kit brought to it. No default moves.*

## 1 · The arms and the reader

Three AV1 views of `dbts_b1` (50 slices of 2560 × 3328, 10-bit; its exact series 107 MB), each opened in a fresh browser:

| arm | series | bytes of the exact series |
| --- | --- | --- |
| `g1` | Q 8, every frame alone (`dbts_b1-q8-g1`) | 23.5 MB, 1/4.57 (*measured*, the bundles, `lab/devices/feel/series.sh`) |
| `g8` | Q 8 in groups of 8 (`dbts_b1-q8-g8`), the release's view | 23.2 MB, 1/4.63 |
| `q24` | Q 24 in groups of 16 (`dbts_b1-q24-g16`) | 1.63 MB, 1/66.0 |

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

## 4 · The cloud's run

*2026-12-03 14:49–15:48 UTC, `lab/devices/feel/cloud.sh docs/phone-rows/raw/view-feel 8` on `claude/view-feel` `09f3b3d04` with
`decode-floor.patch` applied (its lever unset), headless Chromium 158, SwiftShader, 4 cores. Cell C: the three views, each again
under `?window=v0`, and `g8` twice (the A/A), 7 opens a round in a turning order, a fresh browser each; 8 rounds on each link, the
two links' rounds alternated. 112 opens, none failed. Rows: [`raw/view-feel/`](raw/view-feel/) (`open-plain/`, `lte-plain/`);
the read: `raw/view-feel/read.txt` (`lab/devices/feel/read.py`). Every number is **measured** here: a paired ratio to `g8`,
median [its 95 % interval], decided where the difference's interval lies past the tenth (or the refresh, or one step).*

**Where the host saturates.** On its decoders. A view frame of `dbts_b1` decoded in 294 ms (median of the opens' means;
`g1` 282, `g8` 323, `q24` 241) on each of 3 decoders, against the phone's 133–135 ms: this container is **about twice as slow
as the phone** at decoding, so every arm here is more decode-bound than the phone, and the 135 ms floor the brief asks for
changes nothing (the lever works: at 600 ms every decode read 600). Every step of every scroll, in every arm and on both links,
waited over 100 ms: the scrolls measure this decoder, not a reader's phone, and no claim is made of a phone's scroll.

**Unshaped** (decode-bound), `g8`'s medians and the others against it:

| measure | `g8` | `g1` ÷ `g8` | `q24` ÷ `g8` |
| --- | --: | --- | --- |
| first picture | 828 ms | ×1.02, n.d. | ×0.89 [0.75–1.17], n.d. |
| jump to 45 (during the fill) | 1 760 ms | **×0.47** [0.34–0.67] | **×1.72** [1.55–2.24] |
| jump to 20 | 1 258 ms | **×0.53** [0.38–0.78] | **×0.12** [0.10–0.15] |
| scroll at 9.4 a second: longest wait | 900 ms | ×0.72, n.d. | **×0.31** [0.28–0.38] |
| scroll at 9.4 a second: slices passed unpainted | 18 | ×1.00, n.d. | **×0.54** [0.44–0.69] |
| scroll back at 25 a second: median wait | 377 ms | ×3.03 [1.01–3.78], n.d. | **×0.63** [0.21–0.82] |
| scroll back at 25 a second: the last step's wait | 833 ms | ×0.99, n.d. | **×0.31** [0.18–0.49] |
| the window's fill | 2 775 ms | ×1.14, n.d. | **×1.41** [1.31–1.73] |
| every frame arrived | 5 470 ms | ×0.96, n.d. | **×0.15** [0.14–0.20] |

**LTE by the relay** (50 Mbit/s, 19 ms each way, 0.1 % loss): the same picture. `q24`'s first picture ×0.81 [0.76–0.93] (n.d.:
the difference is not past a tenth); `g1` jumps to 20 ×0.38, `q24` ×0.12; `q24`'s scrolls ×0.30–0.55 on waits and ×0.42 on slices
passed at 9.4 a second; `g1`'s fast scroll back **×2.50** [1.89–3.67] on the median wait and ×1.32 on the longest, decided
*higher*; every frame arrived: `g8` 7 992 ms, `q24` **×0.12**; `q24`'s window fill ×1.16, n.d.

**The A/A**: `g8` again against `g8`, n.d. on every measure on both links (medians ×0.72–1.11), no decision: the spread is
what the intervals above already carry.

**`?window=v0`**, each view against itself: n.d. on every measure but one, on both links. Unshaped, every frame arrived
×0.11 (`g1`), ×0.09 (`g8`), ×0.39 (`q24`), decided *lower*: v0 asks the whole series at once where today's window paces the
rest with the reader. On LTE the same measure is not decided (`g1` ×1.40 [0.45–2.40], `g8` ×0.93). No reader's measure moves.

**The predictions, read** (§3):

* First picture: **held** unshaped (all n.d.); on LTE `q24` first, **not decided** (×0.81, under a tenth).
* Jumps: `g1` fastest **held**; `q24` between **refuted**: slowest to 45 (its 16-frame group decoded from its key frame, ×1.72),
  fastest to 20 (already arrived, ×0.12).
* Scroll at 9.4 a second, every arm keeps up: **refuted** by this host's decoder (every step over 100 ms); `q24` waits least.
* Scroll back at 25 a second, groups lose and `g1` passes the fewest: **refuted**: `q24` is best on every wait, `g1` worst on
  the median wait (×2.5–3.0) with the same slices passed.
* The window's fill, `q24` ×0.8 unshaped: **refuted**, ×1.41 slower (sixteen-frame groups decode in order on three decoders).
  Every frame arrived, `q24` ×0.3–0.6 on LTE: **refuted low**, ×0.12.
* The floor: not run (above). `?window=v0` no better on any measure: **refuted** on one, every frame arrived unshaped; held on
  every reader's measure.

## 5 · The answer

*From one container's decoder and a relay, not from a phone; the phone's command of §2 decides.*

* **Which feels fastest, on Wi-Fi and on a mobile link: `q24` (Q 24 in groups of 16)** for a reader who reads through and turns
  back, on both links: the same first picture, a third of the longest wait, half the slices passed unpainted, and the whole series
  in hand in 0.8–1.0 s against 5.5–8.0 s. It loses on one move: a jump into the middle of a group not yet decoded (to 45: ×1.7,
  3.1 s here), and its window fills ×1.2–1.4 later. **`g1` (Q 8, every frame alone)** is the fastest jump (×0.4–0.5) and the
  slowest fast scroll back (×2.5–3.0). **`g8`, today's view, is best on no decided measure.** On a mobile link `q24`'s advantage
  grows with the wire (1.6 MB against 23); on these rows the link barely moved it, because this host's decoder is the bound.
* **What Q 24 costs in the picture** (`docs/av1/snr-preview.md` §3b, `dbts_b1`, PSNR all-sample, median frame, *derived* there
  from the quality-metrics rows): **45.2 dB at Q 24 against 51.9–52.1 dB at Q 8**, 6.7–6.9 dB less; Q 8 is the highest rung at
  which every frame's error stays within its noise on `dbts_b1` (the same file, §3a, anchor (a)), so Q 24 is past what the noise
  rule allows. Its SSIM and noise-rule figures at Q 24 on `dbts_b1` are
  not in the repository: not measured here (the brief asks for no new study).
* **Not known:** how a phone's decoder (twice as fast here, hardware or not) changes the scrolls; whether `q24`'s ×1.7 far jump
  holds where decodes take half the time; a real Wi-Fi or radio link; any series but `dbts_b1`. No default moves.

## Fixtures and limits

`dbts_b1` alone (one DBT volume, CC BY 4.0): one size of frame, 50 slices; no ultrasound, no colour. The cloud's rows: one
4-core container, headless Chromium, SwiftShader, software AV1 decode; links by a userspace relay, none a radio. The phone's
pace is imitated by a floor on each decode, not by a phone's decoder or memory.
