state: done
started: 2026-12-12 18:31 UTC
heartbeat: 2026-12-12 20:27 UTC
by: mLZwkoPw
outputs: claude/us-element-bench at addca8ad6 (draft PR 526, no new PR): bench.mjs and bench-read.mjs (ca96474b2), rows lab/element/paths/rows/bench-2026-12-12-origin.jsonl and -origin-long.jsonl, docs/design/us-element-bench.md §2, §4.1 to §4.4, docs/lines/codecs.md

## Resume

2026-12-12 20:27 UTC: done. Gate green on addca8ad6 in 963 s (PATH with the ingest venv; REGISTRY=mirror.gcr.io/library; skipped as logged: dependency audit, link-profile namespace test, native painter and window checks, stacks end to end, cross-codec arm and Firefox, web host check). Nothing running.

2026-12-12 20:05 UTC: 48 of 48 rows, page §4.1, §4.2, §4.3 struck in place, §4.4 written, line doc codecs.md updated (addca8ad6). Running scripts/gate.sh on the branch (log /tmp/claude-0/s/gate.log). Next: result, done, DONE.log.

2026-12-12 19:56 UTC: three clips done, 36 of 36 rows, pushed (15c5389c9). From navigation: loopback E and U tie O on all three; at 2 Mbit/s E worse on the two small clips, ties on ustrus_1, U worse on all. Mutant (bench-read on firstRafMs) restores the old better calls. Offset nav minus issuedAt, medians: O 95-107 ms loopback, 477-491 shaped; E and U 152-169, 1730-1759. Waiting on usb_cine_long (6 of 12). Next: its cells, §4.4 and the struck cells, gate, PR comment none (the review row reads the branch), done.

2026-12-12 18:54 UTC: built. Docker Hub refused the nginx pull (429): REGISTRY=mirror.gcr.io/library, the same digest. Running /tmp/claude-0/s/run.sh (log /tmp/claude-0/s/run.log): bench.mjs 2 rounds O E U on uscine_crc1, uscine_crc2, ustrus_1 into lab/element/paths/rows/bench-2026-12-12-origin.jsonl, then usb_cine_long into bench-2026-12-12-origin-long.jsonl; about 65 min. If stalled: rows already in the files are kept; rerun the missing sets only.

2026-12-12 18:48 UTC (first written 19:12 by a typing slip): M1 to M4 answered on the page (pushed). The first build stopped at wasm-pack (absent): cargo install wasm-pack, then /tmp/claude-0/s/build2.sh (WASM, decoders, series, MP4s). Next unchanged: the bench, the mutant, §4.4.

2026-12-12 18:45 UTC: ca96474b2 on claude/us-element-bench: bench.mjs's firstOf returns navigationMs (rAF t, from performance.timeOrigin) beside firstRafMs (from issuedAt, the old origin); bench-read.mjs reads navigationMs (old rows: no data). Building in /home/user/wt-pacs (/tmp/claude-0/s/build.sh: venv, ingest/tools.sh, series-server, WASM, series.sh to /home/user/series for the four clips, their MP4s). Next: the full bench, 2 rounds, three clips then usb_cine_long alone, as the original (NODE_PATH=$(npm root -g) node lab/element/paths/bench.mjs /home/user/series ROWS.jsonl --rounds 2 [--sets usb_cine_long]); first-frame cells from it, the mutant (bench-read on firstRafMs), the page.

2026-12-12 18:31 UTC: claimed. Next: read B1 and M1 to M4 in docs/queue/US-ELEMENT-BENCH-REVIEW.md, then bench.mjs's firstOf and lab/viewer/levers.js's origin.

## Result

1. B1 closed: bench.mjs times every arm's first frame from navigation start (the rAF timestamp, from performance.timeOrigin), the old issuedAt-based value kept beside it in each row; bench-read.mjs reads the new one (the first run's rows read "no data" there).
2. Checked by reading and mutant (measured, same rows): the gap between the origins is O 95-107 ms loopback, 477-491 ms at 2 Mbit/s; E and U 152-172 ms, 1730-1759 ms. The extra 50-70 ms and ~1.25 s is B1's bias. Mutant (reader on the old field) restores the first run's "E better at 2 Mbit/s" on every clip.
3. Re-run: 48 rows, 2 rounds, interleaved and mirrored, four clips, no run lost, 48 of 48 exact frames lossless, T1 and T2 held, busiest cell 2.65 of 4 cores.
4. From one origin: loopback, E and U tie O on all four clips. 2 Mbit/s: E worse on uscine_crc1 (2694 vs 2079 ms) and uscine_crc2 (2434 vs 2111), ties on ustrus_1 and usb_cine_long; U worse on all four (3.2-21.4 s). No element arm is better on any first frame. "E is the fastest first frame on a slow link" is withdrawn, struck in place.
5. M1 (three changes after data, T2's now declared), M2 (on-time low edge calls printed, why not read), M3 (step medians do not resolve, p90 carries), M4 (renderer swap, under every margin) answered on the page.
6. The verdict holds: the baseline (O) stays. Not fixed here: lab/element/paths/race.mjs's firstRafMs has the same issuedAt origin (the dry run's and phone protocol's reader); a row of its own if those numbers are used again.
Fixtures and limits: four public ultrasound clips at Q 8 G 8; headless Chromium 158, software decode, one 4-vCPU container, loopback and a 2 Mbit/s token bucket without delay or loss; nginx at the image's digest pulled through mirror.gcr.io. Nothing about a phone or a real link.

**For the owner, in plain words.** The review found the stopwatch for the first picture started at different moments: for our decoder before the page fetched the clip's description, for the two video-element ways after it and after loading their extra code. I restarted every stopwatch at the same moment, when the browser begins loading the page, and ran the four clips again. The head start was real and sizeable: about a twentieth of a second on a fast connection and about one and a quarter seconds on the slow 2 Mbit/s link. With it removed, the video element is never faster at showing the first picture: on a fast link all three are level, and on the slow link the element is slower on the small clips and level on the large ones, while playing the MP4 by URL is slower everywhere. So the one advantage the bench had credited to the element is gone, and the conclusion is now stronger: our own decoder stays.
