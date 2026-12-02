FIT-SWITCH (`claude/work-ledger:docs/queue-2026-11-30.md`, Amendment 3): one URL setting chooses among the three deliveries. The default is unchanged.

| `?delivery=` | first | then |
| --- | --- | --- |
| `view` (default) | the AV1 view | the exact frame on request, as before |
| `exact` | the exact series' frames, whole | — |
| `level` | each frame's **resolution preview** (level L of its own HTJ2K codestream) | each frame whole, painted in its place, digest-checked |

## What changes

* **Decoder build**: `htj2k_decoder.cpp` gains `decodeLevel(level)` (OpenJPH `restrict_input_resolution`, clamped like a whole frame) and turns OpenJPH's info stream off. Rebuilt with `UPDATE=1 build.sh`; only `openjph.wasm` and the manifest changed.
* **Level series**: `scripts/level-series.mjs` writes `<exact>-level`. Entry i < F is frame i's smallest prefix that decodes at L to the same picture as the whole codestream; entry F + i is the rest. Each whole frame is checked against its digest, and a prefix that still works one byte shorter is refused. `demo-series.sh` runs it with L = 1.
* **Client**: the downloader keeps each prefix for the session and joins each rest to it before decoding. `htj2k.js` decodes entries below F at L. Controller and store key frames by entry; each whole replaces its level picture; the fill ends on the wholes. The mark reads *resolution preview · level L*.
* **Page**: the level is used only where the frame shrinks onto the canvas by 2^L or more. Elsewhere the page shows the exact series and the status line says why. The status line also gains the first picture's time.
* **Dev host**: `dev-server.py --level-metadata --level-transport`.

## Tests, each mutated (17 mutants, all killed)

Log: `claude/work-ledger:docs/queue/FIT-SWITCH/mutants.log`.

* `client/decode/level.test.mjs`: level 1 against an independent 5/3 low-band witness, the minimal prefix, and a whole frame after a level picture.
* `downloader.test.mjs`: the join.
* Four controller and store tests.
* `pair.test.mjs` and `screen.test.mjs`.
* `client/viewer/level-check.mjs`: headless Chromium, page view and view worker, plus the fallback. It runs inside `run_check.sh`.

## Measured

Rows: `claude/work-ledger:docs/queue/FIT-SWITCH/time-rows.jsonl`. Interleaved ABBA, 6 rounds, fresh context per load, 1080 × 2100 canvas, `link_impair.py` CLEAN and LTE (no blackouts). Medians from navigation, as level ÷ view.

* **`dbts_b1`** (the level applies):
  * first picture: ×0.59 on CLEAN, ×0.92 on LTE
  * fill (exact wholes against view frames): ×1.58 on CLEAN, ×5.18 on LTE
* **`dbts_a1`, `dbts_c1`**: the level does not apply on this canvas, so the exact series is delivered.
* **Quality** (`dbts_b1`, phone canvas): PSNR 46.1 dB, SSIM 0.990, e_N ÷ σ 2.67. That is above the noise rule's bar, partly because of the reference's own aliasing (theory).
* **Default path**: whole-frame decode ×0.990 [IQR 0.954–1.003], a tie.

Full table: `client/README.md` §Deliveries.

## Gate

`scripts/gate.sh --quick` passed in 563 s. It names its skips: ingest-build steps, no nginx, Firefox, and the absence checks under `--quick`.

## Fixtures and limits

* Three DBT volumes, one 4-core container, SwiftShader, a Python relay.
* No phone, no real link.
* LTE goodput reached about 12 of the 50 Mbit/s offered; the cause is not separated.
* One level per series.
* The deploy image does not serve a level series yet.

## For the owner

`?delivery=level` sends each slice in two parts. The first, about a quarter of its bytes, is already the slice at half its width and height, exactly as its own file holds it. It is shown at once and marked as a preview. The rest follows, and the full slice, checked bit for bit, replaces it. It is used only where the screen is at most half the slice's size, so the preview is never enlarged. `view` stays the default.
