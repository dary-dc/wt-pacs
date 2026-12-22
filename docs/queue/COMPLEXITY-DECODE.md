state: done
started: 2026-12-22 00:11 UTC
heartbeat: 2026-12-22 00:26 UTC
by: DAUvuEse
outputs: claude/work-ledger, docs/queue/COMPLEXITY-DECODE/page.md (a3cae5cef), no PR

## Plan

Decides: which mechanisms in decode, paint, the workers and the frame memory earn their cost (skeptic's page; no code change).
1. Pin the release tip (`claude/release-v0` aa8e4958e); list mechanisms from the code, not from the inventories.
2. Read what is on file (`docs/paths-inventory.md`, product/lab page, `docs/queue/COMPLEXITY-AUDIT-report.md`, `docs/reviews/`) to repeat none of it.
3. Per mechanism: what it does; cost (lines incl. tests via wc, states/options, defects via `git log -S`/`--grep`);
   benefit from `docs/**/evidence` with its label and condition; simplest replacement; cheapest experiment.
4. Order by cost over benefit; 15 rows in full, the rest one line; correctness/data-loss/security judged by the failure stopped.
5. Push `docs/queue/COMPLEXITY-DECODE/page.md` on `claude/work-ledger`; checked by re-running every line count and git query quoted.

## Resume

2026-12-22 00:26 UTC: page pushed (docs/queue/COMPLEXITY-DECODE/page.md); next: line doc, then ledger.py done
2026-12-22 00:21 UTC: two of three evidence reads in (pool/exactness, AV1), spot-checked; waiting on HTJ2K/paint/view worker; then write page.md
2026-12-22 00:14 UTC: mechanisms listed (about 30); three read-only evidence reads running (pool/exactness, AV1, HTJ2K/paint/view worker); next: write docs/queue/COMPLEXITY-DECODE/page.md
2026-12-22 00:13 UTC: plan pushed (ef2471873); reading code at claude/release-v0 aa8e4958e (work tree /tmp/rel); next: evidence per mechanism, then docs/queue/COMPLEXITY-DECODE/page.md on claude/work-ledger
2026-12-22 00:11 UTC: claimed. Next: the brief.

## Result

Skeptic's page for decode, paint, the workers and the frame memory: `docs/queue/COMPLEXITY-DECODE/page.md` at `claude/release-v0` `aa8e4958e`; read only, nothing run or edited; 15 full rows, 9 in one line, 9 kept by the failure they stop.
Earn nothing for a reader: the paint settle shipped in the product (`settle.js` imported by the product's paint module, ~230 check lines beside it), `painter.js` (check-only), `View.valueAt` (no caller).
Reach no series: the lossless-AV1 paths (split frames, colour, 4:2:0 grey, scalable layers), ~135 lines and ~300 test lines.
Measured against themselves: the AV1 read-back overlap, +3.5 % slower at 1× (4-core container); prefetching dav1d loses to form (c), −128 ms on both routes (one host, 20 Mbit/s).
Proof off the real case: the wire ring (measured before the frame cache, which now copies every frame), the pool of 3 on the AV1 view (measured on HTJ2K only), WebCodecs-first (a near tie at today's default on one cell; iPhones never use it), our OpenJPH build (renderer PSS 246 → 239 MB), the two-pass paint (SwiftShader only), the 256 MiB store (assumed).
Security: the decoders' glue needs `'unsafe-eval'` in the CSP; the build pin has a documented bypass under Emscripten ≥ 6.0.2.
Kept by the failure they stop: digest check, header-size check, `continues()`, 9-bit signed output, texture-size refusal, transferred frames, in-order chain; the 2000 ms stall bound may itself lose groups on a phone.
Fixtures and limits: numbers quoted from the files named; 4-core containers or desktops, headless Chromium/Firefox, SwiftShader, software decode, DBT `dbts_*`, synthetic frames, lossy-sourced ultrasound (function check only); no decode number from a phone.
Owner: rows 1, 5, 7, 8, 9 each name a one-evening phone run; row 4 is a reach decision (does lossless AV1 stay?).
