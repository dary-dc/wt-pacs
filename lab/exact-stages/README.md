# The exact frame's latency, by stage

On the one phone measured, the exact frame took **216.5 ms** from the *Lossless* press to *✓ Lossless* on `dbts_b1`
(126.5 ms on `dbts_a1`), against 80–130 ms predicted (**measured**, cell 2's C1,
`claude/phone-run-2:docs/phone-rows/next-round-results.md`; `docs/decisions/phone-decode-route.md` §4 on
`claude/reviews-2026-11-28`, "unexplained, so every latency below is a floor"). The prediction was "the ask in ~0.04 s
plus one HTJ2K decode" (`next-round.md` §Cell 2), the decode 40.4 ms on one decoder. This cell splits the same span at
the stamps the client already takes, so the next phone round can say where the other ~0.1 s goes. §Result has the cloud's answer. Queue row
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

## Result, 2026-12-03 (loopback, 10 loads × 3 presses, every frame exact)

`rows/loopback.jsonl`; `node lab/exact-stages/summary.mjs rows/loopback.jsonl`, ms, median (range), **measured**:

| stage, ms | press 1, n=10 | press 2, n=10 | press 3, n=10 |
| --- | --- | --- | --- |
| page to controller | 5.9 (1.5–58.9) | 1.0 (0.6–2.0) | 47.9 (0.7–108.3) |
| controller to downloader | 0.8 (0.3–8.1) | 0.3 (0.1–3.3) | 0.2 (0.1–3.4) |
| wire (ask to last byte) | 33.1 (18.7–47.3) | 16.1 (8.4–35.3) | 15.8 (7.7–28.3) |
| queued for the decoder | 0.6 (0.5–0.9) | 0.1 (0.1–0.2) | 0.1 (0.0–0.2) |
| to the decoder | 3.6 (1.9–8.7) | 2.1 (1.0–4.2) | 3.0 (1.2–6.9) |
| decode and check | **192.0** (128.4–307.7) | 62.1 (40.2–87.4) | 53.8 (39.7–142.7) |
| decoder to controller | 1.0 (0.3–7.3) | 0.3 (0.2–0.4) | 0.2 (0.2–0.7) |
| to the paint | 0.1 (0.1–0.2) | 0.0 (0.0–0.1) | 0.0 (0.0–0.1) |
| paint | 29.9 (24.4–46.3) | 29.6 (21.7–35.9) | 28.0 (19.0–47.2) |
| paint to label | 0.8 (0.3–1.8) | 1.0 (0.3–11.7) | 0.6 (0.3–2.8) |
| total (press to label) | **275.9** (226.0–397.9) | 119.5 (84.7–138.7) | 174.0 (74.7–250.8) |

* **Cold start, held**: press 1 slower than both later presses of its load in **9 of 10** loads (predicted ≥ 8), its
  decode slower than both in 9 of 10. The excess is the decode: press 1's decode and check over its load's faster
  later one, median **+143 ms** (70–263); warm, 59.9 ms pooled. The paint shows none (29.9 against 29.6 and 28.0).
* **Wire, a smaller first-ask cost**: 33.1 ms against 16 (+13.4 ms median, 9 of 10 loads): the exact session's first
  transfer of 2.16 MB (median `wireBytes`). *Theory, not checked*: the session dialled at the start and carried
  nothing, so its first frame grows the congestion window from quinn's initial 12 000 B; on a link with a real round
  trip this grows with it.
* **Press 3's page to controller, unpredicted**: 47.9 ms median, to 108 ms. Frame 48 is a jump from 12; *hypothesis,
  not checked*: the view worker is still refilling the view's memory window around the jump 500 ms later and takes
  the press after that work. Warm presses without it (press 2) total 119.5 ms, inside the 70–150 predicted.
* **The phone's 216.5 ms, read with this** (**derived**, one phone, ratios carried from one cloud host, so a
  plausibility, not a measurement): C1 pressed once a load, so every press was cold. Its parts at the phone's own
  numbers: wire ≥ 31 ms, a warm decode of 40.4 ms (+ a check of 3–9 ms, theory), a paint the phone's GPU did not
  time; the cold decode here is ×3.2 its warm one (192.0 ÷ 59.9), which on the phone's 40.4 ms is ~130 ms, ~90 ms
  more. 31 + 130 + hops and paint ≈ 0.18–0.22 s: **cold start fits the missing ~0.1 s**; it is not shown on the phone.

**The phone's cell**, for the next round: the same page with `?stages=1` (the demo pair, `scripts/demo-pair.sh` with
`DIAL=` the laptop's address), three presses a load at frames 25, 12 and 48 as §Procedure, read in the phone's
remote DevTools console with `copy(JSON.stringify(await __stages.log()))`, and the label's time as the runner takes it.
What it decides: whether press 1's excess is the decode on the phone too. What would remove it is a product question
for a later row, not this one: warming the exact series' decoder once at connect (one decode before any press),
whose cost is one more HTJ2K frame's bytes and decode per session; this cell does not say which of the WebAssembly
tier-up, the memory's growth or the hasher's start makes the cold decode.
