Draft, into `claude/eval-release`: head `claude/several-series-sets`. Row SEVERAL-SERIES-SETS of
`claude/work-ledger:docs/queue-2026-11-30.md` (SEVERAL-SERIES's item 5, its second PR). Not for `main`; under Amendment 8
it merges only after PR 450 unless RELEASE-REVIEW says otherwise.

## What

* `scripts/demo-series.sh [OUT [SET ...]]` takes the sets to make; by default the brief's twelve: DBT `dbts_b1`,
  `dbts_c1`, `dbts_a1`, `dbts_a2`, `dbts_b_max`; ultrasound `usb_cine`, `usb_cine_rgb`, `uscine_crc1` to `3`,
  `ustrus_1`, `usb_cine_long`. Each set: its exact HTJ2K series, its level series, and its AV1 views at Q 8, DBT at
  G 1 and G 8, the rest at G 8 (Amendment 6). Q 24 and G 16 are no longer made.
* `--plan` prints each series (`ID exact|level|view Q G`) or `ID refused: why`, without making anything: a view the
  ingest refuses (`usb_cine_rgb`: optimal quality is grey only) and an id over 22 characters are refused by name.
* A view past AV1 level 5's 8 912 896 samples is kept only if `scripts/av1-webcodecs-check.mjs` decodes its first group
  and next keyframe on the client's WebCodecs route in headless Chromium (dav1d already checks every frame at ingest).
* `usb_cine_long` pinned in `lab/av1/data.json`: the whole 515-frame clip `usb_cine` is cut from (its first 64 frames
  are `usb_cine`'s, checked digest by digest); its row in `docs/FIXTURES.md`.
* Gate: `scripts/demo-series_test.sh` (with numpy and xxhash) and `scripts/av1-webcodecs-check_test.sh` (browser).
* README §Demo names the series the script now makes; `docs/av1/series.md` note 3 gets the level-6 measurement.

## Tests, mutated

* `demo-series_test.sh` fails on the parent; 8 mutants (DBT at G 8 only, no `-cut`, no id length check, a set dropped,
  a refusal swallowed, no level line, Q 24, arguments ignored), each killed.
* `av1-webcodecs-check_test.sh`: the size check and the failure count, mutated, killed; the route clause survives,
  because the check's page loads no dav1d, so a frame only dav1d decodes fails there anyway.

## The run (measured, once, 2026-12-03)

One 4-core x86-64 cloud container: 884 s, 40 series, 1.4 GB, every id laid out by `scripts/series-root.sh` (none
skipped, the longest 19 characters). Views as a fraction of their exact series' bytes: DBT 0.069 to 0.22 (`dbts_b1`,
10-bit, the largest), `dbts_b_max` 0.15 to 0.16; ultrasound 0.094 to 0.27. Table:
`claude/work-ledger:docs/queue/SEVERAL-SERIES-SETS/table.txt`. `dbts_b_max`'s views (3328 × 4096, level 6) decoded
through WebCodecs at G 1 and G 8 in headless Chromium on x86-64; a phone or hardware decoder not tried.

Fixtures and their limits: the public sets of `docs/FIXTURES.md`; the breast clips are lossy-sourced (MPEG-4 Part 2),
so their views' bytes say little about a clip stored without loss; the liver clips are the only sound cine; one DBT
volume per system plus `dbts_a2` and `dbts_b_max`. No page or timing run: the page is not touched by this PR.

## Gate

`PYTHON=<a venv with ingest/requirements.txt> scripts/gate.sh` on `ade2f4274` (the release tip `759e4a11a` plus this
branch): every step green up to the decoders' rebuild, which failed only for want of a Docker daemon in the container
(the branch touches no decoder; the committed builds matched their manifests); the three absence checks after it run
by hand, each OK. The new steps: the plan's test (3 s) and the WebCodecs check's test (2 s). nginx's equivalence
skipped by name (no nginx). Log: `claude/work-ledger:docs/queue/SEVERAL-SERIES-SETS/gate.log`.
