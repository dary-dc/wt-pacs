state: done
started: 2026-12-06 09:46 UTC
heartbeat: 2026-12-06 09:50 UTC
by: fsVYD2Kv
outputs: findings in this file; the mutation page and runner in docs/queue/FMP4-WT-REVIEW/; nothing merged
## Resume
Done. Nothing owed by this row. The three corrections below (F1 to F3) belong to the evidence file's writer or the element's next
row; none blocks the recommendation.
## Result
Reviewed blind: `claude/us-element` at `bb5c22ce0`, `docs/video-containers/evidence/fmp4-wt.md` and `lab/element/fmp4/`. **No blocker.**
- Boxes against the sources (opened 2026-12-06, w3.org MSE ISO BMFF byte stream format; aomediacodec av1-isobmff): pass. `trun`
  flags 0x000701 (data offset, duration, size, flags; fields in the standard's order), `tfhd` default-base-is-moof with the offset
  to the mdat payload, `tfdt` version 1, `av1C` bit for bit as the record ("marker = 1; version = 1; seq_profile; seq_level_idx_0;
  seq_tier_0; high_bitdepth; twelve_bit; monochrome; chroma_subsampling_x; ..._y; chroma_sample_position"), the sequence header in
  configOBUs, sync 0x02000000 / non-sync 0x01010000 (depends_on 2 / 1, is_non_sync 0 / 1), temporal delimiters dropped,
  `av01` and `iso6` among the brands ("It SHALL have the av01 brand among the compatible brands"). A sync sample "SHALL be a Random
  Access Point ... Its first frame is a Key Frame": the writer marks frames i % G == 0, which are libaom's forced key frames at G 8.
- Cell B (derived, then exact on a synthetic clip): moof = mfhd 16 + traf (8 + tfhd 16 + tfdt 20 + trun 32) + 8 = 100; +8 mdat
  header, less the 20-byte payload header and the 2-byte delimiter: 86 a frame. forms.mjs on a synthetic 21-frame 552 x 421 clip
  (not the fixture, which is not on this host) printed 86 for every frame and a 629-byte init. The clip's total: 21 x 86 + 629 + 8
  (the init's own envelope) = 2 443, as §2 says.
- The verdict read from the rows: every median, range and A/A of §2 and §3.1 reproduces from the three rows files; the relay's
  voided opens move no LTE median by more than 0.6 ms; muxing 3.3 / 3.6 ms; the writer 92 lines, 83 of code. Labels right.
- F1 (correct in place): the diagnostic's own A/A spread is not reported, and by §1's rule it ties: M - S first picture +6.8 ms
  against an A/A of 7.9, frame 0 complete +5.2 against 5.9 (measured, rows-m-frame0.jsonl). "What is left ... was already there
  when frame 0's last byte reached the page" should read "not resolved by this diagnostic".
- F2 (correct in place): the "under one display period" argument does not stand as written. The callback can read before the
  append's `updateend` (median -1.7 / -2.5 ms, confirmed) and in some opens reports two frames presented (LOOP: S 14 of 20, C 9
  of 20), so a single open is coarse; but medians of ten paired rounds with an A/A of 4.4 ms do resolve below 16.7 ms. The 7.6 ms
  stands as measured; the recommendation stands on §1's own clause ("decides unless the code says otherwise, stated"): no wire
  change, no second stored form. It should say that, not the clock's grain.
- F3 (mutation): a dropped sync flag is killed (no picture, nothing buffered). A wrong `tfdt` survives every measure the probe
  records: with `tfdt` = 0 every append succeeds, a picture comes, the video ends, and only the buffered range (0.031 s, not
  0.656) and the painted frames (11, 6 dropped) show it; shifted by three frames it plays all 21 from 0.094 s. The writer itself is
  right (unmutated: buffered [0, 0.65625] = 21/32 s, 21 frames painted, none dropped), so §2's numbers stand; a product writer's
  test must assert the buffered range and the frames painted. Harness: `docs/queue/FMP4-WT-REVIEW/`.
- Minor: run.mjs takes the sequence header as `key.subarray(2, 4 + key[3])`: a one-byte size and no extension header, true for
  this clip's 13 bytes; the metadata path should carry the OBU as parsed, not by offset.
Fixtures: the evidence's rows (uscine_crc1, 21 frames, one patient, headless Chromium, software decode, one 4-vCPU container);
the mutation on a synthetic 21-frame 552 x 421 grey clip (libaom-av1 by forms.mjs), Playwright's Chromium headless, one run each.

For the owner, in plain words: the earlier row wrote the small MP4 wrapper the browser's video element needs around each
ultrasound frame, and measured whether the page or the server should write it. I checked the wrapper against the two standards
line by line and it is right; I recomputed the byte counts and every number in its tables from its raw rows, and they match. Two
sentences overstate what was shown: a follow-up check it ran is itself within its noise, so it explains less than it says; and the
argument that a 7.6 ms gap is "below what the clock can see" is wrong, since ten paired rounds do see it. The recommendation (the
page writes the wrapper) still holds, for the reason the protocol allowed: it keeps the wire and the server unchanged. Breaking the
writer on purpose showed one gap: a wrong timestamp still plays and still shows a picture in that test page, so the product's own
test must check that the whole clip is buffered in the right place.
