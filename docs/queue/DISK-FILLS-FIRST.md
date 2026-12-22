state: done
started: 2026-12-22 22:09 UTC
heartbeat: 2026-12-22 22:31 UTC
by: HyxQgqZG
outputs: claude/disk-fills-first, 1062edaf6, PR 678

## Resume

2026-12-22 22:30 UTC: Pushed f984aa63d (whole-disk device fix, smoke section). Gate --quick --no-browser running, log to /tmp/wt-ledger/docs/queue/DISK-FILLS-FIRST/gate.log. Next: commit the log, draft PR into claude/disk-readers, ledger done.
2026-12-22 22:29 UTC: Pushed ab097d598: series-path fix (pre-existing: --past-ram made the series at dirname(dirname)/name/name.sbnd, then a second one under OUT, then failed). FILL-ONE-BUFFER + review appended aa24f819d. Smoke of --fills running (/home/user/pr/out). Next: Results section from the smoke, PR into claude/disk-readers, done.
2026-12-22 22:22 UTC: Script change pushed a5776da87 (run.sh --fills, counters, MEM_MAX; summary.py fills); building release for a smoke run of --fills (FILL_SESSIONS='1 4' FILL_ROUNDS=1 FILL_MIB=4 ROUNDS=1 SESSIONS=1, 20 GiB series under /home/user/pr/s). Next: smoke, Results section, queue row FILL-ONE-BUFFER-LEVER + review, line doc, PR.
2026-12-22 22:16 UTC: Page pushed b869ecab1 (docs/disk-access/evidence/what-binds-first.md). Next: ADR memory row corrected in place + pointer; run.sh --fills stage, device/vmstat columns, MEM_MAX; summary.py fills; then the row for --fill-one-buffer, line doc, draft PR into claude/disk-readers.
2026-12-22 22:11 UTC: Read the brief, the ADR's Proposed section, asked-frame-readers.md, read_path.rs, quinn's send window (10 MB). Next: write docs/disk-access/evidence/disk-fills-first.md on claude/disk-fills-first (from claude/disk-readers), then the run.sh change.
2026-12-22 22:09 UTC: claimed. Next: the brief.

## Result

Page `docs/disk-access/evidence/what-binds-first.md` on `claude/disk-fills-first` (draft PR 678 into `claude/disk-readers`); theory, nothing timed.
(1) Derived from measured bandwidths, an assumed 8-core 10 Gbit/s host: wherever reads are cold the device fills first (NVMe ~65 sessions, a throttled volume ~4, at 103 Mbit/s); on a shared network volume the card, which carries cold bytes twice; the CPU first nowhere; the pool's 512 threads after the device.
(2) Four reads at once pay only below ~60–250 kB a frame and below the device's depth in sessions; above, under ~10 % gain for 4× memory held.
(3) quinn's default 10 MB send window (quoted) already hides a read, so the fill's second buffer is predicted to tie; the memory lever is the send window. The ADR's memory row (2 buffers a fill) corrected in place.
(4) Under memory pressure advised pages are read twice and, by refault activation (quoted from mm/workingset.c), crowd re-read studies.
Script: `run.sh --fills` (paced fills, a warm asker, send window 10/2 MB + A/A, `MEM_MAX`), device and page-cache counters on every row; two existing defects fixed (a `--past-ram` series written to the wrong path, a whole-disk device unnamed). Smoke run in a container, untimed.
Gate: stops at the wasm package (wasm-pack absent, not installed); no CI on a PR into this branch. Appended FILL-ONE-BUFFER and its review (the lab lever for the one-buffer arm).
Plain words: as sessions grow, the disk runs out first whenever the frames are not already in memory, long before threads or CPU, so the hosts' runs should measure the disk and what wastes it: bytes read twice when read-ahead outgrows memory. Each streaming session also holds up to 10 MB in the network library, more than the reader's own buffers; a 2 MB setting is now an arm of the run.
