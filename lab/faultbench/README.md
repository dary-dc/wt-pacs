# faultbench

One fault for one frame, per decoder path and engine, and what the check, the second decode and the page do: queue
row 145 (FAULTBENCH). The reading is in [`docs/adr/exactness-in-production.md`](../../docs/adr/exactness-in-production.md)
§8, *The fault bench*.

```bash
cargo build --release -p series-server -p pack-series && client/decode/wasm/build/build.sh && bash client/decode/wasm/fetch_xxh3.sh
python3 lab/faultbench/run.py --firefox .../firefox --out rows.jsonl     # Chromium: CHROME_PATH or the lab's Playwright build
python3 lab/faultbench/run.py --summary rows.jsonl
pip install xxhash                                                          # the coded bytes' digests, for --arms coded
python3 lab/faultbench/run.py --faults none,flip-coded,truncate,hang-damaged --arms today,coded --out rows.jsonl
python3 lab/faultbench/run.py --viewer --rounds 2 --out rows.jsonl          # cells 3, 6, 12 in the product's viewer (visit.mjs)
```

The cells and their predictions are [`docs/client/evidence/integrity-model.md`](../../docs/client/evidence/integrity-model.md) §8;
their run of 2026-12-06 is the ADR's §8, *The fault bench's cells*. *flip-coded* flips one coded byte on every decode (a
store's damage), *hang-damaged* halves the bytes and never answers, *throw* fails every decode; the arm *coded* hashes the
coded bytes before each decode against digests `run.py` writes beside the series, a design not built. `--viewer` opens the
product's viewer (`?opts={"decoderWorker": …}`) on lab metadata, one display parameter's digit damaged at a time, and
reads the mark, the label, the status line and the canvas after each step.

**How the fault gets in.** The downloader takes its decoder worker from `config.decoderWorker`; the page points it at
`decode/decoder.js`, a symbolic link to the product's `client/decode/decoder.js`, so the worker runs it unchanged, but
its `./htj2k.js` and `./av1.js` resolve to this directory's wrappers, which re-export the product's modules with
`fault.js` around `decodeFrame`. `fault.js` reads the fault and the frame from the worker's query, and
`webcodecs=off` takes `VideoDecoder` away before the AV1 module looks for it, as `client/contract/webcodecs-spy.js`
does. The series are the contract's frames and golden payloads with their `xxhash` digests, linked under
`lab/.av1-work/faultbench/`. The control row, `none`, must deliver every frame exact.
