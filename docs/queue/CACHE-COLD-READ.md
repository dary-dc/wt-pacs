state: done
started: 2026-12-06 21:38 UTC
heartbeat: 2026-12-06 21:49 UTC
by: y7wwtahF
outputs: claude/cache-cold-read f8ae09797 (from main ab2cc0fb0; commits 5324b90f5..f8ae09797): docs/client/evidence/cache-options.md §7 and its rows in docs/client/evidence/cold-read-2026-12-06/; lab/devices/coldread.html, coldread.js, README.md §The cold read; lab/opfs-cache/cold-read/ (run.mjs, direct.py, summary.py); docs/client/design.md one line; docs/lines/client.md; no PR, nothing merged, nothing in the product
## Resume
Done 2026-12-06 21:49 UTC. Nothing to resume. Next: CACHE-COLD-READ-REVIEW (a session that is not y7wwtahF): git diff ab2cc0fb0 f8ae09797 on claude/cache-cold-read;
rerun `node lab/opfs-cache/cold-read/run.mjs --rounds 8 --frames 48 --out DIR` and `python3 lab/opfs-cache/cold-read/summary.py DIR/rows.jsonl`.
Gate: scripts/gate.sh --quick --no-browser stops at its prerequisites here (no wasm-pack, no wasm32 target; client/transport/wasm/pkg not built;
no product file changed); run instead and passed: comment_budget.sh, check_links.py (0 unresolved), check_personal_paths.sh, web-files_test.sh,
lab/devices/plan.test.mjs, collector_test.py, client/transport/cache.test.mjs.
## Result
1. **No lever in the browser** (S): the File System standard's handles have no cache or direct option; Chromium opens OPFS files with plain open()
   (file_posix.cc at b796ea3c, no O_DIRECT). The miss is forced below it with docs/adr/disk-access.md's own cold lever: a fresh O_DIRECT copy of the
   frame's file between the two browser processes, mincore showing 0 of 4 161 pages resident. No page cache evicted.
2. **Measured** (one 4-vCPU cloud container, ext4 on a virtual disk, Chromium 158 headless, the product's cache.js, 8 rounds x 48 frames of
   17 039 360 B, arms D1 P1 D2 P2 by frame rotated by round, three A/As): first read + XXH3 from disk 25.8 / 25.9 ms, from the page cache in a new
   process 23.2 / 22.4, read again 22.6 / 22.0; D - P +3.4 ms (1.1-5.8) 8/8 rounds, inside the D twins' widest A/A round (6.0). 384/384 reads whole.
   Saturates at two readers at once (~1.15 GB/s). Mutant (+10 ms in each first read): +10.9 ms there, nothing elsewhere: killed.
3. **Against the re-decode** (other runs, not interleaved): the view 97.1 ms WebCodecs (3.7x the cold read), 135.0 dav1d; the exact HTJ2K unit 57.1 ms
   (2.2x). Break-even read rate, worst case (D): 230 MB/s for the view, 500 MB/s for the exact frame.
4. **Verdict** (scope: one cloud host whose disk's backing is unknown, one engine, one frame size): reads pay cold on this host; the phone still
   fails on writing (127 measured and the CDD class V floor of 150 MB/s, against ~358 MB/s), so coded only stands, unchanged. The phone's P1 is
   written as a local protocol (cache-options §7.5; commands in lab/devices/README.md §The cold read), the page's phone mode tested through
   collector.py headless; not run on a phone.

For the owner: the question was whether reading a big decoded slice back from the browser's storage, when it is not already in memory, is faster
than decoding it again. The browser gives a page no way to skip the operating system's memory copy of a file, so I used the same trick the server's
disk tests use: between closing the browser and reopening it, the slice files are replaced by copies written straight to disk, so nothing of them
sits in memory, and the system's own count confirms it. On a cloud machine, reading one 17 MB slice back and checking it took about 26 ms from disk
and about 23 ms from memory, against about 97 ms to decode the same slice again: reading wins by almost four times there. Most of those 23 ms is the
browser's own copying and the check, not the disk. Two limits: the cloud machine's disk is virtual and may itself be cached by the host, so this is
not a phone's or a laptop's flash; and on the phone we measured, the storage cannot even write the slices as fast as the decoders produce them, so the
recommendation stays: keep only compressed slices. A phone test is written (about 15 minutes) if you want the phone's own number for the record.
