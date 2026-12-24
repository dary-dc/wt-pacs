# grey420

8-bit grey coded as full-range 4:2:0 with mid-grey chroma instead of 4:0:0, so Firefox's WebCodecs returns it
exactly (row XENGINE: Firefox refuses monochrome, and expands limited-range grey on its way to RGB). Queue row 80
(GREY420) of [`docs/av1/queue.md`](../../../../docs/av1/queue.md); the decision is in
[`docs/av1/payload-format.md`](../../../../docs/av1/payload-format.md) §8-bit grey as 4:2:0. Run it at `55da266aa`:
`--grey8 420` and every decoder's 4:2:0 grey have since left the ingest and the client.

```bash
lab/av1/tools/tools.sh && VARIANTS=simd client/decode/wasm/dav1d/build.sh
client/decode/wasm/fetch_openjph.sh
FRAMES=1 OUT_ROOT=/tmp/x lab/scripts/gen_htj2k_fixtures.sh g160      # builds ojph_compress once
client/transport/ts/build.sh
lab/av1/fetch_data.sh usb_cine usb_still
P=lab/av1/.venv/bin/python W=lab/.av1-work/grey420
for s in usb_still usb_cine; do
  $P lab/av1/tools/ingest_coded.py lab/.av1-build lab/av1/data/$s $W/ingest/$s.mono
  $P lab/av1/tools/ingest_coded.py lab/.av1-build lab/av1/data/$s $W/ingest/$s.420 --grey8 420
  $P lab/av1/tools/ingest_coded.py lab/.av1-build lab/av1/data/$s $W/ingest/$s.htj2k --codec htj2k
done
$P lab/av1/delivery/grey-420/make_frames.py $W/ingest $W/frames usb_cine usb_still
export FIREFOX_PATH=.../FirefoxApp/firefox   # Firefox 157.0.1 as lab/av1/bytes/jpeg-xl/README.md installs it; the binary, not conda's launcher
node lab/av1/exact/engines/run.mjs --rounds 10 --throttles 1,4 --engines chromium,firefox --frames $W/frames --out decode.json
for r in $(seq 0 9); do
  NODE_PATH=$(npm root -g) node lab/av1/delivery/total-time/run.mjs --frames $W/frames --engines chromium,firefox \
    --variants htj2k,mono,420 --rounds 1 --first-round $r --out total.jsonl
done
NODE_PATH=$(npm root -g) node lab/av1/delivery/total-time/run.mjs --frames $W/frames --engines chromium,firefox --variants htj2k,mono,420 --summary --out total.jsonl
```

**Series.** The two 8-bit grey series the lab holds, every frame: the breast ultrasound cine (`usb_cine`,
64 × 512²) and the stills (`usb_still`, 29 × 276×305). **Variants**, each written by `ingest.py` (optimized
representation, cpu0) and checked exact natively before it is written: `htj2k`, the served profile; `mono`,
today's 4:0:0; `420`, `--grey8 420`. In the decode harness `mono.d` and `420.d` are the same payloads with
`VideoDecoder` removed, so dav1d-WASM. Each variant reaches the decoder the product picks: in Chromium both AV1
variants go to WebCodecs; in Firefox `mono` fails its `g8` probe and goes to dav1d-WASM, `420` passes `g8f`.

**Pins.** Chromium 141 (Playwright 1.56.1's), Firefox 157.0.1 (conda-forge `firefox-157.0.1-hee9eb32_0.conda`,
SHA-256 `f1b53de2…4d7127f35`, micromamba 2.9.0 SHA-256 `8761c382…f13040dd`), libaom 3.15.1, dav1d 1.5.4 and
dav1d-WASM as `lab/av1/tools/tools.sh` and `client/decode/wasm/dav1d/build.sh` pin them, OpenJPH as `client/decode/wasm/fetch_openjph.sh` pins it. Nothing
fetched, built or generated is committed.

## Bytes

| series | HTJ2K, B | 4:0:0 / HTJ2K | 4:2:0 / HTJ2K | 4:2:0 / 4:0:0 | a frame |
| --- | --: | --: | --: | --: | --: |
| `usb_cine` | 4 992 262 | 0.8886 | 0.8903 | **1.00199** | +138 B |
| `usb_still` | 1 322 469 | 1.0013 | 1.0036 | **1.00225** | +103 B |

