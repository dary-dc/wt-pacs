# lab/element

The video element's probes for ultrasound's element playback (`docs/design/us-element.md`). Nothing here is in the product.

| what | entry | claim it reproduces |
| --- | --- | --- |
| a numbered synthetic AV1 clip, fragmented MP4, G 1, 8 and 16 | `python3 clip.py OUT` (ffmpeg with libaom-av1) | — |
| who writes the fragments: two forms of a fetched clip, then cell P over the real server, loopback and the relay's LTE form | `node fmp4/forms.mjs SET_DIR OUT`, then `fmp4/run.mjs` (its header) | `docs/video-containers/evidence/fmp4-wt.md` |
| the element frame against our painted exact frame, grey and colour, range and matrix signalled and not, headless Chromium and Firefox | `colour.sh dry` (fetch, forms by `colour.py`, `colour.mjs`, `colour_score.py`); `colour.sh phone` not run | `docs/video-containers/evidence/element-colour-match.md` |
| the grey cine by range (8-bit full and limited, 10-bit limited and full) with the sequence header's colour description and the MP4 `colr` box, both, either and neither; through the element and WebCodecs, headless Chromium and Firefox, scored in the page | `python range.py DATA OUT` (fetch first; the lab's venv), then `NODE_PATH=$(npm root -g) node range.mjs OUT/uscine_crc1 ROWS [rounds] [chromium,firefox]`; the phone: `range.mjs`'s header (`ACCEL` hints, Chrome over `adb reverse`), not run | `docs/video-containers/evidence/element-colour-match.md` §5 |
| what the grey forms cost a frame (decode, the read-back copy, the texture upload, the paint, the browser's draw, bytes a decoded frame), 8-bit full twice as the A/A, 8-bit limited, 10-bit limited; and what each path shows of every level, on a lossless ramp | `python range.py DATA OUT` and `python ramp.py OUT`, then `NODE_PATH=$(npm root -g) node range_cost.mjs OUT ROWS [rounds] [chromium,firefox]`, then `python3 range_cost_summary.py ROWS`; the phone: `range_cost.mjs`'s header, not run | `docs/video-containers/evidence/element-colour-match.md` §6 |
| steps, seeks and the loop's wrap, headless Chromium and Firefox | `NODE_PATH=/opt/node-tools/node_modules node step.mjs CLIPS ROWS [rounds] [chromium,firefox]` | `docs/video-containers/evidence/element-step.md` |
| decodes a seek: the trace's `VideoDecoderStream::Decode` events (Chromium) and `mozDecodedFrames` (Firefox) a move, forward, back, a jump, the same time again; `--mutate` serves G 8 as G 1 | `NODE_PATH=$(npm root -g) node decodes.mjs CLIPS ROWS [rounds] [chromium,firefox] [--mutate]`, then `python3 decodes_summary.py ROWS` | `docs/video-containers/evidence/element-step.md` §3 |
| cell S on a phone (`docs/design/us-element.md` §6): the step page in a fresh Chrome an open over adb, a planted frame first, the device log naming the decoder per open | `lab/element/phone.sh step` (phone), `lab/element/phone.sh step-dry` (headless, about 3 min) | `phone_step_test.py` (in the gate); the dry rows in `rows/element-step-phone-dry-2026-12-06/` |
| what each browser-drawn path (2D canvas, float16 canvas, WebGL2 8-bit and float textures, WebGPU, the video element) keeps of every 8- and 10-bit grey level; frames held open against the decoder | `python3 drawn_clips.py CLIPS`, then `NODE_PATH=$(npm root -g) node drawn.mjs CLIPS OUT [--mutate]` | `docs/design/us-element.md` §2 |

Firefox is Playwright's own build, downloaded beside the preinstalled Chromium rather than over it:
`PLAYWRIGHT_BROWSERS_PATH=$DIR node $(dirname $(node -p "require.resolve('playwright/package.json')"))/cli.js install firefox`, then
run `step.mjs ... firefox` with the same `PLAYWRIGHT_BROWSERS_PATH`. Software decode only, in both.
