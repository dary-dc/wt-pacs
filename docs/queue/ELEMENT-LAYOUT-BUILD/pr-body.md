ELEMENT-LAYOUT-BUILD (`docs/queue-client-2026-12-09.md`): the element path lands in the release beside the path it competes with, in the product tree, named by its role, and carried by the dev image alone.

## What

1. `dc87c00f8`: `claude/us-element-play` `0110af423` merged `--no-ff`. Six conflicts, each resolved toward the release's one want order and presets; the merge message names each one (`av1-webcodecs.js`, `view-worker.js`, `view.js`, `viewer.js` in VIEWER-FLOW's data-flow order, `web-files.sh`, the glossary).
2. `69a9ac460`: `element.js`, `element-page.js` and `fmp4.js` (with its test) move to `client/view-element/`, following `docs/queue/US-PATHS-SEAM.md`'s inventory. The element-only glue moves with them (the page's `elementOf`, the view worker's `cover`). `VIEWS` gets a second candidate, `view-element`, which `image.yml`'s dev build carries and prod does not. A page without it refuses `?play=element` by name. `entrypoint.sh` adds `media-src blob:` only where `client/view-element/` is carried.
3. `aa5045eaf`, `c4e7513fc`: docs (`us-element-play.md` §6 corrected in place, `deploy/README.md` §Dev and prod images, the glossary, `docs/lines/codecs.md`), and `client/viewer/crafted.mjs` now renders prod's policy with `${MEDIA_SRC}` empty.

Not done here: about 60 element lines remain inside `view.js`, `view-worker.js`, `viewer.js` and `controller.js`. Taking them out is the seam's structural change (US-PATHS-SEAM, its review's M1: the early dial), which is proposed and not built.

## Checked (cloud container, 4 cores, headless Chromium, SwiftShader, software decode)

- The worker path's opening: `lab/page-open/order-trace.mjs` compares the parent `17fdb8629` with this branch. Equal on all seven link forms (15 to 19 events each), and its three mutants are killed.
- The element and the demo's three arms: `lab/element/paths/rules.mjs` (synthetic 160 × 120 ramp, 24 frames, Q 8 G 8): every claim holds on the moved tree. One mutant (the paused video's picture never held) is killed.
- `deploy/web-files_test.sh`: dev's `client/` equals prod's except `client/view-element/`, which prod lacks. Two mutants are killed.
- The prod nginx config, rendered by `entrypoint.sh`, is byte-equal to the parent's. Dev's adds only `media-src blob:`. The images themselves were not built.
- Prod's page file set is the same as the parent's. Eight shared files differ by the element's hooks, which do nothing without `?play=element`.
- `deploy/check_equivalence.sh --local` (nginx installed for it) passes. Its new `media-src` pairing check fails on a mutant (the element served with no `media-src`).
- Gate, whole, on `c4e7513fc`: every step OK up to the decoders' rebuild, which failed with no Docker daemon. That step and the four after it were run by hand once a daemon was started (Docker Hub answered 429, so the pinned digest came through `mirror.gcr.io`): rebuilt to the committed bytes, and the three absence checks OK. Skipped: the dependency audit (no `cargo-audit`), and the viewer's cross-codec arm and Firefox (no DICOM bundles, no GL display).

Fixtures: the contract's grey frame (order trace), the synthetic ramp (rules). No ultrasound series was timed, nothing ran on a phone, and nothing was measured.
