state: done
started: 2026-12-06 16:20 UTC
heartbeat: 2026-12-06 16:32 UTC
by: ffWQZQ6A
outputs: claude/hardware-table b11f99cb7 (lab/av1/bytes/view-420/view420.py), 18cc24abd (docs/decode/hardware.md §20, §On one screen's line, Contents; the cell's rows in lab/av1/bytes/view-420/rows/dbts_b1-q8-2026-12-06/; docs/lines/codecs.md), 879b5d0ee (the folder's README); nothing built in the product; no PR (the row names none); not merged
## Resume
Done 2026-12-06 16:32 UTC. Nothing to resume. DBT-HW-VIEW-REVIEW is next (a session that is not ffWQZQ6A).
## Result
docs/decode/hardware.md §20 on claude/hardware-table. Theory with sources quoted (AV1 Annex A at 5e04f3f75e73; Android
MediaCodecInfo.java at 1cdfff555f4a), one bytes cell measured.
* Form (S, M): Android's API names AV1 profiles only as "4:2:0"; the S23 refused 4:0:0 at flush (§19), so the view would be
  recoded 4:2:0 with neutral chroma at 10 bits (the ingest writes that form for 8-bit only).
* Size (S, D): 2560 x 3328 = 8 519 680 samples, level 5.0 at least (MaxPicSize 8912896); the S23 declares 8192 x 8192 and 138 240
  blocks (dbts_b1: 33 280); Tensor refuses it; Android promises 1080p and, of class V, level 4.1 only.
* Back (M, 256x256): RGBA at 8 bits, off by one on 30-75 % of 10-bit samples: no digest check; a narrow window shows ~w/4 greys.
* Gain (D from declarations, not decoded): software 122-178 ms a frame on the phone (measured); 4.3 ms by the S23's declared
  point, 31 ms at level 5.0's floor. At 256x256 hardware was not faster (measured). Energy: not known.
* Bytes cell (M, dbts_b1, Q 8, G 1 and G 8, 50 frames, aomenc 3.15.1 at the view's settings): 4:2:0/4:0:0 = 0.9996 (G 1) and
  1.0000 (G 8), per frame 0.9905-1.0023; PSNR 51.94/51.94 and 52.05/52.04 dB, SSIM equal to 5 digits, e_N/sigma 1.76/1.76 and
  1.74/1.74; chroma 512 in all 100 decoded frames; the mutant (V fed at 600) flagged 50 of 50.
* A phone cell for the clip probe written (§20.5), not run; owed: a 10-bit form writer in hwclip.py and its 10-to-8-bit read rule.
Fixtures and limits: one volume of one dataset, Q 8 only, one encoder preset, one cloud container; no phone, no hardware decode at
the view's size; the phone numbers quoted are one Galaxy S23 (256x256 units) and one Android phone's software decodes.
Checks: scripts/comment_budget.sh and scripts/check_links.py green on the branch; the full gate not run (docs and a lab script).

For the owner, in plain words: a phone's video chip could decode the DBT preview only if we stored it in a slightly different
layout (with two blank colour planes), and that layout turns out to cost nothing: the same size and the same picture quality,
measured on one volume. But the chip hands the picture back as an ordinary 8-bit colour image, so two things the preview has
today would be lost: we could no longer check every frame against its fingerprint, and window and level would work on 256 grey
steps instead of 1 024, which shows as banding in a narrow window. What it might buy is speed: our phone takes 122-178 ms to
decode one such frame in software, and the chip's own specification suggests a few to about 30 ms, but nobody has timed it at
this size, and on small test frames the chip was not faster. It also needs a phone whose chip accepts a picture this large,
which Android does not promise (Pixels refuse it). So: no change to the product; the phone test in §20.5 is what would tell
whether the speed is real and worth an unchecked display path, which would be your call.
