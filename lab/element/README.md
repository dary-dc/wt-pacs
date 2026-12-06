# lab/element

The video element's probes for ultrasound's element playback (`docs/design/us-element.md`). Nothing here is in the product.

| what | entry | claim it reproduces |
| --- | --- | --- |
| a numbered synthetic AV1 clip, fragmented MP4, G 1, 8 and 16 | `python3 clip.py OUT` (ffmpeg with libaom-av1) | — |
| steps, seeks and the loop's wrap, headless Chromium and Firefox | `NODE_PATH=/opt/node-tools/node_modules node step.mjs CLIPS ROWS [rounds] [chromium,firefox]` | `docs/video-containers/evidence/element-step.md` |

Firefox is Playwright's own build, downloaded beside the preinstalled Chromium rather than over it:
`PLAYWRIGHT_BROWSERS_PATH=$DIR node $(dirname $(node -p "require.resolve('playwright/package.json')"))/cli.js install firefox`, then
run `step.mjs ... firefox` with the same `PLAYWRIGHT_BROWSERS_PATH`. Software decode only, in both.
