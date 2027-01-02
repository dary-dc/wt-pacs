state: started
started: 2027-01-02 12:00 UTC
heartbeat: 2027-01-02 12:44 UTC
by: VQa3Jv9M
outputs: claude/large-series-fixtures e1f0ebfa00, PR 1120

## Plan

Decided by the brief: survey real data, compare four synthetic forms, build one generator; page at `docs/queue/LARGE-SERIES-FIXTURES/page.md`, code on `claude/large-series-fixtures` (from `claude/release-v0` `c03da8432a`), draft PR into `claude/release-v0`.
1. Real data: search public archives (TCIA, IDC, Zenodo, OpenNeuro, Kaggle, Cancer Imaging Archive DBT/US, whole-slide) for one series >= 1 GB coded with a usable licence; record every query and what it returned.
2. Forms, simplest first: sizes only (random bytes, valid SBND, no decode); decodable (real HTJ2K codestreams from generated pictures); a real series repeated/varied; on the fly in the server. For each: what it shows, time and disk, shared-bytes risk. Ruled out by: needs of the map (decode, memory, paint need real codestreams) and the rule "no second server path for fixtures" (on-the-fly changes the server).
3. Build: one generator in `lab/` (Python, stdlib plus the repo's existing encoder), seed, frame count, frame size and spread, form (`bytes` | `htj2k`) as arguments; writes a valid SBND with `metadata.json` and digests; no bytes committed; `docs/FIXTURES.md` gains a section.
4. Check in this container (4 CPU, 15 GB RAM, ~59 GB free disk): `pack-series`/reader accepts it, `series-server` serves it, the viewer opens it headless, digests verify; largest series it holds measured, not assumed.
5. Gate, draft PR, line doc, result with the owner's plain-prose paragraph.

## Resume

2027-01-02 12:44 UTC: 12:44 draft PR 1120 open; gate fails at check_links on 3 links that fail on claude/release-v0 too; running the viewer's run_check.sh by hand; dbt10 in its digest pass. Next: dbt10 row, done
2027-01-02 12:35 UTC: 12:35 page §4-§5 drafted on ledger; dbt10 coding (~20 min left), wasm-pack installing for the gate. Next: dbt10 row in page §4 (placeholder DBT10_ROW), gate, draft PR, done
2027-01-02 12:29 UTC: 12:29 dbt4 3.79 GB in 684 s; viewer check fixed for >2 GiB bundles (e1f0ebfa00). dbt10 generating; gate running (log docs/queue/LARGE-SERIES-FIXTURES/gate.log). Next: page §4-§5, PR, done
2027-01-02 12:20 UTC: 13:40 measured: dbt1 (1 GB, 156 s), us1 (1 GB, 146 s), bytes10 (10 GB, 34 s); viewer on-demand exact on dbt1/us1; cold_fill 450/450 and 920/920 identical; cold_fill OOM on 10 GB (holds the fill). dbt4 and dbt10 generating (/tmp/claude-0/s/big.log). Next: page §2-§5, line doc, gate, PR
2027-01-02 12:10 UTC: 13:10 viewer check passes within the 256 MiB window; past it readbacks read the store only (check's limit). Running 1/4/10 GB series in /tmp/claude-0/big (log /tmp/claude-0/s/big.log, lost if container ends: rerun with the commands in page §4). Next: page §2-4, FIXTURES.md
2027-01-02 12:08 UTC: 12:50 generator lab/scripts/gen_large_series.py pushed (d0c1df2963). Next: viewer check (node client/viewer/check.mjs --series OUT/series.sbnd --decoder htj2k) on small series, then sizes 1/4/10 GB in container, then page §2-§4, FIXTURES.md section, gate, PR
2027-01-02 12:04 UTC: 12:25 page §1 real data pushed on ledger. Next: §2 forms compared, then the generator lab/scripts/gen_large_series.py on claude/large-series-fixtures; tools: .venv (ingest/requirements.txt), ingest/.build/openjph (as ingest/tools.sh), cargo build --release -p pack-series -p series-server
2027-01-02 12:00 UTC: claimed. Next: the brief.

## Result
