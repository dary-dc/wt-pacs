state: done
started: 2026-12-24 02:20 UTC
heartbeat: 2026-12-24 03:16 UTC
by: mkY9Snhc
outputs: claude/view-memory-by-device, 2de315702, PR 801

## Resume

2026-12-24 03:14 UTC: 05:05: page done at 4e2e28972 (§0-§7), rows pushed; next: gate --quick, draft PR, queue's held build row, done
2026-12-24 02:56 UTC: 04:10: round 0 rows pushed; run continues (rounds 1-2)
2026-12-24 02:46 UTC: 03:50: counted run started (20 cells x 3 rounds, dbts_b_max-q8-g1) into lab/view-memory/rows/rows.jsonl; protocol at 827e9a812; if stalled: rerun with FIRST=<next round> on the same OUT
2026-12-24 02:35 UTC: 03:30: §1 sources pushed; encoding demo-series dbts_b_max (scripts/demo-series.sh demo-series dbts_b_max); next: smoke the rig at one cell, then RUNS=3
2026-12-24 02:24 UTC: 03:05: protocol + rig pushed (memory-window-by-device.md §0, lab/view-memory/run.mjs); building fixtures (ingest/tools.sh, demo-series dbts_b_max); next: run DIR=demo-series ID=dbts_b_max-q8-g1 RUNS=3 node lab/view-memory/run.mjs
2026-12-24 02:20 UTC: 02:25: branch claude/view-memory-by-device from release-v0 8d8f81d40; sources research running; next: count the product's memory (store.js, frame-buffer.js, decoders), then Chromium under cgroup limits
2026-12-24 02:20 UTC: claimed. Next: the brief.

## Result

Page: docs/client/evidence/memory-window-by-device.md on claude/view-memory-by-device at 2de315702, draft PR 801 into claude/release-v0. Protocol pushed at 827e9a812 before the first counted row.
Sources (§1): no browser gives a page its free memory or a pressure warning. navigator.deviceMemory is Chrome only (1/2/4/8 on Android). A kill is not observable before it happens. An app sees os_proc_available_memory (iOS) and MemoryInfo (Android).
Measured (§2–§3), headless Chromium in a cgroup with a load holding L/4, on dbts_b_max (26 MiB frames), 3 rounds × 20 cells. Fixture limits: one container, 4 cores, no GPU, no swap; not a phone.
  The tab is about 430 MiB plus the window; a cine adds 130–330 MiB, so transferred frames keep the tab bounded.
  At 512 MiB every window died. At 1 GiB every window died, 64 MiB included. At 2 GiB only the 1 GiB window died. At 4 GiB all lived.
  Every death (33 of 33) was an OOM kill of the renderer with nothing seen in the page first.
  The scroll median was 72–102 ms at every window. Going back 5 frames was a hit from 9 frames up (18–48 ms) against 194–295 ms below. The jump to frame 0 was a miss at every window.
Gate --quick: stops at check_links on 3 links already broken at release-v0 8d8f81d40. Line-doc size passes after trimming client.md.
Appended rows: VIEW-MEMORY-REPORT (the report's memory fields, §5) and its review.
Owner decision (provisional on the phone check, §6, about 20 minutes a phone): keep the 256 MiB constant now; decide the Chrome device class, or a smaller constant, only if a phone reloads at 256 MiB; and choose whether a stored "last load died" boolean may enter the report.
