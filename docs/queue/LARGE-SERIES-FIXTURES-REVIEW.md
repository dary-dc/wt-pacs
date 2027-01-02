state: done
started: 2027-01-02 13:01 UTC
heartbeat: 2027-01-02 13:18 UTC
by: QHyKyM7v
outputs: claude/work-ledger docs/queue/LARGE-SERIES-FIXTURES-REVIEW/findings.md; LARGE-SERIES-FIXTURES-FIX appended

## Plan

Blind review (queue-measure §Reviews) of LARGE-SERIES-FIXTURES: page `docs/queue/LARGE-SERIES-FIXTURES/page.md`, code `claude/large-series-fixtures` dad878767f (PR 1120).
1. Brief coverage: real-data search said and sourced; four forms compared (shows / cannot / time, disk / shared bytes); one seeded generator with count, size, spread, form; no bytes committed; `docs/FIXTURES.md` section; container disk, memory, largest series.
2. Claims rerun, small: generator deterministic from a seed (two runs, same digests; other seed differs); frames differ (no two frames share bytes); `pack-series` accepts, `series-server` serves, viewer check opens, digests verify.
3. The one code fix (viewer check over 2 GiB): re-read, mutate (revert it, watch the check fail on a >2 GiB bundle if the container allows; else theory, said).
4. Nothing outside the brief changed (diff vs `claude/release-v0`); simpler form looked for; comment budget, names.
5. Numbers: recomputable from the rows cited; claims inside fixtures.
Ends "holds" or fix rows (+ their reviews, needs of LARGE-SERIES-RUN re-pointed).

## Resume

2027-01-02 13:11 UTC: 13:35 findings.md pushed (B1, m1-m5), FIX and FIX-REVIEW appended, RUN re-pointed. Waiting on the 2.2 GB decodable on-demand check (scratchpad runs.log) for findings §Large decodable; then done
2027-01-02 13:08 UTC: 13:25 reruns: seeded determinism holds (jobs 1/3/4), 2 GiB fix mutated (old throws ERR_FS_FILE_TOO_LARGE on 2.2 GB, new reads), viewer opens a generated series; IDC rechecked: B1 a CC BY 4.0 whole-body CT, 1877 single-frame objects, 3.4 GB stored, ingest takes 32 of them at 4.96:1 (~0.69 GB coded) missed by §1. Running window 14/16 and a 2.2 GB decodable on-demand check (scratchpad runs.log). Next: findings.md, fix rows
2027-01-02 13:03 UTC: 13:10 plan pushed; page and diff read; building venv, ingest tools, pack-series, series-server to rerun the generator's claims. Next: determinism and distinct-frames reruns, pack/serve/viewer on a small series, the 2 GiB fix mutated, findings.md
2027-01-02 13:01 UTC: claimed. Next: the brief.

## Result

Done 2027-01-02, fix rows appended. Findings: `docs/queue/LARGE-SERIES-FIXTURES-REVIEW/findings.md` (ledger), with `idc.py`, `idc.txt`, `runs.log`.
Reviewed: the page and `claude/large-series-fixtures` `dad878767f` (PR 1120); not merged.
Holds (measured in one 4-CPU container): byte-identical bundles for the same seed across 1, 3 and 4 jobs; 40 distinct digests of 40 frames; the packer takes both forms; the viewer check (TypeScript client, headless Chromium) opens generated series, 14 frames of 2560×3328 pass and 16 fail under the default fill as the page says; the 2 GiB fix is right: the old `metadataOf` throws `ERR_FS_FILE_TOO_LARGE` on a 2.2 GB bundle, the new one reads it; a 2.2 GB decodable series opened on demand, 3 of 3 exact; IDC figures of §1 as written; the three broken links fail on `claude/release-v0` too.
B1 (blocker): §1 missed a real series the ingest takes today: a whole-body CT in IDC (`nlm_visible_human_project`, CC BY 4.0 in the index), 1 877 single-frame objects, 3.4 GB stored; 32 of them ingested exact at 4.96:1, so about 0.69 GB coded (derived). The page, `docs/FIXTURES.md` and the line doc say no usable real series exists.
Minors m1–m5: §1's table leaves out MR, XC, SEG, ANN and 4 US series; "the same bundle on any machine" measured on one; a queue-row path in `docs/FIXTURES.md`; no check on `--spread` ≥ 1; `dbts_b1`'s 2.1 MB a frame unsourced.
Appended: LARGE-SERIES-FIXTURES-FIX (ingest that CT whole, correct §1, FIXTURES.md, the line doc) and its review; LARGE-SERIES-RUN now also needs LARGE-SERIES-FIXTURES-FIX-REVIEW done. The line doc is left to the fix row (the branch is the fixture row's).
Fixtures and limits: small generated series and one of 2.2 GB, one container, SwiftShader, no wasm client, 32 of 1 877 CT objects; times are of making fixtures, not the product's.
Owner: nothing new to decide; the liver-series question stays, and a real ~0.7 GB CT can be used before it is answered.
