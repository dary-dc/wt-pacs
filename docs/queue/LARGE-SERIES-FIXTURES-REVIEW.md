state: started
started: 2027-01-02 13:01 UTC
heartbeat: 2027-01-02 13:11 UTC
by: QHyKyM7v
outputs: (none yet)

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
