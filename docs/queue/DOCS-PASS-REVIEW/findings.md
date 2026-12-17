# DOCS-PASS-REVIEW: PR 561 (`claude/docs-pass` aecbecb28 on `claude/release-v0` a3ac5c27e)

Verdict: **no blocker.** Read against DOCS-PASS's brief (`docs/queue-release-2026-12-16.md` §DOCS-PASS) and its result.

## Checked

* **The partial last group** (`docs/client/design.md` §Known limits). Re-run on the tip's `wantOrder` and `decodedCount`
  (`client/view/controller.js:31-48`, decode = the window, `#keepAhead` off as `budget < n` is false), *derived*:
  n 50, g 8, window 50 → frames 48, 49 missing; n 25, g 8, window 27 → 24; window 56, g 1, n 9 g 8 window 9 → none.
  Matches the page and `claude/dk-simplify:docs/design/dk-simplify.md` §3. The three presets it names are the tip's
  three with `decode: Infinity` (`client/view/presets.js`); *on demand* decodes one frame and is untouched.
* **"Narrow-preset case"**: the owner's words (`docs/lines/coordination.md` §Resume 2026-12-15) are "DK-SIMPLIFY's
  narrow case"; §3's only edge is a window that narrowly holds the series. The reading stands.
* **The painter's edge row.** PR 506 (`claude/paint-edge-row` into `claude/eval-release`) and PR 508
  (`claude/snapped-quad` into it) open, drafts, unmerged; `client/paint/paint-worker.js` on the tip equals the parent
  `c5b811b9b`'s (`git diff --quiet`). Geometry and outcomes match `picture-edge-on-a-pixel-centre.md` on PR 506.
* **Cellular cost.** 434 383 B × 8 = 3.475 Mbit: 34.8 ms at 100 Mbit/s, 0.193 s at 18 Mbit/s; the figures
  are `docs/transport/transport-conclusions.md` lines 24-26 verbatim ("~100 Mbit/s median on cellular (p10 18)",
  "under a saturating transfer 0.7–0.8 s median on cellular").
* **Demo by link.** `deploy/nginx/wt-pacs.conf.template:51` sets `frame-ancestors 'none'` at server level and no
  `location` adds a header of its own, so every response carries it.
* `scripts/check_links.py`: 412 files, 0 unresolved. No host fact. Each item in the file that owns it.
* CI on the tip a3ac5c27e: gate, deploy, both images, manifest, arm64 server tests green.

## Minor (none blocks)

* **m1.** "SwiftShader in Chromium 141": the source says "Chromium's (Playwright's build)", no version; 141 is
  plausible for that container but unsourced. The pointer would be better PR 506's evidence page than the status file.
* **m2.** "16 of 40 edge cells": the source's count is per DPR ("16 of 40 edge cells a DPR wrong"), 32 of 80 in all.

Fixtures and limits: one tree (a3ac5c27e + PR 561); the edge from the functions alone, no browser run; the edge row's
numbers read from PR 506's evidence, not re-run.