The chroma costs a constant ~100–140 B a frame: +0.20–0.23 % here, against row XENGINE's +0.07 % on the
ultrasound's 760×421 green plane at libaom's default tuning.

## Decode (2026-10-07)

`lab/av1/exact/engines`'s harness: the product's decoder worker, one frame at a time after a warm-up frame, every frame
hashed against its source's checksum; 10 rounds, each engine × throttle cell a fresh browser in a Williams order,
sets and variants rotated inside it. **Every frame exact in every cell: 18 600/18 600** (93 frames × 5
variants × 2 engines × 2 throttles × 10 rounds). ms a frame, median of round medians [range]; then 4:2:0 over 4:0:0 through the decoder the product picks,
median of round-paired ratios [range], rounds slower:

| engine | | series | HTJ2K | 4:0:0 (product) | 4:2:0 (product) | 4:2:0 / 4:0:0 |
| --- | --- | --- | --: | --: | --: | --: |
| Chromium | 1× | `usb_cine` | 3.43 | 11.4 WebCodecs | 12.1 WebCodecs | 1.07 [0.93–1.15] 9/10 |
| | | `usb_still` | 1.32 | 7.38 WebCodecs | 7.86 WebCodecs | 1.06 [0.96–1.15] 7/10 |
| | 4× | `usb_cine` | 10.6 | 32.2 WebCodecs | 35.5 WebCodecs | 1.11 [1.04–1.17] 10/10 |
| | | `usb_still` | 1.53 | 20.4 WebCodecs | 21.8 WebCodecs | 1.07 [0.97–1.14] 7/10 |
| Firefox | 1× | `usb_cine` | 2.94 | 13.7 dav1d-WASM | 14.2 WebCodecs | 1.04 [0.95–1.21] 7/10 |
| | | `usb_still` | 1.54 | 7.98 dav1d-WASM | 8.33 WebCodecs | 1.03 [0.73–1.21] 6/10 |
| | 4× | `usb_cine` | 10.9 | 55.9 dav1d-WASM | 36.2 WebCodecs | **0.66** [0.60–0.76] 0/10 |
| | | `usb_still` | 3.57 | 30.7 dav1d-WASM | 19.8 WebCodecs | **0.63** [0.61–0.78] 0/10 |

* **In Chromium 4:2:0 is a cost**: WebCodecs decodes and copies the constant chroma, 6–11 % a frame. Through
  dav1d-WASM alone (`420.d` against `mono.d`) it is 9–15 %, the chroma's decode plus the reader's check that every
  chroma sample is mid-grey.
* **In Firefox it buys WebCodecs, which pays only on a slow CPU**: 0.63–0.66 of dav1d-WASM's time at 4×, and
  1.03–1.04× at 1×, where the RDD process's texture upload and `BGRX` copy outweigh the faster decode.
* AV1 stays 3–15× HTJ2K's decode in both engines either way.

A first run of the same 10 rounds gave the same verdicts at times about 10 % longer; it was replaced because conda's
`firefox` launcher is a script that a kill leaves running, so a Firefox could outlive its cell. This run launched
`FirefoxApp/firefox` itself.

One decoder at a time on four cores: nowhere near the host's saturation. Containers, not phones.

## Total time (2026-10-07)

