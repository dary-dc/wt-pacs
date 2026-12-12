state: done
started: 2026-12-12 16:10 UTC
heartbeat: 2026-12-12 18:25 UTC
by: GV9Aa7u8
outputs: claude/us-element-bench fa5f2a109, draft PR 526 into claude/release-v0; docs/design/us-element-bench.md; lab/element/paths/bench.mjs, bench-read.mjs, web.mjs; rows lab/element/paths/rows/bench-2026-12-12.jsonl, bench-2026-12-12-long.jsonl

## Result

1. Rule committed before any row (9a2bfe24e); one change after the smoke run and before the measured rows (counts have no margin, T3 gates only the far seek), said in §2.
2. Fixtures: uscine_crc1 (21 frames), uscine_crc2 (25), ustrus_1 (280, 5.6 MB), usb_cine_long (515, 3.95 MB), each a Q 8 G 8 4:2:0 view plus its exact series. Limits: headless Chromium 158 with software decode and SwiftShader, on loopback in a 4-vCPU container. The shaped tab ran at 2 Mbit/s through tbf, with no delay or loss. Two rounds, 48 fixtures, none lost. Busiest cell 2.7 of 4 cores.
3. Checks: T1 (HTTP/3) held. T2 (shaping) held. T3 failed for U on three clips, because each was fetched in one 206: no far-seek claim for U there. 48 of 48 exact frames ended lossless.
4. Measured: the element arms (E and U) cost 31-38 % less CPU playing and 40-180 MB less PSS. Paused steps took 33-50 ms against O's 16 ms. Steps and scroll cost 3-4x the CPU.
5. E never shows a far frame sought during the load (16 of 16 rows). The video clamps at the buffered end and never re-seeks. This is a ?play=element defect; theory: set the MediaSource's duration (not built).
6. U on a 2 Mbit/s link: first frame 17.7 s (3.95 MB clip) and 19.6 s (5.6 MB). This matches FFmpeg's default 5 MB probesize (theory). U's far seek never landed on ustrus_1.
7. By the rule the baseline O stays. Phone protocol written (§5); `bench.mjs --phone` owed.
8. Gate OK in 837 s on a92d7a734 (later commits: docs only). Skipped as logged. wasm-pack installed from crates.io: the binary download was refused.

**For the owner, in plain words.** We compared three ways for the page to play an ultrasound clip. The first is ours: our own decoder, which decodes every frame once and keeps it in memory. The second is the browser's video element, fed our frames. The third is the video element loading an MP4 file by URL. All three ran in a headless browser on one machine, so none of this predicts a phone.

The video element is cheaper while a clip loads and plays, and it uses less memory. But each paused step back or forward is a seek: it has to decode from the last key frame. So a step takes two to three screen refreshes instead of one, and stepping or scrolling uses three to four times the CPU.

Two problems decide it. First, with the element fed our frames, jumping far ahead while the clip is still loading never shows the frame you asked for. That is a bug in that mode, with a likely one-line fix. Second, the MP4-by-URL mode shows nothing until the browser has read the whole clip, or about 5 MB of it. On a 2 Mbit/s link that is 18-20 seconds for the larger clips.

So our decoder stays the product's path. If the element is pursued, the bug should be fixed first, and the same cells measured on the phone, where its hardware decoder could change the cost picture. A follow-up row for the defect is recommended (E-FAR-SEEK-FIX), not queued by this row.

## Resume

2026-12-12 18:25 UTC: done. Nothing running; dockerd and tc left clean.
2026-12-12 18:07 UTC: all four clips measured and written (20cab33f2). Running: scripts/gate.sh on the branch (/tmp/claude-0/s/gate.log). Next: the draft PR into claude/release-v0, done.

2026-12-12 17:40 UTC: three clips measured and written (us-element-bench.md §4, rows bench-2026-12-12.jsonl, c0488bba6). Running: usb_cine_long alone, 2 rounds, into rows/bench-2026-12-12-long.jsonl (/tmp/claude-0/s/run4.log). Next: §4.3 for it, the gate on the branch, the draft PR into claude/release-v0, done.

2026-12-12 16:53 UTC: first run aborted (harness: the next set's pair started before the last freed its ports; U's 5.6 MB clip never buffered whole while paused), both fixed and pushed. Measured run restarted 16:53 into lab/element/paths/rows/bench-2026-12-12.jsonl. usb_cine_long's archive now fetched: its series after the run, then a second campaign on it alone.

2026-12-12 16:38 UTC: the measured run started 16:27 (2 rounds, O E U, uscine_crc1, uscine_crc2, ustrus_1, 2 Mbit/s), rows to lab/element/paths/rows/bench-2026-12-12.jsonl in /home/user/rel (pushed when done). §5 the phone protocol pushed.

2026-12-12 16:27 UTC: harness smoke-tested on uscine_crc1 (rows in the session only). Found: E never shows a far frame sought during the load (the video clamps currentTime at the buffered end, then never re-seeks); U fetches a small clip whole in one 206 before frame 0. url.mjs passes on web.mjs (and its mutant). usb_cine_long archive download cut twice by the proxy (resuming). Next: the full run, 2 rounds, uscine_crc1, uscine_crc2, ustrus_1 (+ usb_cine_long if fetched), --rate 2mbit; rows to lab/element/paths/rows/bench-2026-12-12.jsonl. Commands: README of the branch, docs/design/us-element-bench.md §3; REGISTRY=mirror.gcr.io/library; dockerd started by hand.
2026-12-12 16:14 UTC: the rule committed (docs/design/us-element-bench.md at 9a2bfe24e). Building in /home/user/rel: ingest tools (meson pip-installed), series-server, WASM, series.sh for uscine_crc1, uscine_crc2, ustrus_1, usb_cine_long. Next: lab/element/paths/web.mjs (nginx factored from url.mjs), bench.mjs, bench-read.mjs; run 2 rounds; tbf on lo for the shaped tab.
2026-12-12 16:10 UTC: claimed. Next: read the brief's inputs (client/view-element/, the MP4 path from US-MP4-H3-BUILD on claude/release-v0, lab/element/), write the theory and the rule, then the bench.
