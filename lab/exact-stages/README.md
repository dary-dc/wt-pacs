# The exact frame's latency, by stage

On the one phone measured, the exact frame took **216.5 ms** from the *Lossless* press to *✓ Lossless* on `dbts_b1`
(126.5 ms on `dbts_a1`), against 80–130 ms predicted (**measured**, cell 2's C1,
`claude/phone-run-2:docs/phone-rows/next-round-results.md`; `docs/decisions/phone-decode-route.md` §4 on
`claude/reviews-2026-11-28`, "unexplained, so every latency below is a floor"). The prediction was "the ask in ~0.04 s
plus one HTJ2K decode" (`next-round.md` §Cell 2), the decode 40.4 ms on one decoder. This cell splits the same span at
the stamps the client already takes, so the next phone round can say where the other ~0.1 s goes. Queue row
EXACT-FRAME-STAGES (`claude/work-ledger:docs/queue-2026-11-30.md`); this file is its cloud part.

```bash
PATH=$PWD/lab/av1/.venv/bin:$PATH scripts/demo-series.sh OUT dbts_b1      # the pair: dbts_b1 exact and dbts_b1-q8-g8
cargo build --release -p series-server
node lab/exact-stages/run.mjs OUT dbts_b1-q8-g8 --loads 10 --out rows.jsonl   # scripts/demo-pair.sh serves it
node lab/exact-stages/summary.mjs rows.jsonl
```

`--link "OPTIONS"` puts both sessions through `lab/scripts/link_impair.py`, as `client/viewer/demo-check.mjs` does.
On a phone, the page's `?stages=1` records the same; the runner's steps are a reader's (§Procedure).

## Procedure

A fresh browser context a load (an empty OPFS, so every exact frame comes from the wire, not the cache), the view's
fill to its end, then **three presses**: frames n/2, n/4 and n − 2 (25, 12, 48 on `dbts_b1`), each stepped to with the
slider, 500 ms of rest, `l`, *✓ Lossless*, 300 ms, `l` back to the view. The first press of a load is the phone's C1
(one press a load); the second and third find the exact series' decoder, its WebAssembly and the paint's exact-frame
path already used once.

## Stages

`?stages=1` (lab only: `lab/viewer/levers.js`, `hooks.js`) loads `stages-view.js` beside the controller in the view
worker. It wraps the exact client's `requestFrame` and the controller's `paint`, and reads the stamps the downloader
and the decoder already put on every frame (`client/transport/downloader.js` `record`, `landed`, `dispatch`;
`client/decode/decoder.js` `decode`). Every time is `now()`, epoch ms the page and its workers share
(`client/view/clock.js`). The press is the keydown's own `timeStamp`; the label, the `#quality` element's write.

| stage | from | to |
| --- | --- | --- |
| page to controller | keydown | `requestFrame` called in the view worker |
| controller to downloader | that | the downloader's record of the ask (`stamps.ask`) |
| wire | `stamps.ask` | the frame's last byte (`stamps.lastByte`): the ask's trip, the server's read and the bytes |
| queued for the decoder | last byte | `stamps.dispatched` (the exact series has one decoder) |
| to the decoder | dispatched | `stamps.decodeStart`, in the decoder's worker |
| decode and check | `decodeStart` | `decodeEnd`: the HTJ2K decode and the XXH3-64 of the decoded samples |
| decoder to controller | `decodeEnd` | `requestFrame` resolved in the view worker |
| to the paint | resolved | the paint's start |
| paint | its start | its end (the upload and draw as `paint` awaits them) |
| paint to label | the paint's end | *✓ Lossless* written on the page |

Not split: the first byte (no stamp; the wire stage holds the round trip, the server's read and the transfer), and the
check from the decode (one stamp around both; the check's share is **theory** below).

## Theory, written before the data (2026-12-03)

Sizes: a `dbts_b1` frame is 2560 × 3328 samples at 2 bytes, 17.0 MB decoded; its HTJ2K frame about 2.18 MB (the middle
16 frames are 34,929,162 B, **measured** by PHONE-BUILD-M17).

* **Wire**, phone: 2.18 MB × 8 ÷ ≥ 568 Mbit/s ≥ 31 ms plus a round trip of ~2 ms (**derived**, the link's lower bound
  from cell 2). Loopback here: 10–40 ms (**theory**: the transfer is the browser's QUIC receive path, not the link).
* **Decode and check**: the decode 40.4 ms on the phone's one decoder (**measured**, cell 1, in memory, warm); in a
  fill 52–114 ms (**measured**, cell 2's B). The check hashes 17.0 MB; at 2–5 GB/s for XXH3 in WebAssembly that is
  3–9 ms (**theory**; no measurement in this repository).
* **Cold start**. The phone's C1 pressed once a load, so its every decode was the exact series' decoder's **first**.
  V8 tiers WebAssembly up lazily: "compiling only those functions with TurboFan that actually get executed multiple
  times", and "all functions that never qualify for TurboFan compilation get compiled with Liftoff at startup"
  (v8.dev, *WebAssembly Dynamic Tiering ready to try in Chrome 96*, **source**). A first decode also grows the
  decoder's memory to hold a 17 MB picture, and a first paint of a 16-bit frame may build the program and texture for
  that format. So the first press should pay more than the next two (**theory**).
* **Paint**: uploading 17.0 MB as a texture and drawing it; here on SwiftShader (software), 10–40 ms (**theory**).
* **Hops**: each message between threads under 2 ms (**theory**).

Predicted here, loopback: presses 2 and 3 total 70–150 ms; **press 1 slower than both later presses of its load in at
least 8 of 10 loads** if cold start explains part of the phone's excess, and that excess named by stage. If press 1
is not slower, cold start is not the phone's missing ~0.1 s and the wire or the paint is next.

## Fixtures and limits

One volume (`dbts_b1`, 50 frames, 10 of 16 bits, one dataset), its view at Q 8 G 8, three frames a load. One 4-core
cloud container, headless Chromium with SwiftShader (no GPU), loopback with no impairment unless `--link`: the host
is not a phone, so stage times here locate the excess; they do not reproduce the phone's numbers.