`lab/av1/delivery/total-time`'s harness: each series filled whole through the downloader against the real server behind the
relay, the browser on three cores and the relay on the fourth, Chromium on row TOTAL's five links and Firefox on
the three it can dial (below). 17 rounds, each engine's cells in a Williams order, the engines taking turns to go
first; 265 of 1 632 visits `VOID` (the relay's own timing) and dropped, **n = 7–17 a cell and variant. Every frame
that reached the page was exact, 75 760 of 75 888**; the other 128 are two Firefox visits that got no frame at all
(one dial timeout at 50 Mbit, one fill that never ended). Seconds to every frame on the page, HTJ2K's median; then
medians of round-paired ratios, 1× · 4×:

| engine | series | link | HTJ2K, s | 4:0:0 ÷ HTJ2K | 4:2:0 ÷ 4:0:0 |
| --- | --- | --- | --- | --- | --- |
| Chromium | `usb_cine` | 5 Mbit | 8.22 · 8.22 | 0.891 · 0.893 | 1.002 · 1.003 |
| | | 20 Mbit | 2.18 · 2.19 | 0.900 · 0.910 | 1.003 · 1.002 |
| | | 50 Mbit | 1.02 · 1.04 | 0.928 · 1.058 | 1.013 · **1.034** (14/15 slower) |
| | | LTE | 2.14 · 2.13 | 0.907 · 0.977 | 1.003 · **1.034** (10/11) |
| | | Wi-Fi | 2.81 · 2.84 | 0.895 · 0.901 | 1.001 · 0.999 |
| | `usb_still` | 5 Mbit | 2.24 · 2.25 | 1.009 · 1.016 | 1.003 · 1.004 |
| | | 20 Mbit | 0.68 · 0.68 | 1.010 · 1.045 | 1.004 · 1.004 |
| | | 50 Mbit | 0.47 · 0.46 | 1.011 · 1.064 | 1.005 · 1.016 |
| | | LTE | 0.67 · 0.76 | 0.998 · 1.039 | 1.002 · 0.988 |
| | | Wi-Fi | 0.81 · 0.81 | 1.012 · 1.040 | 1.004 · 1.014 |
| Firefox | `usb_cine` | 50 Mbit | 1.02 · 1.02 | 0.957 · 1.837 | 1.022 · **0.755** (0/13 slower) |
| | | LTE | 1.96 · 1.80 | 0.926 · 1.024 | 0.985 · **0.867** (0/9) |
| | | Wi-Fi | 2.81 · 2.81 | 0.903 · 0.936 | 0.991 · 0.990 |
| | `usb_still` | 50 Mbit | 0.47 · 0.47 | 1.075 · 1.407 | 1.028 · 1.018 |
| | | LTE | 0.77 · 0.63 | 1.025 · 1.429 | 0.997 · **0.741** (0/5) |
| | | Wi-Fi | 0.82 · 0.84 | 1.009 · 1.120 | 1.009 · 0.954 |

* **Chromium pays for 4:2:0 on every cell where it differs.** Where the wire is the clock it is the bytes,
  +0.2–0.5 %, slower in most rounds (16/16 on the cine at 5 Mbit). At 4× on the two fast links the cine's fill
  is 3.4 % longer, slower in 24 of 26 rounds: WebCodecs decoding the chroma is the clock there.
* **Firefox gains only where a slow CPU meets a fast link**: at 4× the cine fills in 0.755 of its 4:0:0 time on
  50 Mbit and 0.867 on LTE, the stills in 0.741 on LTE (n = 5 pairs) — dav1d-WASM was the clock and WebCodecs
  takes it off. At 1×, and on Wi-Fi, ±3 %. The first frame is 13 ms later at 1× and 72 ms sooner at 4× (medians).
* 8-bit grey AV1 against HTJ2K, either form: the cine fills in 0.89–0.93 of HTJ2K's time wherever the wire is
  the clock, the stills within 1–2 %; at 4× on fast links HTJ2K wins (Chromium 1.04–1.11; Firefox 4:0:0 up to 1.84, 4:2:0 up to 1.44).
* **Saturation**: at 4× on 50 Mbit and LTE the browser's three slowed cores are the clock for every AV1 variant; nothing
  past that is claimed. Containers, not phones.

**Firefox and the fixed-rate links.** On the relay's fixed 5 Mbit link every Firefox dial failed, and on 10, 20 and
30 Mbit some did: Firefox completes its side of the handshake and sends the session's `CONNECT`, but the server
never finishes the QUIC handshake (no connection driver starts in its debug log), and the downloader's 5 s dial
deadline closes it, five tries running. Chromium dials every link. Not this row's to fix; Firefox's fills here are
on 50 Mbit, LTE and Wi-Fi only. *Corrected 2026-10-09:* the QUIC handshake did complete; the server never wrote its
SETTINGS for a ClientHello split across two datagrams, a server bug since fixed
([`docs/transport/transport-conclusions.md`](../../../../docs/transport/transport-conclusions.md) §3 Firefox's dial on a slow link).

**Checked.** The reader's new paths each failed a test when broken: dav1d-WASM refusing 4:2:0, a wrong mid
value, three planes returned for grey (`av1.test.mjs`); no range check, no R = G = B check, no grey from RGB, and
the `g8f` layout read as `g8` (`av1.test.mjs`); the chroma check always passing let YUV colour through in both
decoder paths (`dispatch-rig.ts`, 2 of 750 failed).
