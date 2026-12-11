state: done
started: 2026-12-11 17:42 UTC
heartbeat: 2026-12-11 18:28 UTC
by: 646bBL9q
outputs: claude/us-group-one-bytes 9edba0065 (docs/av1/groups.md last section, rule c615ba0c9 before any encode; lab/av1/group-one/bytes.py, run.sh, report.py, mutants.txt, rows/; docs/lines/codecs.md); no PR (the brief asks none)

## Resume

18:28 UTC: done. Nothing to resume.

17:51 UTC: fixtures fetched (7 sets, digests pinned); smoke: usb_cine G16 Q8 403 348 B (= groups-1 row), G1 1 451 820 (-0.02 %).
Running in the worktree of claude/us-group-one-bytes: lab/av1/group-one/run.sh usb_cine uscine_crc1 uscine_crc2 uscine_crc3
usb_cine_long ustrus_1 ustrus_2 (rows to lab/av1/group-one/rows/timed.jsonl, ladder.jsonl; about an hour). If stalled: rerun
the cells missing from the rows only (bytes.py SET:G:Q:REPEAT), then write report.py (checks, tables, link seconds).

17:46 UTC: the rule pushed (claude/us-group-one-bytes c615ba0c9, docs/av1/groups.md last section). aomenc/aomdec 3.15.1 built
by ingest/tools.sh (dav1d step fails: no meson; not needed). Next: OUT=lab/av1/data lab/av1/fetch_data.sh usb_cine usb_cine_long
uscine_crc1 uscine_crc2 uscine_crc3 ustrus_1 ustrus_2; then lab/av1/group-one/bytes.py (the cells of the rule), rows pushed as
they land under lab/av1/group-one/rows/.

## Result

1. **Checks (all held, each failed on a mutant)**: keyframes exactly at multiples of G in 175 cells; bytes equal across 3 interleaved repeats; usb_cine G16 Q8 403 348 B byte-equal to the groups shard-1 row, G1 -0.02 %; the 1/G model (bytes = keys x K + rest x P) predicts G2/4/16 within -4.6..+3.0 %.
2. **Bytes, G1 / release's G8, Q8 (measured)**: breast cines x3.12 (usb_cine), x2.78 (usb_cine_long); liver clips x1.96-2.10; prostate sweeps x1.27-1.28. G2 already x1.39-1.88, G4 x1.10-1.24. A G1 frame is 21-29 kB on every set.
3. **Equal quality**: equal Q favours G1 (mean PSNR +0.65 dB on usb_cine, +0.1-0.2 elsewhere). At G1's Q8 PSNR (derived from the Q4/8/12 ladder) G1 is x2.9 / x2.6 (breast), x1.9-2.1 (liver), x1.25 (sweeps) of G8.
4. **Encode CPU per frame (measured, one thread, this host)**: G1 132-154 ms, G8 46-67 ms; G1 runs one aomenc a frame.
5. **Download (derived, bytes / ((1-loss) x rate))**: usb_cine whole clip 0.59 s vs 0.19 s on LOSS (20 Mbit/s), 1.16 vs 0.37 on policer-10; usb_cine_long 4.43 vs 1.59 s on LOSS, 8.76 vs 3.16 on policer-10.
6. **Fixtures and limits**: usb_cine, usb_cine_long (one lossy-sourced clip), uscine_crc1-3 (one liver series), ustrus_1/2 (sweeps, not a time series); grey 8-bit only (the view refuses RGB: usb_cine_rgb, us_liver out); release settings only (lag 0, speed 6, q pinned); one 4-vCPU container, load <= 1.08 during timed cells; no phone, no decode timed.
7. Gate: --quick --no-browser stops at its prerequisites (no WASM build here); comment budget ok.

**For the owner, in plain words**: in a coded clip, a keyframe is a full picture and the frames after it store only what changed. A video element can only start decoding at a keyframe, so stepping back through a clip is cheap only if every frame is a keyframe (a group of one). That is the price measured here. On the breast ultrasound clips a keyframe is about 22 kB and a "changes only" frame about 5 kB, so making every frame a keyframe makes the clip about three times larger than today's groups of eight (1.45 MB instead of 0.47 MB for 64 frames); on the liver clips, where frames change more, about twice; on the prostate sweeps, a quarter more. At the same picture fidelity the factor is a little smaller (about 2.9 on breast), because the all-keyframe clip is also slightly sharper at the same setting. In time, a 64-frame breast clip goes from 0.2 to 0.6 s on a 20 Mbit/s lossy link, and a 515-frame clip from 1.6 to 4.4 s. Groups of two or four sit between (x1.9 and x1.2 on breast). Encoding takes two to three times the CPU. Whether a cheaper step back is worth tripling the clip is the trade-off; the step cost itself is measured elsewhere (ELEMENT-SEEK-DECODES, protocol B cell S).
