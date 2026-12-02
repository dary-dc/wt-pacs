FIT-SWITCH (`claude/work-ledger:docs/queue-2026-11-30.md`, Amendment 3): one URL setting chooses among the three deliveries. The default is unchanged.

Built on `claude/eval-release` `014822c5e`; FIT-SWITCH-FIX merged the tip `8233112a7` in (the one view, the cache, window v0, the refetch fixes) and resolved 11 conflicting files in the tip's shape: the page view's half of the switch went with the page view.

| `?delivery=` | first | then |
| --- | --- | --- |
| `view` (default) | the AV1 view | the exact frame on request, as before |
| `exact` | the exact series' frames, whole | — |
| `level` | each frame's **resolution preview** (level L of its own HTJ2K codestream) | each frame whole, painted in its place, digest-checked |

## What changes

* **Decoder build**: `htj2k_decoder.cpp` gains `decodeLevel(level)` (OpenJPH `restrict_input_resolution`, clamped like a whole frame) and turns OpenJPH's info stream off. Rebuilt with `UPDATE=1 build.sh`; only `openjph.wasm` and the manifest changed.
* **Level series**: `scripts/level-series.mjs` writes `<exact>-level`. Entry i < F is frame i's smallest prefix that decodes at L to the same picture as the whole codestream; entry F + i is the rest. Each whole frame is checked against its digest, and a prefix that still works one byte shorter is refused. `demo-series.sh` runs it with L = 1.
* **Client**: the downloader keeps each prefix for the session, from the wire or its cache, and joins each rest to it before decoding. `htj2k.js` decodes entries below F at L. Controller and store key frames by entry; each whole replaces its level picture, and a level picture decoded after its whole is let go; the fill ends on the wholes. The mark reads *resolution preview · level L*.
* **Cache**: a level series has its own directory (its transport URL); entry i keeps the prefix, entry F + i the joined whole, so a revisit reads both and asks nothing. Each prefix is on disk twice, about 27 % more than the exact series' bytes (derived).
* **`?window=v0`** under a level series is refused by name; where the level does not apply, the exact series runs under it as any series does.
* **Page**: the level is used only where the frame shrinks onto the canvas by 2^L or more. Elsewhere the page shows the exact series and the status line says why. The status line also gains the first picture's time.
* **Dev host**: `dev-server.py --level-metadata --level-transport`.

## Tests, each mutated (24 mutants on the merged tree: 23 killed, 1 equivalent)

Log and runner: `claude/work-ledger:docs/queue/FIT-SWITCH-FIX/mutants.log`, `mutants.py` (the first 17: `docs/queue/FIT-SWITCH/mutants.log`). The equivalent one, C2, swaps the order in which a frame's whole and level picture are read for the paint; the store never holds both now, so the order cannot matter.

* `client/decode/level.test.mjs`: level 1 against an independent 5/3 low-band witness, the minimal prefix, and a whole frame after a level picture.
* `downloader.test.mjs`: the join.
* Four controller and store tests.
* `pair.test.mjs` and `screen.test.mjs`.
* `client/viewer/level-check.mjs`: headless Chromium on the one view, 24 frames: level pictures first, then every whole exact; a second load in the same profile read wholly from the cache; `?window=v0` refused; the fallback. It runs inside `run_check.sh`.
* `downloader.test.mjs`: a prefix read from the cache joins its rest, the rest landing before the read or after. `controller.test.mjs`: a level picture after its whole is let go.

## Measured

**On the merged tree** (FIT-SWITCH-FIX; rows, harness and summary `claude/work-ledger:docs/queue/FIT-SWITCH-FIX/`):

* **Default delivery**, `view` on `dbts_b1` Q 8 G 8, the parent's page (A, A2) against this branch's (B), 24 rounds interleaved, loopback, 1080 × 2100: fill from navigation B ÷ A ×0.931 [IQR 0.851–1.018] against A/A ×0.961 [0.904–1.073]; first view frame ×0.968 against ×0.974. A tie: no slowdown.
* **`level` on `dbts_b1`**, 6 rounds ABBA a link: first picture ×0.55 on CLEAN (571 → 305 ms), ×0.86 on LTE (1476 → 1265 ms); fill ×1.38 on CLEAN, ×2.54 [1.99–6.16] on LTE.

**Before the merge** (FIT-SWITCH, on `014822c5e`):

Rows: `claude/work-ledger:docs/queue/FIT-SWITCH/time-rows.jsonl`. Interleaved ABBA, 6 rounds, fresh context per load, 1080 × 2100 canvas, `link_impair.py` CLEAN and LTE (no blackouts). Medians from navigation, as level ÷ view.

* **`dbts_b1`** (the level applies):
  * first picture: ×0.59 on CLEAN, ×0.92 on LTE
  * fill (exact wholes against view frames): ×1.58 on CLEAN, ×5.18 on LTE
* **`dbts_a1`, `dbts_c1`**: the level does not apply on this canvas, so the exact series is delivered.
* **Quality** (`dbts_b1`, phone canvas): PSNR 46.1 dB, SSIM 0.990, e_N ÷ σ 2.67. That is above the noise rule's bar, partly because of the reference's own aliasing (theory).
* **Default path**: whole-frame decode ×0.990 [IQR 0.954–1.003], a tie.

Full table: `client/README.md` §Deliveries.

## Gate

On the merged tree (`18b9189f2`; its code as at `4f2a679af`, the later commits docs): the full `scripts/gate.sh` passed every step up to the decoders' rebuild, where Docker Hub answered 429 for the pinned base; that step ran by hand from `mirror.gcr.io` at the same digest and rebuilt the committed bytes, and the three absence checks then passed. Skipped by name: the native painter and window, the stacks end to end, the viewer's cross-codec arm and Firefox, the web host's nginx check. (Before the merge: `--quick` in 563 s on `8a95e52c1`.)

## Fixtures and limits

* Three DBT volumes before the merge, `dbts_b1` alone after it (2560 × 3328, 50 frames, 107 MB exact: the largest fixture); one 4-core container, SwiftShader, headless Chromium, a Python relay for CLEAN and LTE, loopback for the default delivery's A/B.
* No phone, no real link, no Firefox.
* LTE goodput reached about 12 of the 50 Mbit/s offered; the cause is not separated, so LTE fills are not claimed.
* One level per series.
* The deploy image does not serve a level series yet.

## For the owner

`?delivery=level` sends each slice in two parts. The first, about a quarter of its bytes, is already the slice at half its width and height, exactly as its own file holds it. It is shown at once and marked as a preview. The rest follows, and the full slice, checked bit for bit, replaces it. It is used only where the screen is at most half the slice's size, so the preview is never enlarged. `view` stays the default.

On the release as it now stands, the cache keeps both parts of each slice, so a second visit reads everything from the device and asks nothing of the server. On the largest volume the first picture came in about half the view's time on a clean link (0.55×) and 0.86× on the simulated LTE link; finishing on lossless slices takes longer than the view's lossy fill (1.4× clean). Nothing in the default path got slower: against the release, the difference was smaller than the release against itself.
