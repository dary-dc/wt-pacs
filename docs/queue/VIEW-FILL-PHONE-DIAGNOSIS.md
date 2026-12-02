state: done
started: 2026-12-02 03:07 UTC
heartbeat: 2026-12-02 03:16 UTC
by: JZ57YPDD
outputs: claude/view-fill-phone a9424daca (docs only: docs/decode/README.md section The view's fill on a phone, diagnosed; docs/lines/client.md); docs/queue/VIEW-FILL-PHONE-DIAGNOSIS/ (conc.py, stat.py, read-back-bench/ with rows.jsonl)

## Resume

Done. Nothing left in this row. The phone cells it names (the copyTo buffer reused; the view at 2-4 tile columns; G 1
against G 8; a per-thread trace of one fill) are not queued: a coordinator or next week's queue decides.

## Result

* **What binds** (measured, 11-22 rows, 8 view and 8 exact loads of dbts_b1): the decode. Three decoders all busy for
  83 % of the view fill (3106 of 3746 ms), no moment without a decode after the first start, the next unit ready
  0.17 ms after its decoder frees; 22.66 MB at >= 568 Mbit/s is <= 0.32 s (derived). A fourth decoder: no gain (bench).
* **Round 2** (12-01, 32 loads, PR 447's overlap in): 2.41 s, against 11-22's 3.75 s; across days, not interleaved,
  so not a measurement of the overlap. It sits near the bench's three-decoder rate (48 against 43.7 ms a frame).
* **Per frame**: the read-back copies 25.6 MB (Chromium returns monochrome as three planes, source quoted) and packs
  17 MB; ~22.5 k minor faults a view frame against ~14.2 k exact (measured, /proc). Cloud check (4-core host, headless
  Chromium 158, synthetic frame): read-back 34.9 ms a frame, 20.7 with the copyTo buffer reused (-41 %).
* **Not yet known**: why a frame takes 173 ms in the fill against 113 in the bench (x1.5); whether the view's one
  tile binds (Chromium gives each decoder 8 threads, source; theory only).
* **G 8 buys little**: a view keyframe is x1.013-1.014 an inter frame (dbts_b1, dbts_a1); G 1 would cost +1.1-1.2 %
  bytes (derived on an assumption). This questions WINDOW-V0-DESIGN's premise; its review should read it.
* Levers and costs: the section's table. No product change; no owner decision needed.
* Fixtures and limits: one premium phone, one home Wi-Fi link, two DBT volumes (dbts_b1 50 x 2560x3328 10-bit,
  dbts_a1's cut), view Q 8 G 8 one tile, software decode; no wire time or per-thread CPU recorded; no ultrasound;
  the cloud check is x86 with a synthetic frame.

*For the owner:* on a fast home link the view arrives in a third of a second, then waits for the phone to decode it.
The three decoders are already busy almost all the time, and a fourth does not help. The phone is simply doing a lot
of work for each slice: it decodes a 10-bit picture of 8.5 megapixels, then copies about 43 MB in memory to hand it to
the painter. Monday's round had a change that overlaps that copy with the next decode, and the fill went from 3.7 s to
2.4 s. Those two runs were on different days, so treat the drop as likely but not proven. The exact series still
fills faster on that link (1.7 s), because its decoder is four times cheaper per slice; it only loses when the link
is slow. Three cheap things could cut the phone's work further, and each needs one timed phone cell: reuse one copy
buffer instead of a fresh one per slice (41 % less copy time in the cloud); code the view in 2-4 tiles so one slice
can use several cores; and, as a side finding, groups of 8 frames save almost no bytes on these volumes (about 1 %),
so single-frame groups would make the window and the cache simpler for about 1 % more data.
